// One surface shader for the whole game: baked candlelight + live daylight beams.
export const NB = 18, NS = 5, NO = 10
export const LIGHT = /* glsl */`
#define NB ${NB}
#define NS ${NS}
#define NO ${NO}
uniform vec4 uBO[NB]; uniform vec4 uBD[NB]; uniform vec4 uBC[NB]; uniform vec4 uBE[NB]; uniform int uNB;
uniform vec4 uSnuff[NS]; uniform float uCandle; uniform float uTime;
uniform vec4 uFlashP; uniform vec3 uFlashC; uniform vec4 uLanP; uniform vec3 uLanC; uniform vec4 uPtP;
uniform vec4 uOcc[NO]; uniform int uNO;
uniform vec3 uFogC; uniform float uFogD; uniform vec3 uSkyU; uniform vec3 uSkyD; uniform vec4 uSun; uniform vec3 uSunC;
uniform sampler3D probeA; uniform sampler3D probeD; uniform vec3 probeLo; uniform vec3 probeHi;
const float RNG=4.0;
float snuff(vec3 p){ float k=1.; for(int i=0;i<NS;i++){ vec4 s=uSnuff[i]; if(s.w<=0.) continue; vec3 d=p-s.xyz; k*=1.-exp(-dot(d,d)/(s.w*s.w)*1.4)*.96; } return k*uCandle; }
vec3 pcoord(vec3 p){ return (vec3(p.x,-p.z,p.y)-probeLo)/(probeHi-probeLo); }
void probe(vec3 p,out vec3 a,out vec3 d){ vec3 c=clamp(pcoord(p),.001,.999); a=texture(probeA,c).rgb; a=a*a*RNG; vec3 q=texture(probeD,c).rgb*2.-1.; d=vec3(q.x,q.z,-q.y); }
`
export const VERT = /* glsl */`
#include <common>
#include <skinning_pars_vertex>
varying vec3 vP; varying vec3 vN; varying vec2 vUv; varying float vH; varying vec3 vL;
#ifdef LM
attribute vec2 uv1; varying vec2 vUv1;
#endif
#ifdef VC
attribute vec3 col; varying vec3 vC;
#endif
#ifdef VIEWMODEL
uniform mat4 uGunProj;
#endif
#ifdef SWAY
uniform float uTime; uniform vec4 uKick;
#endif
#ifdef WAX
uniform float uMelt; uniform float uTime2;
#endif
#ifdef CLAP
attribute vec3 pos2; uniform float uClap; uniform float uTime;
#endif
#ifdef PARTS
attribute float part; uniform float uParts[8]; 
#endif
void main(){
  vec3 transformed=position; vec3 objectNormal=normal;
  #ifdef CLAP
  { float ph=fract(sin(dot(instanceMatrix[3].xz,vec2(12.9898,78.233)))*43758.5); float tt=floor(uTime*14.)/14.; float q=pow(abs(sin(tt*(7.+3.*ph)+ph*20.)),.6); transformed=mix(position,pos2,step(ph,uClap)*q); }
  #endif
  #ifdef WAX
  { float h=transformed.y; float n=sin(transformed.x*23.+h*9.)*.5+sin(transformed.z*19.-h*7.)*.5; transformed.y-=uMelt*(.10+.12*n)*smoothstep(0.,1.2,h); transformed+=normal*uMelt*(.012*n-.008); }
  #endif
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  #ifdef PARTS
  { int k=int(part+.5); transformed*=uParts[k]>.5?1.:0.; }
  #endif
  vH=position.y; vL=position; vUv=uv;
  mat4 M=modelMatrix;
  #ifdef USE_INSTANCING
  M=modelMatrix*instanceMatrix;
  #endif
  vec4 w=M*vec4(transformed,1.);
  #ifdef SWAY
  { vec3 b=(M*vec4(0.,0.,0.,1.)).xyz; float k=dist2(b,uKick.xyz); float amp=.012+uKick.w*exp(-k*.10); float ph=b.x*3.1+b.z*2.3; float drop=-position.z; w.x+=drop*amp*sin(uTime*2.6+ph)*1.; w.z+=drop*amp*cos(uTime*2.1+ph*1.3); }
  #endif
  vP=w.xyz; vN=normalize(mat3(M)*objectNormal);
  #ifdef LM
  vUv1=uv1;
  #endif
  #ifdef VC
  vC=col;
  #endif
  #ifdef VIEWMODEL
  gl_Position=uGunProj*viewMatrix*w; gl_Position.z=gl_Position.z*.04-.955*gl_Position.w;
  #else
  gl_Position=projectionMatrix*viewMatrix*w;
  #endif
}`.replace('#include <skinning_pars_vertex>', '#include <skinning_pars_vertex>\nfloat dist2(vec3 a,vec3 b){vec3 d=a-b;return dot(d,d);}')
export const FRAG = /* glsl */`
precision highp float; precision highp sampler3D;
varying vec3 vP; varying vec3 vN; varying vec2 vUv; varying float vH; varying vec3 vL;
#ifdef LM
varying vec2 vUv1; uniform sampler2D tLM;
#endif
#ifdef VC
varying vec3 vC;
#endif
uniform sampler2D tC; uniform sampler2D tN; uniform vec3 uCol; uniform float uRough; uniform float uMetal; uniform vec3 uEmit; uniform float uUV; uniform float uAlpha;
uniform samplerCube tEnv; uniform vec3 envLo; uniform vec3 envHi; uniform vec3 envC; uniform float uEnv;
#ifdef WAX
uniform float uMelt; uniform float uGlow; uniform float uHit;
#endif
#ifdef PLAT
uniform float uPlat;
#endif
#ifdef PROJ
uniform sampler2D tProj; uniform vec4 uProjO; uniform vec3 uProjD; uniform float uProjK; uniform float uProjF; uniform vec4 uProjP;
#endif
${LIGHT}
vec3 bump(vec3 N,vec2 uv,vec3 m){
  vec3 dp1=dFdx(vP),dp2=dFdy(vP); vec2 d1=dFdx(uv),d2=dFdy(uv);
  vec3 p2=cross(dp2,N),p1=cross(N,dp1); vec3 T=p2*d1.x+p1*d2.x,B=p2*d1.y+p1*d2.y; float im=inversesqrt(max(dot(T,T),dot(B,B))+1e-20);
  return normalize(T*im*m.x+B*im*m.y+N*m.z);
}
#ifdef WATER
uniform vec4 uRip[12];
#ifdef REFL
uniform sampler2D tRefl; uniform mat4 uReflM;
#endif
vec2 wgrad(vec2 p){ vec2 g=vec2(0.); g+=vec2(.8,.6)*cos(dot(p,vec2(.8,.6))*3.1+uTime*.9)*.010; g+=vec2(-.5,.86)*cos(dot(p,vec2(-.5,.86))*5.3-uTime*1.15)*.009; g+=vec2(.2,-.98)*cos(dot(p,vec2(.2,-.98))*9.7+uTime*1.7)*.006; g+=vec2(-.94,-.33)*cos(dot(p,vec2(-.94,-.33))*15.1+uTime*2.3)*.004;
  for(int i=0;i<12;i++){ vec4 r=uRip[i]; float a=uTime-r.z; if(r.w<=0.||a<0.||a>3.) continue; vec2 d=p-r.xy; float L=length(d)+1e-3; float q=L-a*1.7-.1; g+=d/L*r.w*exp(-a*1.5)*exp(-q*q*9.)*cos(q*17.)*.34; } return g; }
#endif
#if defined(WATER)||defined(MIRROR)
// the daylight shafts, as seen in a reflection
vec3 shafts(vec3 p,vec3 rd){ vec3 s=vec3(0.); for(int i=0;i<uNB;i++){ vec4 O=uBO[i]; vec4 D=uBD[i]; vec4 C=uBC[i]; vec3 d=D.xyz,w0=p-O.xyz; float b=dot(rd,d),dd=dot(rd,w0),e=dot(d,w0),den=max(1.-b*b,.002); float t=clamp((e-b*dd)/den,0.,O.w); float sc=max(dot(O.xyz+d*t-p,rd),0.); t=clamp(dot(p+rd*sc-O.xyz,d),0.,O.w); vec3 q=p+rd*sc-O.xyz-d*t; float R=C.w+D.w*t; s+=C.rgb*exp(-dot(q,q)/(R*R*.42))*min(R*1.7/sqrt(den),7.)/(R*R*5.+.35)*.05*smoothstep(.0,.6,sc); } return s/(1.+.3*max(s.r,max(s.g,s.b))); }
#endif
#if defined(SELF)&&defined(WAX)
float hv(vec3 p){ return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453); }
float vn(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(hv(i),hv(i+vec3(1,0,0)),f.x),mix(hv(i+vec3(0,1,0)),hv(i+vec3(1,1,0)),f.x),f.y),mix(mix(hv(i+vec3(0,0,1)),hv(i+vec3(1,0,1)),f.x),mix(hv(i+vec3(0,1,1)),hv(i+vec3(1,1,1)),f.x),f.y),f.z); }
#endif
float D_GGX(float h,float a){ float a2=a*a; float d=h*h*(a2-1.)+1.; return a2/(3.14159*d*d+1e-5); }
vec3 specL(vec3 N,vec3 V,vec3 L,float r,vec3 f0){ vec3 H=normalize(V+L); float a=max(r*r,.008); float nl=max(dot(N,L),0.),nv=max(dot(N,V),.05); float vh=max(dot(V,H),0.); vec3 F=f0+(1.-f0)*pow(clamp(1.-vh,0.,1.),5.); float k=a*.5; float G=1./((nl*(1.-k)+k)*(nv*(1.-k)+k)*4.); return F*D_GGX(max(dot(N,H),0.),a)*G*nl; }
void main(){
  vec3 Ng=normalize(vN); if(!gl_FrontFacing) Ng=-Ng; vec3 V=normalize(cameraPosition-vP); vec3 N=Ng; vec3 alb=uCol; float ro=uRough; float met=uMetal;
  #ifdef TEX
  { vec2 u=vUv*uUV; alb*=texture2D(tC,u).rgb; vec3 n=texture2D(tN,u).rgb; vec2 xy=n.xy*2.-1.; ro=clamp(n.z*uRough,.04,1.); N=bump(Ng,u,vec3(xy*1.15,sqrt(max(1.-dot(xy,xy),.05)))); }
  #endif
  #ifdef PUP
  { float ao=clamp(vUv.x,0.,1.); vec3 q3=vL*vec3(1.,1.,1.); float fb=sin(q3.x*510.+sin(q3.y*330.)*2.)*sin(q3.y*470.+sin(q3.z*390.)*2.)*sin(q3.z*530.); float hh=fb*.35;
    #if PUP==2
    float ua=atan(vL.x,vL.z)*9.5; float fu=abs(fract(ua)-.5); float st=sin((vL.y*150.+fu*2.4)*3.1416)*.5+.5; float gr=smoothstep(.5,.38,fu); hh=st*.7+gr*.6; alb*=.55+.62*st*(.6+.4*gr);
    #else
    alb*=.92+.16*fb;
    #endif
    vec3 dx=dFdx(vP),dy=dFdy(vP); float hx=dFdx(hh),hy=dFdy(hh); vec3 rx=cross(dy,N),ry=cross(N,dx); float dt=dot(dx,rx); float fdl=length(dx)+length(dy); N=normalize(abs(dt)*N-sign(dt)*(hx*rx+hy*ry)*.0022*smoothstep(.006,.0015,fdl)); 
    alb*=mix(vec3(.20,.15,.14),vec3(1.),smoothstep(.0,.95,ao)); alb=mix(alb,alb*vec3(1.12,.50,.44),clamp(vUv.y,0.,1.)*.75); }
  #endif
  #ifdef BRASSY
  { float n=sin(vL.x*31.+vL.y*17.)*sin(vL.z*29.-vL.y*13.); ro=clamp(ro+n*.10,.08,1.); alb*=.86+.14*n; }
  #endif
  #ifdef WATER
  { vec2 g=wgrad(vP.xz); N=normalize(vec3(-g.x,1.,-g.y)); alb=texture2D(tC,(vP.xz-g*.9)/4.).rgb*vec3(.13,.17,.23); ro=.05; met=0.; }
  #endif
  #ifdef MIRROR
  { float fx=sin(vP.x*5.+sin(vP.y*3.7)*2.)*sin(vP.y*4.3+sin(vP.z*6.1)*2.)*sin(vP.z*5.7+vP.y*2.)*.5+.5; float f2=sin(vP.x*31.+vP.y*23.)*sin(vP.z*29.-vP.y*37.)*.5+.5; float ed=smoothstep(.60,1.05,fx*.94+f2*.10); ro=mix(.045,.42,ed); alb=mix(vec3(.74,.77,.80),vec3(.16,.13,.10),ed); }
  #endif
  #if defined(SELF)&&defined(WAX)
  { vec3 q=vL*vec3(17.,2.6,17.); q.xz+=.8*vec2(vn(vL*5.),vn(vL*5.+9.)); float h1=vn(q)*.62+vn(q*vec3(2.1,1.6,2.1)+7.)*.38; float hh=smoothstep(.36,.66,h1)+.25*vn(vL*34.); vec3 dx=dFdx(vP),dy=dFdy(vP); float hx=dFdx(hh),hy=dFdy(hh); vec3 rx=cross(dy,N),ry=cross(N,dx); float dt=dot(dx,rx); N=normalize(abs(dt)*N-sign(dt)*(hx*rx+hy*ry)*.060); alb*=mix(vec3(.30,.27,.25),vec3(1.30,1.30,1.32),smoothstep(.0,1.1,hh)); ro=mix(.55,.30,hh); }
  #endif
  vec3 f0=mix(vec3(.04),alb,met);
  #ifdef WAX
  f0=vec3(.085,.078,.075);
  #endif
  vec3 dif=alb*(1.-met);
  vec3 pa,pd; probe(vP+Ng*.25,pa,pd); float pl=length(pd); vec3 pdn=pd/(pl+1e-4); float sn=snuff(vP); pa*=sn;
  #ifdef SELF
  pa*=.06+.006*float(SELF);
  #endif
  vec3 E;
  #ifdef LM
  { vec3 l=texture2D(tLM,vUv1).rgb; l=l*l*RNG*sn; float a=dot(N,pdn),b=dot(Ng,pdn); E=l*clamp(mix(1.,(a*.6+.55)/(max(b,0.)*.6+.55),pl*1.3),.35,1.9); }
  #elif defined(VC)
  { vec3 l=vC*vC*RNG*sn; float a=dot(N,pdn),b=dot(Ng,pdn); E=l*clamp(mix(1.,(a*.6+.55)/(max(b,0.)*.6+.55),pl*1.2),.4,1.8); }
  #else
  E=pa*mix(.55,max(dot(N,pdn)*.72+.34,.05)*1.5,clamp(pl*1.4,0.,1.));
  #endif
  #ifdef CURT
  { float sg=V.z>0.?1.:-1.; float q=smoothstep(-.24,.24,vL.z*sg); E*=mix(.16,1.55,q*q); }
  #endif
  #ifdef PLAT
  { float k=exp(-vP.y*vP.y/42.); vec3 ax=normalize(vec3(-vP.x,(1.6-vP.y)*.8,-vP.z)); E+=vec3(1.,.60,.29)*uPlat*k*(.35+.65*max(dot(N,ax),0.)); }
  #endif
  vec3 up=vec3(0.,1.,0.); E+=mix(uSkyD,uSkyU,N.y*.5+.5);
  vec3 S=vec3(0.);
  // candle glints from the strongest nearby flame
  S+=specL(N,V,pdn,max(ro,.18),f0)*pa*pl*2.6;
  // contact shade under moving things
  for(int i=0;i<uNO;i++){ vec4 o=uOcc[i]; vec3 d=vP-o.xyz; float h=max(d.y+.1,0.); float k=exp(-dot(d.xz,d.xz)/(o.w*o.w))*smoothstep(1.4,0.,abs(d.y)); E*=1.-.72*k*smoothstep(.2,.9,Ng.y); }
  // sun, for the world outside
  if(uSun.w>0.){ float nl=max(dot(N,uSun.xyz),0.); E+=uSunC*nl; S+=specL(N,V,uSun.xyz,max(ro,.2),f0)*uSunC; }
  float inBeam=0.; vec3 trans=vec3(0.),Bn=vec3(0.);
  for(int i=0;i<uNB;i++){
    vec4 O=uBO[i]; vec4 D=uBD[i]; vec4 C=uBC[i]; vec3 q=vP-O.xyz; float t=dot(q,D.xyz);
    if(t>.0&&t<O.w+.4){ float R=C.w+D.w*t; vec3 rr=q-D.xyz*t; float r=length(rr); if(r<R){ float a=smoothstep(R,R*.6,r)*smoothstep(O.w+.4,O.w+.1,t)*(1./(1.+R*R*1.6)); vec3 c=C.rgb*a; float nl=dot(N,-D.xyz); E+=c*max(nl,0.); S+=specL(N,V,-D.xyz,max(ro,.16),f0)*c; inBeam+=a; trans+=c; } }
    vec3 e=uBE[i].xyz-vP; float e2=dot(e,e); float w=uBE[i].w; Bn+=C.rgb*w*max(dot(N,e)*inversesqrt(e2+1e-4)*.65+.35,0.)/(e2+1.3);
    float h2=dot(q,q); Bn+=C.rgb*.012/(h2+.05)*max(dot(N,-normalize(q+1e-4))*.5+.5,0.)*step(.01,O.w);
  }
  #ifdef SELF
  Bn*=.22;
  #endif
  E+=Bn;
  // muzzle flash and the hand lantern
  { vec3 l=uFlashP.xyz-vP; float d2=dot(l,l); vec3 L=l*inversesqrt(d2+1e-4); float at=uFlashP.w/(d2+.25); E+=uFlashC*at*max(dot(N,L),0.); S+=specL(N,V,L,max(ro,.2),f0)*uFlashC*at; }
  if(uPtP.w>0.){ vec3 l=uPtP.xyz-vP; float d2=dot(l,l); vec3 L=l*inversesqrt(d2+1e-4); float at=uPtP.w/(d2+1.5);
#ifdef SELF
at*=float(SELF)*.026; float sk=pow(max(dot(N,L)*.62+.38,0.),2.2); E+=vec3(1.,.55,.22)*at*(sk*1.5-max(dot(N,L)*.85+.15,0.)); { float h=vP.y-uPtP.y+7.4; E+=vec3(1.,.42,.13)*.030*uPtP.w*exp(-h*.42)*pow(max(.5-N.y*.5,0.),1.4); }
#endif
 vec3 pc=vec3(1.,.55,.22); E+=pc*at*max(dot(N,L)*.85+.15,0.); S+=specL(N,V,L,max(ro,.25),f0)*pc*at; }
  { vec3 l=uLanP.xyz-vP; float d2=dot(l,l); vec3 L=l*inversesqrt(d2+1e-4); float at=uLanP.w/(d2+.3)*smoothstep(12.,3.,sqrt(d2)); E+=uLanC*at*max(dot(N,L)*.8+.2,0.); S+=specL(N,V,L,max(ro,.25),f0)*uLanC*at; }
  #ifdef PROJ
  { vec3 q=vP-uProjO.xyz; vec3 Q=normalize(q); vec3 F=uProjD; vec3 R=normalize(cross(F,vec3(0.,1.,0.))); vec3 U=cross(R,F); float z=dot(Q,F);
    if(z>.02){ vec2 s=vec2(dot(Q,R),dot(Q,U))/z*uProjK; float r=length(q); vec2 uv=vec2(atan(dot(Q,R),z)*uProjK+.5, .5+asin(clamp(dot(Q,U),-1.,1.))*uProjK*1.6); uv=1.-uv; float sway=(1.-smoothstep(.30,.62,uv.y))*.0016+.0006; uv+=sway*vec2(sin(uTime*1.7+uv.x*31.+uv.y*17.),cos(uTime*1.3+uv.x*23.)); float ed=smoothstep(.0,.05,uv.x)*smoothstep(1.,.95,uv.x)*smoothstep(.0,.05,uv.y)*smoothstep(1.,.95,uv.y);
      vec3 im=texture2D(tProj,uv).rgb; // whoever stands in the way throws a shadow into the sky
      float ta=dot(uProjP.xz-uProjO.xz,q.xz)/max(dot(q.xz,q.xz),1e-4); if(ta>0.&&ta<1.){ vec3 h=uProjO.xyz+q*ta; float w=length(h.xz-uProjP.xz),y=h.y-uProjP.y; float sh=y<1.16?.205+.035*smoothstep(.75,.0,y)-.035*exp(-pow((y-.92)/.14,2.)):.205*sqrt(max(1.-pow((y-1.16)/.27,2.),0.)); float bd=smoothstep(.028,-.028,w-max(sh,y<1.52?.05:0.))*step(0.,y); float hd=smoothstep(.025,-.025,length(vec2(w,(y-1.585)*.84))-.108); ed*=1.-.94*max(bd,hd); }
      E+=im*im*ed*uProjF*max(dot(Ng,-Q)*.6+.4,0.); } }
  #endif
  vec3 R=reflect(-V,N);
  #ifdef ENVMAP
  { vec3 a=(envHi-vP)/R,b=(envLo-vP)/R; vec3 m=max(a,b); float t=max(min(min(m.x,m.y),m.z),0.);
  #ifdef MIRROR
  { float qa=dot(R.xz,R.xz),qb=dot(R.xz,vP.xz),qc=dot(vP.xz,vP.xz)-163.; t=(-qb+sqrt(max(qb*qb-qa*qc,0.)))/max(qa,1e-4); if(R.y>0.) t=min(t,max((11.5-vP.y)/R.y,0.)); else t=min(t,(.1-vP.y)/min(R.y,-1e-3)); }
  #endif
  vec3 Rc=vP+R*t-envC; vec3 e=textureCubeLodEXT(tEnv,vec3(Rc.x,Rc.y,Rc.z),ro*6.5).rgb; float fr=pow(clamp(1.-dot(N,V),0.,1.),5.); vec3 F=f0+(max(vec3(1.-ro),f0)-f0)*fr; float occ=clamp(dot(E,vec3(.4))*6.+.25,0.,1.); 
  #ifdef WAX
  occ=min(occ+.35,1.)*2.4;
  #endif
  #ifdef WATER
  F=vec3(.17+.83*pow(clamp(1.-dot(N,V),0.,1.),3.6)); occ=1.;
  #ifdef REFL
  { vec4 rp=uReflM*vec4(vP,1.); vec2 ru=rp.xy/rp.w+N.xz*vec2(.55,.8)*min(1.,2.2/length(cameraPosition-vP)); e=texture2D(tRefl,clamp(ru,.002,.998)).rgb; }
  #endif
  e+=shafts(vP,R);
  #endif
  #ifdef MIRROR
  occ=1.; e+=shafts(vP,R)*(1.-ro*2.);
  #endif
  S+=e*F*uEnv*occ; }
  #endif
  #if defined(CLOTH)||defined(PUP)
  { float fz=pow(clamp(1.-dot(N,V),0.,1.),2.5); S+=E*alb*fz*2.2+E*.02*fz; }
  #endif
  vec3 c=dif*E+S;
  #ifdef CANDLEWAX
  c+=alb*vec3(1.,.58,.26)*(pa*.24+trans*.04)*(.55+.45*smoothstep(-.6,0.,vL.y));
  #endif
  #ifdef WAX
  { float nv=clamp(dot(N,V),0.,1.); float fz=pow(1.-nv,3.); float soft=pow(1.-nv,1.4);
    c+=alb*pa*1.6*(.5+.5*soft)+fz*(pa*.16+vec3(.004,.005,.007));
    float n1=sin(vL.x*17.+sin(vL.y*6.+vL.z*8.)*1.6)*sin(vL.z*19.+sin(vL.y*5.+vL.x*7.)*1.7)*.5+.5; float n2=sin(vL.x*41.+vL.y*13.)*sin(vL.z*37.-vL.y*17.)*.5+.5; float nn=n1*.72+n2*.28;
    float m=smoothstep(.04,1.,uMelt); float hot=smoothstep(1.02-m*1.05,1.32-m*1.0,nn+.22*soft); vec3 heat=mix(vec3(.75,.12,.012),vec3(1.,.34,.05),hot);
    c+=heat*(min(trans,vec3(5.))*.15*(.35+.65*fz)+uGlow*(.03+.4*fz)+m*(.05+.10*soft)+hot*(.26+.42*m)); c+=vec3(1.,.8,.55)*uHit*(.10+fz); }
  #endif
  c+=uEmit;
  #ifdef FLICK
  c+=uEmit*(sin(uTime*7.+vP.x*3.+vP.z*5.)*.22+sin(uTime*13.+vP.x*7.)*.14)*1.;
  #endif
  float dist=length(cameraPosition-vP); float f=1.-exp(-dist*uFogD*(1.+max(0.,2.-vP.y)*.12)); c=mix(c,uFogC,f); c=clamp(c,vec3(0.),vec3(14.)); if(!(c.r+c.g+c.b<99.)) c=vec3(0.);
  gl_FragColor=vec4(c,uAlpha);
}`
// ---- volumetric beams, drawn as boxes at half size, reading scene depth
export const BEAM_V = /* glsl */`
attribute vec4 iO; attribute vec4 iD; attribute vec4 iC; varying vec3 vW; varying vec4 O; varying vec4 D; varying vec4 C;
void main(){ O=iO; D=iD; C=iC; vec3 d=iD.xyz; vec3 a=normalize(abs(d.y)<.95?cross(d,vec3(0.,1.,0.)):cross(d,vec3(1.,0.,0.))); vec3 b=cross(d,a); float t=mix(-.05,iO.w+.1,position.z+.5); float R=(iC.w+iD.w*max(t,0.))*1.9+.03; vec3 w=iO.xyz+d*t+a*position.x*2.*R+b*position.y*2.*R; vW=w; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); if(iO.w<.01) gl_Position=vec4(2.,2.,2.,1.); }`
export const BEAM_F = /* glsl */`
precision highp float; varying vec3 vW; varying vec4 O; varying vec4 D; varying vec4 C; uniform sampler2D tD; uniform vec2 uRes; uniform float uNear; uniform float uFar; uniform float uTime; uniform float uVol; uniform vec3 uCam; uniform vec3 uFwd;
float h(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float ns(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
void main(){ float z=texture2D(tD,gl_FragCoord.xy/uRes).r; float zn=z*2.-1.; float lin=2.*uNear*uFar/(uFar+uNear-zn*(uFar-uNear)); vec3 V=normalize(vW-uCam); float sd=lin/max(dot(V,uFwd),.05);
  if(z<.03) sd=.8;
  vec3 d=D.xyz; vec3 w0=uCam-O.xyz; float b=dot(V,d),dd=dot(V,w0),e=dot(d,w0); float den=max(1.-b*b,.0004); float s=(b*e-dd)/den; float t=(e-b*dd)/den; t=clamp(t,0.,O.w); s=max(dot(O.xyz+d*t-uCam,V),0.); float t2=clamp(dot(uCam+V*s-O.xyz,d),0.,O.w); 
  float dist=length(uCam+V*s-O.xyz-d*t2); float R=C.w+D.w*t2; float g=exp(-dist*dist/(R*R*.42)); float sn=sqrt(den); float path=min(R*1.7/max(sn,.10),7.);
  float cut=smoothstep(-1.,1.,(sd-s)*max(sn,.12)/R); 
  float ends=smoothstep(O.w+.1,O.w-.4,t2)*smoothstep(-.05,.1,t2+.05);
  vec3 p=uCam+V*s; float n=.62+.55*ns(p*2.3+vec3(uTime*.12,-uTime*.05,uTime*.07))+.35*ns(p*7.+vec3(-uTime*.2,uTime*.1,0.)); 
  float ph=.55+.9*pow(max(dot(V,-d),0.),6.)+.25*b*b; float dens=1./(R*R*7.+.35);
  float ct=clamp(dot(uCam-O.xyz,d),0.,O.w); float cr=length(uCam-O.xyz-d*ct); float ins=smoothstep(.6,2.3,cr/(C.w+D.w*ct)); float nr=mix(.26,1.,smoothstep(.5,6.,s)); vec3 c=C.rgb*g*path*dens*cut*ends*n*ph*uVol*nr*mix(.09,1.,ins); c=c/(1.+mix(.9,.27,ins*nr)*max(c.r,max(c.g,c.b))); gl_FragColor=vec4(c,1.); }`
export const DUST_V = /* glsl */`
precision highp sampler3D; attribute float seed; uniform vec3 uCam; uniform float uSize; uniform float uDust; varying vec3 vK;
${LIGHT}
void main(){ vec3 B=vec3(14.,8.,14.); vec3 p=position*B; p+=vec3(sin(uTime*.21+seed*40.)*.5+uTime*.05,sin(uTime*.17+seed*70.)*.4-uTime*.02,cos(uTime*.19+seed*20.)*.5); p=mod(p-uCam+B*.5,B)-B*.5+uCam; 
  vec3 a,d; probe(p,a,d); vec3 l=a*snuff(p)*.10; for(int i=0;i<uNB;i++){ vec3 q=p-uBO[i].xyz; float t=dot(q,uBD[i].xyz); if(t>0.&&t<uBO[i].w){ float R=uBC[i].w+uBD[i].w*t; float r=length(q-uBD[i].xyz*t); l+=uBC[i].rgb*smoothstep(R*1.1,R*.4,r)*.55/(1.+R*R*2.); } }
  l+=uSkyU*.0; float ds=length(p-uCam); vK=l*uDust*smoothstep(.25,1.,ds)*smoothstep(7.,4.,ds)*(.4+.6*fract(seed*91.)); vec4 v=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*v; gl_PointSize=max(uSize*(.6+fract(seed*37.))/max(-v.z,.3),1.); }`
export const DUST_F = `precision highp float; varying vec3 vK; void main(){ vec2 q=gl_PointCoord*2.-1.; float a=smoothstep(1.,.1,dot(q,q)); gl_FragColor=vec4(vK*a,1.); }`
export const FLAME_V = /* glsl */`
precision highp sampler3D; attribute vec4 iF;
#ifdef LOOSE
uniform float uK;
#endif
 varying vec2 q; varying float sd; varying float on; varying float lod;
${LIGHT}
void main(){ sd=fract(iF.x*7.13+iF.z*3.71); q=position.xy*2.; vec3 c=(modelMatrix*vec4(iF.xyz,1.)).xyz; float s=iF.w; 
#ifdef LOOSE
on=uK;
#else
on=snuff(c+vec3(0.,.05,0.));
#endif
vec3 r=normalize(vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0])); vec3 v=cameraPosition-c; lod=length(v); float w=sin(uTime*(5.+sd*3.)+sd*50.)*.10+sin(uTime*11.3+sd*90.)*.05; float k=1.+max(lod-9.,0.)*.035; vec3 p=c+r*(position.x*.16*s*k+w*.05*s*(position.y+.5))+vec3(0.,1.,0.)*(position.y*.24*k+.055)*s; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); if(on<.12) gl_Position=vec4(2.); }`
export const FLAME_F = /* glsl */`
precision highp float; varying vec2 q; varying float sd; varying float on; varying float lod; uniform float uTime;
void main(){ float y=q.y*.5+.5; float fl=.92+.08*sin(uTime*9.+sd*60.); float w=.34*sqrt(max(y,0.))*pow(max(1.-y/fl,0.),.62)*2.0; float d=abs(q.x)/(w+1e-3); float a=smoothstep(1.,.35,d)*step(y,fl); vec3 c=mix(vec3(1.,.42,.08),vec3(1.,.86,.55),smoothstep(.9,.0,d)*smoothstep(.0,.35,y)); c=mix(vec3(.12,.18,.7)*.6,c,smoothstep(.02,.24,y)); float halo=exp(-dot(q*vec2(1.6,1.1),q*vec2(1.6,1.1))*2.2)*.05; gl_FragColor=vec4((c*a*3.4+vec3(1.,.5,.18)*halo)*on,1.); }`
export const QUAD_V = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`
export const DOWN_F = `precision highp float; varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float first; void main(){ vec3 c=texture2D(t,vUv).rgb*4.; c+=texture2D(t,vUv+px).rgb+texture2D(t,vUv-px).rgb+texture2D(t,vUv+vec2(px.x,-px.y)).rgb+texture2D(t,vUv+vec2(-px.x,px.y)).rgb; c/=8.; if(!(c.r+c.g+c.b<1e4)) c=vec3(0.); if(first>.5){ float l=max(max(c.r,c.g),c.b); c*=smoothstep(.15,1.6,l)*min(1.,14./max(l,1e-3)); } gl_FragColor=vec4(max(c,0.),1.); }`
export const UP_F = `precision highp float; varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float k; void main(){ vec3 c=texture2D(t,vUv+vec2(px.x*2.,0.)).rgb+texture2D(t,vUv-vec2(px.x*2.,0.)).rgb+texture2D(t,vUv+vec2(0.,px.y*2.)).rgb+texture2D(t,vUv-vec2(0.,px.y*2.)).rgb+2.*(texture2D(t,vUv+px).rgb+texture2D(t,vUv-px).rgb+texture2D(t,vUv+vec2(px.x,-px.y)).rgb+texture2D(t,vUv+vec2(-px.x,px.y)).rgb); gl_FragColor=vec4(c/12.*k,1.); }`
export const FINAL_F = /* glsl */`
precision highp float; varying vec2 vUv; uniform sampler2D t; uniform sampler2D tB; uniform sampler2D tV; uniform float uExp; uniform float uTime; uniform vec2 px; uniform float uHurt; uniform float uFade; uniform vec3 uFadeC; uniform float uWarp; uniform float uGrain; uniform float uFx; uniform float uBloom; uniform float uSat;
vec3 aces(vec3 x){ const mat3 a=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777); const mat3 b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602); x=a*x; x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081); return clamp(b*x,0.,1.); }
float hs(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
vec3 smp(vec2 u){ return texture2D(t,u).rgb; }
void main(){ vec2 u=vUv; vec2 c=u-.5; float r2=dot(c,c); u=.5+c*(1.-uWarp*.06*r2*4.); vec3 a;
  if(uFx>.5){ vec3 m=smp(u); vec3 n=smp(u+vec2(0.,-px.y)),s=smp(u+vec2(0.,px.y)),e=smp(u+vec2(px.x,0.)),w=smp(u-vec2(px.x,0.)); vec3 L=vec3(.3,.6,.1); float lm=dot(m/(1.+m),L),ln=dot(n/(1.+n),L),ls=dot(s/(1.+s),L),le=dot(e/(1.+e),L),lw=dot(w/(1.+w),L); float mn=min(lm,min(min(ln,ls),min(le,lw))),mx=max(lm,max(max(ln,ls),max(le,lw))); float rg=mx-mn; if(rg>.05){ vec2 d=vec2(-((ln+ls)-2.*lm)*0.+(ls-ln),(le-lw)); d=normalize(d+1e-5)*px; a=(m*2.+smp(u+d*.6)+smp(u-d*.6)+smp(u+d*1.3)*.5+smp(u-d*1.3)*.5)/5.; } else a=m; }
  else { float ca=(.0016+uHurt*.006)*r2*4.; a=vec3(smp(u+c*ca).r,smp(u).g,smp(u-c*ca).b); }
  vec3 vl=texture2D(tV,u).rgb; a+=vl/(1.+.30*max(vl.r,max(vl.g,vl.b))); a+=texture2D(tB,u).rgb*uBloom; a*=uExp; a*=1.-r2*.95; a=mix(vec3(dot(a,vec3(.25,.65,.1))),a,uSat);
  a=aces(a); a=pow(a,vec3(1./2.2)); float l=dot(a,vec3(.3,.6,.1)); a=mix(a,a*vec3(.93,1.0,1.10),(1.-smoothstep(0.,.35,l))*.6); 
  a=mix(a,a*vec3(.75,.16,.10)+vec3(.10,.0,.0),uHurt*smoothstep(.05,.45,r2)); a+=(hs(vUv*917.+fract(uTime)*7.)-.5)*uGrain*(1.-.5*l); a=mix(a,uFadeC,uFade); gl_FragColor=vec4(a,1.); }`
