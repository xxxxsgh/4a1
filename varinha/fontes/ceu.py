import numpy as np;from PIL import Image
W,H=4096,2048;R=np.random.default_rng(4)
lon=(np.arange(W)+.5)/W*2*np.pi-np.pi;lat=np.pi/2-(np.arange(H)+.5)/H*np.pi;LO,LA=np.meshgrid(lon,lat)
# direção: lon=0 -> -z
X=np.sin(LO)*np.cos(LA);Y=np.sin(LA);Z=-np.cos(LO)*np.cos(LA)
G=R.random((32,32,32))
def n3(x,y,z):
    i,j,k=(np.floor(q).astype(int) for q in (x,y,z));f,g,h=x-i,y-j,z-k;f,g,h=(q*q*(3-2*q) for q in (f,g,h));a=lambda p,q,r:G[(i+p)%32,(j+q)%32,(k+r)%32]
    return ((a(0,0,0)*(1-f)+a(1,0,0)*f)*(1-g)+(a(0,1,0)*(1-f)+a(1,1,0)*f)*g)*(1-h)+((a(0,0,1)*(1-f)+a(1,0,1)*f)*(1-g)+(a(0,1,1)*(1-f)+a(1,1,1)*f)*g)*h
def fbm(x,y,z,o=6): return sum(n3(x*2**i+7*i,y*2**i,z*2**i)/2**(i+1) for i in range(o))
L=np.array([-.80,.52,.28]);L/=np.linalg.norm(L);dl=X*L[0]+Y*L[1]+Z*L[2];ang=np.arccos(np.clip(dl,-1,1))
up=np.clip(Y,0,1);C=np.zeros((H,W,3));C+=np.array([.020,.042,.105])*(1-up[...,None])**2.2+np.array([.004,.009,.030])
C+=np.array([.10,.15,.26])*np.exp(-ang*3.2)[...,None]
# via láctea
v=np.array([.5,.35,.8]);v/=np.linalg.norm(v);b=X*v[0]+Y*v[1]+Z*v[2];mw=np.exp(-(b/.16)**2)*(.35+1.2*fbm(X*3,Y*3,Z*3))*np.clip(1-1.3*fbm(X*5+3,Y*5,Z*5)*np.exp(-(b/.05)**2),0,1);C+=mw[...,None]*np.array([.030,.032,.055])
st=np.zeros((H,W,3));n=9000;y=R.uniform(-.05,1,n);q=R.uniform(-np.pi,np.pi,n);px=((q+np.pi)/(2*np.pi)*W).astype(int)%W;py=((np.pi/2-np.arcsin(y))/np.pi*H).astype(int).clip(1,H-2);m=R.pareto(1.5,n).clip(.05,14)*.10;cc=np.array([[.75,.85,1.1],[1,1,1],[1.1,.9,.7]])[R.integers(0,3,n)]
for x_,y_,a,c in zip(px,py,m,cc):
    st[y_,x_]+=a*c
    if a>.35:
        for ex,ey in((1,0),(-1,0),(0,1),(0,-1)): st[y_+ey,(x_+ex)%W]+=a*c*.35
# nuvens
nv=fbm(X/(Y+.28)*1.1+5,Y*1.5,Z/(Y+.28)*1.1,8);cob=np.clip((nv-.50)*4.6,0,1)*np.clip(Y*9,0,1)*np.clip(1.15-Y*.55,0,1)*np.clip((ang-.10)/.22,.0,1);nv2=fbm((X+L[0]*.05)/(Y+.28)*1.1+5,Y*1.5,(Z+L[2]*.05)/(Y+.28)*1.1,7);rel=np.clip(.5+(nv-nv2)*7,0,1)
lu=np.exp(-ang*1.7)*1.0+.10;borda=np.exp(-((cob-.25)/.2)**2);CN=(np.array([.020,.030,.058])+lu[...,None]*(rel[...,None]*.32+borda[...,None]*np.exp(-ang*4)[...,None]*1.2)*np.array([.75,.86,1.0]))
C=(C+st*(1-cob[...,None])**3)*(1-cob[...,None]*.9)+CN*cob[...,None]
# lua
r=.075;d=ang/r;disco=np.clip((1-d)*r/.0015,0,1);ma=np.clip((fbm(X*22,Y*22,Z*22)-.47)*5,0,1);C=C*(1-disco[...,None])+disco[...,None]*(np.array([1.0,.97,.90])*(2.0-.95*ma)[...,None]*np.sqrt(np.clip(1-(d*.92)**2,0,1))[...,None]);C+=np.array([.6,.72,1.])*(np.exp(-np.clip(ang-r,0,9)*22)*.32)[...,None]
# montanhas
for k,(h0,a,col) in enumerate(((.15,.34,(.030,.046,.085)),(.07,.22,(.016,.026,.052)),(.02,.11,(.007,.012,.026)))):
    rid=h0+a*(sum(np.abs(np.interp(((lon+np.pi)*f*(2**i)+k*9)%32,np.arange(33),np.append(G[k,i],G[k,i,0]))-.5)/1.9**i for i,f in ((i,3.0 if False else 32/(2*np.pi)*.5) for i in range(6)))-.35)
    rid=np.maximum(rid,.004);mk=np.clip((rid[None,:]-LA)*H/np.pi,0,1);prof=np.clip((rid[None,:]-LA)/a,0,1);tx=fbm(X*26,LA*60,Z*26,5);snow=np.clip((LA-h0-.0+ (tx-.5)*.08)*22,0,1)*(1 if k==0 else .35);c=np.array(col)[None,None]*(.75+.6*tx[...,None])*(1-.35*prof[...,None])+snow[...,None]*np.array([.14,.18,.26])*(.35+tx[...,None])*(k<2);C=C*(1-mk[...,None])+c*mk[...,None]
hz=np.exp(-np.abs(LA)*16);C=C*(1-.55*hz[...,None])+np.array([.026,.042,.080])*(.55*hz)[...,None];C[LA<0]=np.array([.010,.018,.034])
q=np.sqrt(np.clip(C/2.2,0,1))*255+R.uniform(-.5,.5,C.shape);Image.fromarray(np.clip(q+.5,0,255).astype(np.uint8)).save(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../mundos/ceu.webp',quality=90,method=5);Image.fromarray((np.clip(C*2.2,0,1)**.45*255).astype(np.uint8)[300:1100]).resize((1600,312)).save('out/ceu_prev.png')
