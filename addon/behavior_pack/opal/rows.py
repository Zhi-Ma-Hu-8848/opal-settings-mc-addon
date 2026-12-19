# -*- coding: utf-8 -*-
"""Bind the visible settings to the original JSONUI screen and scroll viewport."""
from __future__ import division
from opal.motion import Lens, slider_width
from opal.paint import clean,INK,GREY,HAIR,SUB,BLUE,WHITE,MUTED
from opal.core import clamp

ROOT='/variables_button_mappings_and_controls'
MAIN=ROOT+'/safezone_screen_matrix/inner_matrix/safezone_screen_panel/root_screen_panel'
STACK=MAIN+'/stack_panel/content_panel'
DIALOG=STACK+'/container/settings_common.dialog_content'
LEFT=DIALOG+'/selector_area'
RIGHT=DIALOG+'/content_area'
SCROLL='/scrolling_panel/scroll_mouse/scroll_view'
END='/stack_panel/background_and_viewport/scrolling_view_port'
NAV=LEFT+SCROLL+END+'/scrolling_content'
VIEW=RIGHT+'/control'+SCROLL
PORT=VIEW+END
CONTENT=PORT+'/scrolling_content'
BAR=VIEW+'/stack_panel/bar_and_track/stack_panel/panel/centered_panel'
CORE='/option_generic_core'
ONE=CORE+'/one_line_layout/option_label_subpanel_01'
TWO=CORE+'/two_line_layout'
TOGGLE=ONE+'/settings_common.option_toggle_control'
LABEL=TWO+'/option_label_panel/option_label_subpanel_01/option_label'
SIDE=ONE+'/option_label'
DROPTEXT='/button_panel/button_content/settings_common.default_options_dropdown_toggle_button_state_content/label_panel/label'

BREAKS={
 'video_section':set(('perspective_dropdown','fullscreen_toggle','hud_opacity_slider',
   'split_screen_dropdown','view_bobbing_toggle','fancy_leaves_toggle','damage_bob_option_slider',
   'ui_profile_dropdown','render_distance_slider','rendering_engine')),
 'sound_section':set(('option_slider_2','option_slider_5','option_slider_9')),
 'accessibility_section':set(('option_slider_0','hud_text_background_opacity_slider','camera_shake_toggle',
   'darkness_slider','toast_notification_duration_dropdown','gui_scale_slider')),
 'game_section':set(('is_hardcore_toggle','option_dropdown_permissions','server_sim_distance_slider',
   'fire_spreads_toggle','mob_loot_toggle','player_sleep_toggle','immediate_respawn_toggle')),
 'keyboard_and_mouse_section':set(('option_toggle_0','keyboard_section','reset_button')),
 'controller_section':set(('option_toggle_0','gamepad_swap_ab','gamepad_cursor_sensitivity_option_slider')),
 'touch_section':set(('option_slider_0','option_show_action_button','reset_button')),
}
SUBTITLES={
 'option_toggle_screen_animations':(u'屏幕动画',u'重启游戏后生效'),
 'fullscreen_toggle':(u'全屏',u'以全屏方式运行游戏'),
 'option_toggle_hidehand':(u'隐藏手',u'隐藏第一人称视角中的手和物品'),
 'hide_paperdoll_toggle':(u'隐藏纸娃娃',u'隐藏左上角的人物模型'),
 'option_toggle_hidehud':(u'隐藏 HUD',u'包括快捷栏、生命值和准星'),
}
TITLES={u'亮度':u'屏幕亮度',u'允许PvP':u'允许 PvP'}


def names(node,p):
    return node.GetChildrenName(p) or ()


def readlabel(node,path):
    c=node.GetBaseUIControl(path)
    return clean(c.asLabel().GetText()) if c and c.ControlType==9 else u''


def actual(ctrl,key,default=None):
    return (ctrl.GetPropertyBag() or {}).get(key,default)


def walk(node,path,limit=7,visible=False):
    control=node.GetBaseUIControl(path)
    if not control or (visible and not control.GetVisible()):
        return
    yield path,control
    if not limit or control.ControlType in (7,9):
        if control.ControlType!=7:
            return
        if not limit:
            return
    for name in set(names(node,path)):
        for child in walk(node,path+'/'+name,limit-1,visible):
            yield child


def mute(node,path):
    for p,item in walk(node,path,11):
        if item.ControlType in (7,9):
            item.SetAlpha(0.)


def active_section(n):
    for kind in ('world_sections','general_and_controls_sections','realm_sections'):
        group=CONTENT+'/'+kind
        container=n.GetBaseUIControl(group)
        if not container or not container.GetVisible() or container.GetSize()[1]<1:
            continue
        for k in names(n,group):
            path=group+'/'+k
            c=n.GetBaseUIControl(path)
            if c and c.GetVisible() and c.GetSize()[1]>1.:
                return path


def enabled_state(c,bag):
    if '#enabled' in bag:
        return bool(bag['#enabled'])
    for name in ('unchecked_locked','checked_locked','unchecked_locked_hover','checked_locked_hover','locked'):
        child=c.GetChildByName(name)
        if child and child.GetVisible():
            return False
    return True


def value_of(bag):
    raw=float(bag.get('#slider_value',0.) or 0.)
    steps=float(bag.get('#slider_steps',1.) or 1.)
    return clamp(raw/max(1.,steps-1.),0.,1.)


def halves(text):
    text=clean(text)
    for ch in (u'：',u':'):
        if ch in text:
            a,b=text.split(ch,1)
            return a.strip(),b.lstrip(u'：: ')
    return text,u''


class Row(object):
    def __init__(self, node, path, kind, link, section):
        self.node,self.path,self.kind=node,path,kind
        self.name=path.rsplit('/',1)[1]
        self.root=node.GetBaseUIControl(path)
        self.ctrl=node.GetBaseUIControl(link) if link else None
        self.link=link
        self.lens=None
        self.value=u''
        self.subtitle=u''
        self.title=u''
        self.caption=path+LABEL
        self.enabled=True
        self.popup=None
        self.accessory=None
        self.editing=False
        self.display=None
        self.source=None
        self.controls=[]
        self.natural=self.root.GetSize()[1]
        self.gap=0.
        self.h=40.
        self.top=self.bottom=self.mid=0.
        self.alt=False
        self.first=self.last=False
        self.presented=False
        self.section=section
        self.set_content()

    def set_content(self):
        n,p,k=self.node,self.path,self.kind
        if k=='toggle':
            self.caption=self.link.rsplit('/',1)[0]+'/option_label'
            self.title=readlabel(n,self.caption)
            self.lens=Lens(True,actual(self.ctrl,'#toggle_state',False))
            if self.name in SUBTITLES:
                self.title,self.subtitle=SUBTITLES[self.name]
            if u'屏幕阅读器' in self.title:
                self.title,self.subtitle=u'启用 UI 屏幕阅读器',u'可能导致部分设备卡顿，请谨慎开启'
            mute(n,p)
        elif k in ('range','menu','edit'):
            if not readlabel(n,self.caption):
                alt=self.caption.replace('_01/','_02/')
                if n.GetBaseUIControl(alt):
                    self.caption=alt
            self.title=readlabel(n,self.caption)
            self.subtitle=readlabel(n,p+TWO+'/option_descriptive_text_0')
            if k=='range':
                self.title,self.value=halves(self.title)
                self.lens=Lens(False,value_of(self.ctrl.GetPropertyBag() or {}))
                mute(n,p)
            if k=='menu':
                self.popup=n.GetBaseUIControl(self.link.rsplit('/',1)[0]+'/dropdown_content')
                # The dropdown itself must remain at its native local (0,0).
                # Its engine-owned flyout is a sibling, not part of button state art.
                mute(n,self.link)
                mute(n,p+TWO+'/option_label_panel')
                for sub in ('option_descriptive_text_0','option_descriptive_text_1'):
                    label=n.GetBaseUIControl(p+TWO+'/'+sub)
                    if label:
                        label.SetAlpha(0.)
                caption=DROPTEXT
                if self.name=='option_dropdown_permissions':
                    caption=caption.replace('settings_common.default_options_dropdown_toggle_button_state_content',
                                             'permissions.permission_level_dropdown_state_content')
                self.controls=[self.link+'/'+key+caption for key in names(n,self.link)]
                self.read_menu()
            if k=='edit':
                mute(n,p+TWO+'/option_label_panel')
                for sub,item in walk(n,self.link,6):
                    if item.ControlType==7:
                        item.SetAlpha(0.)
                    if item.ControlType==9:
                        item.asLabel().SetTextColor(SUB)
                self.display=n.GetBaseUIControl(self.link+'/centering_panel/clipper_panel/display_text')
                self.input_state=n.GetBaseUIControl(self.link+'/pressed')
                self.accessory=n.GetBaseUIControl(self.link.rsplit('/',1)[0]+'/button')
                button=self.accessory
                if button:
                    mute(n,button.GetPath())
                    if self.name!='random_tick_speed':
                        button.SetPosition((-1600.,0.))
                        self.accessory=None
        elif k in ('header','button'):
            for sub,item in walk(n,p,6,True):
                if item.ControlType==9:
                    self.title=clean(item.asLabel().GetText())
                    if self.title:
                        break
            if self.title:
                mute(n,p)
            else:
                self.kind='other'
        self.title=TITLES.get(self.title,self.title)
        if k=='range':
            if self.name=='brightness_slider':
                self.alt=('moon','high')
            elif self.name=='graphics_level':
                self.alt=('bars1','bars4')
            elif self.section=='sound_section':
                self.alt=('silent','loud')
            else:
                self.alt=('small','large')
        self.refresh()

    def read_menu(self):
        for path in self.controls:
            text=readlabel(self.node,path)
            if text:
                self.value=text
                if self.node.GetBaseUIControl(path.rsplit('/button_panel/',1)[0]).GetVisible():
                    break

    def refresh(self):
        if not self.ctrl:
            return
        bag=self.ctrl.GetPropertyBag() or {}
        k=self.kind
        if not self.title and k in ('toggle','menu','edit'):
            self.title=readlabel(self.node,self.caption)
        self.enabled=enabled_state(self.ctrl,bag) if k in ('toggle','menu','button','scheme') else bag.get('#enabled',True)
        if self.lens:
            self.lens.enabled=self.enabled
        if k=='toggle':
            self.lens.follow(bag.get('#toggle_state',False))
        elif k=='range':
            self.lens.follow(value_of(bag))
            label=readlabel(self.node,self.caption)
            if label!=self.source:
                self.source=label
                title,value=halves(label)
                if not value:
                    for key,text in bag.items():
                        if key.endswith('_text_value') and text:
                            value=clean(text)
                            break
                self.value=value
                if title:
                    self.title=TITLES.get(title,title)
                self.lens.number(value.rstrip(u'%'))
        elif k=='menu':
            self.read_menu()
        elif k=='edit':
            self.value=clean(self.ctrl.asTextEditBox().GetEditText())
            self.editing=bool(self.enabled and self.input_state and self.input_state.GetVisible())
            if self.display:
                self.display.SetAlpha(1. if self.editing else 0.)
                if self.editing:
                    self.display.asLabel().SetTextColor(INK)

    def size(self,s,group):
        k=self.kind
        self.gap=group
        if k=='header':
            self.h=30.
        elif k=='guide':
            self.h=140.
        elif k=='range':
            self.h=76.+(14. if self.subtitle else 0.)
        elif k=='menu':
            self.h=max(39.,30./s)+(13. if self.subtitle else 0.)
        elif k=='edit':
            self.h=max(48.,36./s)
        elif k=='scheme':
            self.h=72.
        elif k=='button':
            self.h=42.
        elif k=='toggle':
            self.h=44. if self.subtitle else 38.
        else:
            self.h=self.natural/s
            return
        self.root.SetFullSize('y',dict(absoluteValue=(self.h+group)*s))

    def fit(self,s,width):
        if self.kind=='scheme':
            self.special.fit(self,s)
        if self.kind=='range':
            # The engine creates batches of same-name tick marks after layout.
            # A zero-height child clip keeps the slider's native hit area alive.
            self.ctrl.SetSize((slider_width(width)*s,21.*s),True)
            self.ctrl.SetClipsChildren(True)
            self.ctrl.SetClipOffset((0.,21.*s+1.))
        elif self.kind=='edit':
            self.ctrl.SetSize((width*(.21 if self.accessory else .46)*s,23.*s),True)
            if self.accessory:
                self.accessory.SetSize((64.*s,31.*s),True)

    def align(self,s,left,right):
        if not self.ctrl:
            return
        k=self.kind
        if k=='toggle':
            # Keep the original bound toggle alive for gamepad/engine state.
            # Pointer handling uses the visible track so drag reversal is possible.
            self.ctrl.SetPosition((-1600.,0.))
        if k=='range':
            self.offset(s,(left+right)*.5, self.h-28.)
        if k=='menu':
            # Align its two_line_layout, never translate its dropdown component.
            core=self.node.GetBaseUIControl(self.path+CORE)
            if core:
                target=self.root.GetGlobalPosition()[1]+(self.gap+self.h*.5)*s
                now=self.ctrl.GetGlobalPosition()[1]+.5*self.ctrl.GetSize()[1]
                pos=core.GetPosition()
                core.SetPosition((pos[0],pos[1]+target-now))
        if k=='edit':
            if self.accessory:
                self.offset(s,right-77.-(right-left)*.105,self.h*.5)
                self.offset(s,right-32.,self.h*.5,self.accessory)
            else:
                self.offset(s, right-(right-left)*.23-18., self.h*.5)

    def offset(self,s,x,y,item=None):
        elem=item or self.ctrl
        old=elem.GetPosition()
        here=elem.GetGlobalPosition()
        size=elem.GetSize()
        dx=x*s-here[0]-size[0]*.5
        dy=self.root.GetGlobalPosition()[1]+(self.gap+y)*s-here[1]-.5*size[1]
        elem.SetPosition((old[0]+dx,old[1]+dy))

    def update(self,s,left,right,dt,mouse):
        y=self.root.GetGlobalPosition()[1]/s
        self.top=y+self.gap
        self.bottom=self.top+self.h
        self.mid=self.top+self.h*.5
        if self.bottom<24. or self.top>520.:
            return
        self.refresh()
        if self.lens:
            if not self.presented:
                # Native settings may populate their bindings lazily when
                # scrolled into view. The first valid value is not a gesture.
                self.lens.a.x=self.lens.goal
                self.lens.a.v=0.
                self.presented=True
            cy=self.mid
            if self.kind=='range':
                cy=self.top+self.h-28.
            self.lens.place(left,right,cy)

    def draw(self,canvas,key,width,clip,rolling):
        k=self.kind
        y=self.mid-clip
        alpha=1. if self.enabled else .43
        x=16.
        if k not in ('header','other','keygrid','flags') and not self.last:
            canvas.art(key+'hr','@line',x,self.bottom-clip-.25,width-x,.54,HAIR,.92,2)
        if k=='guide':
            canvas.icon(key+'book','book',width*.5,y-29.,45.)
            canvas.text(key+'label',u'游戏指南',width*.5,y+13.,15.,INK,.5,width-24.,bold=True)
            canvas.text(key+'text',self.title,width*.5,y+37.,12.,GREY,.5,width-32.)
        elif k in ('keygrid','flags'):
            self.special.draw(canvas,key,width,clip)
        elif k=='scheme':
            self.special.draw(canvas,key,width,y,alpha)
        elif k=='range':
            dy=self.lens.origin[1]-clip
            canvas.icon(key+'low',self.alt[0],20.7,dy,15.,SUB,alpha)
            canvas.icon(key+'high',self.alt[1],width-20.7,dy,15.,SUB,alpha)
            y=self.top-clip+17.
            canvas.text(key+'title',self.title,x,y,12.35,INK,0.,width*.68,alpha)
            if self.subtitle:
                canvas.text(key+'hint',self.subtitle,x,y+14.5,10.2,GREY,0.,width-30.,alpha)
            if rolling:
                if self.value.endswith(u'%'):
                    canvas.text(key+'pct',u'%',width-16.,y,11.3,SUB,1.,24.,alpha)
            else:
                canvas.value(key+'val',self.value,width-16.,y,11.7,SUB,width*.33,alpha)
        elif k in ('toggle','menu','edit'):
            limit=width-(92. if k=='toggle' else width*.5+12.)
            if k=='menu' and self.subtitle:
                limit=width-137.
            canvas.text(key+'title',self.title,x,y-(7. if self.subtitle else 0.),12.65,INK,0.,limit,alpha)
            if self.subtitle:
                canvas.text(key+'hint',self.subtitle,x,y+8.1,10.2,GREY,0.,limit,alpha)
            if k=='menu':
                canvas.text(key+'val',self.value,width-33.,y,12.2,GREY,1.,width*.45-24.,alpha)
                canvas.icon(key+'pick','choice',width-20.2,y,11.,GREY,alpha)
            elif k=='edit':
                if self.accessory:
                    canvas.text(key+'reset',u'重置',width-32.,y,12.2,BLUE,.5,60.,alpha)
                    canvas.art(key+'vbar','@line',width-64.,y-8.,.55,16.,HAIR,.88)
                if not self.editing:
                    canvas.value(key+'val',self.value,width-(80. if self.accessory else 17.),
                                 y,12.2,GREY,width*(.21 if self.accessory else .45),1. if self.enabled else .77)
        elif k=='header':
            canvas.text(key+'title',self.title,x,y+2.,10.9,GREY,0.,width-x-8.)
        elif k=='button':
            canvas.text(key+'title',self.title,x,y,12.5,BLUE,0.,width-54.,alpha)
            canvas.icon(key+'go','chevron',width-19.,y,11.5,MUTED,alpha)
