# -*- coding: utf-8 -*-
"""Share the original 7-pass lens across moving rows, keep other rows in a single batch."""
from __future__ import division
import traceback
from opal.core import pair


def span(top, bottom):
    return pair(512.+4.*top,512.+4.*bottom)


def pack(frame, rest):
    return dict(frame=list(frame),tune=list(rest[:4]),data=list(rest[4:]))


def controls(dpr, clip, a, b=None):
    if a and not b:
        tune,data=a.exact()
        return dict(frame=[a.zoom,0.,dpr,clip],tune=tune,data=data)
    return dict(frame=[a.zoom if a else 0., b.zoom if b else 0., dpr,clip],
                tune=a.vectors() if a else [0.]*4,data=b.vectors() if b else [0.]*4)


def parameters(dpr, layout, clip, cards, lenses, drum, menu=None):
    side,left,right = layout
    c=span(*clip)
    rects=[c]+[span(*s) for s in cards]
    result={'opal_sheet':pack([side,left,dpr,right],(rects+[0.]*8)[:8])}
    popup=menu and menu[0][1]==-4.
    active=[] if popup else sorted([l for l in lenses if l.enabled and l.energy()>.00015],
                  key=lambda l:-l.energy())[:4]
    rest=[l.still() for l in lenses if l not in active]
    result['opal_rest']=pack([left,right,dpr,c],(rest+[0.]*8)[:8])
    if len(rest)>8:
        result['opal_rest_more']=pack([left,right,dpr,c],(rest[8:16]+[0.]*8)[:8])
    if len(active)>1:
        result['opal_after']=controls(dpr,c,*active[1::2])
    if active:
        result['opal_glass']=controls(dpr,c,*active[::2])
    if menu and len(active)<2:
        result['opal_after' if active else 'opal_glass']=dict(frame=[0.,menu[0][1],dpr,c],tune=menu[1],data=menu[2])
    if drum and not popup:
        x,y,scale,count=drum
        result['opal_ink']=dict(frame=[x,y,dpr,scale],tune=[clip[0],clip[1],len(count.cols),int(count.digits)],data=count.vectors())
    return result


ORDER=('opal_sheet','opal_rest','opal_rest_more','opal_glass','opal_after','opal_ink')
SURFACES=('opal_glass','opal_after')


class Pipeline(object):
    def __init__(self, post):
        self.post=post
        self.owned=[]
        self.sent={}
        self.extent=None
        self.fault=None

    def close(self):
        for name in self.owned[::-1]:
            try:
                if self.post.SetEnableByName(name,False) is not False:
                    self.owned.remove(name)
            except Exception:
                traceback.print_exc()
        self.extent=None
        self.sent.clear()

    def send(self, extent, params):
        if self.fault:
            return False
        try:
            if self.extent!=extent:
                self.close()
                if self.owned:
                    raise RuntimeError('Cannot release previous list')
                self.extent=extent
            enabled=False
            for name in ORDER:
                needed=name in params
                if needed==(name in self.owned):
                    continue
                if needed:
                    self.owned.append(name)
                if self.post.SetEnableByName(name,needed) is False:
                    raise RuntimeError('Cannot activate '+name)
                if not needed:
                    self.owned.remove(name)
                enabled=True
            if enabled:
                self.sent.clear()
                for name in SURFACES:
                    if name in params:
                        for mip in range(5):
                            if self.post.PostPassResultToOtherPass(name,mip,name,6,3+mip) is False:
                                raise RuntimeError('Missing mip %s/%s'%(name,mip))
            for name in self.owned:
                for key,vec in params[name].items():
                    if self.sent.get((name,key))!=vec:
                        if self.post.SetParameter(name,key,vec) is False:
                            raise RuntimeError('Cannot upload %s/%s'%(name,key))
                        self.sent[name,key]=list(vec)
            return True
        except Exception as exc:
            self.fault=str(exc)
            traceback.print_exc()
            self.close()
            return False
