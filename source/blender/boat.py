# our wooden boat, seen from the inside. boat.py look  -> one test picture;  boat.py bake -> light and paint into one picture for the web page
import sys; MODE=sys.argv[1]; SIZE=int(sys.argv[2]) if len(sys.argv)>2 else 2048; SPPB=int(sys.argv[3]) if len(sys.argv)>3 else 40
sys.argv=['river.py','64','64','1','/tmp/x.png']; src=open('river.py').read()
exec(src[:src.index("# banks: low walkway")]); exec(src[src.index("# ---------- pale sky"):src.index("c=bpy.data.cameras.new('c')")])
import struct,os,json,base64,bmesh
s.cycles.max_bounces=9; s.cycles.diffuse_bounces=8
def half(t): return .80*(1-t**2.7)**.72+.012
def sheer(t): return .50+.30*t**2.4
def keel(t): return -.12+.52*max(0,t-.72)**1.6/.28**1.6*.9
Y0,Y1=-.6,3.75; T_=lambda y:(y-Y0)/(Y1-Y0)
def sec(t,a,off=0.): # a point on the inner side: a goes 0 at the keel to 1 at the top
    h=max(.005,half(t)-.030-off); zt=sheer(t); zk=keel(t)+.030+off; return h*(1-(1-a)**2.4),zk+(zt-zk)*a**2.6
# ---- old paint on wood: paint thins where feet and water touch it, dirt stays in the low places
def paint(name,wd,pc,ax,chip=.56,low=None,dirt=.55):
    m=M(name,wd,.62); wd=np.array(wd); pc=np.array(pc); grain=noi(m,pos(m,ax),3.4,10,.72); w=rmp(m,grain,[(.28,tuple(wd*.42)),(.5,tuple(wd)),(.74,tuple(np.minimum(1,wd*1.45)))]); p=rmp(m,noi(m,pos(m,(2.,1.1,2.)),2.4,9,.7),[(.30,tuple(pc*.66)),(.52,tuple(pc)),(.76,tuple(np.minimum(1,pc*1.22+.015)))])
    a=noi(m,pos(m,tuple(k*.8 for k in ax)),2.1,11,.74)
    if low is not None: # more bare wood near the floor
        z=nd(m,'ShaderNodeSeparateXYZ'); lk(m,pos(m),z.inputs[0]); r1=nd(m,'ShaderNodeMapRange'); r1.inputs['From Min'].default_value=low[0]; r1.inputs['From Max'].default_value=low[1]; r1.inputs['To Min'].default_value=.16; r1.inputs['To Max'].default_value=0; lk(m,z.outputs[2],r1.inputs['Value']); ad=nd(m,'ShaderNodeMath',operation='ADD'); lk(m,a,ad.inputs[0]); lk(m,r1.outputs[0],ad.inputs[1]); a=ad.outputs[0]
    f=rmp(m,a,[(chip,(0,0,0)),(chip+.022,(1,1,1))]); n=nd(m,'ShaderNodeMix',data_type='RGBA'); lk(m,f,n.inputs[0]); lk(m,p,n.inputs[6]); lk(m,w,n.inputs[7]); g=n.outputs[2]
    ao=nd(m,'ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.05; ao.samples=8; g=mul(m,g,rmp(m,ao.outputs['AO'],[(.30,(dirt*.62,dirt*.56,dirt*.48)),(.85,(1,1,1))])); g=mul(m,g,rmp(m,noi(m,pos(m,(1.3,1.3,1.3)),1.7,8,.7),[(.34,(.66,.63,.58)),(.56,(1,1,1))]),.8)
    lk(m,g,bs(m).inputs['Base Color']); b1=bmp(m,grain,.55,.004); b2=bmp(m,f,.5,.0016); lk(m,b1.outputs[0],b2.inputs['Normal']); lk(m,b2.outputs[0],bs(m).inputs['Normal']); return m
Lx=(16,1.1,16); Cx=(1.1,16,16)
SIDE=[paint('side%d'%i,(.25,.19,.135),c,Lx,.555,(.02,.30)) for i,c in enumerate(((.135,.300,.325),(.150,.315,.330),(.125,.280,.310)))]
RIB=paint('rib',(.27,.205,.145),(.145,.300,.320),(7,7,7),.50,(.02,.34)); FLO=[paint('floor%d'%i,c,tuple(np.array(c)*.8),Lx,.40) for i,c in enumerate(((.30,.235,.17),(.255,.20,.145),(.33,.265,.195)))]
CAP=paint('cap',(.27,.205,.145),(.50,.495,.455),(12,2.2,12),.585); DEC=[paint('deck%d'%i,c,tuple(np.array(c)*.85),Cx,.42) for i,c in enumerate(((.32,.25,.18),(.275,.215,.155),(.35,.28,.205)))]; SEAT=paint('seat',(.33,.255,.18),(.50,.495,.455),Cx,.515); OAR=paint('oar',(.40,.31,.21),(.38,.30,.205),(22,1.2,22),.5); BLADE=paint('blade',(.38,.30,.21),(.50,.495,.455),(16,1.4,16),.57)
ROP=M('rop',(.40,.345,.25),.95); lk(ROP,rmp(ROP,noi(ROP,pos(ROP,(1,1,1)),55,6,.7),[(.35,(.24,.20,.14)),(.65,(.46,.40,.30))]),bs(ROP).inputs['Base Color']); TIN=M('tin',(.42,.43,.43),.45,.7)
OB=[]; KIND={}
def add(o,k,bev=0.): OB.append(o); KIND[o.name]=k; (lambda d:(setattr(d,'width',bev),setattr(d,'segments',2),setattr(d,'limit_method','ANGLE')))(o.modifiers.new('b','BEVEL')) if bev else None; return o
# ---- planks of the side: each one lies a little over the next
NS=8; cut=[0,.30,.46,.58,.68,.775,.86,.935,1.0]; nu=64
for sx in(-1,1):
    for k in range(NS):
        v=[];f=[]; q=[(cut[k]-.004,.0),(cut[k]+.004,.013)]+[(cut[k]+(cut[k+1]-cut[k])*u,.013*(1-u)+.001) for u in(.25,.5,.75,1.)]; m=len(q)
        for i in range(nu):
            t=i/(nu-1)*.995; y=Y0+(Y1-Y0)*t
            for a,o in q: x,z=sec(t,min(1,max(0,a)),o); v.append((sx*x,y,z))
        for i in range(nu-1):
            for j in range(m-1): p=i*m+j; f.append((p,p+1,p+m+1,p+m) if sx<0 else (p,p+m,p+m+1,p+1))
        add(mk('side',v,f,SIDE[(k*2+(sx>0))%3],True),0)
def sweep(b,P,w,h,up): # one smooth bar along a curved line
    P=np.array(P,float); D=np.gradient(P,axis=0); k=len(b.v); n=len(P)
    for p,d in zip(P,D): d=d/np.linalg.norm(d); u=np.cross(d,up); u/=np.linalg.norm(u); v=np.cross(u,d); b.v+=[tuple(p+u*i*w/2+v*j*h/2) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
    b.f+=[(k+i*4+j,k+i*4+(j+1)%4,k+i*4+4+(j+1)%4,k+i*4+4+j) for i in range(n-1) for j in range(4)]+[(k,k+3,k+2,k+1),tuple(k+(n-1)*4+j for j in range(4))]
# ---- ribs, close together like on a real boat
g=Bin()
for y in np.arange(.02,3.0,.265):
    t=T_(y)
    for sx in(-1,1):
        P=[(sx*x,y+.004*math.sin(9*y+sx),z) for x,z in(sec(t,a,.021) for a in np.linspace(.02,.985,26))]; sweep(g,P,.030,.036,(0,1,0))
add(g.out('ribs',RIB),0,.005)
# long strips that hold the seat, and the inner rail
g=Bin()
for sx in(-1,1):
    for a,w,h,e in((.955,.030,.055,.93),(.80,.026,.05,.78)):
        P=[(sx*x,Y0+(Y1-Y0)*t,z) for t in np.linspace(0,e,70) for x,z in(sec(t,a,.050 if a>.9 else .046),)]; sweep(g,P,w,h,(0,0,1))
add(g.out('strips',RIB),0,.005)
# ---- floor boards with gaps, nailed on the ribs
def reach(x,z): # how far a board can go before it meets the side
    for y in np.arange(2.95,0,-.01):
        t=T_(y); a=((z-keel(t)-.03)/max(.01,sheer(t)-keel(t)-.03)); 
        if a>0 and (half(t)-.075)*(1-(1-min(1,a**(1/2.6)))**2.4)>abs(x)+.075: return y
    return 0
for i in range(7):
    x=-.48+i*.16; y1=min(2.92,reach(x,.045)); g=Bin(); g.box((x+.002*((i*7)%3-1),(y1-.5)/2,.040+.002*((i*5)%3)),(.146,y1+.5,.022)); add(g.out('floor',FLO[(i*2+1)%3]),1,.0035)
g=Bin(); [g.box((0,y,.012),(1.0*half(T_(y))*1.25,.045,.03)) for y in np.arange(.4,2.8,.53)]; add(g.out('bearers',FLO[1]),2,.003)
# ---- the seat across, with knees
yb=1.93; 
for k,(dy,w) in enumerate(((-.085,.158),(.083,.158))):
    y=yb+dy; W=2*(sec(T_(y),.84,.012)[0]); g=Bin(); g.box((0,y,.405+.0015*k),(W,w,.030)); add(g.out('seat',SEAT),2,.006)
g=Bin(); g.box((0,yb,.372),(1.2,.05,.035)); g.bar((0,yb,.05),(0,yb,.38),.05,.05)
for sx in(-1,1):
    X=sec(T_(yb+.05),.93,.03)[0]; g.bar((sx*(X-.02),yb+.17,.50),(sx*(X-.16),yb+.17,.425),.035,.03)
add(g.out('knees',RIB),2,.004)
# ---- front deck: planks across, and the beam under it
Yd=2.82; n=9; ys=np.linspace(Yd,3.66,n+1)
for i in range(n):
    y0,y1=ys[i],ys[i+1]-.007; a,c=sec(T_(y0),.985,.0)[0]-.012,sec(T_(y1),.985,.0)[0]-.012; z0,z1=sheer(T_(y0))-.032,sheer(T_(y1))-.032; h=.024
    v=[(-a,y0,z0),(a,y0,z0),(c,y1,z1),(-c,y1,z1),(-a,y0,z0-h),(a,y0,z0-h),(c,y1,z1-h),(-c,y1,z1-h)]; add(mk('deck',v,[(0,1,2,3),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3),(7,6,5,4)],DEC[(i*2)%3]),2,.004)
g=Bin(); a=sec(T_(Yd+.02),.97)[0]-.02; z=sheer(T_(Yd))-.092; P=[(x,Yd+.022,z+.022*(1-(x/a)**2)) for x in np.linspace(-a,a,13)]; sweep(g,P,.036,.075,(0,0,1)); add(g.out('beam',SEAT),2,.005)
# ---- top rail
for sx in(-1,1):
    v=[];f=[]; prof=[(-.050,-.006),(-.050,.014),(-.042,.024),(-.010,.029),(.022,.024),(.031,.014),(.031,-.012)]; m=len(prof); L=np.linspace(0,1,90)
    for t in L:
        y=Y0+(Y1-Y0)*t; h=half(t)
        for dx,dz in prof: v.append((sx*max(.004 if dx<0 else 0,h+dx),y,sheer(t)+dz))
    for i in range(89):
        for j in range(m-1): p=i*m+j; f.append((p,p+1,p+m+1,p+m) if sx>0 else (p,p+m,p+m+1,p+1))
    add(mk('cap',v,f,CAP,True),1)
g=Bin(); g.box((0,3.70,.800),(.082,.11,.24)); add(g.out('stem',CAP),1,.012); g=Bin(); g.cyl((-.02,3.24),.034,.60,.815,24,.032); g.cyl((-.02,3.24),.047,.815,.842,24,.044); add(g.out('post',CAP),1,.005)
def tube(P,ra,m,name,k,res=3):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=ra; c.bevel_resolution=res; sp=c.splines.new('POLY'); sp.points.add(len(P)-1)
    for q,p in zip(sp.points,P): q.co=(*map(float,p),1)
    c.materials.append(m); o=bpy.data.objects.new(name,c); col.objects.link(o); OB.append(o); KIND[o.name]=k; return o
zd=lambda y:sheer(T_(y))-.032
r=np.random.default_rng(3); cx,cy=.235,3.05
P=[]; 
for k in range(150): a=k*.30; q=.088+.012*math.sin(k*.11)+.010*(k//42)*.6; yy=cy+q*.92*math.sin(a); P.append((cx+q*math.cos(a),yy,zd(yy)+.010+.0165*(k/21.)*.62+.002*math.sin(k*1.7)))
P+=[(cx-.12,cy+.05,zd(cy)+.020),(.06,3.13,zd(3.13)+.012),(.035,3.20,.70),(.02,3.235,.72)]; tube(P,.0088,ROP,'rope',3); tube([(-.02+.042*math.cos(a),3.24+.042*math.sin(a),.700+.0165*a/6.283) for a in np.linspace(0,22,110)],.0083,ROP,'rope',3)
# ---- the oar: round handle, a blade with a soft shape, lying on the seat and the deck
A=np.array([.52,-.5,.452]); B=np.array([.30,2.36,.590]); tube([A+(B-A)*t for t in np.linspace(0,1,12)],.0205,OAR,'oar',1,5); d=(B-A)/np.linalg.norm(B-A); u=np.cross(d,(0,0,1)); u/=np.linalg.norm(u); w=np.cross(u,d); v=[];f=[]; nl,nw=22,12
for sd in(1,-1):
    for i in range(nl+1):
        q=i/nl; W=.020+.062*min(1,q*2.6)**.8*(1-.10*q); W*=1 if q<.93 else math.sqrt(max(0.,1-((q-.93)/.075)**2)); th=.0195*(1-q)**1.7+.0045
        for j in range(nw+1): e=j/nw*2-1; v.append(tuple(B+d*(q*.64-.05)+u*W*e+w*(sd*th*(1-e*e)**.5+.012*math.sin(q*2.6))))
for sd in(0,1):
    for i in range(nl):
        for j in range(nw): p=sd*(nl+1)*(nw+1)+i*(nw+1)+j; q_=(p,p+1,p+nw+2,p+nw+1); f.append(q_ if sd==0 else q_[::-1])
add(mk('blade',v,f,BLADE,True),1)
# a small tin for throwing water out
c=B0=None; g=Bin(); n=28; zt=.052; q=[(.062,zt),(.070,zt+.115),(.0725,zt+.117),(.066,zt+.115),(.058,zt+.006),(.0,zt+.006)]; v=[(-.24+a*math.cos(x),2.50+a*math.sin(x),z) for a,z in q for x in np.linspace(0,2*math.pi,n,endpoint=False)]; f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(5) for i in range(n)]; add(mk('tin',v,f,TIN,True),4)
for o in OB:
    bpy.context.view_layer.objects.active=o; [x.select_set(False) for x in bpy.data.objects]; o.select_set(True); bpy.ops.object.convert(target='MESH')
    if o.name.split('.')[0]!='side': bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if o.name.split('.')[0] not in('cap','tin') or 1 else None; bm.to_mesh(o.data); bm.free()
bg.inputs[1].default_value=1.6
for o in OB: # the planks must look to the inside
    if o.name.split('.')[0]=='side':
        q=o.data.polygons[len(o.data.polygons)//3]
        if q.normal.x*q.center.x>0: o.data.flip_normals()
if MODE=='look':
    c=bpy.data.cameras.new('c'); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=24; co_=bpy.data.objects.new('c',c); co_.location=(0,0,1.42); co_.rotation_euler=(math.radians(92),0,0); col.objects.link(co_); s.camera=co_; mk('w',[(-9,-3,0),(9,-3,0),(9,60,0),(-9,60,0)],[(0,1,2,3)],M('ww',(.06,.09,.09),.3)); s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'
    # cut the water out of the boat
    bpy.data.objects['w'].location.z=-.2; s.render.resolution_x=585; s.render.resolution_y=1170; s.cycles.samples=24; s.render.filepath='/tmp/look.png'; bpy.ops.render.render(write_still=True); sys.exit()
# ---- faces that nobody can see are taken away, so the picture has more room
for o in OB:
    n=o.name.split('.')[0]
    if n in('floor','bearers','seat','deck'): bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[q for q in bm.faces if q.normal.z<-.6],context='FACES'); bm.to_mesh(o.data); bm.free()
    a=o.data.attributes.new('kind','FLOAT','FACE'); a.data.foreach_set('value',[float(KIND[o.name])]*len(a.data))
[x.select_set(x in OB) for x in bpy.data.objects]; bpy.context.view_layer.objects.active=OB[0]; bpy.ops.object.join(); B=bpy.context.view_layer.objects.active; print('triangles',sum(len(p.vertices)-2 for p in B.data.polygons))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0012,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
# near the eye more picture, far behind the eye less
mk('w',[(-9,-9,0),(9,-9,0),(9,30,0),(-9,30,0)],[(0,1,2,3)],M('ww',(.05,.08,.08),.4)).location.z=-.2; import time
def bake(name,size,spp,flt,dn): # colour and light apart: the colour stays sharp, the light stays smooth
    im=bpy.data.images.new(name,size,size,float_buffer=True); im.colorspace_settings.name='Non-Color'
    for m in B.data.materials:
        n=m.node_tree.nodes.get('BK') or m.node_tree.nodes.new('ShaderNodeTexImage'); n.name='BK'; n.image=im; m.node_tree.nodes.active=n
    s.cycles.samples=spp; s.cycles.use_denoising=dn; s.render.bake.margin=6 if size>1500 else 4; t0=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter=flt); a=np.empty(size*size*4,np.float32); im.pixels.foreach_get(a); print(name,round(time.time()-t0),'s',flush=True); return a.reshape(size,size,4)[::-1,:,:3]
bpy.context.view_layer.objects.active=B; [x.select_set(x is B) for x in bpy.data.objects]
import cv2
AL=bake('colour',SIZE,12,{'COLOR'},False); LI=bake('light',SIZE//2,SPPB,{'DIRECT','INDIRECT'},True); print('light mean',LI.mean(),'colour mean',AL.mean())
C=AL*np.maximum(0,cv2.resize(LI,(SIZE,SIZE),interpolation=cv2.INTER_CUBIC)); C=np.clip(C,0,1)**(1/2.2); cv2.imwrite('/home/claude/river/boat.png',(C[:,:,::-1]*255+.5).astype(np.uint8))
me=B.data; me.calc_loop_triangles(); L=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',L); V=np.empty(len(L),int); me.loop_triangles.foreach_get('vertices',V); F=np.empty(len(me.loop_triangles),int); me.loop_triangles.foreach_get('polygon_index',F); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); kd=np.empty(len(me.polygons),np.float32); me.attributes['kind'].data.foreach_get('value',kd); Mx=np.array(B.matrix_world); co=co.reshape(-1,3)@Mx[:3,:3].T+Mx[:3,3]; p=co[V]; u=uv.reshape(-1,2)[L]; lo,hi=p.min(0),p.max(0)
rec=np.zeros(len(p),dtype=[('p','<u2',3),('u','<u2',3)]); rec['p']=np.round((p-lo)/(hi-lo)*65535); rec['u'][:,:2]=np.round(np.clip(u,0,1)*65535); rec['u'][:,2]=np.repeat(np.round(kd[F]/8*65535),3); un,inv=np.unique(rec,return_inverse=True); b=struct.pack('<II6f',len(un),len(inv),*map(float,lo),*map(float,hi))+un.tobytes()+inv.astype('<u4').tobytes(); json.dump([base64.b64encode(b).decode()],open('web/dist/boat.json','w')); print('boat',len(un),len(inv)//3,len(b)//1024,'KB')
