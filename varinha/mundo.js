// Mundos em VR: geometria e luz calculadas no Blender (mundos/*.bin + *_luz.webp), desenhadas aqui com um shader leve para o Quest.
import * as THREE from 'three';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), BASE=new URL('./mundos/',import.meta.url);
export const NLUZ=4;
const comum={tempo:{value:0},escuro:{value:0},luzP:{value:Array.from({length:NLUZ},()=>new THREE.Vector4(0,-999,0,1))},luzC:{value:Array.from({length:NLUZ},()=>V())},altura:{value:900}};
const RUIDO=`float h1(float n){return fract(sin(n)*43758.5453);}float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float rd(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y);}`;
const FIM=`
#include <tonemapping_fragment>
#include <colorspace_fragment>
`;

function matSolido(o){
  const d={}; if(o.tex)d.TEX=1; if(o.nor)d.NOR=1; if(o.luz)d.LUZ=1; if(o.refl)d.REFL=1; if(o.metal)d.METAL=1; if(o.nevoa)d.NEVOA=1; if(o.caixa)d.CAIXA=1; if(o.aberto)d.ABERTO=1;
  return new THREE.ShaderMaterial({defines:d,side:o.dois?THREE.DoubleSide:THREE.FrontSide,uniforms:{...comum,tex:{value:o.tex},nor:{value:o.nor},luz:{value:o.luz},maxv:{value:o.maxv||8},tint:{value:new THREE.Color().setRGB(...(o.tint||[1,1,1]))},rel:{value:o.rel??1},refl:{value:o.refl||0},lod:{value:o.lod??2},ambiente:{value:null},boxA:{value:o.boxA||V()},boxB:{value:o.boxB||V()},boxP:{value:o.boxP||V()},nevoa:{value:new THREE.Color(o.nevoa||0)},densi:{value:o.densi||0},ganho:{value:o.ganho||1},alvoL:{value:o.alvoL||V(0,4,0)}},
  vertexShader:`attribute vec2 uvl;varying vec3 wp,vn;varying vec2 vu,vl;void main(){vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;vn=normal;vu=uv;vl=uvl;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`precision highp float;uniform sampler2D tex,nor,luz;uniform samplerCube ambiente;uniform vec3 tint,boxA,boxB,boxP,nevoa,alvoL;uniform float maxv,rel,refl,lod,tempo,escuro,densi,ganho;uniform vec4 luzP[${NLUZ}];uniform vec3 luzC[${NLUZ}];varying vec3 wp,vn;varying vec2 vu,vl;${RUIDO}
  void main(){
    #ifdef ABERTO
      // por dentro do Grande Salão o telhado some e aparece o céu encantado
      if(!gl_FrontFacing&&abs(cameraPosition.x)<7.&&cameraPosition.z<-19.5&&cameraPosition.z>-57.&&cameraPosition.y<16.)discard;
    #endif
    vec3 N=normalize(vn),G=N,E=normalize(cameraPosition-wp);
    #ifdef TEX
      vec3 a=texture2D(tex,vu).rgb*tint;
    #else
      vec3 a=tint;
    #endif
    #ifdef NOR
      vec3 p1=dFdx(wp),p2=dFdy(wp);vec2 u1=dFdx(vu),u2=dFdy(vu);vec3 q1=cross(p2,N),q2=cross(N,p1);vec3 T=q1*u1.x+q2*u2.x,B=q1*u1.y+q2*u2.y;float iv=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));vec3 m=texture2D(nor,vu).xyz*2.-1.;m.xy*=rel;N=normalize(T*iv*m.x+B*iv*m.y+N*m.z);
    #endif
    #ifdef LUZ
      vec3 L=texture2D(luz,vl).rgb;L=L*L*maxv*ganho;
    #else
      vec3 L=vec3(.4)*ganho;
    #endif
    // relevo: a luz gravada vem, em média, do alto e do centro do ambiente
    vec3 D=normalize(G*.7+normalize(alvoL-wp)*.8+vec3(0.,.35,0.));L*=clamp(dot(N,D)/max(dot(G,D),.25),.25,1.9);
    float quente=clamp((L.r-L.b)/(L.r+.02),0.,1.);L*=1.+quente*(.10*sin(tempo*7.+wp.x*.7+wp.z*.9)+.07*sin(tempo*12.7+wp.z*1.7)-.03);
    L*=1.-.8*escuro;
    vec3 S=vec3(0.);
    for(int i=0;i<${NLUZ};i++){vec3 d=luzP[i].xyz-wp;float r=length(d);d/=r;float k=1./(1.+r*r*luzP[i].w);k*=smoothstep(14.,4.,r);L+=luzC[i]*k*max(0.,dot(N,d)*.85+.15);
    #ifdef REFL
      S+=luzC[i]*k*pow(max(0.,dot(N,normalize(d+E))),90.)*4.*refl;
    #endif
    }
    #ifdef METAL
      vec3 c=a*L*.35;
    #else
      vec3 c=a*L;
    #endif
    #ifdef REFL
      vec3 R=reflect(-E,normalize(mix(G,N,.35)));
      #ifdef CAIXA
        vec3 t=max((boxB-wp)/R,(boxA-wp)/R);R=wp+R*min(min(t.x,t.y),t.z)-boxP;
      #endif
      vec3 e=textureCube(ambiente,vec3(-R.x,R.yz),lod).rgb*(1.-.8*escuro);
      #ifdef METAL
        S+=e*a*3.*refl;
      #else
        float F=.06+.94*pow(1.-max(0.,dot(E,N)),4.);S+=e*F*refl;
      #endif
      c+=S;
    #endif
    #ifdef NEVOA
      float dist=length(cameraPosition-wp);c=mix(nevoa,c,exp(-dist*densi));
    #endif
    gl_FragColor=vec4(c,1.);${FIM}}`});
}
const matVidro=(tex,ganho,ladoClaro,nevoa,densi)=>new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{...comum,tex:{value:tex},ganho:{value:ganho},lado:{value:ladoClaro||0},nevoa:{value:new THREE.Color(nevoa||0)},densi:{value:densi||0}},
  vertexShader:`varying vec2 vu;varying vec3 wp;void main(){vu=uv;vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`uniform sampler2D tex;uniform float ganho,lado,tempo,escuro,densi;uniform vec3 nevoa;varying vec2 vu;varying vec3 wp;void main(){vec3 c=texture2D(tex,vu).rgb;c=c*c*.35+c*.75;float g=ganho*(lado!=0.&&wp.x*lado>5.?2.4:1.);c*=g*(1.-.55*escuro);c=mix(nevoa,c,exp(-length(cameraPosition-wp)*densi));gl_FragColor=vec4(c,1.);${FIM}}`});

const BOIA=`float boia(float s){return .07*sin(tempo*(.6+.3*fract(s*7.))+s*40.);}`;
function chamas(lista){ // [x,y,z,tamanho,flutua]
  const g=new THREE.InstancedBufferGeometry(),q=new THREE.PlaneGeometry(1,1); g.index=q.index; g.setAttribute('position',q.attributes.position); g.setAttribute('uv',q.attributes.uv); g.instanceCount=lista.length;
  g.setAttribute('ip',new THREE.InstancedBufferAttribute(new Float32Array(lista.flatMap(c=>c.slice(0,4))),4)); g.setAttribute('is',new THREE.InstancedBufferAttribute(new Float32Array(lista.flatMap((c,i)=>[(i*.6180339)%1,c[4]||0])),2));
  const faz=(halo)=>{const m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:comum,
    vertexShader:`attribute vec4 ip;attribute vec2 is;uniform float tempo;varying vec2 vu;varying float s,lj;${BOIA}void main(){vu=uv;s=is.x;vec3 c=ip.xyz;c.y+=boia(is.x)*is.y;vec3 f=cameraPosition-c;lj=length(f);
      ${halo?`f/=lj;vec3 r=normalize(cross(vec3(0,1,0),f)),u=cross(f,r);float k=ip.w>.6?1.5*ip.w:.55*sqrt(ip.w);vec3 p=c+(r*position.x+u*position.y)*k+f*.1;`:`f.y=0.;f=normalize(f);vec3 r=vec3(f.z,0.,-f.x);float al=ip.w>.6?.62*ip.w:.05+.22*ip.w;vec3 p=c+r*position.x*al*.62+vec3(0.,(position.y+.32)*al,0.);`}
      gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader:`uniform float tempo;varying vec2 vu;varying float s,lj;${RUIDO}void main(){float t=tempo+s*50.;${halo?`float d=length(vu-.5)*2.;float a=pow(max(0.,1.-d),2.6)*(.42+.06*sin(t*9.));gl_FragColor=vec4(vec3(1.,.48,.16)*a,1.);`
      :`vec2 p=vu;float y=p.y;p.x+=(rd(vec2(p.x*3.,y*3.-t*2.6))-.5)*.34*y+(rd(vec2(t*1.3,s))-.5)*.25*y*y;float x=abs(p.x-.5)*2.;float w=mix(.52,.0,pow(y,.75))*smoothstep(0.,.16,y+.03);float f=smoothstep(w+.16,w-.16,x)*smoothstep(1.,.55,y);float n=rd(vec2(p.x*5.,y*4.-t*3.4));f*=.65+.6*n;vec3 c=mix(vec3(1.,.22,.03),vec3(1.,.82,.42),clamp(f*1.5-y*.55,0.,1.));c=mix(c,vec3(.25,.4,1.),smoothstep(.16,.0,y)*.7);gl_FragColor=vec4(c*f*3.2,1.);`}${FIM}}`}));m.frustumCulled=false;m.renderOrder=halo?3:2;return m;};
  const o=new THREE.Group(); o.add(faz(false),faz(true)); return o;
}
function velas(lista){ // velas flutuantes
  const g=new THREE.CylinderGeometry(.022,.024,.24,10); g.translate(0,-.12,0); const m=new THREE.InstancedMesh(g,new THREE.ShaderMaterial({uniforms:comum,vertexShader:`attribute float sem;uniform float tempo;varying float y;varying vec3 n;${BOIA}void main(){y=position.y;n=normal;vec4 w=instanceMatrix*vec4(position,1.);w.y+=boia(sem);gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader:`varying float y;varying vec3 n;uniform float escuro;void main(){float b=exp(y*9.);vec3 c=mix(vec3(.30,.2,.12),vec3(1.5,.85,.4),b)*(.75+.25*n.x);gl_FragColor=vec4(c*(1.-.4*escuro),1.);${FIM}}`}),lista.length),M4=new THREE.Matrix4();
  lista.forEach((c,i)=>m.setMatrixAt(i,M4.makeTranslation(c[0],c[1],c[2]))); g.setAttribute('sem',new THREE.InstancedBufferAttribute(new Float32Array(lista.map((c,i)=>(i*.6180339)%1)),1)); m.frustumCulled=false; return m;
}
function feixesDeLuz(fx,sol,piso,X){ // folhas de luz da lua com poeira
  const pos=[],uv=[],cor=[],C=[[.35,.5,1],[1,.45,.35],[.4,.95,.7],[.75,.45,1]],D=V(...sol);
  fx.forEach(([s,z,y0,y1,w],i)=>{ if(s*sol[0]>0)return; const A=V(s*X,y0,z),B=V(s*X,y1-.5,z),kA=(y0-piso)/-D.y,kB=(y1-.5-piso)/-D.y,A2=A.clone().addScaledVector(D,kA),B2=B.clone().addScaledVector(D,kB);
    for(const [p,u] of [[A,[0,0]],[B,[0,1]],[B2,[1,1]],[A,[0,0]],[B2,[1,1]],[A2,[1,0]]]){pos.push(p.x,p.y,p.z);uv.push(...u);cor.push(...C[(i*3+1)%4]);} });
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2)); g.setAttribute('cor',new THREE.Float32BufferAttribute(cor,3));
  const m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:comum,vertexShader:`attribute vec3 cor;varying vec2 vu;varying vec3 c,wp;void main(){vu=uv;c=cor;wp=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform float tempo,escuro;varying vec2 vu;varying vec3 c,wp;${RUIDO}void main(){float v=smoothstep(0.,.18,vu.y)*smoothstep(1.,.82,vu.y);float faixa=.55+.45*rd(vec2(vu.y*9.,3.));float n=.6+.4*rd(wp.xy*1.1+vec2(tempo*.12,-tempo*.05));float a=v*faixa*n*mix(.030,.006,vu.x)*smoothstep(0.,2.5,length(cameraPosition-wp));gl_FragColor=vec4(mix(vec3(.45,.6,1.),c,.45)*a*(1.-.6*escuro),1.);${FIM}}`}));
  m.renderOrder=3; m.frustumCulled=false; return m;
}
function poeira(a,b,n,cor=[1,.8,.55],tam=.012){
  const p=new Float32Array(n*3),s=new Float32Array(n); for(let i=0;i<n;i++){p[i*3]=a.x+Math.random()*(b.x-a.x);p[i*3+1]=a.y+Math.random()*(b.y-a.y);p[i*3+2]=a.z+Math.random()*(b.z-a.z);s[i]=Math.random();}
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(p,3)); g.setAttribute('s',new THREE.BufferAttribute(s,1));
  const m=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{...comum,cor:{value:V(...cor)},tam:{value:tam}},vertexShader:`attribute float s;uniform float tempo,altura,tam;varying float a;void main(){vec3 p=position;float t=tempo*.12+s*60.;p+=vec3(sin(t*1.3+s*9.),sin(t*.9+s*5.)*.6,cos(t+s*7.))*.5;a=.35+.35*sin(tempo*(.5+s)+s*40.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);gl_PointSize=clamp(tam*projectionMatrix[1][1]*altura/gl_Position.w,1.,14.);}`,fragmentShader:`uniform vec3 cor;varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(cor*a*pow(max(0.,1.-d),2.),1.);}`})); m.frustumCulled=false; m.renderOrder=3; return m;
}
function ceu(tex){ const m=new THREE.Mesh(new THREE.SphereGeometry(900,48,32),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:{...comum,tex:{value:tex}},vertexShader:`varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}`,
  fragmentShader:`uniform sampler2D tex;uniform float tempo;varying vec3 d;${RUIDO}void main(){vec3 n=normalize(d);vec2 u=vec2(atan(n.x,-n.z)/6.2831853+.5,asin(clamp(n.y,-1.,1.))/3.14159265+.5);vec3 c=textureLod(tex,u,0.).rgb;c=c*c*2.2;float s=rd(n.xz*220.+n.y*90.+tempo*.7);vec3 b=textureLod(tex,u,3.).rgb;b=b*b*2.2;c+=max(vec3(0.),c-b*1.3)*(s*1.6-.8)*step(n.y,.99);gl_FragColor=vec4(c,1.);${FIM}}`})); m.renderOrder=1; m.frustumCulled=false; return m; }
function agua(y,texCeu,lua,nevoa,densi){ const m=new THREE.Mesh(new THREE.CircleGeometry(880,64).rotateX(-Math.PI/2),new THREE.ShaderMaterial({uniforms:{...comum,tex:{value:texCeu},lua:{value:lua},nevoa:{value:new THREE.Color(nevoa)},densi:{value:densi}},vertexShader:`varying vec3 wp;void main(){vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`uniform sampler2D tex;uniform vec3 lua,nevoa;uniform float tempo,densi;varying vec3 wp;${RUIDO}void main(){vec3 E=wp-cameraPosition;float l=length(E);E/=l;vec2 p=wp.xz;float k=1./(1.+l*.012);vec2 g=vec2(rd(p*.35+tempo*.35)-rd(p*.35+vec2(.6,0.)+tempo*.35),rd(p*.35+tempo*.35)-rd(p*.35+vec2(0.,.6)+tempo*.35))*.5+vec2(rd(p*1.7-tempo*.6)-rd(p*1.7+vec2(.4,0.)-tempo*.6),rd(p*1.7-tempo*.6)-rd(p*1.7+vec2(0.,.4)-tempo*.6))*.35*k;vec3 N=normalize(vec3(g.x*.5,1.,g.y*.5));vec3 R=reflect(E,N);R.y=abs(R.y);vec2 u=vec2(atan(R.x,-R.z)/6.2831853+.5,asin(clamp(R.y,-1.,1.))/3.14159265+.5);vec3 c=textureLod(tex,u,3.).rgb;c=c*c*1.6;float F=.05+.95*pow(1.-max(0.,-dot(E,N)),4.);c=mix(vec3(.004,.012,.022),c,F);c+=vec3(.9,.95,1.)*pow(max(0.,dot(R,lua)),220.)*2.2;c=mix(nevoa,c,exp(-l*densi*.6));gl_FragColor=vec4(c,1.);${FIM}}`})); m.position.y=y; m.frustumCulled=false; return m; }

const cache={};
function textura(renderer,nome,srgb){ return cache[nome+srgb]??=new Promise((ok,erro)=>new THREE.TextureLoader().load(new URL(nome,BASE).href,t=>{t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=Math.min(6,renderer.capabilities.getMaxAnisotropy());ok(t);},undefined,()=>erro(new Error('não carregou '+nome)))); }
async function binario(nome){
  const r=await fetch(new URL(nome,BASE)); if(!r.ok)throw new Error('não carregou '+nome); let b=await r.arrayBuffer(); const u=new Uint8Array(b,0,2);
  if(u[0]===0x1f&&u[1]===0x8b)b=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const n=new DataView(b).getUint32(0,true),cab=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n))); return {cab,b,o:4+n};
}
function malha(p,b,o,mat){
  const dv=b.slice(o+p.vo,o+p.vo+p.v*20),u16=new Uint16Array(dv),i8=new Int8Array(dv),pos=new Uint16Array(p.v*4),nor=new Int8Array(p.v*4),uv=new Uint16Array(p.v*2),ul=new Uint16Array(p.v*2);
  for(let i=0;i<p.v;i++){const a=i*10;pos[i*4]=u16[a];pos[i*4+1]=u16[a+1];pos[i*4+2]=u16[a+2];nor[i*4]=i8[i*20+8];nor[i*4+1]=i8[i*20+9];nor[i*4+2]=i8[i*20+10];uv[i*2]=u16[a+6];uv[i*2+1]=u16[a+7];ul[i*2]=u16[a+8];ul[i*2+1]=u16[a+9];}
  const g=new THREE.BufferGeometry(),ix=new Uint32Array(b.slice(o+p.io,o+p.io+p.i*4)); g.setIndex(new THREE.BufferAttribute(p.v<65536?new Uint16Array(ix):ix,1));
  g.setAttribute('position',new THREE.BufferAttribute(pos,4,true)); g.setAttribute('normal',new THREE.BufferAttribute(nor,4,true)); g.setAttribute('uv',new THREE.Float16BufferAttribute(uv,2)); g.setAttribute('uvl',new THREE.BufferAttribute(ul,2,true));
  g.boundingSphere=new THREE.Sphere(V(.5,.5,.5),.8661); const m=new THREE.Mesh(g,mat); m.scale.fromArray(p.s); m.position.fromArray(p.p); m.updateMatrix(); m.matrixAutoUpdate=false; return m;
}

export const DEFS={
  sala:{bin:'sala.bin',luzes:['sala_luz'],caixa:[V(-7.6,-.6,-17.5),V(7.6,12,12.5)],sonda:V(0,2.6,-2.5),dist:5,pisoMin:-.6,ambiente:{ceu:0x9fb4e8,chao:0x5a3a22,q:1.1,sol:0xa9c2ff,qs:1.3,dir:[-.8,.6,.12]},exposicao:1.12,
    mats:{pedra:{t:'marble_01',rel:1.4,tint:[.50,.60,.82]},piso:{t:'marble_01',rel:.8,refl:1.5,lod:1.6},madeira:{t:'dark_wood',rel:1,refl:.9,lod:2.2},ouro:{metal:1,refl:1,lod:2},ferro:{refl:.8,lod:3.5},vela:{ganho:2.2},estatua:{metal:1,refl:.9,lod:3},tapete:{img:'tapete'},est0:{img:'est0',dois:1},est1:{img:'est1',dois:1},est2:{img:'est2',dois:1},est3:{img:'est3',dois:1}},
    vidros:{vitral0:1,vitral1:1,vitral2:1,vitral3:1,rosacea:.9},lado:-1},
  castelo:{bin:'castelo.bin',luzes:['c_patio','c_longe','c_salao'],ceu:true,sonda:V(-9,3,10),dist:5.5,pisoMin:0,ambiente:{ceu:0x8fa8e8,chao:0x4a3a30,q:1.0,sol:0xb4caff,qs:2.0,dir:[-.80,.52,.28]},envQ:1.2,exposicao:1.35,nevoa:0x0c1629,densi:.0016,alvoL:V(-60,60,30),
    mats:{muro:{t:'old_stone_wall',rel:1.3},pedra:{t:'marble_01',rel:1.4},piso:{t:'marble_01',rel:.8,refl:.8,lod:3},telha:{t:'grey_roof_01',dois:1,aberto:1,rel:1.2,refl:.25,lod:4},patio:{t:'cobblestone_floor_08',rel:1.2,refl:.55,lod:3},madeira:{t:'dark_wood'},rocha:{t:'rock_face_03',rel:1.3},grama:{t:'aerial_grass_rock'},pinho:{},ouro:{metal:1,refl:1,lod:2.5},ferro:{refl:.5,lod:4},espelho:{refl:3,lod:0},vela:{ganho:2.2},janE:{refl:2,lod:2,tint:[.012,.018,.03]},est0:{img:'est0',dois:1},est1:{img:'est1',dois:1},est2:{img:'est2',dois:1},est3:{img:'est3',dois:1}},
    vidros:{vitral0:.55,vitral1:.55,vitral2:.55,vitral3:.55,rosacea:1.1,janA:['janela',1.5]}}
};
export async function carregarMundo(nome,{renderer,scene,aviso=()=>{}}){
  const d=DEFS[nome],g=new THREE.Group(); let feito=0,total=1; const conta=p=>{total++;return p.then(r=>{feito++;aviso(feito/total);return r;});};
  const T=(n,s)=>conta(textura(renderer,n+'.webp',s));
  const pb=conta(binario(d.bin)),pl=Promise.all(d.luzes.map(l=>T(l,false))),pm=Promise.all(Object.entries(d.mats).map(async([k,m])=>[k,m,await(m.t?T(m.t+'_diff',true):m.img?T(m.img,true):null),await(m.t?T(m.t+'_nor',false):null)])),pv=Promise.all(Object.entries(d.vidros||{}).map(async([k,q])=>[k,q[1]??q,await T(q[0]||k,true)])),pc=d.ceu?T('ceu',false):null;
  const {cab,b,o}=await pb,luzes=Object.fromEntries((await pl).map((t,i)=>{t.anisotropy=2;t.wrapS=t.wrapT=THREE.ClampToEdgeWrapping;return [d.luzes[i],t];})),mats=await pm,vidros=await pv,tc=await pc;
  const MM={},pega=(k,l)=>{const id=k+'|'+l;if(MM[id])return MM[id];const m=mats.find(q=>q[0]===k);if(m)return MM[id]=matSolido({...m[1],tex:m[2],nor:m[3],luz:luzes[l],maxv:cab.maxv,tint:m[1].tint||cab.tint?.[k],nevoa:d.nevoa,densi:d.densi,caixa:!!d.caixa,boxA:d.caixa?.[0],boxB:d.caixa?.[1],boxP:d.sonda,alvoL:d.alvoL||d.sonda,ganho:m[1].ganho});const v=vidros.find(q=>q[0]===k);return MM[id]=matVidro(v[2],v[1],d.lado,d.nevoa,d.densi);};
  for(const p of cab.partes)g.add(malha(p,b,o,pega(p.mat,p.luz)));
  const fl=[...cab.chamas.map(c=>[...c,0]),...(cab.velas||[]).map(c=>[c[0],c[1]+.0,c[2],.42,1])]; if(fl.length)g.add(chamas(fl)); if(cab.velas?.length)g.add(velas(cab.velas));
  let fx=null; if(cab.feixes)g.add(fx=feixesDeLuz(cab.feixes,cab.sol,d.pisoMin,7.25)); const extras=[];
  if(d.caixa)g.add(poeira(d.caixa[0],V(d.caixa[1].x,6,d.caixa[1].z),350));
  if(tc){ tc.wrapT=THREE.ClampToEdgeWrapping; g.add(ceu(tc)); if(cab.agua!==undefined)g.add(agua(cab.agua,tc,V(...cab.sol).negate(),d.nevoa,d.densi)); }
  if(d.extra)d.extra({g,cab,THREE,comum,poeira,extras});
  scene.add(g); g.updateMatrixWorld(true);
  // reflexos: fotografa o mundo uma vez, do centro
  const rt=new THREE.WebGLCubeRenderTarget(512,{type:THREE.HalfFloatType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter}),cc=new THREE.CubeCamera(.1,1500,rt),outros=[...scene.children.filter(c=>c!==g&&c.visible),...(fx?[fx]:[])]; outros.forEach(c=>c.visible=false); cc.position.copy(d.sonda); scene.add(cc); const fundo=scene.environment; scene.environment=null;
  const vazio=new THREE.WebGLCubeRenderTarget(1); for(const m of Object.values(MM))if(m.uniforms.ambiente)m.uniforms.ambiente.value=vazio.texture; cc.update(renderer,scene); for(const m of Object.values(MM))if(m.uniforms.ambiente)m.uniforms.ambiente.value=rt.texture;
  scene.remove(cc); outros.forEach(c=>c.visible=true); scene.environment=fundo; const pg=new THREE.PMREMGenerator(renderer),env=pg.fromCubemap(rt.texture).texture; pg.dispose(); g.visible=false; aviso(1);
  return {nome,g,def:d,cab,env,passo(dt){for(const f of extras)f(dt);}};
}
export function passoMundo(t,dt,luzQ,luzes,alt){ comum.tempo.value=t%600; comum.escuro.value=luzQ; if(alt)comum.altura.value=alt; for(let i=0;i<NLUZ;i++){const l=luzes[i],p=comum.luzP.value[i],c=comum.luzC.value[i]; if(l){p.set(l.p.x,l.p.y,l.p.z,l.k||1.2);c.setRGB?c.setRGB(l.c.r*l.q,l.c.g*l.q,l.c.b*l.q):c.set(l.c.r*l.q,l.c.g*l.q,l.c.b*l.q);}else c.set(0,0,0);} }
