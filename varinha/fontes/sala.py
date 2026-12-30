import sys;sys.path.insert(0,'.');from lib import *
modo=sys.argv[1];zera();T=HERE+'/tex/';O=HERE+'/out/'
TINT=dict(pedra=(.58,.62,.72),piso=(.27,.30,.38),madeira=(.55,.42,.36),ouro=(.75,.5,.2),ferro=(.06,.06,.07),vela=(.85,.78,.62),estatua=(.22,.17,.11))
MT=dict(pedra=mat_img('pedra',T+'marble_01_diff.jpg',TINT['pedra']),piso=mat_img('piso',T+'marble_01_diff.jpg',TINT['piso']),madeira=mat_img('madeira',T+'dark_wood_diff.jpg',TINT['madeira']),ouro=mat_img('ouro',cor=TINT['ouro']),ferro=mat_img('ferro',cor=TINT['ferro']),vela=mat_img('vela',cor=TINT['vela']),estatua=mat_img('estatua',cor=TINT['estatua']),tapete=mat_img('tapete',O+'tapete.png'))
for i in range(4): MT[f'est{i}']=mat_img(f'est{i}',O+f'est{i}.png')
m=Malha();X=7.6;Z0=12.5;NB=5;B=6.0;H0=7.2;HA=5.6;PF=-.6;chamas=[];feixes=[]
def lado(s):
    n=(-s,0,0);vaos=[];org=(s*X,0,Z0)
    for b in range(NB):
        for q in (-.95,.95): vaos.append((B*b+B/2+q,1.5,3.6,8.6,1.0))
    parede_arcos(m,org,(0,0,-1),NB*B,PF,14,vaos,.7,'pedra',normal=n,tras=False)
    # friso e lambri de arcos cegos
    for y,h,d in ((2.75,.16,.16),(PF,.35,.14),(3.25,.12,.24)):
        m.caixa(min(s*X,s*(X-d)),max(s*X,s*(X-d)),y,y+h,Z0-NB*B,Z0,'pedra')
    for b in range(NB):
        for k in range(5):
            zc=Z0-B*b-1.02-k*.99;o=[(x,y) for x,y in ogiva(.78,1.7,1,6)];o=[(-.39,PF+.35)]+o+[(.39,PF+.35)];m.tubo([(s*(X-.06),y,zc-x) for x,y in o],.055,'pedra',6)
    for q in (0,):
        for b in range(NB):
            for c in (-.95,.95):
                zc=Z0-B*b-B/2-c;o=[(-.75,3.6)]+ogiva(1.5,8.6,1,10)+[(.75,3.6)]
                for d,r in ((.02,.085),(.3,.05)): m.tubo([(s*(X+d),y,zc-x) for x,y in o],r,'pedra',6)
            zc=Z0-B*b-B/2;m.tubo([(s*(X+.02),y,zc-x) for x,y in [(-1.95,3.6)]+ogiva(3.9,8.6,.86,14)+[(1.95,3.6)]],.12,'pedra',8)
            # óculo decorativo
            m.tubo([(s*(X-.02),10.55+.36*sin(t),zc+.36*cos(t)) for t in np.linspace(0,2*pi,20)],.05,'pedra',6)
lado(-1);lado(1)
# paredes das pontas
def ponta(z,n,trono):
    if trono: v=[(X-3.1,1.9,2.6,9,1),(X,2.4,2.6,10,1),(X+3.1,1.9,2.6,9,1)]
    else: v=[(X,3.2,PF,2.9,.85)]
    parede_arcos(m,(-X,0,z),(1,0,0),2*X,PF,14,v,.7,'pedra',normal=(0,0,n),tras=False,n=12)
    for c,w,p,h,k in v:
        o=[(-w/2,p)]+ogiva(w,h,k,12)+[(w/2,p)]
        for d,r in ((-.02,.11),(.28,.07)): m.tubo([(-X+c+x,y,z-n*d) for x,y in o],r,'pedra',8)
        if trono:
            for q in (-w/6,w/6): m.tubo([(-X+c+q,p,z-n*.33),(-X+c+q,h+w*.55,z-n*.33)],.04,'pedra',6)
            for y in (4.6,6.8,9): m.tubo([(-X+c-w/2,y,z-n*.33),(-X+c+w/2,y,z-n*.33)],.035,'pedra',6)
ponta(Z0-NB*B,1,True)
ponta(Z0,-1,False)
# rosácea acima da porta: aro
for r,q in ((2.25,.16),(2.5,.08)): m.tubo([(r*cos(t),8.6+r*sin(t),Z0-.06) for t in np.linspace(0,2*pi,49)],q,'pedra',8)
# porta de madeira com ferragens
o=ogiva(3.1,2.9,.85,10);m.grade([[(x,PF,Z0+.35) for x,y in o],[(x,y,Z0+.35) for x,y in o]],'madeira',('dir',(0,0,-1)),1.6)
for y in (.3,1.5,2.7):
    for s in (-1,1): m.tubo([(s*.12,y,Z0+.3),(s*.8,y+.05,Z0+.3),(s*1.4,y,Z0+.3)],.035,'ferro',6)
m.caixa(-.015,.015,PF,5.3,Z0+.28,Z0+.36,'ferro',faces='xXz')
for s in (-1,1): m.tubo([(s*.35+.13*cos(t),1.0+.13*sin(t),Z0+.25) for t in np.linspace(0,2*pi,17)],.02,'ouro',6)
# colunas em feixe, capitéis e abóbada
cap=lambda r:[(r*1.55,PF),(r*1.55,PF+.28),(r*1.4,PF+.34),(r*1.42,PF+.46),(r*1.12,PF+.56),(r,PF+.66)]
top=lambda r:[(r,H0-.62),(r*1.12,H0-.55),(r*1.02,H0-.5),(r*1.1,H0-.36),(r*1.4,H0-.14),(r*1.5,H0-.1),(r*1.5,H0)]
XC=7.05
for b in range(NB+1):
    z=Z0-b*B;fora=(b in(0,NB))
    for s in (-1,1):
        zz=z+(-.35 if b==0 else .35 if b==NB else 0);c=(s*XC,0,zz)
        m.torno(c,cap(.3)+top(.3),'pedra',20)
        for t in np.linspace(pi/2,3*pi/2,5): 
            k=(s*XC+s*.34*cos(t)*1.0,0,zz+.34*sin(t));m.torno(k,cap(.095)+[(.095,2.7),(.14,2.76),(.14,2.86),(.095,2.92)]+top(.095),'pedra',10)
def arco_h(u,n=1): # perfil ogival normalizado
    k=1.0;R=2*k;cx=R-1;return sqrt(max(0,R*R-(cx+min(1,abs(u)))**2))/sqrt(R*R-cx*cx)
N=14;zf=lambda x,v:max(arco_h(x),arco_h(v))
for b in range(NB):
    zc=Z0-B*b-B/2;U=np.linspace(-1,1,N*2+1)
    ab=lambda u,v:(u*XC,H0+HA*max(arco_h(u),arco_h(v)),zc+v*B/2)
    for q in range(4): # quatro panos, cada um liso até a aresta
        g=[]
        for r in np.linspace(0.001,1,N+1): g.append([ab(*((r*w,r) if q==0 else (r*w,-r) if q==1 else (r,r*w) if q==2 else (-r,r*w))) for w in np.linspace(-1,1,N+1)])
        m.grade(g,'pedra',('dir',(0,-1,0)),2.0,[[((p[0] if q<2 else p[2])/2,(p[2] if q<2 else p[0])/2+p[1]/3) for p in l] for l in g])
    for s in (-1,1): m.tubo([A(ab(t,s*t))-A([0,.03,0]) for t in np.linspace(-1,1,40)],.13,'pedra',8)
    m.tubo([A(ab(0,t))-A([0,.03,0]) for t in np.linspace(-1,1,9)],.08,'pedra',6);m.tubo([A(ab(t,0))-A([0,.03,0]) for t in np.linspace(-1,1,9)],.08,'pedra',6)
    m.torno((0,H0+HA-.34,zc),[(.001,0),(.1,.02),(.22,.1),(.34,.2),(.34,.32),(.2,.4)],'ouro',20)
    for s in (-1,1): # arcos formeiros
        m.tubo([(s*(XC+.1),H0+HA*arco_h(t)-.03,zc+t*B/2) for t in np.linspace(-1,1,30)],.12,'pedra',8)
        # fecha o vão entre abóbada e parede
        L=np.linspace(-1,1,25);m.grade([[(s*XC,H0+HA*arco_h(t),zc+t*B/2) for t in L],[(s*X,H0+HA*arco_h(t),zc+t*B/2) for t in L]],'pedra',('dir',(0,-1,0)))
for b in range(NB+1):
    z=Z0-b*B;m.tubo([(t*XC,H0+HA*arco_h(t)-.05,z) for t in np.linspace(-1,1,44)],.2,'pedra',10)
# piso
m.quad((-X,PF,Z0+.7),(X,PF,Z0+.7),(X,PF,Z0-NB*B),(-X,PF,Z0-NB*B),'piso',(0,1,0),2.4,sub=(4,8))
# plataforma do duelo
PX=1.75;PA=5.2;PB=-10.2
m.caixa(-PX,PX,-.1,0,PB,PA,'madeira',1.4,topo='madeira');m.caixa(-PX+.12,PX-.12,PF,-.1,PB+.12,PA-.12,'madeira',1.4,faces='xXzZ')
for s in (-1,1):
    m.tubo([(s*(PX+.0),-.05,PA),(s*PX,-.05,PB)],.035,'ouro',6)
    for i in range(9):
        z=PA-.6-i*(PA-PB-1.2)/8;m.caixa(min(s*(PX-.13),s*(PX-.02)),max(s*(PX-.13),s*(PX-.02)),PF,-.1,z-.09,z+.09,'madeira',1)
        if i<8: 
            zz=z-(PA-PB-1.2)/16;m.torno((s*(PX-.12),0,zz),[(.001,-.35)],'ouro',4) if False else None
for i in (0,1):
    zz=PA+.32*(i) ;h=PF+.6*(2-i)/3;m.caixa(-1,1,PF,h,PA+.32*i,PA+.32*(i+1),'madeira',1.4,faces='xXZY');zz=PB-.32*i;m.caixa(-1,1,PF,h,PB-.32*(i+1),PB-.32*i,'madeira',1.4,faces='xXzY')
m.quad((-1.15,.012,PA-.25),(1.15,.012,PA-.25),(1.15,.012,PB+.25),(-1.15,.012,PB+.25),'tapete',(0,1,0),uv='01',sub=(2,10))
# estrado e tochas nas colunas
def tocha(p,n):
    x,y,z=p;m.tubo([(x,y-.5,z),(x+n[0]*.16,y-.42,z+n[2]*.16),(x+n[0]*.24,y-.2,z+n[2]*.24)],.022,'ferro',6);m.torno((x+n[0]*.24,y-.2,z+n[2]*.24),[(.02,-.1),(.06,0),(.1,.12),(.12,.14),(.1,.1),(.001,.08)],'ferro',12);chamas.append((x+n[0]*.24,y+.0,z+n[2]*.24,1.0))
for b in range(1,NB):
    for s in (-1,1): tocha((s*(XC-.42),3.1,Z0-b*B),(-s,0,0))
for s in (-1,1): tocha((s*2.5,2.9,Z0),(0,0,-1))
# lustres de ferro
def lustre(x,y,z,r,n):
    m.tubo([(x+r*cos(t),y,z+r*sin(t)) for t in np.linspace(0,2*pi,41)],.035,'ferro',6);m.tubo([(x+r*.55*cos(t),y+.45,z+r*.55*sin(t)) for t in np.linspace(0,2*pi,31)],.025,'ferro',6);m.tubo([(x,y+1.3,z),(x,H0+HA-.4,z)],.02,'ferro',5)
    for i in range(4): t=i*pi/2+.4;m.tubo([(x+r*cos(t),y,z+r*sin(t)),(x+r*.55*cos(t),y+.45,z+r*.55*sin(t)),(x,y+1.3,z)],.016,'ferro',5)
    for k,(rr,yy,nn) in enumerate(((r,y,n),(r*.55,y+.45,n//2))):
        for i in range(nn): t=i*2*pi/nn;p=(x+rr*cos(t),yy,z+rr*sin(t));m.torno(p,[(.05,.03),(.055,.05),(.022,.055),(.022,.2),(.001,.205)],'vela',8);chamas.append((p[0],p[1]+.25,p[2],.3))
for z in (3.5,-8.5): lustre(0,6.9,z,1.25,12)
# candelabros de chão nas pontas da plataforma
for x,z in ((-2.6,5.4),(2.6,5.4),(-2.6,-10.4),(2.6,-10.4)):
    m.torno((x,0,z),[(.24,PF),(.24,PF+.04),(.06,PF+.1),(.03,PF+.2),(.03,.2),(.05,.24),(.03,.28),(.03,1.0),(.06,1.04)],'ouro',14)
    for i in range(5):
        dx=(i-2)*.17;h=1.25-abs(i-2)*.09
        if i!=2: m.tubo([(x,.8,z),(x+dx*.7,.82,z),(x+dx,h-.08,z)],.014,'ouro',5)
        m.torno((x+dx,h,z),[(.045,-.06),(.05,-.02),(.02,-.015),(.02,.16),(.001,.165)],'vela',8);chamas.append((x+dx,h+.21,z,.35))
# estandartes entre as janelas e estátuas de magos
for b in range(NB+1):
    if b in (0,NB): continue
    z=Z0-b*B
    for s in (-1,1):
        x=s*(XC-.52);P=[[(x-s*(.03*sin(u*9+y*2)*(1-v)),y,z+u*.62) for u in np.linspace(-1,1,13)] for v,y in [(v,3.75+v*3.0) for v in np.linspace(0,1,9)]]
        P[0]=[(p[0],p[1]-.32*(1-abs(u)),p[2]) for p,u in zip(P[0],np.linspace(-1,1,13))]
        q=(b+(s>0)*2)%4;m.grade(P,f'est{q}',('dir',(-s,0,0)),uv=[[((1-s*u)/2,.06+v*.94) for u in np.linspace(-1,1,13)] for v in np.linspace(0,1,9)]);m.tubo([(x,6.78,z-.72),(x,6.78,z+.72)],.03,'ouro',6)
def mago(x,z,n,k):
    a=atan2(n[2],n[0]);c=(x,PF,z);m.torno(c,[(.5,0),(.5,.5),(.42,.55),(.42,.9),(.48,.95),(.48,1.02)],'pedra',8,facetado=True);y=1.02
    R=lambda px,py,pz:(x+px*cos(a)-pz*sin(a),PF+y+py,z+px*sin(a)+pz*cos(a))
    pf=[(.36,0),(.33,.05),(.27,.7),(.23,1.15),(.27,1.4),(.2,1.55),(.1,1.62)];T=np.linspace(0,2*pi,41);g=[[R(r*(1+.09*sin(t*9+k)*max(0,1-h/1.5))*cos(t)*.85,h,r*(1+.09*sin(t*9+k)*max(0,1-h/1.5))*sin(t)) for t in T] for r,h in pf];m.grade(g,'estatua',('eixo',c,(0,1,0)),1)
    m.esfera(R(.03,1.74,0),.115,'estatua',14,ey=1.15)
    CH=lambda pf,dx=0:m.grade([[R(.03+dx*(h-1.8)+rr*cos(t),h,rr*sin(t)) for t in T] for rr,h in pf],'estatua',('eixo',R(.03,0,0),(0,1,0)),1)
    CH([(.13,1.8),(.3,1.79),(.31,1.8),(.3,1.815),(.14,1.84)]);CH([(.145,1.82),(.12,1.95),(.085,2.1),(.05,2.24)],-.12);m.tubo([R(-.02,2.22,0),R(-.08,2.36,.03),R(-.17,2.4,.05)],[.05,.03,.008],'estatua',8)
    m.grade([[R(.11+rr*cos(t)*.7,h,rr*sin(t)) for t in T[::2]] for rr,h in ((.001,1.02),(.05,1.2),(.09,1.42),(.1,1.6),(.06,1.7))],'estatua',('eixo',R(.11,0,0),(0,1,0)),1)
    for s in (-1,1): m.tubo([R(0,1.4,s*.24),R(.1,1.12,s*.33),R(.3,1.05,s*.16)],[.1,.09,.075],'estatua',8)
    m.tubo([R(.32,0,.12),R(.32,1.95,.12)],.024,'estatua',6);m.esfera(R(.32,2.02,.12),.075,'ouro',10)
for b in range(NB):
    for s in (-1,1): mago(s*(X-.75),Z0-B*b-B/2,(-s,0,0),b+s)
# arquibancadas baixas
for s in (-1,1):
    for zc in (-.5+1.5,-5.5):
        for i in range(2):
            x=s*(4.3+i*.75);m.caixa(x-.2,x+.2,PF+.42+i*.0,PF+.48,zc-1.9,zc+1.9,'madeira',1.2)
            for e in (-1.6,0,1.6): m.caixa(x-.16,x+.16,PF,PF+.42,zc+e-.05,zc+e+.05,'madeira',1.2)
ob=m.objeto('sala',MT)
# vidros
g=Malha();MV={};ordem=[]
def vidro(nome,P,uv,n): g.grade(P,nome,('dir',n),uv=uv);MV.setdefault(nome,mat_vidro(nome,O+nome+'.png'))
for s in (-1,1):
    for b in range(NB):
        for j,c in enumerate((-.95,.95)):
            zc=Z0-B*b-B/2-c;o=ogiva(1.5,8.6,1,10);yt=max(y for _,y in o);P=[[(s*(X+.36),3.6,zc-x) for x,y in o],[(s*(X+.36),y,zc-x) for x,y in o]]
            vidro(f'vitral{(b+j*2+(s>0))%4}',P,[[(.5+s*x/1.5,0) for x,y in o],[(.5+s*x/1.5,(y-3.6)/(yt-3.6)) for x,y in o]],(-s,0,0));feixes.append((s,zc,3.6,yt,1.5))
for i,(c,w,h) in enumerate(((-3.1,1.9,9),(0,2.4,10),(3.1,1.9,9))):
    o=ogiva(w,h,1,12);yt=max(y for _,y in o);zz=Z0-NB*B-.36;vidro(f'vitral{(0,1,3)[i]}',[[(c+x,2.6,zz) for x,y in o],[(c+x,y,zz) for x,y in o]],[[(.5+x/w,0) for x,y in o],[(.5+x/w,(y-2.6)/(yt-2.6)) for x,y in o]],(0,0,1))
T_=np.linspace(0,2*pi,49);vidro('rosacea',[[(0,8.6,Z0-.03) for t in T_],[(2.25*cos(t),8.6+2.25*sin(t),Z0-.03) for t in T_]],[[(.5,.5) for t in T_],[(.5-.5*cos(t),.5+.5*sin(t)) for t in T_]],(0,0,-1))
vd=g.objeto('vidro',MV)
D=A([.80,-.60,-.12]);D/=np.linalg.norm(D);sol(D,(.62,.76,1.0),26,.5);ceu((.14,.25,.6),1.5)
for x,y,z,f in chamas: luz((x,y+.05,z),(1,.50,.17),190*f if f>.9 else 48*f,.07)
luz((0,3.4,Z0-NB*B+1.2),(.35,.5,1),60,.6)
print('tris',len(m.f),sum(map(len,m.f))*2,flush=True)
if modo=='ver':
    s=bpy.context.scene;c=cam();s.camera=c;c.data.angle=math.radians(95);s.cycles.samples=40;s.cycles.use_denoising=True;s.render.resolution_x=1100;s.render.resolution_y=720;s.view_settings.view_transform='AgX';s.view_settings.exposure=.6
    import mathutils
    for i,(p,d) in enumerate((((.0,1.65,1.0),(0,.02,-1)),((-4,2.2,-14),(.5,.12,1)))): c.location=(p[0],-p[2],p[1]);c.rotation_euler=mathutils.Vector((d[0],-d[2],d[1])).to_track_quat('-Z','Y').to_euler();s.render.filepath=O+f'ver{i}.png';bpy.ops.render.render(write_still=True)
else:
    res,spp=int(sys.argv[2]),int(sys.argv[3]);t=time.time();uv_luz([ob]);print('uv',round(time.time()-t),flush=True);ob['luz']='sala_luz';os.makedirs('out',exist_ok=True);exporta([ob,vd],'sala.bin',dict(chamas=[[round(q,3) for q in c] for c in chamas],feixes=feixes,sol=[round(float(q),4) for q in D],tint=TINT,maxv=8));assar([ob],'sala_luz',res,spp)
