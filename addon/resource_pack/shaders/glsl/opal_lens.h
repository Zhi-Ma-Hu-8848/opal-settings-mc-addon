// Extracted by tools/optics.py from the original addon. See LICENSE-liquid-glass.txt.
vec3 controlLens(vec3 base) {
    bool toggle=SP==5.0;
    bool checkBox=SP==6.0;
    bool top=sampleAt.y<0.0;
    float press=checkBox?(top?SD.z:SD.w):SA;
    float p=clamp(press,-.12,1.15);
    float pc=sat(p);
    float unit=toggle?.76*28.0/60.0:(checkBox?.76*22.0/100.0:.285);
    float k=toggle?51.0*1.55/120.0:(checkBox?1.18:1.0);
    float rest=toggle?51.0:(checkBox?120.0:68.0);
    vec2 centre;
    vec2 stretch=vec2(1.0);
    vec2 shift=vec2(0.0);
    if(toggle) {
        centre=sSwitch();
        uHalf=vec2(40.5,25.5)*(1.0+.55*p);
    } else if(checkBox) {
        centre=sBox(top);
        uHalf=vec2(60.0)*(1.0+.18*p);
    } else {
        uHalf=mix(vec2(66.0,34.0),vec2(122.5,60.0),p);
        float inset=uHalf.x*unit*(1.0-.44*pc);
        centre=vec2(clamp(243.0*SD.x-22.0*unit*pc,inset,243.0-inset)-121.5,10.0);
        stretch+=abs(SD.z)*vec2(1.0,-.45);
        shift.x=-60.0*SD.z;
    }
    if(any(greaterThan(abs(sampleAt-centre),uHalf*unit*stretch+25.0))) return base;
    uUnit=unit*SZ*LG_DPR;
    uDevicePx=max(1.0,LG_DPR*SZ/1.48)/uUnit;
    uCenter=(LG_ORIGIN+(SC+centre*SZ)*LG_DPR)/uUnit;
    uSurface=CANVAS;
    float radius=checkBox?uHalf.y*(top?.6:1.0):uHalf.y-1.0;
    uFrost=checkBox?0.0:1.0-pc;
    float clear=1.0-uFrost;
    uBevel=mix(rest*.42,62.0*k,pc);
    uRefract=checkBox?37.0*k*mix(.55,1.0,pc):mix(6.0*k,toggle?26.0:37.0*k,pc)*mix(.06,1.0,clear);
    uMag=0.0;
    uDisp=.12*clear;
    uBlurCenter=mix(.35,4.0,uFrost);
    uBlurEdge=mix(2.2,4.0,uFrost);
    uBlurShift=log2(max(uUnit/2.27,.001));
    uRim=.55*mix(.04,1.0,clear);
    uTopRefl=.3*clear;
    uInner=.1*clear;
    uCaustic=.08*clear;
    uShadow=.12*mix(.55,1.0,pc)*clear;
    uShadowSoft=34.0*k*mix(.6,1.0,pc);
    uShadowOffset=22.0*k*mix(.5,1.0,pc);
    vec2 light=(SPOS-centre)/unit;
    uLightMix=checkBox?0.0:pc;
    uLightDir=length(light)>.01?normalize(light):vec2(0.0,-1.0);
    uLight=vec4(light,2.0*uHalf.x,.30*(checkBox?pc:SD.y));
    return sControlLayer(base,radius,stretch,shift);
}
