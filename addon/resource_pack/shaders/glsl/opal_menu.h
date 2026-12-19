// Studio 2, page 9 FIELD. Retain the native cursor and input method.
vec3 opalSearch(vec3 base,vec2 p) {
    vec4 b=EXTRA_VECTOR2;
    float d=sDist(p,b,b.w*.5);
    if(d>43.) return base;
    float unit=32.6/120.;
    lgInit(b.xy,b.zw*.5,unit,b.w*.5,0.);
    uSurface=CANVAS;
    uColor=LG_WHITE;
    uRefract=22.;
    uFrostBlur=2.25/unit;
    uOutline=vec4(0.,0.,0.,.13);
    uOutlineWidth=.58/unit;
    uBorder=LG_WHITE;
    uBorderWidth=1.64/unit;
    uBorderAlpha=.93;
    uSaturation=2.;
    uFrost=.731;
    uShadowOffset=14.8/unit;
    uShadowSoft=15.6/unit;
    uShadow=.114;
    lgLighting(.21,36.);
    lgPaint();
    return mix(base,outColor.rgb+base*(1.-outColor.a),EXTRA_VECTOR3.x);
}
// Studio 2, page 13 PANEL path of materialise() with unit layout scale.
// Only the game-supplied size, anchor and rounding vary by list.
vec3 opalMenu(vec3 base,vec2 p) {
    vec4 bounds=EXTRA_VECTOR2;
    float corner=EXTRA_VECTOR3.x;
    float opened=EXTRA_VECTOR3.y;
    float distanceToGlass=sDist(p,bounds,corner);
    if(distanceToGlass>55.) return base;
    float unit=min(bounds.w,55.)/120.;
    lgInit(bounds.xy,bounds.zw*.5,unit,corner,0.);
    uSurface=CANVAS;
    uColor=LG_WHITE;
    uRefract=22.;
    float card=smoothstep(.24,.88,opened);
    float compact=1.-smoothstep(.0,.21,opened);
    uFrost=mix(mix(.94,.60,card),.65,compact);
    uRadial=.065*uSize/uUnit;
    uSaturation=1.5;
    uBendCurve=12.;
    uFrostBlur=6.97/unit;
    uFrostMix=.89;
    uDisp=0.;
    uBorder=vec3(0.);
    uBorderAlpha=.08*card;
    uBorderWidth=.204/unit;
    uShadow=.07*compact;
    uShadowOffset=4.2/unit;
    uShadowSoft=7.5/unit;
    lgLighting(mix(.20*(1.-card),1.,compact),36.);
    lgPaint();
    vec3 glass=outColor.rgb+base*(1.-outColor.a);
    float high=sDist(p-vec2(0.,13.6),bounds,length(vec2(corner,16.32)));
    float low=sDist(p-vec2(0.,2.04),bounds,length(vec2(corner,3.4)));
    float shade=.105*(1.-smoothstep(-32.64,32.64,high))+.045*(1.-smoothstep(-6.8,6.8,low));
    return glass*(1.-shade*smoothstep(.02,.66,opened)*aaMask(-distanceToGlass));
}
