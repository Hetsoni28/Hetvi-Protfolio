// The same mist, sky and film look for everything in the scene
export const COMMON = `precision highp float; precision highp int; uniform vec3 eye, FOG; uniform float t, tm, ev, thin;
#define AMB mix(vec3(1.),vec3(.17,.215,.285),ev)
#define WARM vec3(1.,.86,.66)
 const vec3 SUN=vec3(.378428,.901019,.211739);
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ float a=0.,k=.5; for(int i=0;i<4;i++){ a+=k*vn(p); p=p*2.07+vec2(3.1,7.7); k*=.5; } return a; }
float under(vec2 p){ vec2 a=abs(vec2(p.y-150.,p.y-292.)), b=abs(vec2(p.y-434.,p.y-576.)); return max(max(smoothstep(6.8,3.6,a.x),smoothstep(7.4,4.6,a.y)),max(smoothstep(10.4,7.2,b.x),smoothstep(7.6,4.8,b.y))); }
float mist(vec3 p){ float d=distance(p,eye)*thin, k=mix(1./300.,1./640.,clamp(p.z/34.,0.,1.)); return exp(-pow(d*k,1.25)); }
vec3 sky(vec3 d, float disc){ float z=max(d.z,0.); vec3 c=z<.10?mix(vec3(.565,.625,.655),vec3(.555,.625,.665),z*10.):z<.38?mix(vec3(.555,.625,.665),vec3(.37,.48,.565),(z-.10)/.28):mix(vec3(.37,.48,.565),vec3(.27,.36,.45),(z-.38)/.62);
 vec2 q=d.xy/(z+.22); float f=fb(q*vec2(.55,1.5)+vec2(t*.004,0.)); vec3 e=mix(vec3(.150,.195,.255),vec3(.040,.060,.098),smoothstep(.0,.55,z)); e*=mix(.86,1.22,smoothstep(.3,.8,f)); c=mix(c*mix(.94,1.12,smoothstep(.3,.75,f)),e,ev); float s=max(dot(d,SUN),0.); c=mix(FOG,c,smoothstep(-.01,.045,z)); c+=(1.-smoothstep(.15,.75,ev))*vec3(1.,.965,.88)*(pow(s,45.)*.13+pow(s,900.)*.22+smoothstep(.99976,.99984,s)*1.6*disc); return c; }
vec3 agx(vec3 v){ const mat3 A=mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956), I=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859), O=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405), B=mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187);
 v=I*(A*v); v=(log2(max(v,1e-10))+12.47393)/(4.026069+12.47393); v=clamp((v-.606)*1.28+.606,0.,1.); vec3 x2=v*v,x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232;
  v=O*v; v=pow(max(v,0.),vec3(2.2)); v=B*v; return pow(clamp(v,0.,1.),vec3(1./2.2)); }
vec4 film(vec3 c){ if(tm<.5) return vec4(c,1.); c=agx(c); c+=(h21(gl_FragCoord.xy+fract(t)*61.)-.5)*.012; return vec4(c,1.); }
vec3 lit(vec3 a, vec3 n, float ao, float sh){ vec3 up=vec3(.40,.48,.56), side=vec3(.42,.47,.49), dn=vec3(.12,.15,.15); vec3 L=n.z>0.?mix(side,up,n.z):mix(side,dn,-n.z); return a*(L*ao*AMB+vec3(.60,.58,.545)*max(dot(n,SUN),0.)*sh*(1.-smoothstep(.1,.7,ev))); }
vec3 lamp1(vec3 p, vec3 n, vec3 l, float k){ vec3 d=l-p; float q=dot(d,d); return WARM*k*(.25+.75*max(dot(n,d)/sqrt(q),0.))/(q+5.); }
`
export const WORLD_VS = `attribute vec2 kind; attribute vec3 nrm;
#ifdef USE_INSTANCING
attribute float tn;
#endif
 varying vec3 w; varying vec3 n; varying vec2 kd; varying float tint;
void main(){ mat4 M=modelMatrix; tint=0.;
#ifdef USE_INSTANCING
 M=modelMatrix*instanceMatrix; tint=tn;
#endif
 vec4 p=M*vec4(position,1.); w=p.xyz; mat3 Q=mat3(M); Q[0]/=dot(Q[0],Q[0]); Q[1]/=dot(Q[1],Q[1]); Q[2]/=dot(Q[2],Q[2]);
#ifndef USE_INSTANCING
 n=nrm;
#else
 n=mat3(instanceMatrix)*nrm;
#endif
 kd=kind; gl_Position=projectionMatrix*viewMatrix*p; }`
export const WORLD_FS = COMMON + `varying vec3 w; varying vec3 n; varying vec2 kd; varying float tint; uniform float mirror, lit4;
void main(){ if(mirror>.5&&w.z<0.) discard; vec3 N=normalize(n); if(dot(N,w-eye)>0.&&mirror<.5) N=-N; int id=int(kd.x+.5); float cv=floor((kd.y+.5)/40.); vec2 q=abs(N.z)>.7?w.xy:abs(N.x)>abs(N.y)?w.yz:w.xz; vec3 a, glow=vec3(0.); float d=distance(w,eye);
 float g=fb(q*.35+cv*7.), st=smoothstep(.45,.72,fb(vec2(q.x*1.1,w.z*.06+3.)))*step(abs(N.z),.7)*(id==0&&w.x>-71.9&&w.x<0.&&w.y<94.?.12:1.);
 if(id==0) a=vec3(.31,.305,.29)*mix(.62,1.18,g)*(1.-.48*st); else if(id==1) a=vec3(.10,.11,.115); else if(id==2) a=vec3(.115,.125,.13)*mix(.6,1.35,g); else if(id==3) a=vec3(.25,.24,.215)*mix(.55,1.2,g)*(1.-.4*st)*mix(.45,1.,smoothstep(.1,1.6,w.z+fb(w.xy)*.8));
 else if(id==6){ vec3 P=tint<.32?vec3(.055,.135,.180):tint<.58?vec3(.27,.275,.25):tint<.82?vec3(.085,.150,.105):vec3(.170,.070,.055); float ch=fb(vec2(w.x+w.y,w.z*2.2)*9.); a=mix(P*mix(.75,1.15,fb(w.xy*2.+5.)),vec3(.15,.12,.09),smoothstep(.62,.68,ch)); a*=mix(.45,1.,smoothstep(.02,.30,w.z)); } else if(id==7) a=vec3(.36,.345,.31);
 else if(id==8){ a=vec3(.34,.34,.33); glow=WARM*3.2*smoothstep(.25,.5,ev); } else if(id==9){ a=vec3(.36,.36,.35); glow=WARM*3.6*smoothstep(0.,.012,lit4-(w.x+80.)/163.); }
 else if(id==10||id==11){ vec3 b=id==10?vec3(.295,.265,.222):vec3(.355,.325,.280); vec2 u=q/vec2(1.35,.46); u.x+=.5*mod(floor(u.y),2.); vec2 f=abs(fract(u)-.5), e=fwidth(u); float jn=max(smoothstep(.5-.018-e.x,.5-.006,f.x),smoothstep(.5-.05-e.y,.5-.015,f.y))*step(abs(N.z),.6)*clamp(1.3-e.y*2.2,0.,1.)*(id==10?1.:0.); float tb=h21(floor(u)+cv); a=b*mix(.60,1.16,g)*(abs(N.z)<.6?mix(.86,1.10,tb):1.)*(1.-.42*jn)*(1.-.42*st)*mix(.42,1.,smoothstep(.05,1.5,w.z+fb(w.xy*.6)*.9)); if(id==10&&w.x>57.&&w.x<90.&&w.y>650.&&w.y<726.&&abs(N.x)>.7) a*=mix(.46,1.22,smoothstep(.0,.75,fract((w.z+.35)/.31))); }
 else if(id==12) a=vec3(.40,.41,.41)*mix(.80,1.08,g)*(1.-.30*st)*mix(.5,1.,smoothstep(.1,1.8,w.z)); else if(id==13) a=vec3(.26,.28,.29);
 else if(id==14){ a=tint<.34?vec3(.52,.53,.53):tint<.52?vec3(.20,.21,.22):tint<.66?vec3(.05,.052,.056):tint<.80?vec3(.035,.075,.15):tint<.90?vec3(.20,.035,.032):vec3(.36,.36,.35); vec3 r2=reflect(normalize(w-eye),N); glow=sky(vec3(r2.xy,abs(r2.z)+.05),0.)*(.05+.35*pow(1.-abs(dot(N,normalize(w-eye))),4.)); }
 else if(id==15){ vec3 r2=reflect(normalize(w-eye),N); a=vec3(.018,.020,.022); if(w.z>9.35) glow=sky(vec3(r2.xy,abs(r2.z)+.05),0.)*.22; } else if(id==16) a=vec3(.30); else if(id==17){ a=vec3(.6); glow=vec3(1.,.97,.9)*(.35+2.4*ev); } else if(id==18){ a=vec3(.22,.02,.018); glow=vec3(.9,.05,.03)*.9*ev; }
 else { vec3 c=id==5?vec3(.40,.40,.38):cv<.5?vec3(.40,.385,.35):cv<1.5?vec3(.33,.335,.33):cv<2.5?vec3(.38,.345,.30):cv<3.5?vec3(.46,.455,.43):vec3(.27,.29,.30); float bw=cv<.5?3.4:cv<1.5?2.9:cv<2.5?3.8:cv<3.5?3.1:2.6; vec2 u=vec2(w.x+w.y,w.z)/vec2(bw,3.1); vec2 f=abs(fract(u)-.5); vec2 e=fwidth(u)*.7+.01; float win=(1.-smoothstep(.5-.75/bw-e.x,.5-.75/bw+e.x,f.x))*(1.-smoothstep(.258-e.y,.258+e.y,f.y))*step(abs(N.z),.5); win*=clamp(1.4-e.x*2.,.35,1.); float hh=h21(floor(u)); a=mix(c*mix(.65,1.05,fb(q*.1)),mix(vec3(.045,.055,.065),vec3(.10,.115,.125),hh),win);
  float h2=h21(floor(u)*1.37+cv*5.+floor(kd.y+.5)); glow=win*step(h2,.36)*smoothstep(.0,.08,ev-.22-hh*.62)*mix(vec3(.95,.74,.50),vec3(.80,.86,.88),step(.27,h2))*mix(.35,1.15,hh); }
 float ao=1.,sh=1.; if(id<=3||(id>=10&&id<=13)){ float by=under(w.xy), k=step(w.z,9.2); ao=mix(1.,mix(.42,1.,smoothstep(9.2,1.5,w.z)),by*k); sh=mix(1.,.15,by*k); }
 if(id==0&&N.z>.7&&w.x<-60.&&w.x>-72.&&w.y>62.&&w.y<94.&&w.z>-.1) a*=1.25; vec3 c=lit(a,N,ao,sh)+glow; c+=a*AMB*vec3(.10,.12,.11)*clamp(1.-w.z/6.,0.,1.)*(.5+.5*sin(w.y*2.1+t*1.3+sin(w.x*1.7+t)))*.6;
 if(ev>.2){ float le=smoothstep(.25,.5,ev); vec3 li=vec3(0.); if(abs(w.x)>58.&&abs(w.x)<112.&&!(w.x>0.&&w.y>645.&&w.y<731.)){ float ly=mod(w.y+33.,26.)-13.; li+=lamp1(w,N,vec3(sign(w.x)*72.8,w.y-ly,9.4),22.); } if(w.x>56.&&abs(w.y-688.)<48.){ for(int i=-1;i<2;i++) li+=lamp1(w,N,vec3(75.1,688.+18.*float(i),9.3),46.); float r1=length(vec2(fract(w.y/3.1)-.5,0.)); li+=WARM*.050*smoothstep(13.,0.,w.x-58.); } c+=a*li*le; }
 gl_FragColor=film(mix(FOG,c,mist(w))); }`
// sheets of paper on the ropes. sc: how many lines match, a: place before, place after, rope, nothing
export const PAPER_VS = `attribute vec4 a4; attribute float sc; uniform float k, t; varying vec2 v; varying vec3 w; varying float s1, seed; float ez(float x){ x=clamp(x,0.,1.); return x*x*(3.-2.*x); }
void main(){ v=uv; s1=sc; seed=a4.x*.37+a4.z; float m=ez((k-.42-abs(a4.x-a4.y)*.004)/.42), x=mix(a4.x,a4.y,m), up=sin(m*3.14159), c=a4.z*31., q=(x-c)/15.5; float rp=5.70-.62*(1.-q*q), dn=(1.-uv.y); vec3 p=vec3(x+(uv.x-.5)*1.72,284.95-up*(.35+.35*sign(a4.y-a4.x)),rp-dn*2.42+up*.10); float sw=sin(t*.9+x*.6)*.5+sin(t*1.63+x*1.1)*.3; p.y-=dn*dn*(.16*sw+.10)+.05*sin((uv.x*3.+dn*2.)+t*1.2+x)*dn; p.x+=dn*dn*.04*sw; w=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`
export const PAPER_FS = COMMON + `uniform float k, mirror; varying vec2 v; varying vec3 w; varying float s1, seed; float bx(vec2 p, vec2 a, vec2 b, float e){ vec2 q=smoothstep(a-e,a+e,p)*(1.-smoothstep(b-e,b+e,p)); return q.x*q.y; }
void main(){ if(mirror>.5&&w.z<0.) discard; vec2 p=v; float e=max(fwidth(p.x),fwidth(p.y))*.7+.0005; vec3 pa=vec3(.60,.61,.60), ink=vec3(.12,.13,.14), blue=vec3(.030,.095,.235), c=pa; c=mix(c,vec3(.23,.26,.28),bx(p,vec2(.09,.80),vec2(.28,.94),e)); c=mix(c,ink,bx(p,vec2(.34,.885),vec2(.60+.22*fract(seed*7.),.93),e)); c=mix(c,vec3(.33),bx(p,vec2(.34,.825),vec2(.62+.1*fract(seed*3.),.85),e));
 for(int i=0;i<10;i++){ float y=.735-float(i)*.066, L=.60+.30*fract(sin(float(i)*3.7+seed*9.)*43.); c=mix(c,vec3(.40),bx(p,vec2(.09,y),vec2(L,y+.022),e)); float hit=step(fract(float(i)*.618+seed*.31),s1), on=smoothstep(0.,.03,k*3.1-(1.-p.y)*.72-.10); c=mix(c,blue,hit*on*bx(p,vec2(.075,y-.013),vec2(.09+(L-.09)*(.45+.4*fract(seed*5.+float(i)*.4)),y+.036),e)); }
 c=mix(c,vec3(.16,.13,.10),bx(p,vec2(.20,.975),vec2(.235,1.),e)+bx(p,vec2(.765,.975),vec2(.80,1.),e)); float sh=gl_FrontFacing?1.:.8; c*=(.90+.10*sin(p.x*4.+seed*3.))*sh; gl_FragColor=film(mix(FOG,c*AMB*vec3(.70,.74,.77),mist(w))); }`
// soft light round every lamp
export const HALO_VS = `attribute vec4 at; attribute float sz; uniform float ev, lit4; varying vec2 v; varying vec3 w; varying float on; uniform vec3 eye; uniform float t; void main(){ v=uv*2.-1.; on=at.w<.5?smoothstep(.25,.5,ev):at.w<1.5?smoothstep(0.,.02,lit4-(at.x+80.)/163.):smoothstep(.55,.8,ev)*(.75+.25*sin(t*7.+at.y*9.)*sin(t*4.3+at.x*5.)); vec3 f=normalize(at.xyz-eye), r=normalize(vec3(f.y,-f.x,0.)), u=cross(r,f); vec3 p=at.xyz+(r*position.x+u*position.y)*sz-f*.3; w=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`
export const HALO_FS = COMMON + `uniform float mirror; varying vec2 v; varying vec3 w; varying float on; void main(){ if(mirror>.5&&w.z<0.) discard; float r=length(v); if(r>1.||on<.01) discard; float g=pow(1.-r,3.2)*.30+smoothstep(.16,.06,r)*1.5; vec3 c=WARM*g*on*mist(w); gl_FragColor=vec4(tm<.5?c:c*.62,1.); }`
export const BOAT_FS = COMMON + `uniform sampler2D a; varying vec2 v; varying vec3 w, o; varying float kdv;
void main(){ vec3 c=pow(texture2D(a,v).rgb,vec3(2.2)); int k=int(kdv*8.+.5); float d=distance(w,eye), near=smoothstep(3.6,1.1,d); // fine wood lines, only close to the eye
 vec2 q=k==2?o.xy*vec2(7.,150.):k==1?vec2(o.x*150.+o.z*60.,o.y*7.):vec2(o.z*150.,o.y*7.); if(k<3){ float g=fb(q)+.5*vn(q*vec2(2.3,2.3)+9.), crack=smoothstep(.70,.80,fb(q*vec2(.35,.5)+31.)); c*=mix(1.,(.52+.66*g)*(1.-.38*crack),near); } else if(k==3) c*=mix(1.,.72+.56*vn(vec2((o.x+o.y)*260.,(o.x-o.y)*260.)),near);
 c*=mix(vec3(1.),vec3(.27,.31,.38),ev); gl_FragColor=film(mix(FOG,c,mist(w))); }`
export const BOAT_VS = `attribute float kd; varying float kdv; varying vec2 v; varying vec3 w, o; void main(){ v=uv; o=position; kdv=kd; vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; gl_Position=projectionMatrix*viewMatrix*p; }`
export const TREE_VS = `attribute vec4 at; attribute vec2 sc; varying vec2 v; varying vec3 w; varying float tv; uniform vec3 eye; void main(){ tv=fract(at.y*.731); vec2 d=normalize(at.xy-eye.xy); vec3 r=vec3(d.y,-d.x,0.); vec3 p=at.xyz+r*position.x*sc.x*9.6+vec3(0,0,(position.y*9.6-.2)*sc.y); w=p; float k=at.w; v=(uv+vec2(mod(k,2.),1.-floor(k/2.)))*.5; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`
export const TREE_FS = COMMON + `uniform sampler2D a; varying float tv; varying vec2 v; varying vec3 w; void main(){ vec4 c=texture2D(a,v); if(c.a<.42) discard; vec3 k=pow(c.rgb/max(c.a,.3),vec3(2.2)); k=mix(vec3(dot(k,vec3(.3,.6,.1))),k,.78)*(.80+.35*tv)*AMB; float lz=smoothstep(.25,.5,ev); k+=k*WARM*lz*3.2*smoothstep(5.,0.,abs(w.z-8.5)); gl_FragColor=film(mix(FOG,k,mist(w))); }`
export const SKY_VS = `varying vec3 d; void main(){ d=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*100.,1.); gl_Position=p.xyww; }`
export const SKY_FS = COMMON + `varying vec3 d; uniform float disc; void main(){ gl_FragColor=film(sky(normalize(d),disc)); }`
export const WATER_VS = `varying vec3 w; void main(){ vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; gl_Position=projectionMatrix*viewMatrix*p; }`
export const WATER_FS = COMMON + `uniform sampler2D nm, rf; uniform mat4 VP; uniform vec4 boat; uniform float go; varying vec3 w;
vec2 nn(vec2 p){ return texture2D(nm,p).xy*2.-1.; }
float half_(float k){ return .80*pow(max(1.-pow(k,2.7),0.),.72); }
void main(){ vec2 bl=w.xy-boat.xy; vec2 q=vec2(dot(bl,vec2(boat.w,-boat.z)),dot(bl,vec2(boat.z,boat.w))); float k=(q.y+.6)/4.35; if(k>-.6&&k<1.&&abs(q.x)<half_(max(k,0.))-.02) discard;
 float d=distance(w,eye); vec2 p=w.xy; vec2 s=nn(p*vec2(1./6.,1./11.)+vec2(.010,.021)*t)*.026+nn(p.yx*vec2(1./2.3,1./1.5)+vec2(-.03,.024)*t)*.022+nn(p*vec2(1./34.,1./72.)-vec2(.0025,.005)*t)*.014+nn(p*vec2(1./.62,1./.9)+vec2(.05,-.07)*t)*.010*smoothstep(22.,3.,d);
 float sb=3.7-q.y, l=abs(q.x); if(sb>-.4&&sb<40.){ float arm=max(sb,0.)*.40+.10, wd=.16+.075*max(sb,0.), e=(l-arm)/wd; float A=exp(-e*e)*exp(-max(sb,0.)*.075)*go; float ph=cos(e*4.2-t*1.2); vec2 dr=normalize(vec2(sign(q.x)*.93,.37)); vec2 off=dr*ph*A*.16; s+=vec2(off.x*boat.w+off.y*boat.z,-off.x*boat.z+off.y*boat.w); }
 s*=mix(1.,.55,smoothstep(40.,260.,d)); vec3 N=normalize(vec3(s,1.)); vec3 V=normalize(w-eye); vec3 R=reflect(V,N); R.z=abs(R.z)+.002; R=normalize(R);
 vec3 f=w+vec3(R.xy,-R.z)*min(70.,18.+d*.35); vec4 c4=VP*vec4(f,1.); vec2 u=c4.xy/c4.w*.5+.5; vec3 sk=sky(R,0.); vec3 rc=c4.w>0.?texture2D(rf,clamp(u,.002,.998)).rgb:sk; float ed=smoothstep(-.5,-.1,u.x)*smoothstep(1.5,1.1,u.x)*smoothstep(1.06,.96,u.y); rc=mix(sk,rc,ed);
 float F=.02+.98*pow(1.-max(dot(-V,N),0.),5.); float ub=under(w.xy)*.75; vec3 deep=vec3(.027,.050,.046)*vec3(.44,.52,.58)*AMB*(1.-ub); float sp=max(dot(R,SUN),0.); vec3 gl=vec3(1.,.965,.88)*(pow(sp,2600.)*9.+pow(sp,420.)*.42)*(1.-ub)*(1.-smoothstep(.15,.75,ev));
 vec3 c=mix(deep,rc,clamp(F*1.02,0.,1.))+gl*F*2.4; gl_FragColor=film(mix(FOG,c,mist(w))); }`
