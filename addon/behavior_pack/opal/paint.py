# -*- coding: utf-8 -*-
"""Bilinear type and icons on actual JSONUI images over the post-process surface."""
from __future__ import division
from opal.glyphs import GLYPHS
from opal.core import text_value

INK=(.10,.10,.115)
GREY=(.46,.46,.50)
SUB=(.37,.37,.40)
BLUE=(.0,.478,1.)
WHITE=(1.,1.,1.)
HAIR=(.796,.796,.817)
MUTED=(.66,.66,.69)


def place(item,x,y,w,h):
    item.SetSize((max(w,.01),max(h,.01)))
    item.SetPosition((x,y))


def clean(s):
    t=text_value(s).replace(u'%%',u'%').strip()
    while u'§' in t:
        n=t.index(u'§')
        t=t[:n]+t[n+2:]
    return t.strip()


class Canvas(object):
    def __init__(self, node, parent, key, clip=False):
        self.node=node
        self.name=key
        kind='opal.menu' if key=='menu' else 'opal.clip' if clip else 'opal.pane'
        self.parent=node.CreateChildControl(kind,key,parent,False)
        self.pool={}
        self.used=set()
        self.state={}
        self.bounds=None
        self.s=1.
        self.changed=False

    def begin(self,s,x,y,w,h):
        self.s=s
        bounds=(x*s,y*s,w*s,h*s)
        if bounds!=self.bounds:
            self.bounds=bounds
            place(self.parent,*bounds)
        self.used.clear()

    def end(self):
        for key in self.pool:
            if key not in self.used and key in self.state:
                # Art and labels have no input targets. Clearing just their
                # opacity avoids a synchronous relayout on every recycled row.
                self.pool[key].SetAlpha(0.)
                del self.state[key]

    def item(self,key,label=False,layer=6):
        key=('t' if label else 'p'+str(layer))+key
        self.used.add(key)
        if key not in self.pool:
            element=self.node.CreateChildControl('opal.label' if label else 'opal.art'+str(layer),key,self.parent,False)
            self.pool[key]=element.asLabel() if label else element.asImage()
            self.changed=True
        item=self.pool[key]
        return key,item

    def art(self,key,asset,x,y,w,h,color=WHITE,alpha=1.,layer=4):
        if w<=0. or h<=0. or alpha<.001:
            return
        key,item=self.item(key,False,layer)
        size=(w*self.s,h*self.s)
        pos=(self.s*x,self.s*y)
        old=self.state.get(key)
        val=(asset,color,alpha,size,pos,layer)
        if old==val:
            return
        if not old or old[0]!=asset:
            u,v,a,b=GLYPHS[asset]
            item.SetSpriteUV((u,v))
            item.SetSpriteUVSize((a,b))
        if not old or old[1]!=color:
            item.SetSpriteColor(color)
        if not old or old[2]!=alpha:
            item.SetAlpha(alpha)
        if not old or old[3]!=size:
            item.SetSize(size)
        if not old or old[3:5]!=val[3:5]:
            item.SetPosition(pos)
        self.state[key]=val

    def icon(self,key,asset,x,y,dim,color=WHITE,alpha=1.):
        self.art(key,'@'+asset,x-dim*.5,y-dim*.5,dim,dim,color,alpha,6)

    def text(self,key,text,x,y,points=12.6,color=INK,align=0.,limit=999.,alpha=1.,bold=False):
        t=clean(text)
        if not t or limit<=0. or alpha<.001:
            return
        asset=u'!'+t if bold and u'!'+t in GLYPHS else t
        if asset not in GLYPHS:
            self.native(key,t,x,y,points,color,align,limit,alpha)
            return
        a,b,w,h=GLYPHS[asset]
        ref=26. if asset==u'!设置' else 16. if asset[0]=='!' else 13.
        factor=min(points/(3.*ref),limit/w)
        width,height=w*factor,h*factor
        self.art(key,asset,x-align*width,y-height*.5,width,height,color,alpha,6)

    def native(self,key,t,x,y,points,color,align,limit,alpha):
        key,item=self.item(key,True)
        val=(t,x,y,points,color,align,limit,alpha,self.s)
        if self.state.get(key)==val:
            return
        old=self.state.get(key)
        if not old or old[0]!=t or old[3:]!=val[3:]:
            item.SetText(t.encode('utf8'))
            item.SetTextColor(color)
            item.SetAlpha(alpha)
            item.SetTextFontSize(max(.36,points*self.s*.128))
        w,h=item.GetSize()
        if w>limit*self.s and w>1.:
            item.SetTextFontSize(max(.32,points*self.s*.128*limit*self.s/w))
            w,h=item.GetSize()
        item.SetPosition((x*self.s-w*align,y*self.s-h*.5))
        self.state[key]=val

    def value(self,key,text,x,y,points=11.8,color=GREY,limit=121.,alpha=1.):
        text=clean(text)
        if not text:
            return
        for suffix in (u'个区块',u'个方块',u'区块',u'秒'):
            if text.endswith(suffix) and text!=suffix:
                self.text(key+'unit',suffix,x,y,points,color,1.,limit,alpha)
                x-=points*(len(suffix)+.36)
                text=text[:-len(suffix)].rstrip()
                break
        if text in GLYPHS or not all(c in u'0123456789.- +%°' for c in text):
            self.text(key,text,x,y,points,color,1.,limit,alpha)
            return
        for index,ch in enumerate(reversed(text)):
            advance=points*(.34 if ch in '. ' else .88 if ch=='%' else .62)
            self.text(key+str(index),ch,x-advance*.5,y+(points*.27 if ch=='.' else
                      -points*.19 if ch==u'°' else 0.),points,color,.5,advance+1.,alpha)
            x-=advance
