# -*- coding: utf-8 -*-
"""Motion for exhibition 2 only. Design constants from the MIT liquid-glass kit."""
from __future__ import division
import math

from opal.core import Spring, clamp
from opal.core import days

DISTANCES=('84','521','214','2480')
AXES=(-74.,-44.,-11.,23.,49.,77.)


def nearest(x,centres):
    return min(range(len(centres)),key=lambda i:abs(x-centres[i]))


def ease(t,x1=.35,y1=-.02,x2=.43,y2=1.):
    """Invert the time axis of a CSS timing function."""
    if t<=0. or t>=1.:
        return clamp(t,0.,1.)
    lo,hi=0.,1.
    for _ in range(15):
        r=(lo+hi)*.5
        a=3.*r*(1.-r)*(1.-r)
        b=3.*r*r*(1.-r)
        c=r*r*r
        if a*x1+b*x2+c<t:
            lo=r
        else:
            hi=r
    return a*y1+b*y2+c


def spring_at(t,omega,zeta):
    s=Spring()
    s.step(1.,(omega,zeta),max(0.,t))
    return s.x


class Column(object):
    """One independently timed drum in glass-counter.tsx, right-aligned on retarget."""
    def __init__(self,digit,index,was=None,direction=1):
        self.digit=digit
        self.carried=was is not None and not was.done
        self.pos=self.start=(was.pos%10. if was else 0.)
        self.time=0. if self.carried else -.09*index
        self.direction=direction
        self.total=((digit-self.start)*direction)%10.
        if self.carried and self.total>9.5:
            self.total=10.-self.total
            self.direction=-direction
        self.done=was is None or (not self.carried and self.total==0)
        self.land=None
        self.spread=1. if self.carried else 0.
        if was is None:
            self.pos=float(digit)

    def step(self,dt):
        if self.done:
            return
        self.time+=dt
        t=self.time
        if t<=0.:
            return
        share=min(1.,t/(.13*self.total)) if self.total else 1.
        left=self.total*(1.-(share if self.carried else ease(share)))
        self.pos=self.start+self.direction*(self.total-left)
        self.spread=1. if self.carried else min(1.,t/.12)
        if self.land is None and left<.6:
            self.land=t
        if self.land is not None:
            since=t-self.land
            if since>.1:
                self.spread=max(0.,1.-(since-.1)/.2)
            if since>=.84:
                self.pos=float(self.digit)
                self.done=True

    def pack(self):
        # 11/5/8 bits: fractional row, motion blur, time since deceleration.
        land=255 if self.done else (0 if self.land is None else 1+int(min(.84,self.time-self.land)*300.))
        return float(int(round((self.pos%10.)*200.))+2048*int(round(self.spread*31.))+65536*land)


class Counter(object):
    def __init__(self,digits):
        self.digits=digits
        self.cols=[Column(int(d),i) for i,d in enumerate(digits)]

    def change(self,digits,follow=False):
        if self.digits==digits:
            return
        direction=-1 if follow and int(digits)<int(self.digits) else 1
        cols=[]
        for i,ch in enumerate(digits):
            j=i-len(digits)+len(self.cols)
            was=self.cols[j] if j>=0 else None
            if was and not was.done and was.digit==int(ch) and was.time>=0.:
                cols.append(was)
            else:
                cols.append(Column(int(ch),i,was or Column(0,0),direction))
        self.cols,self.digits=cols,digits

    def step(self,dt):
        for c in self.cols:
            c.step(dt)

    def vectors(self):
        return [c.pack() for c in self.cols]+[0.]*(4-len(self.cols))
