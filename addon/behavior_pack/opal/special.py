# -*- coding: utf-8 -*-
"""Special native rows: virtualized bindings, touch layout, and locked experiments."""
from __future__ import division
from opal.paint import INK,SUB,BLUE,GREY,HAIR,WHITE
from opal.rows import names,readlabel,walk,mute,MAIN
from opal.motion import Lens

CONTENT='/button_content/common_buttons.button_content_panel/content'
INFO='/option_info_label_control/keymapping_label_control'
EXPERIMENT_NAMES={
    u'Automated test experiment setting, ignore this please':u'自动化测试（内部）',
    u'Next Update (NON_LOC)':u'下次更新',
    u'enable experimental text':u'实验性文本',
    u'Allow seed change':u'允许更改种子',
    u'createWorldScreen.experimentalCreatorFeatures':u'即将到来的创作者功能',
    u'createWorldScreen.experimentalGameTest':u'Beta 版 API',
    u"Disable 'Data Driven Vanilla Blocks And Items' (internal) (NON_LOC)":u'停用数据驱动的原版方块和物品',
    u'createWorldScreen.experimentalCreatorCameraFeatures':u'创建者照相机的实验性功能',
    u'Enable Minecraft Explorer (internal) (NON_LOC)':u'启用 Minecraft Explorer（内部）',
    u'createWorldScreen.experimentalDeferredTechnicalPreview':u'创作者的 Render Dragon 功能',
    u'createWorldScreen.experimentalVillagerTradesRebalance':u'村民交易的平衡性调整',
    u'Vanilla Blocks use Data-driven Geometry (internal) (NON_LOC)':u'原版方块使用数据驱动的几何体',
    u'Simplified spawn rules (internal) (NON_LOC)':u'简化生物生成规则（内部）',
    u'Voxel Shapes (internal) (NON_LOC)':u'体素形状（内部）',
    u'Experimental POI (NON_LOC)':u'实验性兴趣点',
}


def binding(n,path,controller):
    # Only mute decoration. Keep the native capture state and button events.
    c=n.GetBaseUIControl
    c(path+'/option_info_label_control').SetAlpha(0.)
    c(path+INFO).SetAlpha(0.)
    primary=path+'/keymapping_button_0'
    reset=path+'/keymapping_button_1'
    undo=c(reset)
    if undo:
        undo.SetClipsChildren(True)
        undo.SetClipOffset((0.,undo.GetSize()[1]+1.))
    for state in ('default','hover','pressed','locked'):
        base=primary+'/'+state
        for key in ('/common_buttons.button_image','/border'):
            bg=c(base+key)
            if bg:
                bg.SetAlpha(0.)
        for key in ('default','hover','pressed','locked'):
            label=c(base+CONTENT+'/'+key+'_label')
            if label:
                label.SetAlpha(0.)
    return readlabel(n,path+INFO)


class KeyGrid(object):
    def __init__(self,r):
        self.pad=r.name.startswith('gamepad')
        self.cache={}
        self.cells=[]

    def read(self,r,s):
        n=r.node
        c=n.GetBaseUIControl
        old=self.cache
        self.cache={}
        self.cells=[]
        for key in names(n,r.path):
            path=r.path+'/'+key
            cell=c(path)
            if not cell or not cell.GetVisible() or not c(path+INFO):
                continue
            control=path+'/keymapping_button_0'
            b=c(control)
            if not b:
                continue
            index=(b.GetPropertyBag() or {}).get('#collection_index')
            slot=key,index
            title=old.get(slot)
            if not title or readlabel(n,path+INFO)!=title:
                title=binding(n,path,self.pad)
            self.cache[slot]=title
            x,y=b.GetGlobalPosition()
            w,h=b.GetSize()
            state='default'
            for mode in ('hover','pressed','locked'):
                pic=c(control+'/'+mode)
                if pic and pic.GetVisible():
                    state=mode
                    break
            value=readlabel(n,control+'/'+state+CONTENT+'/default_label')
            if not value and not self.pad:
                value=readlabel(n,control+'/default'+CONTENT+'/default_label')
            start=r.root.GetGlobalPosition()[0]
            self.cells.append(((y+.5*h)/s,(x+.5*w-start)/s,(x+w-start)/s,title,value,state))

    def draw(self,cv,key,width,clip):
        for i,(cy,px,edge,title,value,state) in enumerate(self.cells):
            y=cy-clip
            if y < -35. or y>cv.bounds[3]/cv.s+35.:
                continue
            k=key+str(i)
            cv.text(k+'name',title,16.,y,12.3,INK,0.,2.*px-edge-21.)
            if not self.pad:
                ww=min((edge-px)*1.75,max(37.,len(value)*8.7+19.))
                if state in ('hover','pressed'):
                    cv.art(k+'hover','@selected',px-ww*.5,y-12.,ww,24.,(.885,.933,.99))
            if value:
                cv.text(k+'binding',value,px,y,12.2,BLUE if state!='locked' else GREY,.5,
                        (edge-px)*1.85)
            cv.icon(k+'undo','undo',(edge+width)*.5,y,15.,BLUE,.90)
            cv.art(k+'line','@line',16.,y+(.5*35.+2.)/cv.s,width-16.,.52,HAIR,.8,2)


class TouchLayout(object):
    def __init__(self,row):
        n=row.node
        p=row.path
        self.key=p+'/image_and_button/scheme_button_section/caption/selected_control'
        self.name=readlabel(n,self.key)
        self.icon='sticks'
        for image in names(n,p+'/image_and_button/images'):
            child=n.GetBaseUIControl(p+'/image_and_button/images/'+image)
            if child and child.GetVisible():
                if 'crosshair' in image:
                    self.icon='crosshair'
                elif 'dpad' in image:
                    self.icon='dpad'
        row.title=u'控制模式'
        for name in names(n,p):
            path=p+'/'+name
            part=n.GetBaseUIControl(path)
            if name!='select_control_mode':
                part.SetFullSize('y',dict(absoluteValue=0.))
            mute(n,path)

    def fit(self,row,s):
        row.ctrl.SetFullSize('y',dict(absoluteValue=row.h*s))
        row.ctrl.SetPosition((0.,row.gap*s))

    def draw(self,cv,k,width,y,alpha):
        cv.art(k+'diagram','@'+self.icon,15.,y-21.,82.,42.)
        cv.text(k+'title',u'控制模式',110.,y-8.,12.6,INK,0.,width-150.,alpha)
        cv.text(k+'desc',self.name,110.,y+9.,10.6,GREY,0.,width-150.,alpha)
        cv.icon(k+'go','chevron',width-19.,y,11.5,GREY,alpha)


class Experiments(object):
    """Read collection slots by index instead of reusing the first factory node."""
    def __init__(self,r):
        self.lines=[]
        self.count=int((r.root.GetPropertyBag() or {}).get('#collection_length',0))
        self.bound=False
        self.attempts=0
        if not 1<=self.count<=128:
            return
        n=r.node
        parent=n.GetBaseUIControl(MAIN+'/opal_layer')
        grid=n.GetBaseUIControl(parent.GetPath()+'/flags')
        if not grid:
            grid=n.CreateChildControl('opal.flags','flags',parent,False)
        if grid:
            grid.SetPosition((2.,2.))
            grid.SetSize((8.,float(self.count+1)),True)
            grid.asGrid().SetGridDimension((1,self.count))
            n.UpdateScreen(False)
            self.grid=grid
            self.read(r)

    def read(self,r):
        if self.bound or not hasattr(self,'grid'):
            return
        p=self.grid.GetPath()
        n=r.node
        values={}
        children=names(n,p)
        if not children and self.attempts<3:
            # Before the grid's first layout pass the engine can discard a
            # requested dimension. Bind once the UI owns its children.
            self.attempts+=1
            self.grid.asGrid().SetGridDimension((1,self.count))
            return
        for i,name in enumerate(children):
            key=p+'/'+name
            ctrl=n.GetBaseUIControl(key)
            bag=ctrl.GetPropertyBag() or {}
            text=readlabel(n,key)
            if not text or '#experimental_toggle_value' not in bag or bag.get('#experimental_toggle_enabled'):
                return
            idx=int(bag.get('#collection_index',i))
            values[idx]=(EXPERIMENT_NAMES.get(text,text),Lens(True,bool(bag['#experimental_toggle_value'])))
        if set(values)!=set(range(self.count)):
            return
        self.lines=[values[i] for i in range(self.count)]
        self.bound=True
        r.root.SetClipsChildren(True)
        r.root.SetClipOffset((0.,r.root.GetSize()[1]+4.))

    def update(self,r,page):
        self.read(r)
        if not self.bound:
            return
        self.visible=[]
        pitch=r.h/len(self.lines)
        for i,(text,lens) in enumerate(self.lines):
            cy=r.top+(i+.5)*pitch-2./page.s
            if page.top-pitch*.5<cy<page.end+pitch*.5:
                lens.enabled=False
                lens.place(page.left,page.right,cy)
                self.visible.append((cy,text))
                page.lenses.append(lens)

    def draw(self,cv,k,width,clip):
        if not self.bound:
            return
        for i,(cy,text) in enumerate(self.visible):
            cv.text(k+'flag'+str(i),text,16.,cy-clip,11.8,SUB,0.,width-97.,.77)
