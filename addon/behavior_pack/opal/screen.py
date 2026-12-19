# -*- coding: utf-8 -*-
"""iPad-style split view hosted by the game's own in-world settings screen."""
from __future__ import division
from opal.core import clamp
from opal.paint import Canvas
from opal.sidebar import Sidebar
from opal.page import Page
from opal.rows import (MAIN,ROOT,STACK,DIALOG,RIGHT,LEFT,NAV,PORT,VIEW,BAR,
                       active_section,mute)
from opal.pipeline import parameters


class Screen(object):
    def __init__(self,n):
        self.node=n
        self.root=n.GetBaseUIControl(ROOT)
        self.surface=n.GetBaseUIControl(MAIN)
        self.layer=n.CreateChildControl('opal.layer','opal_layer',self.surface,False)
        self.head=Canvas(n,self.layer,'header')
        self.nav=Canvas(n,self.layer,'sidebar',True)
        self.content=Canvas(n,self.layer,'rows',True)
        self.overlay=Canvas(n,self.layer,'menu',True)
        self.sidebar=Sidebar(n,NAV,self.layer)
        self.listener=n.CreateChildControl('opal.observer','contact',self.layer,False)
        self.press=n.GetBaseUIControl(self.listener.GetPath()+'/press')
        self.page=None
        self.last_id=self.bounds=None
        self.target=None
        self.previous=False
        self.down_pos=None
        self.was_pressed=False
        self.pointer=(0.,0.)
        self.clip=(44.,400.)
        self.initial=False
        self.armed=False

    def attach(self):
        c=self.node.GetBaseUIControl
        for path in (ROOT+'/screen_background',ROOT+'/bg_no_safezone_screen_panel',MAIN+'/background',
                     STACK+'/common_panel',DIALOG+'/dialog_titles',DIALOG+'/section_divider'):
            item=c(path)
            if item:
                item.SetVisible(False,False)
        # Keep navigation_tab selectable. Making its parent invisible breaks the
        # native screen's tab restore logic, even when the same tab is selected.
        c(LEFT).SetPosition((-4096.,0.))
        mute(self.node,BAR)
        self.layer.SetVisible(True,False)
        self.armed=True

    def measure(self,size,fb):
        n=self.node
        c=n.GetBaseUIControl
        self.bounds=(size,fb)
        if self.page:
            self.page.release(self.pointer,True)
        self.page=None
        self.previous=False
        self.target=self.down_pos=None
        self.s=s=min(size[1]/400.,size[0]/510.)
        self.w,self.h=w,h=size[0]/s,size[1]/s
        self.dpr=fb[0]/size[0]*s
        self.side=side=clamp(.302*w,156.,234.)
        mid=(w+side)*.5
        half=min(253.,(w-side)*.5-clamp(w*.036,15.,31.))
        self.left=mid-half
        self.right=mid+half
        # The vanilla entrance animation translates root_screen_panel. Measure
        # descendants in that moving parent's space, never in transient pixels.
        mx,my=self.surface.GetGlobalPosition()
        ax,ay=c(DIALOG).GetGlobalPosition()
        area=c(RIGHT)
        area.SetSize((2.*s*half+12.,(h-44.)*s),True)
        area.SetPosition((self.left*s-ax+mx-2.,44.*s-ay+my))
        self.layer.SetSize(size)
        self.layer.SetPosition((0.,0.))
        self.sidebar.layout(s,w,h,side)

    def choose_initial(self,desired):
        current=self.sidebar.current()
        if not current:
            return
        self.initial=True
        if desired or current.name=='game':
            tab=self.sidebar.by_name.get(desired or 'video')
            if tab:
                self.sidebar.choose(tab)

    def abort(self):
        if self.page:
            self.page.release(self.pointer,True)
        self.target,self.down_pos=None,None
        self.previous=False

    def touch(self,pos):
        if pos and self.bounds and not (self.page and self.page.pop):
            self.down_pos=tuple(v/self.s for v in pos)

    def wheel(self,direction):
        if self.page and self.page.pop:
            return
        if self.pointer[0]<self.side:
            self.sidebar.wheel(direction)
        elif self.page:
            self.page.wheel=.48

    def input(self,dt):
        held=bool(self.press and self.press.GetVisible())
        rising=held and not self.was_pressed
        self.was_pressed=held
        side=self.sidebar
        page=self.page
        pt=self.pointer
        if page and page.pop:
            self.abort()
            return
        # A native flyout may capture the release. A stale pressed observer
        # cannot start an action, but the next real pointer-down still can.
        if not self.previous and (rising or self.down_pos is not None):
            start=self.down_pos or pt
            self.target=side.hit(start)
            self.previous=True
            if not self.target and page:
                row=page.hit(start)
                if row:
                    page.down(row,start)
        self.down_pos=None
        if self.previous:
            if page and page.focus:
                page.focus.lens.move(pt)
            if not held:
                if self.target and self.target==side.hit(pt):
                    if self.target=='clear':
                        side.search.SetEditText('')
                    else:
                        side.choose(self.target)
                if page:
                    page.release(pt)
                self.target=None
                self.previous=False

    def draw(self,size,fb,mouse,tag,dt):
        n=self.node
        if not self.armed:
            self.attach()
        if self.bounds!=(size,fb):
            self.measure(size,fb)
        s,w,h=self.s,self.w,self.h
        side=self.sidebar
        self.pointer=tuple(v/s for v in mouse)
        side.layout(s,w,h,self.side)
        if not self.initial:
            self.choose_initial(None)
        if self.last_id!=tag or not self.page or self.page.dirty(dt):
            self.abort()
            path=active_section(n)
            side.current()
            self.last_id=tag
            if path:
                self.page=Page(n,path,s,self.left,self.right)
            else:
                self.page=None
        page=self.page
        self.head.begin(s,0.,0.,w,h)
        self.nav.begin(s,0.,side.top,self.side,h-side.top)
        if page:
            page.read(dt,self.pointer,h)
            self.clip=(page.top,page.end)
        self.input(dt)
        side.draw(self.head,self.nav,dt,self.pointer)
        self.content.begin(s,self.left,self.clip[0],self.right-self.left,self.clip[1]-self.clip[0])
        if page:
            page.draw(self.content,self.head,self.pointer,dt)
        if page and page.fly.frame:
            page.fly.paint(self.overlay,s,self.pointer)
        else:
            self.overlay.begin(s,0.,0.,.01,.01)
        refresh=False
        for cv in (self.head,self.nav,self.content,self.overlay):
            cv.end()
            refresh=refresh or cv.changed
            cv.changed=False
        if refresh:
            n.UpdateScreen(False)
        return parameters(self.dpr,(self.side,self.left,self.right),self.clip,
                          page.rects if page else [],page.lenses if page else [],page.drum if page else None,
                          page.fly.frame if page and page.fly.frame else side.frame)
