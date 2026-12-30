import sys;sys.path.insert(0,'.');from lib import *;import random
modo=sys.argv[1];zera();T=HERE+'/tex/';O=HERE+'/out/';rn=random.Random(5)
TINT=dict(muro=(.62,.62,.68),pedra=(.60,.60,.64),piso=(.36,.36,.42),telha=(.42,.50,.66),patio=(.62,.62,.68),madeira=(.55,.46,.40),ouro=(.78,.52,.2),ferro=(.06,.06,.07),rocha=(.42,.46,.52),grama=(.30,.42,.30),pinho=(.03,.07,.05),espelho=(.05,.08,.10),vela=(.85,.78,.62))
tx=dict(muro='old_stone_wall',pedra='marble_01',piso='marble_01',telha='grey_roof_01',patio='cobblestone_floor_08',madeira='dark_wood',rocha='rock_face_03',grama='aerial_grass_rock')
MT={k:mat_img(k,T+tx[k]+'_diff.jpg' if k in tx else None,TINT[k]) for k in TINT}
for i in range(4): MT[f'est{i}']=mat_img(f'est{i}',O+f'est{i}.png')
MT['janA']=mat_emite('janA',(1,.6,.25),1.6,O+'janela.png');MT['janE']=mat_emite('janE',(.02,.03,.06),.2)
for i in range(4): MT[f'vitral{i}']=mat_emite(f'vitral{i}',(1,1,1),.5,O+f'vitral{i}.png')
MT['rosacea']=mat_emite('rosacea',(1,1,1),1.2,O+'rosacea.png')
mp,ml,ms,gl=Malha(),Malha(),Malha(),Malha();chamas=[];velas=[];tochas=[]
def tocha(p,n,m=None,w=1.0):
    m=m or mp;x,y,z=p;e=(x+n[0]*.26,y-.2,z+n[2]*.26);m.tubo([(x,y-.55,z),(x+n[0]*.18,y-.45,z+n[2]*.18),e],.025,'ferro',6);m.torno(e,[(.02,-.1),(.07,0),(.12,.13),(.14,.16),(.11,.12),(.001,.09)],'ferro',10);chamas.append((e[0],y,e[2],w));tochas.append((e[0],y+.15,e[2],w))
def janela(m,p,n,w,h,acesa=None,frame=True,mat=None):
    """janela ogival encostada na parede; p = centro do peitoril"""
    p=A(p,float);n=A(n,float);n/=np.linalg.norm(n);u=np.cross((0,1,0),n);h0=h-w*.866;o=ogiva(w,h0,1,5);yt=max(y for _,y in o);a=rn.random()<.62 if acesa is None else acesa;b=p+n*.05
    gl.grade([[b+u*x for x,y in o],[b+u*x+A([0,y,0]) for x,y in o]],mat or ('janA' if a else 'janE'),('dir',n),uv=[[(.5+x/w,0) for x,y in o],[(.5+x/w,y/yt) for x,y in o]])
    if frame:
        m.tubo([b+u*x+A([0,y,0])+n*.04 for x,y in [(-w/2-.05,0)]+[(x*1.08,y+.03) for x,y in o]+[(w/2+.05,0)]],.1,'pedra',5);q=[p-u*(w/2+.25)+n*c for c in (0,.28)]+[];m.quad(p-u*(w/2+.2),p+u*(w/2+.2),p+u*(w/2+.2)+n*.25,p-u*(w/2+.2)+n*.25,'pedra',(0,1,0));m.quad(p-u*(w/2+.2)+n*.25,p+u*(w/2+.2)+n*.25,p+u*(w/2+.2)+n*.25-A([0,.2,0]),p-u*(w/2+.2)+n*.25-A([0,.2,0]),'pedra',n)
def ameias(m,pts,y,h=1.1,l=.9,e=.5,mat='muro'):
    for a,b in zip(pts[:-1],pts[1:]):
        a=A(a,float);b=A(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;n=np.cross(d,(0,1,0));k=max(1,int(L/(l*2)));q=L/k
        def bl(t0,t1,y0,y1):
            c=[a+d*t0-n*e/2,a+d*t1-n*e/2,a+d*t1+n*e/2,a+d*t0+n*e/2];f=lambda i,yy:c[i]+A([0,yy,0])
            for i,j,nn in ((0,1,-n),(1,2,d),(2,3,n),(3,0,-d)): m.quad(f(i,y0),f(j,y0),f(j,y1),f(i,y1),mat,nn)
            m.quad(f(0,y1),f(1,y1),f(2,y1),f(3,y1),mat,(0,1,0))
        bl(0,L,y,y+h*.55)
        for i in range(k): bl(i*q+q*.25,i*q+q*.75,y+h*.55,y+h*1.25)
def torre(x,z,r,h,y0=0,cone=None,m=None,seg=28,jan=True,topo='cone',andar=8,fac=False,acesa=None,mat='muro'):
    m=m or ml;c=(x,0,z);pf=[(r*1.14,y0),(r*1.1,y0+2.2),(r*1.02,y0+3.2)]
    ks=max(1,int((h-y0)/andar));pf+=[(r,y0+3.3)]
    for i in range(1,ks): y=y0+(h-y0)*i/ks;pf+=[(r,y-.25),(r*1.05,y-.12),(r*1.05,y+.12),(r,y+.25)]
    pf+=[(r,h-2.2),(r*1.08,h-1.7),(r*1.1,h-1.5),(r*1.2,h-.9),(r*1.22,h)];m.torno(c,pf,mat,seg,2.0,facetado=fac)
    for i in range(int(6.283*r*1.1/1.1)): # mísulas
        t=i*2*pi/int(6.283*r*1.1/1.1);a=A([cos(t),0,sin(t)]);b=A([-sin(t),0,cos(t)])*.16;p0=A([x,h-2.3,z])+a*r*1.0;p1=A([x,h-1.2,z])+a*r*1.2;m.grade([[p0-b,p0+b],[p1-b,p1+b]],'pedra',('dir',a-A([0,.6,0])))
    if topo=='cone':
        H=cone or r*3.2;m.torno((x,h,z),[(r*1.22,0),(r*1.38,-.25),(r*1.36,-.1),(r*1.05,H*.16),(r*.72,H*.36),(r*.36,H*.66),(.06,H)],'telha',seg,2.4,facetado=fac);m.torno((x,h+H,z),[(.06,-.2),(.09,0),(.05,.3),(.2,.5),(.2,.62),(.05,.8),(.03,1.8),(.001,2.2)],'ouro',8)
        if r>3: # lucarnas
            for i in range(4):
                t=i*pi/2+.6;a=A([cos(t),0,sin(t)]);b=A([-sin(t),0,cos(t)]);p=A([x,h+H*.1,z])+a*r*1.13;L=.55;q=lambda u,y,d:p+b*u+A([0,y,0])-a*d
                m.quad(q(-L,0,0),q(L,0,0),q(L,1.3,0),q(-L,1.3,0),mat,a);m.quad(q(-L,0,0),q(-L,0,r*.5),q(-L,1.3,r*.5),q(-L,1.3,0),mat,-b);m.quad(q(L,0,0),q(L,0,r*.5),q(L,1.3,r*.5),q(L,1.3,0),mat,b)
                for s in (-1,1): m.quad(q(s*(L+.15),1.2,-.15),q(0,2.2,-.15),q(0,2.2,r*.7),q(s*(L+.15),1.2,r*.7),'telha',b*s+A([0,1,0]))
                m.grade([[q(-L,1.3,0),q(L,1.3,0)],[q(0,2.1,0),q(0,2.1,0)]],mat,('dir',a));janela(m,q(0,.15,0),a,.6,1.05,frame=False)
    else:
        m.torno((x,h,z),[(r*1.22,0),(r*1.22,.02),(.001,.02)],'patio',seg);n=max(8,int(r*2.4));ameias(m,[(x+r*1.14*cos(t),0,z+r*1.14*sin(t)) for t in np.linspace(0,2*pi,n+1)],h,1.05,.8,.35)
    if jan:
        for i in range(ks):
            y=y0+(h-y0)*(i+.42)/ks;q=max(3,int(r*1.1))
            if y<1.2: continue
            for j in range(q): t=(j+.5*(i%2))*2*pi/q+.35;a=(cos(t),0,sin(t));janela(m,(x+a[0]*r*1.0,y,z+a[2]*r*1.0),a,min(1.1,r*.3),min(2.6,r*.75),acesa)
def telhado(m,x0,x1,z0,z1,y,H,eixo='z',bei=.7,mat='muro'):
    if eixo=='z':
        c=(x0+x1)/2;k=H/((x1-x0)/2)
        for s,xe in ((-1,x0-bei),(1,x1+bei)): m.quad((xe,y-bei*k,z0-.3),(xe,y-bei*k,z1+.3),(c,y+H,z1+.3),(c,y+H,z0-.3),'telha',(s,1,0),2.4,sub=(4,3))
        for z,n in ((z0,-1),(z1,1)): m.grade([[(x0,y,z),(x1,y,z)],[(c,y+H,z),(c,y+H,z)]],mat,('dir',(0,0,n)))
        m.tubo([(c,y+H+.05,z0-.3),(c,y+H+.05,z1+.3)],.16,'telha',6)
    else:
        c=(z0+z1)/2;k=H/((z1-z0)/2)
        for s,ze in ((-1,z0-bei),(1,z1+bei)): m.quad((x0-.3,y-bei*k,ze),(x1+.3,y-bei*k,ze),(x1+.3,y+H,c),(x0-.3,y+H,c),'telha',(0,1,s),2.4,sub=(4,3))
        for x,n in ((x0,-1),(x1,1)): m.grade([[(x,y,z0),(x,y,z1)],[(x,y+H,c),(x,y+H,c)]],mat,('dir',(n,0,0)))
        m.tubo([(x0-.3,y+H+.05,c),(x1+.3,y+H+.05,c)],.16,'telha',6)
def predio(x0,x1,z0,z1,y0,h,H,eixo='z',lados='xXzZ',andares=3,m=None,passo=4.5,pular=lambda p:False):
    m=m or ml
    for f in lados: m.caixa(x0,x1,y0,h,z0,z1,'muro',faces=f)
    telhado(m,x0,x1,z0,z1,h,H,eixo)
    for f in lados:
        L=(z1-z0) if f in 'xX' else (x1-x0);n=max(1,int(L/passo));N={'x':(-1,0,0),'X':(1,0,0),'z':(0,0,-1),'Z':(0,0,1)}[f];q=L/n
        for i in range(n+1): # contrafortes
            t=i*q;px,pz=(x0 if f=='x' else x1,z0+t) if f in 'xX' else (x0+t,z0 if f=='z' else z1);a=(px+N[0]*.0,pz+N[2]*.0);d=.75
            if i in(0,n) or pular((px,2,pz)): continue
            X0,X1=(min(px,px+N[0]*d),max(px,px+N[0]*d)) if f in 'xX' else (px-.4,px+.4);Z0_,Z1_=(pz-.4,pz+.4) if f in 'xX' else (min(pz,pz+N[2]*d),max(pz,pz+N[2]*d));m.caixa(X0,X1,y0,h-2.5,Z0_,Z1_,'muro')
        for a in range(andares):
            y=max(y0,0)+(h-max(y0,0))*(a+.28)/andares
            for i in range(n):
                t=(i+.5)*q;p=(x0 if f=='x' else x1,y,z0+t) if f in 'xX' else (x0+t,y,z0 if f=='z' else z1)
                if pular(p): continue
                janela(m,p,N,1.2,min(3.2,(h-max(0,y0))/andares*.6))
        for y in (h-.5,): # cornija
            if f in 'xX': xx=x0 if f=='x' else x1;m.caixa(min(xx,xx+N[0]*.3),max(xx,xx+N[0]*.3),y,y+.45,z0,z1,'pedra')
            else: zz=z0 if f=='z' else z1;m.caixa(x0,x1,y,y+.45,min(zz,zz+N[2]*.3),max(zz,zz+N[2]*.3),'pedra')
# ================= GRANDE SALÃO =================
GX,GZ0,GZ1,GB=6.5,-20,-56,6;GH=13
for s in (-1,1):
    v=[(GB*b+3,2.0,4.4,9.4,1) for b in range(6)]
    parede_arcos(ms,(s*GX,0,GZ0),(0,0,-1),36,0,GH,v,1,'pedra',normal=(-s,0,0),tras=False);parede_arcos(ml,(s*GX,0,GZ0),(0,0,-1),36,-1,GH,v,1.0,'muro',normal=(-s,0,0),frente=False,jamba=False)
    for b in range(6):
        zc=GZ0-GB*b-3;o=ogiva(2,9.4,1,10);yt=max(y for _,y in o)
        for d,mt,n in ((.42,f'vitral{(b+(s>0)*2)%4}',-s),(.62,'janA',s)): gl.grade([[(s*(GX+d),4.4,zc-x) for x,y in o],[(s*(GX+d),y,zc-x) for x,y in o]],mt,('dir',(n,0,0)),uv=[[(.5-n*x/2,0) for x,y in o],[(.5-n*x/2,(y-4.4)/(yt-4.4)) for x,y in o]])
        ms.tubo([(s*(GX-.02),y,zc-x) for x,y in [(-1.1,4.4)]+[(x*1.1,y+.05) for x,y in o]+[(1.1,4.4)]],.11,'pedra',8);ms.tubo([(s*(GX+.35),4.4,zc),(s*(GX+.35),yt,zc)],.05,'pedra',6)
        # contraforte externo com pináculo
    for b in range(7):
        z=GZ0-GB*b;xa=s*(GX+1);ml.caixa(min(xa,xa+s*1.5),max(xa,xa+s*1.5),-1,6,z-.55,z+.55,'muro');ml.caixa(min(xa,xa+s*.9),max(xa,xa+s*.9),6,GH+.5,z-.45,z+.45,'muro');ml.torno((xa+s*.45,GH+.5,z),[(.6,0),(.62,.2),(.3,.5),(.25,.6),(.001,3)],'pedra',4,facetado=True)
        ms.torno((s*(GX-.12),0,z+(-.3 if b==0 else .3 if b==6 else 0)),[(.36,0),(.36,.4),(.24,.55),(.2,.7),(.2,6.6),(.3,6.9),(.38,7.2),(.38,7.35)],'pedra',14)
        if 0<b<6: tocha((s*(GX-.34),3.0,z),(-s,0,0),ms,1.0)
    for y,h,d in ((0,.5,.12),(3.9,.18,.16),(12.4,.5,.25)): ms.caixa(min(s*GX,s*(GX-d)),max(s*GX,s*(GX-d)),y,y+h,GZ1,GZ0,'pedra')
    for b in range(6):# lambri de madeira
        z=GZ0-GB*b;ms.caixa(min(s*GX,s*(GX-.07)),max(s*GX,s*(GX-.07)),.5,2.9,z-GB+.4,z-.4,'madeira',1.5)
        for k in range(9): zz=z-.55-k*.61;ms.caixa(min(s*(GX-.07),s*(GX-.12)),max(s*(GX-.07),s*(GX-.12)),.55,2.85,zz-.035,zz+.035,'madeira',1,faces='xXzZ')
v=[(GX-3.9,1.9,3.2,8.2,1),(GX,2.6,3.2,10.2,1),(GX+3.9,1.9,3.2,8.2,1)]
parede_arcos(ms,(-GX,0,GZ1),(1,0,0),2*GX,0,GH,v,1,'pedra',normal=(0,0,1),tras=False);parede_arcos(ml,(-GX-1,0,GZ1),(1,0,0),2*GX+2,-1,GH,[],1,'muro',normal=(0,0,1),frente=False)
for i,(c,w,p,h0,k) in enumerate(v):
    c-=GX;o=ogiva(w,h0,1,12);yt=max(y for _,y in o);gl.grade([[(c+x,p,GZ1-.45) for x,y in o],[(c+x,y,GZ1-.45) for x,y in o]],f'vitral{(1,0,3)[i]}',('dir',(0,0,1)),uv=[[(.5+x/w,0) for x,y in o],[(.5+x/w,(y-p)/(yt-p)) for x,y in o]]);ms.tubo([(c+x,y,GZ1+.02) for x,y in [(-w/2,p)]+o+[(w/2,p)]],.13,'pedra',8)
    if i!=1: janela(ml,(c,3.2,GZ1-1),(0,0,-1),1.9,6.8,True)
PV=[(GX,3.4,0,3.0,.85)]
parede_arcos(ms,(-GX,0,GZ0),(1,0,0),2*GX,0,GH,PV,1,'pedra',normal=(0,0,-1),tras=False)
parede_arcos(mp,(-GX-1,0,GZ0+1),(1,0,0),2*GX+2,-.1,GH,[(GX+1,3.4,-.1,3.0,.85)],1,'muro',normal=(0,0,1),tras=False,jamba=False)
ms.grade([[(x,y,GZ0) for x,y in [(-GX,GH),(GX,GH)]],[(0,22,GZ0),(0,22,GZ0)]],'pedra',('dir',(0,0,-1)));ms.grade([[(x,y,GZ1) for x,y in [(-GX,GH),(GX,GH)]],[(0,22,GZ1),(0,22,GZ1)]],'pedra',('dir',(0,0,1)))
telhado(ml,-GX-1,GX+1,GZ1-1,GZ0+1,GH,9.6)
ms.quad((-GX,0,GZ0+1),(GX,0,GZ0+1),(GX,0,GZ1),(-GX,0,GZ1),'piso',(0,1,0),2.4,sub=(3,9))
# tesouras do telhado, em arco, contra o céu encantado
for b in range(1,6):
    z=GZ0-GB*b
    for s in (-1,1):
        ms.tubo([(s*(GX-.1),7.4,z),(s*(GX-.9),9.6,z),(s*(GX-2.4),11.4,z),(s*2.2,12.6,z),(0,13.1,z)],.17,'madeira',6);ms.tubo([(s*GX,GH-.2,z),(0,21.2,z)],.16,'madeira',6);ms.tubo([(s*3.4,GH-.1,z),(s*3.4,17,z)],.11,'madeira',6)
    ms.tubo([(-GX,GH-.2,z),(GX,GH-.2,z)],.17,'madeira',6);ms.tubo([(-3.3,17,z),(3.3,17,z)],.13,'madeira',6);ms.tubo([(0,13,z),(0,21,z)],.1,'madeira',6)
    for k,x in enumerate((-4.9,-2.3,2.3,4.9)): # estandartes pendurados
        q=k;P=[[(x+u*.62,yy,z+.2+.05*sin(u*6+yy*2)) for u in np.linspace(-1,1,9)] for yy in np.linspace(9.3,12.55,7)];P[0]=[(p[0],p[1]-.4*(1-abs(u)),p[2]) for p,u in zip(P[0],np.linspace(-1,1,9))]
        if abs(x)>4: P=[[(p[0],p[1]+.6,p[2]) for p in l] for l in P]
        ms.grade(P,f'est{q}',('dir',(0,0,1)),uv=[[((1+u)/2,.05+v*.95) for u in np.linspace(-1,1,9)] for v in np.linspace(0,1,7)])
for s in (-1,1):
    for yy,xx in ((13,GX-.3),(17,3.35)): ms.tubo([(s*xx,yy+.1,GZ0),(s*xx,yy+.1,GZ1)],.1,'madeira',5)
# mesas, bancos, pratos
TX=(-4.55,-1.75,1.75,4.55)
def prato(x,y,z):
    ms.torno((x,y,z),[(.07,.0),(.14,.018),(.12,.012),(.001,.008)],'ouro',10,1)
def taca(x,y,z): ms.torno((x,y,z),[(.045,0),(.012,.02),(.012,.09),(.04,.12),(.045,.19),(.036,.18),(.001,.13)],'ouro',8,1)
for x in TX:
    ms.caixa(x-.45,x+.45,.72,.8,-49,-24.5,'madeira',1.3)
    for z in np.linspace(-48.2,-25.3,7): ms.caixa(x-.3,x+.3,0,.72,z-.08,z+.08,'madeira',1)
    for s in (-1,1):
        ms.caixa(x+s*.8-.15,x+s*.8+.15,.42,.47,-49,-24.5,'madeira',1.3)
        for z in np.linspace(-48.2,-25.3,7): ms.caixa(x+s*.8-.12,x+s*.8+.12,0,.42,z-.05,z+.05,'madeira',1,faces='xXzZ')
        for z in np.arange(-48.3,-24.8,1.35): prato(x+s*.28,.8,z);taca(x+s*.2,.8,z+.24)
    for z in np.arange(-46.5,-25,5.4):
        ms.torno((x,.8,z),[(.09,0),(.09,.02),(.02,.05),(.02,.25),(.05,.28)],'ouro',10,1)
        for q in (-.16,0,.16): ms.torno((x,1.1,z+q),[(.03,-.03),(.018,0),(.018,.16),(.001,.165)],'vela',6,1);chamas.append((x,1.31,z+q,.3))
        ms.tubo([(x,1.06,z-.16),(x,1.04,z),(x,1.06,z+.16)],.012,'ouro',5)
for i in range(3): ms.caixa(-GX,GX,i*.17,(i+1)*.17,GZ1,-51.2-i*.35,'piso',2.4,faces='ZY')
ms.caixa(-4.6,4.6,1.22,1.3,-54.2,-53.2,'madeira',1.3);ms.caixa(-4.4,4.4,.51,1.22,-53.9,-53.8,'madeira',1.3)
for i in range(9):
    x=(i-4)*1.0;H=1.35 if i!=4 else 2.3;ms.caixa(x-.3,x+.3,.95,1.0,-55.1,-54.5,'madeira',1);ms.caixa(x-.3,x+.3,.51,.51+H,-55.2,-55.1,'madeira',1);prato(x,1.3,-53.7);taca(x+.2,1.3,-53.6)
ms.torno((0,2.95,-55.15),[(.001,-.16),(.16,0),(.001,.16)],'ouro',12)
# lareira
ms.caixa(GX-.9,GX-.05,0,3.4,-40.9,-40.3,'pedra');ms.caixa(GX-.9,GX-.05,0,3.4,-37.7,-37.1,'pedra');ms.caixa(GX-1.05,GX-.05,2.3,3.5,-41.0,-37.0,'pedra');ms.caixa(GX-.1,GX-.05,0,2.4,-40.3,-37.7,'ferro')
for i in range(4): ms.tubo([(GX-.45,.12+.12*(i%2),-39.9+i*.35),(GX-.4,.2+.1*(i%2),-39.0+i*.3)],.08,'madeira',6)
for z in (-39.5,-39,-38.5): chamas.append((GX-.45,.35,z,1.7));
tochas.append((GX-1.0,1.0,-39,3.0))
for i in range(230):
    x=rn.uniform(-5.7,5.7);z=rn.uniform(-54,-22);velas.append((round(x,2),round(rn.uniform(5.2,8.6)+abs(x)*.12,2),round(z,2)))
for x in (-3.4,3.4):
    for z in np.arange(-52,-22,5): luz((x,6.8,z),(1,.55,.22),330,.5)
for z in (-54.5,): luz((0,4.6,z),(1,.6,.3),200,.5)
# folhas da porta abertas
for s in (-1,1): ms.caixa(min(s*1.75,s*1.87),max(s*1.75,s*1.87),0,4.2,GZ0-1.75,GZ0-.05,'madeira',1.5)
# ================= PÁTIO =================
PXx,PZ0,PZ1=20,22,-19
mp.quad((-PXx-4,0,PZ0),(PXx+4,0,PZ0),(PXx+4,0,PZ1-1),(-PXx-4,0,PZ1-1),'patio',(0,1,0),3,sub=(8,8))
for s in (-1,1):
    arc=[(3.1+i*5.0,3.4,0,2.6,.9) for i in range(8)];parede_arcos(mp,(s*PXx,0,PZ0),(0,0,-1),41,0,7.2,arc,.8,'pedra',normal=(-s,0,0))
    xb=s*(PXx+4);mp.quad((xb,0,PZ0),(xb,0,PZ1),(xb,6.4,PZ1),(xb,6.4,PZ0),'muro',(-s,0,0));L=np.linspace(0,1,9);mp.grade([[(s*(PXx+.8)+(xb-s*(PXx+.8))*t,5.6+.8*sin(t*pi),z) for t in L] for z in (PZ0,0,PZ1)],'pedra',('dir',(0,-1,0)))
    for zz,n in ((PZ0-.06,-1),(PZ1+.06,1)): mp.quad((s*PXx,0,zz),(xb,0,zz),(xb,6.6,zz),(s*PXx,6.6,zz),'muro',(0,0,n))
    for i in range(8):
        zc=PZ0-3.1-i*5;janela(mp,(xb,1.3,zc),(-s,0,0),1.1,2.6,True)
        o=ogiva(3.4,2.6,.9,8);mp.tubo([(s*(PXx-.03),y,zc-x) for x,y in [(-1.7,0)]+o+[(1.7,0)]],.12,'pedra',7)
        if i%2==0: tocha((xb-s*.02,3.2,zc-2.5),(-s,0,0),mp,.9)
    mp.caixa(min(s*PXx,s*(PXx-.25)),max(s*PXx,s*(PXx-.25)),6.6,7.0,PZ1,PZ0,'pedra')
    for i in range(9): z=PZ0-.6-i*4.98;mp.torno((s*(PXx-.1),0,z),[(.5,0),(.5,.5),(.36,.7),(.3,.9),(.3,5.8),(.42,6.2),(.42,6.6)],'pedra',10)
# alas acima dos claustros
semP=lambda p:False
for s in (-1,1):
    x0,x1=(PXx,PXx+17) if s>0 else (-PXx-17,-PXx);h=(21 if s>0 else 17)
    m=mp;f='x' if s>0 else 'X';xx=s*PXx;mp.quad((xx,7.2,PZ0),(xx,7.2,PZ1),(xx,h,PZ1),(xx,h,PZ0),'muro',(-s,0,0),sub=(6,3))
    for a in range(2 if s<0 else 3):
        for i in range(8): janela(mp,(xx,8.4+a*4.3,PZ0-3.1-i*5),(-s,0,0),1.25,3.0)
    mp.caixa(min(xx,xx-s*.35),max(xx,xx-s*.35),h-.5,h,PZ1,PZ0,'pedra')
    xe=x1 if s>0 else x0;ml.quad((xe,-14,PZ0),(xe,-14,PZ1),(xe,h,PZ1),(xe,h,PZ0),'muro',(s,0,0),sub=(4,3))
    for a in range(4):
        for i in range(8): janela(ml,(xe,1.5+a*4.6,PZ0-3.1-i*5),(s,0,0),1.2,2.8)
    for i in range(9): z=PZ0-.6-i*5;ml.caixa(min(xe,xe+s*1.1),max(xe,xe+s*1.1),-14,h-4,z-.5,z+.5,'muro')
    ml.quad((x0,-14,PZ0),(x1,-14,PZ0),(x1,h,PZ0),(x0,h,PZ0),'muro',(0,0,1),sub=(3,3));mp.quad((xb,0,PZ0),(xb,0,PZ1),(xb,.02,PZ1),(xb,.02,PZ0),'muro',(-s,0,0));ml.quad((x0,-14,PZ1),(x1,-14,PZ1),(x1,h,PZ1),(x0,h,PZ1),'muro',(0,0,-1),sub=(3,3))
    for a in range(3):
        for i in range(3): janela(ml,(x0+3+i*5.4,3+a*5,PZ0),(0,0,1),1.2,3)
    telhado(ml,x0,x1,PZ1,PZ0,h,10 if s>0 else 8.5)
    for i in range(4): z=PZ0-5-i*10;xq=s*(PXx+8.5+3.4);ml.caixa(xq-.5,xq+.5,h+2,h+(9.6 if s>0 else 8.6),z-.5,z+.5,'muro');ml.caixa(xq-.6,xq+.6,h+(9.6 if s>0 else 8.6),h+(9.9 if s>0 else 8.9),z-.6,z+.6,'pedra')
# fachada norte do pátio: portal do salão
for q in range(3): w=3.4+.55*q;mp.tubo([(x,y,GZ0+1.02+.1*q) for x,y in [(-w/2,0)]+ogiva(w,3.0,.85,10)+[(w/2,0)]],.16,'pedra',8)
T_=np.linspace(0,2*pi,49);gl.grade([[(0,10.2,GZ0+1.06) for t in T_],[(2.3*cos(t),10.2+2.3*sin(t),GZ0+1.06) for t in T_]],'rosacea',('dir',(0,0,1)),uv=[[(.5,.5) for t in T_],[(.5+.5*cos(t),.5+.5*sin(t)) for t in T_]])
for r,q in ((2.4,.2),(2.75,.1)): mp.tubo([(r*cos(t),10.2+r*sin(t),GZ0+1.08) for t in T_],q,'pedra',8)
for s in (-1,1):
    janela(mp,(s*4.9,5.2,GZ0+1),(0,0,1),1.5,5,True);tocha((s*2.9,3.0,GZ0+1),(0,0,1),mp,1.2);torre(s*8.9,-19.2,2.3,25,0,10,mp,20,True);
    mp.quad((s*11,0,PZ1),(s*20,0,PZ1),(s*20,14,PZ1),(s*11,14,PZ1),'muro',(0,0,1),sub=(3,3));ameias(mp,[(s*10.8,0,PZ1-.3),(s*20,0,PZ1-.3)][::s],14)
    for a in range(2):
        for i in range(2): janela(mp,(s*(13.6+i*4),1.4+a*6,PZ1),(0,0,1),1.4,4)
    ml.quad((s*7.5,-1,PZ1-1),(s*20,-1,PZ1-1),(s*20,14,PZ1-1),(s*7.5,14,PZ1-1),'muro',(0,0,-1))
# fonte
mp.torno((0,0,4),[(3.4,0),(3.4,.12),(3.05,.12),(3.0,.62),(3.15,.7),(3.15,.8),(2.75,.8),(2.72,.3),(.001,.3)],'pedra',40);mp.torno((0,0,4),[(2.75,.62),(.001,.62)],'espelho',36);mp.torno((0,0,4),[(.55,.3),(.5,.9),(.24,1.1),(.2,1.9),(.34,2.05),(1.25,2.35),(1.32,2.46),(1.2,2.44),(.3,2.25),(.2,2.4),(.15,3.1),(.5,3.3),(.55,3.4),(.12,3.34),(.1,3.7)],'pedra',28);mp.torno((0,2.38,4),[(1.18,0),(.001,0)],'espelho',24)
mp.esfera((0,4.05,4),.3,'ouro',18)
for i in range(8): t=i*pi/4;mp.tubo([(.28*cos(t),4.05+.28*sin(t),4),(.75*cos(t),4.05+.75*sin(t),4)],[.07,.005],'ouro',6)
def braseiro(x,z):
    mp.torno((x,0,z),[(.42,0),(.42,.12),(.12,.25),(.09,1.0),(.2,1.15),(.42,1.35),(.46,1.45),(.38,1.42),(.001,1.32)],'ferro',14);chamas.append((x,1.45,z,1.7));tochas.append((x,1.8,z,2.6))
for x,z in ((-8,13),(8,13),(-8,-9),(8,-9)): braseiro(x,z)
# ================= PORTÃO E PONTE =================
ZG0,ZG1=22,30
parede_arcos(mp,(-20,0,ZG0),(1,0,0),40,0,14,[(20,5,0,3.4,.9)],1,'muro',normal=(0,0,-1),tras=False)
parede_arcos(ml,(-20,0,ZG1),(1,0,0),40,-14,14,[(20,5,0,3.4,.9)],8,'muro',mat_vao='pedra',normal=(0,0,1),tras=False,n=10)
for s in (-1,1): ml.quad((s*20,-14,ZG0),(s*20,-14,ZG1),(s*20,14,ZG1),(s*20,14,ZG0),'muro',(s,0,0))
ml.quad((-20,14,ZG0),(20,14,ZG0),(20,14,ZG1),(-20,14,ZG1),'patio',(0,1,0),3);ameias(ml,[(20,0,ZG1-.3),(-20,0,ZG1-.3)],14);ameias(ml,[(-20,0,ZG0+.3),(20,0,ZG0+.3)],14)
mp.quad((-2.6,.004,ZG0),(2.6,.004,ZG0),(2.6,.004,ZG1+.1),(-2.6,.004,ZG1+.1),'patio',(0,1,0),3)
ml.caixa(-5,5,14,20,ZG0+.8,ZG1-.8,'muro',faces='xXzZ');telhado(ml,-5,5,ZG0+.8,ZG1-.8,20,6,'x')
for i in (-1,0,1):
    janela(ml,(i*2.8,15.2,ZG1-.8),(0,0,1),1.2,3.2,True);janela(ml,(i*2.8,15.2,ZG0+.8),(0,0,-1),1.2,3.2,True)
    for s in (-1,1): janela(mp,(s*(8.5+(i+1)*4),4.2,ZG0),(0,0,-1),1.3,3.8);
for s in (-1,1):
    torre(s*7,29,3.6,24,-16,12,ml,24);tocha((s*3.2,3.2,ZG0),(0,0,-1),mp,1.2)
    for z in (24.5,28): tocha((s*2.5,2.6,z),(-s,0,0),mp,.7)
for q in range(2): w=5+.5*q;ml.tubo([(x,y,ZG1+.05) for x,y in [(-w/2,0)]+ogiva(w,3.4,.9,10)+[(w/2,0)]],.18,'pedra',8)
ZB=112;NV=5;sp=(ZB-ZG1)/NV
for s in (-1,1): parede_arcos(ml,(s*3.4,0,ZG1),(0,0,1),ZB-ZG1,-46,0,[(sp*(i+.5),sp-4.2,-46,-18,1.0) for i in range(NV)],3.4,'muro',normal=(s,0,0),tras=False,n=12)
mp.quad((-3.4,0,ZG1),(3.4,0,ZG1),(3.4,0,ZB),(-3.4,0,ZB),'patio',(0,1,0),3,sub=(2,12))
for s in (-1,1):
    mp.caixa(min(s*3,s*3.4),max(s*3,s*3.4),0,1.0,ZG1+1.5,ZB,'muro');mp.caixa(min(s*2.92,s*3.5),max(s*2.92,s*3.5),1.0,1.16,ZG1+1.5,ZB,'pedra')
    for i in range(NV+1):
        z=ZG1+3+i*(ZB-ZG1-4)/NV;mp.caixa(min(s*2.8,s*3.6),max(s*2.8,s*3.6),0,1.9,z-.4,z+.4,'pedra');mp.torno((s*3.2,1.9,z),[(.5,0),(.5,.1),(.16,.25),(.12,.4),(.26,.55),(.3,.65),(.001,.6)],'ferro',10);chamas.append((s*3.2,2.6,z,1.1));tochas.append((s*3.2,2.9,z,1.5))
    for i in range(1,NV): z=ZG1+sp*i;ml.caixa(min(s*3.4,s*5),max(s*3.4,s*5),-46,-14,z-1.3,z+1.3,'muro');ml.grade([[(s*5,-14,z-1.3),(s*5,-14,z+1.3)],[(s*3.4,-9,z-1.3),(s*3.4,-9,z+1.3)]],'telha',('dir',(s,1,0)))
# ================= TORRES =================
# torre principal: base quadrada, corpo octogonal, quatro torreões, agulha
predio(-37,-17,-46,-24,-12,34,.1,'z','xXzZ',4,ml,5);ameias(ml,[(-37,0,-24),(-37,0,-46),(-17,0,-46),(-17,0,-24),(-37,0,-24)],34)
torre(-27,-35,7.6,60,30,25,ml,8,True,'cone',8,True)
for x,z in ((-36.4,-24.6),(-17.6,-24.6),(-36.4,-45.4),(-17.6,-45.4)): torre(x,z,2.3,43,-12,9,ml,16)
AST=(27,-46);torre(*AST,6,54,-14,None,ml,28,True,'terraco')
torre(27+5.6,-46-4.6,1.9,60,44,7,ml,14);ml.torno((27+5.6,0,-46-4.6),[(.1,39),(1.2,41),(1.9*1.14,44)],'muro',14)
predio(12,25,-44,-21,-10,18,8,'z','xXzZ',3,ml,4.5)
torre(37,21,4,30,-16,13,ml);torre(38,-20,4.6,40,-16,15,ml);torre(-37,21,4,26,-16,12,ml);torre(-38.5,-20,3.4,33,-16,11,ml)
torre(-9.6,-57.5,2.8,33,-10,11,ml,20);torre(9.6,-57.5,2.8,37,-10,12,ml,20);torre(18,-58,3.6,29,-14,12,ml,22);torre(-14,-62,4.6,46,-14,17,ml,24)
predio(-10,14,-72,-60,-14,20,8,'x','xXzZ',4,ml,4.5);torre(15,-71,3,34,-14,11,ml,20)
mp_=ml
# luneta de latão no terraço
ax,az=AST;ml.tubo([(ax-.8,55.2,az+.3),(ax+.6,56.6,az-.9)],[.12,.17],'ouro',12)
for t in (0,2.1,4.2): ml.tubo([(ax-.1,55.8,az-.3),(ax-.1+.7*cos(t),54.02,az-.3+.7*sin(t))],.03,'madeira',5)
for t in (.6,2.6,4.4): x,z=ax+5.6*cos(t),az+5.6*sin(t);ml.torno((x,54,z),[(.25,0),(.08,.15),(.07,.9),(.3,1.15),(.001,1.1)],'ferro',10);chamas.append((x,55.2,z,1.0));tochas.append((x,55.5,z,1.0))
# ================= TERRENO =================
rg=np.random.default_rng(3);GR=[rg.random((64,64)) for _ in range(6)]
def rui(x,z,e,k=0):
    x=x/e+100;z=z/e+100;i=np.floor(x).astype(int);j=np.floor(z).astype(int);f=x-i;g=z-j;f=f*f*(3-2*f);g=g*g*(3-2*g);G=GR[k];a=lambda p,q:G[(i+p)%64,(j+q)%64];return a(0,0)*(1-f)*(1-g)+a(1,0)*f*(1-g)+a(0,1)*(1-f)*g+a(1,1)*f*g
def alt(x,z):
    d=np.hypot(np.maximum(np.maximum(-43-x,x-43),0),np.maximum(np.maximum(-78-z,z-34),0))-6*(rui(x,z,14)-.4);h1=-.35-np.clip(d,0,60)**.9*1.75-(d>0)*np.minimum(d*2,9)*rui(x,z,5,1)-(d>0)*np.minimum(d,5)*rui(x,z,2.2,2)*.7
    d2=112-z+5*(rui(x,z,16,3)-.5)+np.abs(x)**1.5*.015;h2=np.where(d2>0,-.3-d2**.95*2.2-np.minimum(d2*2,8)*rui(x,z,6,1),-.3+np.clip(-d2-6-np.maximum(0,8-np.abs(x))*3,0,70)*.42*(.35+rui(x,z,34,2))*np.clip((np.abs(x)-4)/22,0,1.5))
    return np.maximum(np.maximum(h1,h2),-52)
ax_=np.concatenate([np.linspace(-170,-62,28)[:-1],np.linspace(-62,62,72),np.linspace(62,170,28)[1:]]);az_=np.concatenate([np.linspace(-190,-96,24)[:-1],np.linspace(-96,150,130),np.linspace(150,240,22)[1:]])
XX,ZZ=np.meshgrid(ax_,az_);YY=alt(XX,ZZ);PT=np.stack([XX,YY,ZZ],2);IN=(np.abs(XX)<36)&(ZZ>-55)&(ZZ<21)
nn=np.zeros_like(PT);nn[1:-1,1:-1]=np.cross(PT[2:,1:-1]-PT[:-2,1:-1],PT[1:-1,2:]-PT[1:-1,:-2]);nn/=np.linalg.norm(nn,axis=2)[...,None]+1e-9
Vt=PT.reshape(-1,3);UVt=np.stack([(XX+YY*.55)/7,(ZZ+YY*.75)/7],2).reshape(-1,2);w=len(ax_)
for mt in ('rocha','grama'):
    F=[]
    for i in range(len(az_)-1):
        for j in range(w-1):
            y=YY[i:i+2,j:j+2]
            if y.max()<-44.5 or IN[i:i+2,j:j+2].all(): continue
            g='grama' if nn[i,j,1]>.72 and y.min()>-34 else 'rocha'
            if g==mt: F.append((i*w+j,(i+1)*w+j,(i+1)*w+j+1,i*w+j+1))
    us=np.unique(A(F));mpn=np.full(len(Vt),-1);mpn[us]=np.arange(len(us));ml.v.append(Vt[us]);ml.uv.append(UVt[us]);ml.f.append(mpn[A(F)]+ml.n);ml.m+=[mt]*len(F);ml.n+=len(us)
np_=0
for i in range(5200): # pinheiros
    if np_>=520: break
    x=rn.uniform(-165,165);z=rn.uniform(-120,236);y=float(alt(A([x]),A([z]))[0]);y2=float(alt(A([x+1.5]),A([z+1.5]))[0])
    if y<-36 or abs(y2-y)>1.6 or (abs(x)<44 and -80<z<36) or (abs(x)<7 and z>20): continue
    H=rn.uniform(7,15);R=H*.2;np_+=1;ml.torno((x,y,z),[(R*.12,-.6),(R*.1,H*.16)],'madeira',5,1)
    for k in range(4): a=H*(.12+.2*k);b=a+H*(.36-.03*k);rr=R*(1-.22*k);ml.torno((x,y,z),[(rr*.35,a+.1),(rr,a),(.02,b)],'pinho',7,1,a0=k,a1=k+2*pi)
# ================= LUZ =================
D=A([.80,-.52,-.28]);D/=np.linalg.norm(D);sol(D,(.60,.74,1.0),4.6,.7);ceu((.10,.18,.42),.42)
for x,y,z,f in tochas: luz((x,y+.1,z),(1,.48,.16),150*f,.12)
objs=[]
for n,m in (('patio',mp),('longe',ml),('salao',ms)): o=m.objeto(n,MT);o['luz']='c_'+n;objs.append(o);print(n,sum(map(len,m.f))*2,'tris',flush=True)
vd=gl.objeto('vidros',MT);print('vidros',sum(map(len,gl.f))*2,'tochas',len(tochas),'chamas',len(chamas),flush=True)
if modo=='ver':
    import mathutils
    s=bpy.context.scene;c=cam();s.camera=c;s.cycles.samples=int(sys.argv[3]) if len(sys.argv)>3 else 16;s.cycles.use_denoising=True;s.render.resolution_x=960;s.render.resolution_y=600;s.view_settings.view_transform='AgX'
    V_={'ponte':((0,1.7,100),(0,.10,-1),75,2.2),'patio':((0,1.7,18),(0,.16,-1),95,1.6),'salao':((0,1.7,-22),(0,.12,-1),95,.6),'ar':((95,34,110),(-.62,-.13,-1),62,2.4),'torre':((27,55.7,-42),(-.6,-.35,.9),95,2.2)}
    for n in sys.argv[2].split(','): p,d,f,e=V_[n];c.data.angle=math.radians(f);s.view_settings.exposure=e;c.location=(p[0],-p[2],p[1]);c.rotation_euler=mathutils.Vector((d[0],-d[2],d[1])).to_track_quat('-Z','Y').to_euler();s.render.filepath=O+f'c_{n}.png';bpy.ops.render.render(write_still=True)
else:
    res,spp=int(sys.argv[2]),int(sys.argv[3]);uv_luz(objs[:1]);uv_luz(objs[1:2],.0006);uv_luz(objs[2:]);exporta(objs+[vd],'castelo.bin',dict(chamas=[[round(float(q),2) for q in c] for c in chamas],velas=velas,sol=[round(float(q),4) for q in D],agua=-40,tint=TINT,maxv=8),celula=70)
    for o in objs:
        if len(sys.argv)<5 or o.name in sys.argv[4]: assar([o],'c_'+o.name,3072 if o.name=='longe' else res,spp//2 if o.name=='longe' else spp)
