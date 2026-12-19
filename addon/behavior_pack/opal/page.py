# -*- coding: utf-8 -*-
"""Build a page from the currently selected native section. Keep unknown custom widgets usable."""
from __future__ import division
from opal.rows import (Row, CORE, TWO, TOGGLE, BREAKS, names, walk, mute, RIGHT,
                       PORT, VIEW, BAR)
from opal.paint import SUB,GREY,INK,WHITE,HAIR,BLUE,clean
from opal.flyout import Flyout
from opal.special import KeyGrid, TouchLayout, Experiments


def locate(n,path):
    core=n.GetBaseUIControl(path+CORE)
    if core:
        for suffix in (TOGGLE,TOGGLE.replace('_01/','_02/')):
            slot=n.GetBaseUIControl(path+suffix)
            if slot and slot.GetVisible() and n.GetBaseUIControl((path+suffix).rsplit('/',1)[0]).GetVisible():
                return 'toggle',path+suffix
        for name in names(n,path+TWO):
            control=path+TWO+'/'+name
            if 'slider' in name and n.GetBaseUIControl(control+'/slider'):
                return 'range',control+'/slider'
            if 'dropdown' in name:
                for key,c in walk(n,control,3):
                    if c.ControlType==3:
                        return 'menu',key
            if 'text_edit' in name:
                for key,c in walk(n,control,2):
                    if c.ControlType==4:
                        return 'edit',key
    return None,None


class Page(object):
    def __init__(self,n,section,s,left,right):
        self.node=n
        self.path=section
        self.id=section.rsplit('/',1)[-1]
        self.s=s
        self.left=left
        self.right=right
        self.rows=[]
        self.groups=[]
        self.menus=[]
        self.controls=[]
        self.drum=None
        self.focus=None
        self.pop=None
        self.fly=Flyout()
        self.timer=.35
        self.last_pressed=None
        self.collect(section,0)
        self.arrange()
        self.wheel=0.
        self.viewport=n.GetBaseUIControl(PORT)
        self.bar=n.GetBaseUIControl(BAR+'/scroll_box/box')
        self.view=n.GetBaseUIControl(VIEW)

    def collect(self,p,depth):
        n=self.node
        seen=set()
        children=names(n,p)
        for name in children:
            if name in seen:
                continue
            seen.add(name)
            path=p+'/'+name
            ctrl=n.GetBaseUIControl(path)
            if not ctrl:
                continue
            visible=ctrl.GetVisible()
            self.controls.append((ctrl,visible))
            if not visible:
                continue
            h=ctrl.GetSize()[1]
            if self.id=='creator_section' and (name=='editor_icon' or name=='section_panel_1'
                                                 or 'spacer' in name or name=='editor_image_panel'):
                mute(n,path)
                ctrl.SetFullSize('y',dict(absoluteValue=0.))
                continue
            duration=p.endswith('_duration_options_panel')
            if duration and ('_label_wrapper' in name or 'spacer' in name):
                mute(n,path)
                ctrl.SetFullSize('y',dict(absoluteValue=0.))
                continue
            kind,link=locate(n,path)
            if not kind:
                if name.startswith(('padding','spacer')) or h<.05:
                    if name.startswith(('padding','spacer')):
                        ctrl.SetFullSize('y',{'absoluteValue':0.})
                    continue
                if ctrl.ControlType==18 and depth<4 and name not in ('experimental_toggles','control_scheme_section'):
                    self.collect(path,depth+1)
                    continue
                if name.endswith('keymapping_grid'):
                    kind='keygrid'
                elif name=='experimental_toggles':
                    kind='flags'
                elif name=='control_scheme_section':
                    kind,link='scheme',path+'/select_control_mode'
                elif ctrl.ControlType==0:
                    kind,link='button',path
                elif 'label' in name or 'title' in name or ctrl.ControlType==9:
                    kind='header'
                else:
                    kind='other'
            row=Row(n,path,kind,link,self.id)
            if duration and kind=='menu':
                if name.startswith('chat'):
                    row.title,row.subtitle=u'聊天消息持续时间',u'选择聊天中的消息保持可见的时间'
                else:
                    row.title,row.subtitle=u'通知提示持续时间',u'选择游戏邀请和市场优惠等消息的可见时间'
            if kind=='keygrid':
                row.special=KeyGrid(row)
            elif kind=='scheme':
                row.special=TouchLayout(row)
            elif kind=='flags':
                row.special=Experiments(row)
            if row.kind=='menu':
                self.menus.append(row)
            if row.kind=='other':
                self.native_part(row)
            if self.id=='how_to_play_section' and name=='generic_label':
                row.kind='guide'
            self.rows.append(row)

    def native_part(self,row):
        # Binding grids can contain repeated children with the same name.
        # Retain their key labels, capture prompts and native focus navigation.
        n=self.node
        if row.natural<1. or row.name=='experimental_toggles':
            return
        for p,c in walk(n,row.path,7):
            if c.ControlType==9:
                c.asLabel().SetTextColor(SUB)

    def arrange(self):
        group=None
        counts=0
        for i,row in enumerate(self.rows):
            if row.kind in ('header','other'):
                group=None
                row.size(self.s,0.)
                continue
            start=(group is None or row.name in BREAKS.get(self.id,()) or counts>=7 or
                   row.kind in ('keygrid','flags') or self.rows[i-1].kind in ('keygrid','flags'))
            if start:
                group=[]
                self.groups.append(group)
                counts=0
            counts+=1
            group.append(row)
            gap=(10. if i==0 else 0. if self.rows[i-1].kind=='header' else 14.) if start else 0.
            if row.kind in ('keygrid','flags'):
                gap=0.
            row.size(self.s,gap)
        for group in self.groups:
            group[0].first=group[-1].last=True
        for row in self.rows:
            row.fit(self.s,self.right-self.left)
        self.node.UpdateScreen(True)
        x=self.node.GetBaseUIControl(RIGHT).GetGlobalPosition()[0]+2.-self.left*self.s
        for row in self.rows:
            row.align(self.s,self.left+x/self.s,self.right+x/self.s)
        self.node.UpdateScreen(False)

    def dirty(self,dt):
        self.timer-=dt
        if self.timer<=0.:
            self.timer=.24
            for c,visible in self.controls:
                if visible!=c.GetVisible():
                    return True
        return False

    def read(self,dt,mouse,h):
        v=self.viewport
        y=v.GetGlobalPosition()[1]/self.s
        self.top=max(44.,y)
        self.end=min(h,y+v.GetSize()[1]/self.s)
        self.height=self.end-self.top
        self.pop=None
        current=None
        for row in self.menus:
            if row.popup and row.popup.GetVisible():
                self.pop=row.popup
                current=row
                break
        self.visible=[]
        self.lenses=[]
        for row in self.rows:
            row.update(self.s,self.left,self.right,dt,mouse)
            if row.bottom>self.top and row.top<self.end:
                self.visible.append(row)
                if row.kind=='keygrid':
                    row.special.read(row,self.s)
                if row.kind=='flags':
                    row.special.update(row,self)
            lens=row.lens
            if lens and row.bottom>self.top and row.top<self.end:
                self.lenses.append(lens)
        self.rects=[(group[0].top,group[-1].bottom) for group in self.groups
                    if group[-1].bottom>self.top and group[0].top<self.end]
        self.fly.update(current,dt,self.s)

    def hit(self,point):
        x,y=point
        if self.pop or x<self.left or x>self.right or y<self.top or y>=self.end:
            return
        for row in self.visible:
            if not row.lens or not row.enabled or not row.top<=y<row.bottom:
                continue
            if row.kind=='toggle':
                return row
            lens=row.lens
            if abs(y-lens.origin[1])<16. and abs(x-lens.origin[0])<121.5*lens.zoom+5.:
                return row

    def down(self,row,pos):
        self.focus=row
        self.last_pressed=row
        row.lens.down(pos)

    def release(self,point,cancel=False):
        row,self.focus=self.focus,None
        if not row:
            return
        if row.kind=='toggle':
            cancel=cancel or not row.enabled or abs(point[1]-row.mid)>row.h*.75 or point[0]<self.left-4.
            setting=row.lens.release(point,cancel)
            if setting is not None and row.enabled:
                switch=row.ctrl.asSwitchToggle()
                if bool(switch.GetToggleState(''))!=setting:
                    switch.SetToggleState(setting,'')
        else:
            row.lens.release(point,cancel)

    def draw(self,canvas,head,mouse,dt):
        width=self.right-self.left
        self.drum=None
        for row in self.visible:
            if row.lens:
                row.lens.step(dt)
        for i,r in enumerate(self.visible):
            if self.fly.frame:
                x,py,w,ph=self.fly.frame[1]
                if abs(py-r.mid)<(r.h+ph)*.5 and self.fly.layer.x>.09:
                    continue
            elif self.pop:
                py=self.pop.GetGlobalPosition()[1]/self.s
                ph=self.pop.GetSize()[1]/self.s
                if r.bottom>py and r.top<py+ph:
                    continue
            active=(r is self.last_pressed and r.lens.counter is not None and
                    (r.lens.held or any(not col.done for col in r.lens.counter.cols)))
            if active:
                self.drum=(self.right-16.-(10. if r.value.endswith(u'%') else 0.),r.top+17.,1.2,r.lens.counter)
            r.draw(canvas,'r'+str(i),width,self.top,active)
        if self.bar and self.bar.GetVisible() and self.bar.GetSize()[1]>0.:
            y=self.bar.GetGlobalPosition()[1]/self.s
            h=self.bar.GetSize()[1]/self.s
            if h<self.height-11.:
                self.wheel=max(0.,self.wheel-dt)
                hovered=mouse[0]>self.right+2.
                head.art('bar','@round',self.right+6.,y,2.55,h,GREY,.77 if hovered else (
                     .34+.38*min(self.wheel*3.,1.)))
