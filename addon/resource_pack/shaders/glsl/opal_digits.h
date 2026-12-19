// Extracted by tools/optics.py from the original addon. See LICENSE-liquid-glass.txt.
float sText(vec2 p,vec4 b,float k) {
    vec2 q=p*k+b.zw*.5;
    if(min(q.x,q.y)<0.0 || q.x>=b.z || q.y>=b.w) return 0.0;
    return texture2D(TEXTURE_2,(b.xy+q)/vec2(2048.,276.)).r;
}
float sWord(vec2 p,vec4 b) {return sText(p,b,3.0);}
float sLeft(vec2 p,vec4 b) {return sWord(p-vec2(b.z/6.0,0.0),b);}
float sRight(vec2 p,vec4 b) {return sWord(p+vec2(b.z/6.0,0.0),b);}
float sLabel(vec2 p,vec4 b) {return sText(p,b,2.0);}
float sLead(vec2 p,vec4 b) {return sLabel(p-vec2(b.z*.25,0.0),b);}
float sTrail(vec2 p,vec4 b) {return sLabel(p+vec2(b.z*.25,0.0),b);}
#define S_BLUR19 vec4(0.0,0.0,125.0,136.0)
#define S_BLUR18 vec4(127.0,0.0,125.0,136.0)
#define S_BLUR17 vec4(254.0,0.0,125.0,136.0)
#define S_BLUR16 vec4(381.0,0.0,125.0,136.0)
#define S_BLUR15 vec4(508.0,0.0,125.0,136.0)
#define S_BLUR14 vec4(635.0,0.0,125.0,136.0)
#define S_BLUR13 vec4(762.0,0.0,125.0,136.0)
#define S_BLUR12 vec4(889.0,0.0,125.0,136.0)
#define S_BLUR11 vec4(1016.0,0.0,125.0,136.0)
#define S_BLUR10 vec4(1143.0,0.0,125.0,136.0)
#define S_BLUR09 vec4(1270.0,0.0,125.0,136.0)
#define S_BLUR08 vec4(1397.0,0.0,125.0,136.0)
#define S_BLUR07 vec4(1524.0,0.0,125.0,136.0)
#define S_BLUR06 vec4(1651.0,0.0,125.0,136.0)
#define S_BLUR05 vec4(1778.0,0.0,125.0,136.0)
#define S_BLUR04 vec4(1905.0,0.0,125.0,136.0)
#define S_BLUR03 vec4(0.0,138.0,125.0,136.0)
#define S_BLUR02 vec4(127.0,138.0,125.0,136.0)
#define S_BLUR01 vec4(254.0,138.0,125.0,136.0)
#define S_BLUR00 vec4(381.0,138.0,125.0,136.0)
#define S_WHEEL9 vec4(980.0,138.0,94.0,110.0)
#define S_WHEEL8 vec4(1076.0,138.0,94.0,110.0)
#define S_WHEEL7 vec4(1172.0,138.0,94.0,110.0)
#define S_WHEEL6 vec4(1268.0,138.0,94.0,110.0)
#define S_WHEEL5 vec4(1364.0,138.0,94.0,110.0)
#define S_WHEEL4 vec4(1460.0,138.0,94.0,110.0)
#define S_WHEEL3 vec4(1556.0,138.0,94.0,110.0)
#define S_WHEEL2 vec4(1652.0,138.0,94.0,110.0)
#define S_WHEEL1 vec4(1748.0,138.0,94.0,110.0)
#define S_WHEEL0 vec4(1844.0,138.0,94.0,110.0)
vec4 stWheel(float i) {
    if(i<0.5) return S_WHEEL0;
    if(i<1.5) return S_WHEEL1;
    if(i<2.5) return S_WHEEL2;
    if(i<3.5) return S_WHEEL3;
    if(i<4.5) return S_WHEEL4;
    if(i<5.5) return S_WHEEL5;
    if(i<6.5) return S_WHEEL6;
    if(i<7.5) return S_WHEEL7;
    if(i<8.5) return S_WHEEL8;
    return S_WHEEL9;
}
vec4 stBlur0(float i) {
    if(i<0.5) return S_BLUR00;
    if(i<1.5) return S_BLUR01;
    if(i<2.5) return S_BLUR02;
    if(i<3.5) return S_BLUR03;
    if(i<4.5) return S_BLUR04;
    if(i<5.5) return S_BLUR05;
    if(i<6.5) return S_BLUR06;
    if(i<7.5) return S_BLUR07;
    if(i<8.5) return S_BLUR08;
    return S_BLUR09;
}
vec4 stBlur1(float i) {
    if(i<0.5) return S_BLUR10;
    if(i<1.5) return S_BLUR11;
    if(i<2.5) return S_BLUR12;
    if(i<3.5) return S_BLUR13;
    if(i<4.5) return S_BLUR14;
    if(i<5.5) return S_BLUR15;
    if(i<6.5) return S_BLUR16;
    if(i<7.5) return S_BLUR17;
    if(i<8.5) return S_BLUR18;
    return S_BLUR19;
}
// glass-counter.tsx. Each column advances on an independent clock. Atlas
// levels reproduce the changing blur of the digit and its two neighbours.
float sCounterGlyph(vec2 p,float digit,float sigma) {
    if(sigma<.02) return sWord(p,stWheel(digit));
    float soft=sLabel(p,stBlur0(digit));
    if(sigma<2.0) return mix(sWord(p,stWheel(digit)),soft,sigma*.5);
    return mix(soft,sLabel(p,stBlur1(digit)),sat((sigma-2.0)/4.25));
}
float sColumn(vec2 q,float bits,float target,bool large) {
    float pos=mod(bits,2048.0)/200.0;
    float spread=mod(floor(bits/2048.0),32.0)/31.0;
    float land=floor(bits/65536.0);
    vec2 p=large?q*vec2(1.045,1.0):q*vec2(4.73,4.7);
    if(abs(p.x)>21.0 || abs(p.y)>32.0) return 0.0;
    if(land>254.5 || (land<.5 && spread<.001)) {
        return sWord(p,stWheel(mod(floor(pos+.5),10.0)));
    }
    float coverage=0.0;
    for(int i=-1;i<=2;i++) {
        float number=floor(pos)+float(i);
        float d=number-pos;
        float dist=abs(d);
        if(dist>=1.8) continue;
        float digit=mod(number,10.0);
        float a=min(dist*.872664626,1.57079633);
        float face=(cos(a)-.64278761)/.35721239;
        float scale=.7+(.3-.1*spread)*face;
        float y=-sign(d)*31.225*sin(a);
        float alpha=dist<=1.0?1.0-.83*dist:.17*(1.8-dist)/.8;
        alpha*=1.0-(1.0-spread)*sat((dist-.3)*2.0);
        float blur=mix(1.932,large?6.27:3.08,min(1.0,dist))*spread;
        if(land>.5 && digit==target) {
            float t=(land-1.0)/300.0;
            float f=smoothstep(0.0,.1,t);
            float sn=sat((t-.1)/.74);
            float wave=exp(-3.0*sn)*cos(9.424778*sn)*(1.0-sn);
            y=y*(1.0-smoothstep(0.0,.3146,t))-5.75*f*wave;
            scale=mix(scale,1.0-(sn<.16667?.06:.03/.273124)*wave,f);
            alpha=mix(alpha,1.0,f);
        }
        if(alpha<.001 || scale<.1) continue;
        float mark=sCounterGlyph((p-vec2(0.0,y))/scale,digit,blur);
        coverage+=(1.0-coverage)*mark*alpha;
    }
    return coverage;
}
