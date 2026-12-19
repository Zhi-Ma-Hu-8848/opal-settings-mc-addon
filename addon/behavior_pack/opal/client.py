# -*- coding: utf-8 -*-
from __future__ import division
import time
import traceback
import mod.client.extraClientApi as api
from opal.pipeline import Pipeline,parameters
from opal.rows import ROOT,MAIN,RIGHT,NAV,PORT
from opal.screen import Screen

NAME='screen_world_controls_and_settings'


class Settings(api.GetClientSystemCls()):
    def __init__(self, name, system):
        super(Settings, self).__init__(name, system)
        f=api.GetEngineCompFactory()
        level=api.GetLevelId()
        self.game=f.CreateGame(level)
        self.pipeline=Pipeline(f.CreatePostProcess(level))
        self.screen=self.motion=None
        self.previous=None
        self.last=time.time()
        self.problem=None
        self.loaded=False
        self.events=(('OnLocalPlayerStopLoading',self.ready),('GameRenderTickEvent',self.tick),
                     ('MouseWheelClientEvent',self.wheel),('GetEntityByCoordEvent',self.touch))
        for e,m in self.events:
            self.ListenForEvent(api.GetEngineNamespace(),api.GetEngineSystemName(),e,self,m)

    def ready(self,args=None):
        self.motion=api.GetEngineCompFactory().CreateActorMotion(api.GetLocalPlayerId())
        self.loaded=True

    def wheel(self,args):
        if self.screen and self.screen.bounds:
            self.screen.wheel(1 if args.get('direction') else -1)

    def touch(self,args):
        if self.screen and self.screen.bounds:
            self.screen.touch(api.GetTouchPos())

    def detach(self):
        if self.screen:
            tab=self.screen.sidebar.selected
            if tab and tab.name!='how_to_play':
                self.previous=tab.name
            self.screen.abort()
            self.screen=None
        self.pipeline.close()

    def tick(self,args=None):
        if not self.loaded:
            return
        try:
            top=api.GetTopUI() or ''
            name=top.split(' - ',1)[0].rsplit('.',1)[-1]
            if name!=NAME or self.game.GetCurrentDimension()<0:
                if self.screen or self.pipeline.owned:
                    self.detach()
                return
            if self.problem:
                return
            n=api.GetTopUINode()
            if not n:
                return
            viewport=self.game.GetScreenViewInfo()
            fb=self.game.GetScreenSize()
            if not viewport or not fb or min(fb)<2. or min(viewport[:2])<2.:
                self.pipeline.close()
                return
            extent=tuple(fb)+tuple(viewport)
            if not self.screen:
                c=n.GetBaseUIControl
                if not all(c(p) for p in (ROOT,MAIN,RIGHT,NAV,PORT)):
                    return
                if min(c(MAIN).GetSize())<2:
                    return
                # Check the pack before modifying any native visual. A missing
                # resource pack leaves the game settings fully operational.
                if not self.pipeline.send(extent,parameters(1.,(0.,0.,0.),(0.,0.),[],[],None)):
                    raise RuntimeError(self.pipeline.fault or 'Missing Opal resources')
                self.screen=Screen(n)
                if self.screen.sidebar.tabs:
                    self.screen.choose_initial(self.previous)
                self.last=time.time()
            now=time.time()
            dt,self.last=clamp_dt(now-self.last),now
            size=tuple(self.screen.root.GetSize())
            if min(size)<2.:
                self.pipeline.close()
                return
            mouse=self.motion.GetMousePosition() if self.motion else None
            params=self.screen.draw(size,tuple(viewport),mouse or api.GetTouchPos() or (0.,0.),top,dt)
            if not self.pipeline.send(extent,params):
                raise RuntimeError(self.pipeline.fault or 'Unable to render settings')
        except Exception:
            self.problem=traceback.format_exc()
            print('[Opal] '+self.problem)
            self.pipeline.close()

    def Destroy(self):
        self.loaded=False
        self.detach()
        for e,m in self.events:
            self.UnListenForEvent(api.GetEngineNamespace(),api.GetEngineSystemName(),e,self,m)


def clamp_dt(dt):
    return min(.1,max(.0,dt))
