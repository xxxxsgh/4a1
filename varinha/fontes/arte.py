# vitrais, tapete, estandartes: tudo desenhado aqui
import numpy as np;from PIL import Image,ImageDraw,ImageFilter;import math
R=np.random.default_rng(7)
def voronoi(w,h,p):
    y,x=np.mgrid[0:h,0:w];d1=np.full((h,w),1e9);d2=d1.copy();i1=np.zeros((h,w),int)
    for i,(a,b) in enumerate(p):
        d=np.hypot(x-a,y-b);m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));i1=np.where(m,i,i1);d1=np.where(m,d,d1)
    return i1,d2-d1
def estrela(d,cx,cy,r,n,cor,k=.42,rot=0): d.polygon([(cx+math.sin(rot+i*math.pi/n)*(r if i%2==0 else r*k),cy-math.cos(rot+i*math.pi/n)*(r if i%2==0 else r*k)) for i in range(2*n)],fill=cor)
def emblema(d,cx,cy,r,t,cor,fundo):
    if t==0: d.ellipse((cx-r*.8,cy-r*.8,cx+r*.8,cy+r*.8),fill=cor);d.ellipse((cx-r*.35,cy-r*.85,cx+r*1.05,cy+r*.6),fill=fundo);estrela(d,cx+r*.35,cy-r*.1,r*.28,5,cor)
    if t==1: estrela(d,cx,cy,r,8,cor,.38);d.ellipse((cx-r*.3,cy-r*.3,cx+r*.3,cy+r*.3),fill=fundo);d.ellipse((cx-r*.2,cy-r*.2,cx+r*.2,cy+r*.2),fill=cor)
    if t==2: d.polygon([(cx+math.cos(a)*r*q,cy+math.sin(a)*r*q2) for a,q,q2 in [(math.pi/2,1,.95),(.6,.75,.75),(.1,.62,.6),(-.35,.75,.95),(-.8,.35,.3),(-1.45,1,1.05),(-2.2,.45,.4),(-2.75,.8,.8),(-3.2,.6,.6),(2.5,.75,.75)]],fill=cor);d.ellipse((cx-r*.28,cy+r*.1,cx+r*.28,cy+r*.75),fill=fundo)
    if t==3: d.polygon([(cx,cy-r),(cx+r*.62,cy-r*.2),(cx,cy+r),(cx-r*.62,cy-r*.2)],fill=cor);d.line([(cx-r*.62,cy-r*.2),(cx+r*.62,cy-r*.2)],fill=fundo,width=int(r*.07));d.line([(cx,cy-r),(cx-r*.2,cy-r*.2),(cx,cy+r),(cx+r*.2,cy-r*.2),(cx,cy-r)],fill=fundo,width=int(r*.06))
PAL=[[(24,60,170),(40,110,210),(16,34,110),(90,160,230)],[(170,24,30),(210,60,30),(110,14,40),(230,150,40)],[(14,120,80),(40,170,110),(10,70,70),(190,200,80)],[(110,40,160),(160,70,200),(60,24,110),(230,170,70)]]
def lanceta(t,w=320,h=1280):
    p=[(R.uniform(0,w),R.uniform(0,h)) for _ in range(190)];i,b=voronoi(w,h,p);c=np.array([PAL[t][R.choice(4,p=[.4,.27,.25,.08])] for _ in p],float)*np.array([[R.uniform(.75,1.2)] for _ in p]);im=c[i]
    im=Image.fromarray(np.clip(im,0,255).astype(np.uint8));d=ImageDraw.Draw(im);esc=(10,10,12)
    for k,cy in enumerate((230,560,890,1160)):
        r=118 if k<3 else 88;d.ellipse((w/2-r-9,cy-r-9,w/2+r+9,cy+r+9),fill=esc);d.ellipse((w/2-r,cy-r,w/2+r,cy+r),fill=(236,190,84));d.ellipse((w/2-r+16,cy-r+16,w/2+r-16,cy+r-16),fill=esc);f=tuple(int(q*.6) for q in PAL[(t+1)%4][2]);d.ellipse((w/2-r+21,cy-r+21,w/2+r-21,cy+r-21),fill=tuple(int(q*.9) for q in PAL[(t+k)%4][0]));emblema(d,w/2,cy,r*.62,(t+k)%4,(255,232,170),PAL[(t+k)%4][2])
    a=np.asarray(im).astype(float)*(b>5)[...,None] if False else np.asarray(im).astype(float)
    m=np.zeros((h,w),bool)
    for cy,r in ((230,127),(560,127),(890,127),(1160,97)): y,x=np.mgrid[0:h,0:w];m|=np.hypot(x-w/2,y-cy)<r
    a=np.where((~m&(b<5))[...,None],9,a);x=np.arange(w);bd=(x<9)|(x>w-10)|((x>28)&(x<35))|((x<w-28)&(x>w-35));a[:,bd]=9
    bx=((x>=9)&(x<=28))|((x>=w-28)&(x<=w-10));yy=(np.arange(h)//46)%2;a[:,bx]=np.where(yy[:,None,None]==0,np.array(PAL[(t+1)%4][0])*1.0,np.array([225,180,70.]))
    a[(np.arange(h)%46)<4]=np.where(bx[None,:,None],9,a[(np.arange(h)%46)<4]);
    for q in range(160,h,330): a[q-3:q+3]=9
    a*=1+R.normal(0,.05,(h,w,1));return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def rosacea(n=1024):
    y,x=np.mgrid[0:n,0:n];X=(x-n/2)/(n/2);Y=(y-n/2)/(n/2);r=np.hypot(X,Y);t=np.arctan2(Y,X);a=np.zeros((n,n,3));sec=12
    k=((t/(2*np.pi)*sec)%1);ks=np.floor(t/(2*np.pi)*sec).astype(int)%4;fx=np.abs(k-.5)*2
    C=np.array([p[0] for p in PAL],float);C2=np.array([p[1] for p in PAL],float)
    pet=(r>.3)&(r<.66)&(fx<np.sqrt(np.clip(1-((r-.48)/.19)**2,0,1))*.86);a[(r<.98)]=[20,40,120];a[pet]=C[ks][pet]*1.15
    k2=((t/(2*np.pi)*24)%1);c=np.hypot((k2-.5)*2*np.pi*.8/24*1.0,(r-.8));bol=c<.088;a[bol]=C2[(np.floor(t/(2*np.pi)*24).astype(int)+1)%4][bol]*1.1
    a[r<.27]=[230,180,70];s=(r<.23*(.62+.38*np.cos(t*8)));a[s]=[255,240,190];a[(r<.08)]=[190,40,30]
    p=[(R.uniform(0,n),R.uniform(0,n)) for _ in range(420)];i,b=voronoi(n,n,p);a*=np.array([R.uniform(.7,1.2) for _ in p])[i][...,None]
    ch=(b<4)|(np.abs(r-.285)<.012)|(np.abs(r-.68)<.014)|((np.abs(c-.095)<.008))|(r>.93)|((fx>.97)&(r>.28)&(r<.7))|(np.abs(fx-np.sqrt(np.clip(1-((r-.48)/.19)**2,0,1))*.86)<.035)&(r>.29)&(r<.67)
    a[ch]=9;a[r>.985]=9;return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def tecido(im,f=.12):
    a=np.asarray(im).astype(float);h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w];a*=(1+f*.5*np.sin(x*1.6)*np.sin(y*1.6)+R.normal(0,f*.35,(h,w)))[...,None];return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def tapete(w=512,h=2560):
    im=Image.new('RGB',(w,h),(20,30,78));d=ImageDraw.Draw(im);o=(206,158,66)
    for e,l,c in ((0,26,(12,18,50)),(26,8,o),(44,3,o),(78,4,o)): d.rectangle((e,e,w-1-e,h-1-e),outline=c,width=l)
    for y in range(96,h-90,34):
        for x in (62,w-62): estrela(d,x,y,11,4,o,.35)
    n=9
    for i in range(n):
        cy=200+i*(h-400)/(n-1);r=88;f=(i-(n-1)/2)/((n-1)/2);d.ellipse((w/2-r-14,cy-r-14,w/2+r+14,cy+r+14),outline=o,width=4);d.ellipse((w/2-r,cy-r,w/2+r,cy+r),fill=(226,196,120))
        if abs(f)>.01: s=np.sign(f)*(1-abs(f))*2*r+np.sign(f)*0; dx=(1-abs(f))*2*r*np.sign(f); d.ellipse((w/2-r+dx-2,cy-r-2,w/2+r+dx+2,cy+r+2),fill=(20,30,78)) if abs(f)<.99 else d.ellipse((w/2-r-1,cy-r-1,w/2+r+1,cy+r+1),fill=(20,30,78))
        d.ellipse((w/2-r,cy-r,w/2+r,cy+r),outline=o,width=5)
        if i<n-1:
            for q in (-1,0,1): estrela(d,w/2+q*52,cy+(h-400)/(n-1)/2,16 if q==0 else 9,4,o,.3)
    return tecido(im)
def estandarte(t,w=384,h=1024):
    c=[(22,38,104),(120,20,26),(16,78,54),(78,30,110)][t];o=(212,166,74);im=Image.new('RGB',(w,h),c);d=ImageDraw.Draw(im);d.rectangle((14,14,w-15,h+40),outline=o,width=9);d.rectangle((32,32,w-33,h+40),outline=o,width=3)
    d.polygon([(33,h*.1),(w-33,h*.1),(w-33,h*.12),(33,h*.12)],fill=o);emblema(d,w/2,h*.42,w*.33,t,o,c)
    for i in range(3): estrela(d,w/2+(i-1)*78,h*.2,20,5,o)
    for i in range(3): estrela(d,w/2+(i-1)*78,h*.68,16,4,o,.3)
    return tecido(im)
def janela(w=256,h=640):# janela acesa vista de fora
    y,x=np.mgrid[0:h,0:w];g=np.exp(-(((x-w*.5)/(w*.5))**2+((y-h*.62)/(h*.5))**2));a=np.stack([255*(.45+.55*g),170*(.32+.68*g),72*(.2+.7*g)],2);a*=R.uniform(.8,1.1,(h//40+1,w//32+1)).repeat(40,0).repeat(32,1)[:h,:w,None]
    gr=((x+y*.8)%44<5)|((x-y*.8)%44<5);a[gr]*=.25;m=(np.abs(x-w/2)<9)|(x<10)|(x>w-11)|(np.abs(y-h*.36)<8)|(y>h-10);a[m]=[14,12,12];return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
if __name__=='__main__':
    for t in range(4): lanceta(t).save(f'out/vitral{t}.png');estandarte(t).save(f'out/est{t}.png')
    rosacea().save('out/rosacea.png');tapete().save('out/tapete.png');janela().save('out/janela.png')
    f=Image.new('RGB',(1900,680))
    for t in range(4): f.paste(Image.open(f'out/vitral{t}.png').resize((160,640)),(t*170,10));f.paste(Image.open(f'out/est{t}.png').resize((180,480)),(700+t*190,10))
    f.paste(Image.open('out/tapete.png').resize((132,660)),(1470,10));f.paste(Image.open('out/rosacea.png').resize((280,280)),(1612,10));f.paste(Image.open('out/janela.png').resize((120,300)),(1650,310));f.save('out/folha.png')
