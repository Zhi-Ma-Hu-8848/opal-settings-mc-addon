# -*- coding: utf-8 -*-
"""Draw the Studio pop-up on the game-owned radio list. No synthetic radio clicks."""
from __future__ import division
import math
from opal.core import clamp,Spring
from opal.rows import names,readlabel,walk,mute
from opal.paint import INK,BLUE,GREY,HAIR

# Some UI definitions use the *same* literal "{ui_control}" for every child.
# Only substitute labels if the order, language and actual group height match.
ANON={
    'third_person':(u'第一人称',u'第三人称背面',u'第三人称正面'),
    'split_screen':(u'水平拆分屏幕',u'垂直拆分屏幕'),
    'ui_profile':(u'经典',u'携带版'),
    'rendering_engine':(u'OpenGL',u'RenderDragon'),
    'graphics_mode':(u'简约',u'花式',u'灵动视效',u'光线追踪'),
    'content_log_gui_level':(u'详细',u'信息',u'警告',u'错误'),
    'toast_notification_duration':(u'3 秒（默认）',u'10 秒',u'30 秒'),
    'chat_message_duration':(u'3 秒',u'10 秒（默认值）',u'30 秒'),
    'top_button_scale':(u'小',u'中',u'大'),
    'sneak':(u'点击按钮一下即可潜行',u'长按按钮即可潜行'),
    'joystick_visibility':(u'可见的摇杆',u'隐藏的摇杆',u'不使用时摇杆隐藏'),
}
LONG='/scroll/scroll_mouse/scroll_view/panel/background_and_viewport'
LIST='/scrolling_view_port/scrolling_content/radio_control_group'


def smooth(a,b,x):
    f=clamp((x-a)/(b-a),0.,1.)
    return f*f*(3.-2.*f)


def axis(start,end,w0,w1,edge,size):
    dh=.5*(w1-w0)
    f=clamp(abs(end-start)/max(abs(dh),1.),0.,1.)
    q=edge+(size-edge)*f
    mid=start+(end-start)*edge+math.copysign(f,end-start)*dh*(edge-q)
    return mid,max(w0+2.*dh*q,1.)


def radio_caption(n,path):
    for p,c in walk(n,path,7,True):
        if c.ControlType==9 and p.endswith(('/radio_label','/radio_title')):
            return readlabel(n,p)
    return u''


class Flyout(object):
    def __init__(self):
        self.row=None
        self.visible=False
        self.layer=Spring()
        self.along=Spring()
        self.across=Spring()
        self.height=Spring()
        self.width=Spring()
        self.ink=0.
        self.age=0.
        self.frame=None
        self.items=[]
        self.hints={}
        self.scroll=None
        self.native=None

    def bind(self,r,s):
        n=r.node
        c=n.GetBaseUIControl
        root=r.popup.GetPath()
        group=c(root+LONG+LIST)
        bg=c(root+LONG+'/background')
        if not group:
            bg=c(root+'/background')
            group=c(root+'/background/content/radio_control_group')
        if not bg or not group:
            return False
        path=group.GetPath()
        keys=names(n,path)
        if not keys:
            return False
        h=group.GetSize()[1]
        if h<=0. or len(keys)>32:
            return False
        items=[]
        if len(set(keys))!=len(keys):
            key=r.link.split('/')[-1].replace('_dropdown','')
            labels=ANON.get(key)
            first=c(path+'/'+keys[0])
            if not labels or not first or not first.GetVisible():
                return False
            step=first.GetSize()[1]
            count=int(round(h/max(1.,step)))
            if count!=len(labels) or radio_caption(n,first.GetPath())!=labels[0] or r.value not in labels:
                return False
            for i,text in enumerate(labels):
                items.append((text,step*(i+.5),step))
        else:
            for k in keys:
                part=path+'/'+k
                item=c(part)
                if not item or not item.GetVisible() or item.GetSize()[1]<=0.:
                    continue
                text=radio_caption(n,part)
                if not text:
                    return False
                for label,element in walk(n,part,6,True):
                    if element.ControlType==9 and label.endswith('/helper_text'):
                        self.hints[text]=readlabel(n,label)
                top=item.GetGlobalPosition()[1]-group.GetGlobalPosition()[1]
                step=item.GetSize()[1]
                items.append((text,top+step*.5,step))
        if not items:
            return False
        self.items=items
        self.row=r
        self.native=group
        bg.SetAlpha(0.)
        mute(n,root+'/scroll/scroll_mouse/scroll_view/panel/bar_and_track')
        group.SetClipsChildren(True)
        group.SetClipOffset((0.,h+8.))
        return True

    def update(self,r,dt,s):
        if r and r is not self.row:
            if not self.bind(r,s):
                self.frame=None
                self.row=None
                return
        if not self.row:
            self.frame=None
            return
        opened=bool(r)
        if self.visible!=opened:
            self.visible=opened
            self.age=0.
        self.age+=dt
        # Original studio_panels.py, menu pages 2 and 13. Each of the four
        # motion channels retains its velocity across direction reversals.
        t=float(opened)
        back=(2.*math.pi/.56,.9)
        advance=dt if opened else min(dt,max(0.,self.age-.014))
        self.layer.step(t,(2.*math.pi/.94,.82) if opened else back,advance)
        for motion,duration,bounce in ((self.along,.43,.47),(self.across,.54,.28),
                                        (self.height,.33,0.),(self.width,.58,.2)):
            motion.step(t,(2.*math.pi/duration,1.-bounce) if opened else back,advance)
        follows=smooth(.30,.70,self.layer.x)
        self.ink=follows if opened else min(follows,max(0.,self.ink-advance/.12))
        if not opened and self.layer.x<=.012 and abs(self.layer.v)<=.15:
            self.__init__()
            return
        if r:
            x,y=r.popup.GetGlobalPosition()
            w,h=r.popup.GetSize()
            self.bounds=(x/s,y/s,w/s,h/s)
            self.group_y=self.native.GetGlobalPosition()[1]/s
            self.total=self.native.GetSize()[1]/s
        x,y,w,h=self.bounds
        ax,tw=axis(x+w-24.,x+w*.5,30.,w,self.across.x,self.width.x)
        ay,th=axis(self.row.mid,y+h*.5,27.2,h,self.along.x,self.height.x)
        cap=.5*min(tw,th)
        corner=cap+(min(14.,cap)-cap)*smooth(.55,.85,self.layer.x)
        self.frame=([0.,-4.,s,0.],[ax,ay,tw,th],[corner,self.layer.x,0.,0.])

    def paint(self,head,s,mouse):
        x,y,w,h=self.bounds
        ax,ay,tw,th=self.frame[1]
        x0,y0=ax-.5*tw,ay-.5*th+2.
        head.begin(s,x0,y0,tw,max(.1,th-4.))
        if self.ink<=.001:
            return
        x=0.
        p=mouse[0]-x0,mouse[1]-y0
        if self.total>h:
            span=th-16.
            size=span*h/self.total
            fraction=clamp((y+3./s-self.group_y)/(self.total-h+9./s),0.,1.)
            head.art('scroll','@round',tw-6.,6.+(span-size)*fraction,2.4,size,GREY,.6*self.ink,5)
        for i,(text,pos,step) in enumerate(self.items):
            cy=ay-y0+(self.group_y+pos/s-y-h*.5)*th/h
            rh=(step/s)*th/h
            if cy+rh*.5<0. or cy-rh*.5>th:
                continue
            k='menu'+str(i)
            chosen=text==self.row.value
            hovered=self.visible and x<p[0]<x+tw and abs(p[1]-cy)<rh*.5
            if hovered:
                head.art(k+'roll','@selected',x+4.,cy-.5*rh,tw-8.,rh,(.82,.87,.96),.62*self.ink,3)
            if i>0:
                head.art(k+'separator','@line',x+31.,cy-.5*rh,tw-45.,.44,HAIR,.65*self.ink,2)
            hint=self.hints.get(text)
            ty=cy-min(rh*.2,10.) if hint else cy
            if chosen:
                head.icon(k+'icon','check',x+17.,ty,13.,BLUE,self.ink)
            head.text(k+'caption',text,x+32.,ty,min(12.6,.62*rh),INK,0.,tw-48.,self.ink)
            if hint:
                head.text(k+'message',hint,x+32.,cy+8.,10.1,GREY,0.,tw-53.,self.ink)
