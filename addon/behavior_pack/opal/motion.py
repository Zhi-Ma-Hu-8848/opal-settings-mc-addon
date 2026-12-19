# -*- coding: utf-8 -*-
"""Switch + RangeSlider subset of the Studio 2 state machine. Time in seconds."""
from __future__ import division
from opal.core import Spring, PRESS, RISE, FADE, clamp, pair, unit
from opal.counter import Counter

SWITCH_SCALE = -.866


def slider_width(width):
    return min(329., width - 79.)


class Lens(object):
    def __init__(self, toggle, value):
        self.toggle = toggle
        self.value = self.goal = self.initial = float(value)
        self.a, self.press, self.light = Spring(value), Spring(), Spring()
        self.time = self.halo = self.stretch = 0.
        self.held = self.dragged = self.travel = False
        self.counter = None
        self.trail = []
        self.pointer = self.home = (-46.9, 0.) if toggle else (0., 10.)
        self.origin = (0., 0.)
        self.zoom = 1.
        self.enabled = True

    def place(self, left, right, y):
        if self.toggle:
            self.origin = right - 39., y
            self.zoom = SWITCH_SCALE
        else:
            self.origin = (left + right) * .5, y
            self.zoom = slider_width(right - left) / 243.

    def point(self, pos):
        x, y = self.origin
        return (self.home[0] + (pos[0]-x)/abs(self.zoom),
                self.home[1] + (pos[1]-y)/abs(self.zoom))

    def number(self, text):
        if not self.toggle and text.isdigit() and 0 < len(text) <= 4:
            if self.counter is None:
                self.counter = Counter(text)
            else:
                self.counter.change(text, True)
        else:
            self.counter = None

    def down(self, pos):
        self.held = True
        self.dragged = False
        self.start = self.pointer = self.point(pos)
        self.initial = self.value
        self.time, self.halo = 0., .09
        self.trail = [(0., self.start[0])]

    def move(self, pos):
        self.pointer = self.point(pos)
        if not self.held or not self.toggle:
            return
        x = self.pointer[0]
        dx = x - self.start[0]
        self.dragged = self.dragged or abs(dx) >= 2.28
        if x != self.trail[-1][1]:
            self.trail.append((self.time, x))
            while len(self.trail) > 2 and self.time-self.trail[0][0] > .08:
                self.trail.pop(0)
        if self.dragged:
            self.goal = clamp(self.initial + dx/(47.*28.*.76/60.), 0., 1.)

    def release(self, pos=None, cancel=False):
        if not self.held:
            return
        if pos is not None and not cancel:
            self.move(pos)
        self.held = False
        if not self.toggle:
            return
        if cancel:
            self.goal = self.value = self.initial
            return
        t, x = self.trail[0]
        span = self.time-t
        speed = (self.pointer[0]-x)/span if 0. < span <= .16 else 0.
        side = speed > 0 if abs(speed) >= 83.6 else self.goal > .5
        self.goal = self.value = float(side) if self.dragged else 1.-self.value
        return bool(self.value)

    def follow(self, value):
        # The game owns slider snapping, bindings, permissions and confirmation.
        if not self.toggle or not self.held:
            self.goal = self.value = float(value)

    def step(self, dt):
        dt = clamp(dt, 0., .1)
        if self.held:
            self.time += dt
        self.halo = max(0., self.halo-dt)
        lit = self.held or self.halo > 0.
        self.light.step(float(lit), RISE if lit else FADE, dt)
        if self.toggle:
            dragging = self.held and self.dragged
            self.travel = not dragging and abs(self.a.x-self.goal) > .08
            self.a.step(self.goal, (40.,1.) if dragging else (15.,.7), dt)
            self.press.step(float(self.held or self.travel), PRESS, dt)
        else:
            self.a.step(self.goal, (30.,1.), dt)
            strain = clamp(self.a.v*(243./.285)*.00009, -.04, .04)
            self.stretch += (strain-self.stretch)*min(1., dt*18.)
            self.press.step(float(self.held), PRESS, dt)
            if self.counter:
                self.counter.step(dt)

    def energy(self):
        return (2. if self.held else 0.) + abs(self.press.x) + .06*abs(self.press.v) + (
            abs(self.light.x)*.1 + abs(self.a.x-self.goal) + abs(self.a.v)*.015 + abs(self.stretch))

    def vectors(self):
        return [pair(self.origin[0]*2., self.origin[1]*8.),
                unit(self.a.x, self.press.x), unit(self.light.x, self.stretch),
                pair(2048.+self.pointer[0]*6.,2048.+self.pointer[1]*6.)]

    def exact(self):
        # One moving surface can use all eight parameters, preserving the
        # original unquantized centre, deflection, velocity strain and light.
        return ([self.origin[0],self.origin[1],unit(0.,self.press.x),
                 pair(2048.+self.pointer[0]*6.,2048.+self.pointer[1]*6.)],
                [self.a.x,self.light.x,self.stretch,self.value])

    def still(self):
        value = round(clamp(self.a.x,0.,1.)*2047.) + (0 if self.enabled else 2048)
        return (-1. if self.toggle else 1.) * pair(value,self.origin[1]*8.)
