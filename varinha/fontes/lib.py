import bpy,numpy as np,math,struct,gzip,json,os,time
from math import sin,cos,pi,sqrt,atan2
A=np.array
HERE=os.path.dirname(os.path.abspath(__file__))
class Malha:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.m=[];s.n=0
    def grade(s,P,mat,ori=None,esc=2.0,uv=None,fecha=False):
        """superfície em grade P[i][j]; ori: ('dir',v) | ('out',p) | ('in',p) | ('eixo',p,d)"""
        P=np.asarray(P,float);a,b=P.shape[:2]
        if uv is None:
            du=np.linalg.norm(np.diff(P,axis=1),axis=2);dv=np.linalg.norm(np.diff(P,axis=0),axis=2)
            u=np.zeros((a,b));v=np.zeros((a,b));u[:,1:]=np.cumsum(np.broadcast_to(du.mean(0),(a,b-1)),1);v[1:]=np.cumsum(np.broadcast_to(dv.mean(1)[:,None],(a-1,b)),0)
            o=P[0,0];vert=abs(P[-1,0,1]-P[0,0,1])
            if vert>.05 and P[-1,0,1]>P[0,0,1]: v+=o[1]
            elif vert>.05: v=-v+o[1]
            else: v+=o[0]*.37+o[2]*.61
            u+=o[0]+o[2]
            uv=np.stack([u,v],2)/esc
        uv=np.asarray(uv,float)
        F=[(i*b+j,i*b+j+1,(i+1)*b+j+1,(i+1)*b+j) for i in range(a-1) for j in range(b-1)]
        V=P.reshape(-1,3);FA=A(F);n=np.cross(V[FA[:,2]]-V[FA[:,0]],V[FA[:,3]]-V[FA[:,1]])
        ok=np.linalg.norm(n,axis=1)>1e-9;c=V[FA].mean(1);inv=False
        if ori:
            if ori[0]=='dir': k=n@A(ori[1],float)
            else:
                d=c-A(ori[1],float)
                if ori[0]=='eixo': ax=A(ori[2],float);d=d-np.outer(d@ax,ax)
                k=(n*d).sum(1)*(-1 if ori[0]=='in' else 1)
            inv=k.sum()<0
        FA=FA[ok]
        if inv: FA=FA[:,::-1]
        s.v.append(V);s.uv.append(uv.reshape(-1,2));s.f.append(FA+s.n);s.m+= [mat]*len(FA);s.n+=len(V)
    def quad(s,a,b,c,d,mat,n,esc=2.0,uv=None,sub=(1,1)):
        a,b,c,d=map(lambda q:A(q,float),(a,b,c,d));U=np.linspace(0,1,sub[0]+1);W=np.linspace(0,1,sub[1]+1)
        P=[[a*(1-u)*(1-w)+b*u*(1-w)+c*u*w+d*(1-u)*w for u in U] for w in W]
        if uv=='01': uv=[[(u,w) for u in U] for w in W]
        s.grade(P,mat,('dir',n),esc,uv)
    def caixa(s,x0,x1,y0,y1,z0,z1,mat,esc=2.0,faces='xXyYzZ',topo=None):
        q=s.quad
        if 'x' in faces:q((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0),mat,(-1,0,0),esc)
        if 'X' in faces:q((x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0),mat,(1,0,0),esc)
        if 'z' in faces:q((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),mat,(0,0,-1),esc)
        if 'Z' in faces:q((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),mat,(0,0,1),esc)
        if 'y' in faces:q((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),mat,(0,-1,0),esc)
        if 'Y' in faces:q((x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1),topo or mat,(0,1,0),esc)
    def torno(s,c,perfil,mat,seg=24,esc=2.0,a0=0,a1=2*pi,dentro=False,facetado=False):
        """perfil [(raio,y)] girado em volta do eixo vertical em c"""
        c=A(c,float)
        if facetado:
            for k in range(seg):
                b0=a0+(a1-a0)*k/seg;b1=a0+(a1-a0)*(k+1)/seg
                s.grade([[c+A([r*cos(t),y,r*sin(t)]) for t in (b0,b1)] for r,y in perfil],mat,('in' if dentro else 'eixo',c,(0,1,0)),esc)
            return
        T=np.linspace(a0,a1,seg+1);P=[[c+A([r*cos(t),y,r*sin(t)]) for t in T] for r,y in perfil]
        P=A(P);rm=max(r for r,_ in perfil);n=max(1,round(rm*(a1-a0)/esc));ys=np.concatenate([[0],np.cumsum([math.hypot(perfil[i+1][0]-perfil[i][0],perfil[i+1][1]-perfil[i][1]) for i in range(len(perfil)-1)])])+c[1]+perfil[0][1]
        uv=[[(n*j/seg,y/esc) for j in range(seg+1)] for y in ys]
        s.grade(P,mat,('eixo',c,(0,1,0)),esc,uv)
        if dentro: s.f[-1]=s.f[-1][:,::-1]
    def tubo(s,pts,r,mat,seg=8,esc=1.0,fech=False):
        pts=A(pts,float);n=len(pts);t=np.gradient(pts,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];up=A([0,0,1.]) if abs(t[0][2])<.9 else A([1.,0,0]);R=[]
        for i in range(n):
            a=np.cross(t[i],up);a/=np.linalg.norm(a);b=np.cross(a,t[i]);up=b;rr=r[i] if hasattr(r,'__len__') else r
            R.append([pts[i]+rr*(cos(q)*a+sin(q)*b) for q in np.linspace(0,2*pi,seg+1)])
        P=A(R);s.grade(P,mat,None,esc);V=s.v[-1];F=s.f[-1]-(s.n-len(V));m=len(F)//2;f=F[m];nn=np.cross(V[f[2]]-V[f[0]],V[f[3]]-V[f[1]]);i=f[0]//(seg+1)
        if nn@(V[f].mean(0)-pts[min(i,n-1)])<0: s.f[-1]=s.f[-1][:,::-1]
    def esfera(s,c,r,mat,seg=16,esc=1.0,ey=1.0): s.torno(c,[(max(1e-4,r*sin(t)),-r*ey*cos(t)) for t in np.linspace(0,pi,seg//2+1)],mat,seg,esc)
    # arco ogival: altura em função de x em [-1,1] (0 nas pontas, 1 no topo)
    def objeto(s,nome,mats):
        V=np.concatenate(s.v);U=np.concatenate(s.uv);F=np.concatenate(s.f);V=np.stack([V[:,0],-V[:,2],V[:,1]],1)
        me=bpy.data.meshes.new(nome);me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel())
        me.loops.add(len(F)*4);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(len(F))*4)
        nomes=sorted(set(s.m));
        for q in nomes: me.materials.append(mats[q])
        me.polygons.foreach_set('material_index',[nomes.index(q) for q in s.m]);me.update(calc_edges=True)
        l=me.uv_layers.new(name='uv');l.data.foreach_set('uv',U[F.ravel()].ravel().astype(np.float32))
        me.polygons.foreach_set('use_smooth',[True]*len(F));me.set_sharp_from_angle(angle=math.radians(38));me.validate()
        o=bpy.data.objects.new(nome,me);bpy.context.collection.objects.link(o);o['mats']=nomes;return o
def ogiva(w,h0,k=1.0,n=8):
    """contorno de arco ogival de largura w a partir da altura h0; raio=k*w"""
    R=k*w;cx=R-w/2;top=sqrt(R*R-cx*cx);t1=atan2(top,cx)  # ang no topo medido do centro direito
    esq=[(cx-R*cos(t),h0+R*sin(t)) for t in np.linspace(0,atan2(top,cx),n+1)]
    return esq+[(-x,y) for x,y in esq[-2::-1]]
def alt_ogiva(x,w,h0,k=1.0):
    R=k*w;cx=R-w/2;x=min(abs(x),w/2);return h0+sqrt(max(0,R*R-(cx+x)**2))
def parede_arcos(m,org,ux,comp,y0,y1,vaos,esp,mat,mat_vao=None,esc=2.0,n=8,frente=True,tras=True,normal=None,jamba=True):
    """parede plana com vãos ogivais. org ponto base, ux direção; vaos=[(centro,largura,peitoril,h0,k)]; normal: lado da frente; esp p/ trás"""
    org=A(org,float);ux=A(ux,float);nn=A(normal,float);P=lambda u,y,d=0:org+ux*u+A([0,y,0])-nn*d
    vaos=sorted(vaos);
    for d,sn,liga in ((0,1,frente),(esp,-1,tras)):
        if not liga: continue
        x=0
        for c,w,p,h0,k in vaos+[(None,)*5]:
            fim=comp if c is None else c-w/2
            if fim-x>1e-4: m.quad(P(x,y0,d),P(fim,y0,d),P(fim,y1,d),P(x,y1,d),mat,nn*sn,esc)
            if c is None: break
            if p>y0+1e-4: m.quad(P(c-w/2,y0,d),P(c+w/2,y0,d),P(c+w/2,p,d),P(c-w/2,p,d),mat,nn*sn,esc)
            o=ogiva(w,h0,k,n);L=[[P(c+q[0],q[1],d) for q in o],[P(c+q[0],y1,d) for q in o]]
            uv=[[((org@ux+c+q[0])/esc,q[1]/esc) for q in o],[((org@ux+c+q[0])/esc,y1/esc) for q in o]];m.grade(L,mat,('dir',nn*sn),esc,uv);x=c+w/2
    for c,w,p,h0,k in (vaos if jamba else []):
        o=ogiva(w,h0,k,n);cont=[(-w/2,p)]+o+[(w/2,p)]
        m.grade([[P(c+q[0],q[1],0) for q in cont],[P(c+q[0],q[1],esp) for q in cont]],mat_vao or mat,('in',P(c,(p+h0)/2,esp/2)),esc)
        if p>y0+1e-4: m.quad(P(c-w/2,p,0),P(c+w/2,p,0),P(c+w/2,p,esp),P(c-w/2,p,esp),mat_vao or mat,(0,1,0),esc)
def mat_img(nome,tex=None,tint=(1,1,1),rug=.8,cor=None):
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=1;b.inputs['Specular IOR Level'].default_value=0
    if tex:
        i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(tex);u=nt.nodes.new('ShaderNodeUVMap');u.uv_map='uv';nt.links.new(u.outputs[0],i.inputs[0])
        x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*tint,1);nt.links.new(i.outputs[0],x.inputs[6]);nt.links.new(x.outputs[2],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*(cor or tint),1)
    return m
def mat_vidro(nome,tex,forca=1.0,emite=0):
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');t=nt.nodes.new('ShaderNodeBsdfTransparent');i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(tex);u=nt.nodes.new('ShaderNodeUVMap');u.uv_map='uv'
    nt.links.new(u.outputs[0],i.inputs[0]);nt.links.new(i.outputs[0],t.inputs[0]);nt.links.new(t.outputs[0],o.inputs[0]);return m
def mat_emite(nome,cor,f,tex=None):
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*cor,1);e.inputs[1].default_value=f
    if tex: i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(tex);u=nt.nodes.new('ShaderNodeUVMap');u.uv_map='uv';nt.links.new(u.outputs[0],i.inputs[0]);nt.links.new(i.outputs[0],e.inputs[0])
    nt.links.new(e.outputs[0],o.inputs[0]);return m
def luz(p,cor,W,r=.08):
    l=bpy.data.lights.new('l','POINT');l.color=cor;l.energy=W;l.shadow_soft_size=r;o=bpy.data.objects.new('l',l);o.location=(p[0],-p[2],p[1]);bpy.context.collection.objects.link(o);return o
def sol(d,cor,f,ang=.6):
    import mathutils
    l=bpy.data.lights.new('sol','SUN');l.color=cor;l.energy=f;l.angle=math.radians(ang);o=bpy.data.objects.new('sol',l);v=mathutils.Vector((d[0],-d[2],d[1]));o.rotation_euler=v.to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o)
def ceu(cor,f):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*cor,1);b.inputs[1].default_value=f
def zera():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_light_tree=True;s.cycles.max_bounces=6;s.cycles.diffuse_bounces=5;s.cycles.transparent_max_bounces=8;s.cycles.sample_clamp_indirect=6;s.view_settings.view_transform='Raw'
def uv_luz(objs,margem=.0012,densidade=None):
    """segundo canal de UV; densidade {material:fator} aumenta a resolução de certas partes"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True);l=o.data.uv_layers.new(name='luz');o.data.uv_layers.active=l
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=0,area_weight=0,correct_aspect=False,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=margem,shape_method='AABB');bpy.ops.object.mode_set(mode='OBJECT')
def assar(objs,nome,res,spp,maxv=8.0):
    s=bpy.context.scene;s.cycles.samples=spp;img=bpy.data.images.new(nome,res,res,alpha=False,float_buffer=True);img.colorspace_settings.name='Non-Color'
    for o in objs:
        for m in o.data.materials:
            nt=m.node_tree;n=nt.nodes.get('ALVO') or nt.nodes.new('ShaderNodeTexImage');n.name='ALVO';n.image=img;nt.nodes.active=n
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];t=time.time();s.render.bake.margin=6;s.render.bake.margin_type='EXTEND'
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},use_clear=True,margin=6);print('assado',nome,round(time.time()-t),'s',flush=True)
    a=np.empty(res*res*4,np.float32);img.pixels.foreach_get(a);a=a.reshape(res,res,4)[...,:3];np.save(f'{HERE}/out/{nome}_cru.npy',a)
    a=limpar(a,res,nome);grava_luz(a,nome,maxv);return a
def limpar(a,res,nome):
    """tira o ruído com o OpenImageDenoise do compositor"""
    s=bpy.context.scene;s.use_nodes=True;nt=s.node_tree;nt.nodes.clear();i=bpy.data.images.new('r',res,res,float_buffer=True);i.colorspace_settings.name='Non-Color';b=np.ones((res,res,4),np.float32);b[...,:3]=a;i.pixels.foreach_set(b.ravel());i.update()
    n=nt.nodes.new('CompositorNodeImage');n.image=i;d=nt.nodes.new('CompositorNodeDenoise');d.use_hdr=True;c=nt.nodes.new('CompositorNodeComposite');nt.links.new(n.outputs[0],d.inputs[0]);nt.links.new(d.outputs[0],c.inputs[0])
    s.render.resolution_x=s.render.resolution_y=res;s.render.resolution_percentage=100;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='32';s.render.filepath=f'{HERE}/out/{nome}.exr';s.camera=s.camera or cam();bpy.ops.render.render(write_still=True)
    k=bpy.data.images.load(s.render.filepath);k.colorspace_settings.name='Non-Color';o=np.empty(res*res*4,np.float32);k.pixels.foreach_get(o);s.use_nodes=False;return o.reshape(res,res,4)[...,:3]
def cam():
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));bpy.context.collection.objects.link(c);return c
def grava_luz(a,nome,maxv):
    from PIL import Image
    q=np.sqrt(np.clip(a/maxv,0,1));q=q*255+np.random.default_rng(1).uniform(-.5,.5,q.shape);Image.fromarray(np.clip(q+.5,0,255).astype(np.uint8)[::-1]).save(f'{HERE}/out/{nome}.webp',quality=88,method=5)
def exporta(objs,arq,extra,celula=None):
    """binário compacto: por material (e célula), pos uint16, normal int8, uv float16, uv de luz uint16, índices"""
    partes=[];blob=bytearray()
    for o in objs:
        me=o.data;me.calc_loop_triangles();nl=len(me.loops);lt=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',lt);mi=np.empty(len(me.loop_triangles),np.int32);me.loop_triangles.foreach_get('material_index',mi);lt=lt.reshape(-1,3)
        vi=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',vi);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);P=co.reshape(-1,3)[vi];P=np.stack([P[:,0],P[:,2],-P[:,1]],1)
        nr=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',nr);N=nr.reshape(-1,3);N=np.stack([N[:,0],N[:,2],-N[:,1]],1)
        def camada(n):
            l=me.uv_layers.get(n)
            if not l:return np.zeros((nl,2),np.float32)
            u=np.empty(nl*2,np.float32);l.data.foreach_get('uv',u);return u.reshape(-1,2)
        U=camada('uv');L=camada('luz');nomes=list(o['mats']);cen=P[lt].mean(1);cel=np.zeros(len(lt),int) if not celula else (np.floor(cen[:,0]/celula).astype(int)*1000+np.floor(cen[:,2]/celula).astype(int))
        for m in range(len(nomes)):
            for c in np.unique(cel[mi==m]):
                t=lt[(mi==m)&(cel==c)].ravel();p0=P[t].min(0);tam=np.maximum(P[t].max(0)-p0,1e-3);u0=np.floor(U[t].min(0))
                D=np.zeros(len(t),dtype=[('p','<u2',4),('n','i1',4),('u','<f2',2),('l','<u2',2)]);D['p'][:,:3]=np.round((P[t]-p0)/tam*65535);D['n'][:,:3]=np.round(N[t]*127);D['u']=U[t]-u0;D['l']=np.round(np.clip(L[t],0,1)*65535)
                un,ix=np.unique(D,return_inverse=True);ix=ix.ravel().astype('<u4');ini=len(blob);blob+=un.tobytes();i0=len(blob);blob+=ix.tobytes()
                partes.append(dict(mat=nomes[m],obj=o.name,luz=o.get('luz',''),v=len(un),vo=ini,i=len(ix),io=i0,p=[round(float(q),4) for q in p0],s=[round(float(q),5) for q in tam]))
    cab=json.dumps(dict(partes=partes,**extra)).encode();cab+=b' '*((4-len(cab)%4)%4);d=struct.pack('<I',len(cab))+cab+bytes(blob);gz=gzip.compress(d,9);open(f'{HERE}/out/{arq}','wb').write(gz);print(arq,len(gz)//1024,'KB',sum(p['v'] for p in partes),'verts',sum(p['i'] for p in partes)//3,'tris',len(partes),'partes',flush=True)
