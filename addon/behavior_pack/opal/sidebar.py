# -*- coding: utf-8 -*-
"""The in-game navigation toggles remain in the navigation_tab group."""
from __future__ import division
from opal.paint import INK,BLUE,WHITE,GREY,SUB,MUTED,clean,place
from opal.core import Spring,clamp

CATEGORIES={
    'game':(0,0,u'游戏','world',u'世界 坐标 作弊 难度 生存 模式'),
    'how_to_play':(0,1,u'游戏指南','book',u'帮助 教程'),
    'multiplayer':(0,2,u'多人游戏','globe',u'联机'),
    'video':(1,0,u'显示与亮度','sun',u'视频 画质 视角 屏幕 HUD 全屏 图形 渲染'),
    'sound':(1,1,u'声音','sound',u'音乐 音量 音效 音频'),
    'accessibility':(1,2,u'辅助功能','access',u'朗读 文本 聊天'),
    'keyboard_and_mouse':(2,0,u'键盘与鼠标','keys',u'控制 灵敏度 键位'),
    'controller':(2,1,u'手柄','pad',u'控制器 摇杆 灵敏度'),
    'touch':(2,2,u'触摸','tap',u'控制 屏幕 操作'),
    'creator':(3,0,u'创建者','brush',u'脚本 内容 日志'),
    'world_debug':(4,0,u'世界调试','dev',u'开发'),
    'debug':(4,1,u'调试工具','dev',u'开发'),
    'discovery_debug':(4,2,u'探索调试','dev',u'开发'),
    'ui_debug':(4,3,u'界面调试','dev',u'开发'),
    'marketplace_debug':(4,4,u'市场调试','dev',u'开发'),
    'gatherings_debug':(4,5,u'聚会','dev',u'开发'),
    'flighting_debug':(4,6,u'试验功能','dev',u'开发'),
    'realms_debug':(4,7,u'领域调试','dev',u'开发'),
    'automation':(4,8,u'自动化','dev',u'开发'),
}


class Tab(object):
    def __init__(self,path,label):
        self.path=path
        self.name=path.split('/')[-1].replace('_button_toggle','')
        self.group,self.rank,self.title,self.icon,keywords=CATEGORIES.get(
            self.name,(3,1,label,'globe',u''))
        self.search=(self.title+' '+label+' '+keywords+' '+self.name).lower()
        self.y=0.


class Sidebar(object):
    def __init__(self,node,root,layer):
        self.node=node
        self.tabs=[]
        self.find(root)
        self.tabs.sort(key=lambda t:(t.group,t.rank))
        self.by_name={t.name:t for t in self.tabs}
        self.selected=None
        self.search=node.CreateChildControl('opal.query','search',layer,False).asTextEditBox()
        self.edit=self.search.GetChildByName('pressed')
        self.field=Spring()
        self.frame=None
        self.done=node.CreateChildControl('opal.back','done',layer,False)
        self.scroll=Spring()
        self.goal=0.
        self.max_scroll=0.
        self.top=82.
        self.query=None
        self.items=[]
        self.bounds=None

    def find(self,p):
        ctrl=self.node.GetBaseUIControl(p)
        if not ctrl or not ctrl.GetVisible():
            return
        if ctrl.ControlType==19:
            title=u''
            if p.split('/')[-1].replace('_button_toggle','') not in CATEGORIES:
                for sub in self.node.GetChildrenName(p) or []:
                    text=self.node.GetBaseUIControl(p+'/'+sub+'/button_panel/button_content/settings_common.toggle_button_control/tab_button_text')
                    if text:
                        title=clean(text.asLabel().GetText())
                        if title:
                            break
            self.tabs.append(Tab(p,title or p.split('/')[-1].replace('_button_toggle','').replace('_',' ')))
            return
        for k in self.node.GetChildrenName(p) or []:
            self.find(p+'/'+k)

    def choose(self,tab):
        if not tab or tab is self.selected:
            return
        ctrl=self.node.GetBaseUIControl(tab.path)
        if ctrl and ctrl.GetVisible() and ctrl.GetPropertyBag().get('#enabled',True):
            ctrl.asSwitchToggle().SetToggleState(True,'')

    def current(self):
        for tab in self.tabs:
            ctrl=self.node.GetBaseUIControl(tab.path)
            if ctrl and ctrl.asSwitchToggle().GetToggleState(''):
                self.selected=tab
                return tab

    def rebuild(self,query,h):
        self.query=query
        self.goal=0.
        self.scroll=Spring()
        self.items=[]
        last=None
        y=5.
        for tab in self.tabs:
            if query and query not in tab.search:
                continue
            if last is not None and last!=tab.group:
                y+=9.
            last=tab.group
            tab.y=y+16.25
            self.items.append(tab)
            y+=32.5
        self.max_scroll=max(0.,y-(h-self.top)+14.)

    def layout(self,s,w,h,side):
        rect=(s,w,h,side)
        if self.bounds!=rect:
            self.bounds=rect
            place(self.done,(w-65)*s,3.*s,58.*s,36.*s)
            place(self.search,35.*s,48.*s,(side-68.)*s,26.*s)
            self.search.SetSize(((side-68.)*s,26.*s),True)
            self.query=None
        query=clean(self.search.GetEditText()).lower()
        if query!=self.query:
            self.rebuild(query,h)

    def wheel(self,steps):
        self.goal=clamp(self.goal-steps*48.,0.,self.max_scroll)

    def hit(self,pos):
        x,y=pos
        s,w,h,side=self.bounds
        if x<4. or x>side-4.:
            return
        if self.query and abs(y-61)<14. and x>side-40.:
            return 'clear'
        if y<self.top:
            return
        for item in self.items:
            if abs(y-self.top+self.scroll.x-item.y)<16.2:
                return item

    def draw(self,head,nav,dt,mouse):
        s,w,h,side=self.bounds
        self.scroll.step(self.goal,(22.,.96),dt)
        offset=clamp(self.scroll.x,0.,self.max_scroll)
        head.text('settings',u'设置',18.,24.,22.8,INK,bold=True)
        self.field.step(float(self.edit.GetVisible()),(16.,.6),dt)
        phase=clamp(self.field.x,0.,1.)
        self.frame=None
        if self.field.x>.003:
            self.frame=([0.,-5.],[side*.5,61.,side-24.+4.*self.field.x,28.+2.*self.field.x],
                         [phase,0.,0.,0.])
        head.art('box','@searchpill',12.,47.,side-24.,28.,(.865,.867,.894),1.-phase)
        head.icon('find','search',27.,61.,13.5,GREY)
        if not self.query:
            head.text('placeholder',u'搜索',39.,61.,12.,GREY)
        else:
            head.icon('clear','clear',side-27.,61.,13.5,MUTED)
        if not self.items:
            nav.text('empty',u'暂无结果',side*.5,38.,12.,GREY,.5)
        over=self.hit(mouse)
        for i,tab in enumerate(self.items):
            y=tab.y-offset
            if y< -16.3 or y>h-self.top+16.3:
                continue
            key=str(i)
            active=tab is self.selected
            if active or over is tab:
                nav.art('bg'+key,'@selected',9.,y-15.65,side-18.,31.3,BLUE if active else (.86,.87,.90))
            nav.icon('icon'+key,tab.icon,27.5,y,20.6)
            nav.text('name'+key,tab.title,45.,y,12.35,WHITE if active else INK,limit=side-55.)
        if self.max_scroll and mouse[0]<side and (abs(self.scroll.v)>.4 or mouse[0]>side-8.):
            span=h-self.top-13.
            size=max(19.,span*span/(span+self.max_scroll))
            y=6.+(span-size)*offset/self.max_scroll
            nav.art('scroll','@round',side-4.3,y,2.65,size,GREY,.55)
        if self.selected:
            head.text('title',self.selected.title,(w+side)*.5,22.4,14.35,INK,.5,w-side-124.,bold=True)
        head.text('done',u'完成',w-20.,22.3,13.,BLUE,1.,bold=True)
        head.art('hair','@line',side+.5,43.7,w-side-.5,.5,HAIR_COLOR,.76)

HAIR_COLOR=(.821,.821,.844)
