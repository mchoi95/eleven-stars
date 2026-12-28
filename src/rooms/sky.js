import * as THREE from 'three'
import { U, tex } from '../engine/world.js'
// The iron sky, the city below it, and the stars. Every star, now and then, blinks twice.
export const STARS = [[0, 0, 1.5], [-3.2, 1.7, .8], [2.7, 2.5, .9], [-1.1, 4.7, .7], [5.0, -.5, .85], [-5.7, -1.2, .8], [1.4, -3.1, .75], [-2.7, -4.0, .9], [4.1, -4.6, .7], [-6.9, 3.4, .75], [-.4, -7.2, 1.0]], EL = 45, NEW = [1.75, -1.15, 1.25]
const D = Math.PI / 180
export const starDir = (i, k = 1) => { const [x, y] = STARS[i] || NEW, e = (EL + y * k) * D, a = x * k * D / Math.cos(EL * D); return new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)) }
export function makeSky() {
  const u = { uTime: U.uTime, tP: { value: tex('assets/tex/city.webp') }, uOut: { value: 0 }, uS: { value: [...STARS, NEW].map((s, i) => new THREE.Vector4(...starDir(i).toArray(), s[2])) }, uK: { value: [...new Array(11).fill(1), 0] }, uStarK: { value: 1 } }
  const m = new THREE.Mesh(new THREE.SphereGeometry(360, 48, 32), new THREE.ShaderMaterial({ uniforms: u, side: THREE.BackSide, depthWrite: false, vertexShader: `varying vec3 d; void main(){ d=position; vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.); gl_Position=p.xyww; gl_Position.z*=.99999; }`, fragmentShader: `precision highp float; varying vec3 d; uniform sampler2D tP; uniform float uTime; uniform float uOut; uniform vec4 uS[12]; uniform float uK[12]; uniform float uStarK;
float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void main(){ vec3 D=normalize(d); float el=degrees(asin(clamp(D.y,-1.,1.))),az=degrees(atan(D.x,-D.z)); vec2 uv=vec2(az/360.+.5,clamp((el+34.)/88.,.002,.998)); vec2 gx=dFdx(uv),gy=dFdy(uv); if(abs(gx.x)>.5) gx.x=0.; if(abs(gy.x)>.5) gy.x=0.; vec3 c=textureGrad(tP,uv,gx,gy).rgb; c=c*c*4.; float l=max(c.r,c.g);
  c*=vec3(1.,.93,.85); vec2 cell=floor(vec2(az,el)*vec2(2.2,2.6)); float r=h(cell); c*=1.+.22*sin(uTime*(1.+r*3.)+r*40.)*step(.12,l);
  float k=clamp((14.-el)/34.,0.,1.); float wv=smoothstep(k-.02,k+.05,uOut*1.2-.05*sin(az*.09)-.05*sin(az*.23+2.)-.05*h(floor(vec2(az*.22,el*.35)))); float keep=step(.965,h(cell+3.7)); float ch=smoothstep(14.5,12.5,abs(az))*smoothstep(11.,13.,el); float off=wv*(1.-keep*.85)*(1.-ch); c*=1.-off*(l>.10?.985:.72);
  c+=vec3(.050,.024,.0095)*exp(-pow((el-5.)/11.,2.))*(1.-.86*uOut*step(0.,1.))*(1.-ch*.4); float up=smoothstep(9.,46.,el); c=mix(c,vec3(.0026,.0040,.0052)+c*.55,up);
  vec3 s=vec3(0.); for(int i=0;i<12;i++){ vec3 q=D-uS[i].xyz; float a=length(q)*57.3; if(a<4.){ vec3 rt=normalize(vec3(-uS[i].z,0.,uS[i].x)); vec3 tp=cross(uS[i].xyz,rt); vec2 e=vec2(dot(q,rt),dot(q,tp))*57.3; float b=uK[i]*uS[i].w; s+=vec3(1.,.97,.90)*b*(smoothstep(.17,.07,a)*9.+exp(-a*a*9.)*.75+.030/(.06+a*a*1.6)*smoothstep(4.,1.,a)*.5+(exp(-abs(e.x)*46.)*exp(-abs(e.y)*3.6)+exp(-abs(e.y)*46.)*exp(-abs(e.x)*3.6))*.9); } }
  gl_FragColor=vec4(c+s*uStarK,1.); }` }))
  m.frustumCulled = false; m.renderOrder = -5; const T = STARS.map((_, i) => 6 + i * 3.7 + Math.random() * 20), seq = new Array(12).fill(-1)
  return { m, u, twelve: 0, blink(i) { seq[i] = 0 }, hush: false, update(dt) { for (let i = 0; i < 12; i++) { T[i] -= dt; if (i < 11 && T[i] < 0) { if (!this.hush) seq[i] = 0; T[i] = 22 + Math.random() * 40 } let k = 1; if (seq[i] >= 0) { seq[i] += dt; const t = seq[i]; k = (t > .1 && t < .55) || (t > 1.05 && t < 1.5) ? .02 : 1; if (t > 2) seq[i] = -1 } if (i === 11) k *= this.twelve; u.uK.value[i] += (k - u.uK.value[i]) * Math.min(1, dt * 16) } } }
}
