# -*- coding: utf-8 -*-
"""Studio 2 primitives. Uses the original damped spring and 24-bit packing."""
from __future__ import division
import math

PRESS = (16., .6)
SLIDE = (14., .75)
DRAG = (40., .999)
RISE = (2.*math.pi/.24, .8)
FADE = (2.*math.pi/.42, 1.)

def clamp(v, lo, hi):
    return min(hi, max(lo, v))


def pair(lo, hi):
    """Two 12-bit fields. Largest word 2**24-1 is exact in binary32."""
    return float(int(clamp(lo+.5,0.,4095.))+4096*int(clamp(hi+.5,0.,4095.)))


class Spring(object):
    """Closed-form damped spring from engine.ts stepSpring (MIT)."""
    def __init__(self, x=0.):
        self.x = float(x)
        self.v = 0.

    def step(self, target, params, dt):
        if self.x == target and self.v == 0.:
            return
        omega, zeta = params
        d = self.x-target
        if zeta > .9995:
            b = self.v+omega*d
            e = math.exp(-omega*dt)
            self.x = target+(d+b*dt)*e
            self.v = (self.v-omega*b*dt)*e
        else:
            wd = omega*math.sqrt(1.-zeta*zeta)
            b = (self.v+zeta*omega*d)/wd
            e = math.exp(-zeta*omega*dt)
            cs, sn = math.cos(wd*dt), math.sin(wd*dt)
            delta = (d*cs+b*sn)*e
            self.x = target+delta
            self.v = e*wd*(b*cs-d*sn)-zeta*omega*delta
        scale = max(1., abs(target))
        if abs(self.x-target) < .0005*scale and abs(self.v) < .005*scale:
            self.x, self.v = float(target), 0.


def days(y,m):
    if m==2:
        return 28+int(y%4==0 and (y%100!=0 or y%400==0))
    return 30 if m in (4,6,9,11) else 31


def text_value(v):
    if isinstance(v,bytes):
        return v.decode('utf-8','replace')
    return v or u''


def unit(a,b):
    return pair(512.+a*2560.,512.+b*2560.)
