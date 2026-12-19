// Extracted by tools/optics.py from the original addon. See LICENSE-liquid-glass.txt.
const vec3 CANVAS=vec3(236.0,236.0,238.0)/255.0;
const vec3 BLUE=vec3(.196,.569,1.0);
vec2 sUnpack(float v) {return vec2(mod(v,4096.0),floor(v/4096.0));}
vec2 sUnit(float v) {return (sUnpack(v)-512.0)/2560.0;}
float sDist(vec2 p,vec4 box,float r);
float sPill(vec2 p,vec4 box) {return sDist(p,box,999.0);}
float sMask(float d) {return aaMask(d*SZ);}
vec2 sSwitch() {return vec2(-46.9+(SD.x-.5)*47.0*(.76*28.0/60.0),0.0);}
vec2 sBox(bool upper) {return vec2(-56.5,upper?-14.5:14.5);}
float sDist(vec2 p,vec4 box,float r) {
    return lgBox(p-box.xy,.5*box.zw,min(r,.5*min(box.z,box.w)));
}
vec3 opalRail(vec3 c,vec2 q) {
    if(SP==5.0) {
        vec2 size=vec2(137.0,60.0)*(.76*28.0/60.0);
        float d=sPill(q,vec4(-46.9,0.0,size));
        c=mix(c,mix(CANVAS*.835,BLUE,sat(SD.x)),sMask(d));
    } else if(SP==7.0) {
        vec2 z=q-vec2(0.0,10.0);
        float d=lgBox(z,vec2(121.5,4.56),4.56);
        float reach=243.0*sat(SD.x);
        float end=lgBox(z+vec2(121.5-reach*.5,0.0),vec2(reach*.5,4.56),min(reach*.5,4.56));
        c=mix(c,CANVAS*.835,sMask(d));
        c=mix(c,BLUE,sMask(max(d,end))*step(.01,reach));
    }
    return c;
}
