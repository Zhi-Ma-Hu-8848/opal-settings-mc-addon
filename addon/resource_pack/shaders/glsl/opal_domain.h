// Local coordinates for the original Switch (page 5) and RangeSlider (page 7).
// The native setting list supplies a centre and a single isotropic scale.
float SP,SA,SZ;
vec2 SC,SPOS,sampleAt;
vec4 SD;
#include "opal_rail.h"
bool inPort(float y) {
    vec2 clip=(sUnpack(EXTRA_VECTOR1.w)-512.)*.25;
    return y>=clip.x && y<clip.y;
}
void place(vec2 p,vec2 anchor,float zoom){
    SZ=abs(zoom);
    SP=zoom<0.?5.:7.;
    SC=anchor-(SP==5.?vec2(-46.9,0.):vec2(0.,10.))*SZ;
    sampleAt=(p-SC)/SZ;
}
bool activeLens(vec2 p,vec4 bits,float zoom) {
    if(abs(zoom)<.001) return false;
    vec2 anchor=sUnpack(bits.x)*vec2(.5,.125);
    if(abs(p.y-anchor.y)>abs(zoom)*45.0) return false;
    float width=zoom<0.?55.:147.;
    if(abs(p.x-anchor.x)>abs(zoom)*width) return false;
    place(p,anchor,zoom);
    vec2 pos=sUnit(bits.y);
    SA=pos.y;
    SD=vec4(pos.x,sUnit(bits.z),0.);
    SPOS=(sUnpack(bits.w)-2048.)/6.;
    return true;
}
bool chooseLens(vec2 p) {
    if(!inPort(p.y)) return false;
    if(EXTRA_VECTOR1.y==0.0) {
        float zoom=EXTRA_VECTOR1.x;
        vec4 bits=EXTRA_VECTOR2;
        if(abs(zoom)<.001 || abs(p.y-bits.y)>abs(zoom)*45.) return false;
        if(abs(p.x-bits.x)>abs(zoom)*(zoom<0.?55.:147.)) return false;
        place(p,bits.xy,zoom);
        SA=sUnit(bits.z).y;
        SD=EXTRA_VECTOR3;
        SPOS=(sUnpack(bits.w)-2048.)/6.;
        return true;
    }
    // Where two shadow footprints overlap, use the nearer optical surface.
    float a=abs(p.y-sUnpack(EXTRA_VECTOR2.x).y*.125);
    float b=abs(p.y-sUnpack(EXTRA_VECTOR3.x).y*.125);
    if(a>b && activeLens(p,EXTRA_VECTOR3,EXTRA_VECTOR1.y)) return true;
    if(activeLens(p,EXTRA_VECTOR2,EXTRA_VECTOR1.x)) return true;
    return activeLens(p,EXTRA_VECTOR3,EXTRA_VECTOR1.y);
}
