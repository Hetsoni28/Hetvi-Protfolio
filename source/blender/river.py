import bpy, math, sys, numpy as np
from mathutils import Vector
W,H,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); OUT=sys.argv[4]; r=np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; col=s.collection
s.render.engine='CYCLES'; s.cycles.samples=SPP; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.render.resolution_x=W; s.render.resolution_y=H; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'
CAM=(0,0,1.42); FOG=(.565,.625,.655)
# ---------- materials
def M(name,c,rough=.8,metal=0.,spec=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec; return m
def nd(m,t,**k):
    n=m.node_tree.nodes.new(t); [setattr(n,a,v) for a,v in k.items()]; return n
def lk(m,a,b): m.node_tree.links.new(a,b)
def bs(m): return m.node_tree.nodes['Principled BSDF']
def co(m,sc=(1,1,1),gen='Object'): c=nd(m,'ShaderNodeTexCoord'); p=nd(m,'ShaderNodeMapping'); p.inputs['Scale'].default_value=sc; lk(m,c.outputs[gen],p.inputs[0]); return p.outputs[0]
def pos(m,sc=(1,1,1)): c=nd(m,'ShaderNodeNewGeometry'); p=nd(m,'ShaderNodeMapping'); p.inputs['Scale'].default_value=sc; lk(m,c.outputs['Position'],p.inputs[0]); return p.outputs[0]
def noi(m,v,sc,d=6,ro=.6): n=nd(m,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=ro; lk(m,v,n.inputs['Vector']); return n.outputs[0]
def rmp(m,f,st):
    n=nd(m,'ShaderNodeValToRGB'); e=n.color_ramp.elements
    while len(e)<len(st): e.new(.5)
    for q,(p,c) in zip(e,st): q.position=p; q.color=(*c,1)
    lk(m,f,n.inputs[0]); return n.outputs[0]
def mul(m,a,b,k=1.): n=nd(m,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); n.inputs[0].default_value=k; lk(m,a,n.inputs[6]); lk(m,b,n.inputs[7]); return n.outputs[2]
def bmp(m,f,st,d): n=nd(m,'ShaderNodeBump'); n.inputs['Strength'].default_value=st; n.inputs['Distance'].default_value=d; lk(m,f,n.inputs['Height']); return n
def aged(name,c,rough=.9,sc=.25,streak=True):
    m=M(name,c,rough); c=np.array(c); a=rmp(m,noi(m,pos(m),sc,9,.68),[(.32,tuple(c*.62)),(.55,tuple(c)),(.78,tuple(np.minimum(1,c*1.18)))])
    if streak: a=mul(m,a,rmp(m,noi(m,pos(m,(1.2,1.2,.05)),1.,6,.65),[(.45,(1,1,1)),(.70,(.45,.44,.43))]),.75)
    lk(m,a,bs(m).inputs['Base Color']); return m
CONC=aged('concrete',(.30,.295,.28)); CONC2=aged('concrete2',(.36,.35,.33),sc=.4); STEEL=aged('steel',(.115,.125,.13),.6,.8); ST2=aged('stonepier',(.25,.24,.215),.95,.5); RAIL=M('rail',(.10,.11,.115),.5,.3)
def facade(name,c,w,h):
    m=M(name,c,.85); g=nd(m,'ShaderNodeNewGeometry'); x=nd(m,'ShaderNodeSeparateXYZ'); lk(m,g.outputs['Position'],x.inputs[0]); a=nd(m,'ShaderNodeMath',operation='ADD'); lk(m,x.outputs[0],a.inputs[0]); lk(m,x.outputs[1],a.inputs[1]); cb=nd(m,'ShaderNodeCombineXYZ'); lk(m,a.outputs[0],cb.inputs[0]); lk(m,x.outputs[2],cb.inputs[1])
    b=nd(m,'ShaderNodeTexBrick'); b.offset=0; lk(m,cb.outputs[0],b.inputs['Vector']); b.inputs['Color1'].default_value=(.045,.055,.065,1); b.inputs['Color2'].default_value=(.10,.115,.125,1); b.inputs['Mortar'].default_value=(*c,1); b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=w; b.inputs['Row Height'].default_value=h; b.inputs['Mortar Size'].default_value=.75; b.inputs['Mortar Smooth'].default_value=0
    lk(m,mul(m,b.outputs[0],rmp(m,noi(m,pos(m),.12,7,.65),[(.35,(.62,.61,.6)),(.6,(1,1,1))]),.8),bs(m).inputs['Base Color']); return m
FAC=[facade('f%d'%i,c,w,3.1) for i,(c,w) in enumerate((((.40,.385,.35),3.4),((.33,.335,.33),2.9),((.42,.34,.275),3.8),((.46,.455,.43),3.1),((.27,.29,.30),2.6)))]
LEAF=M('leaf',(.060,.115,.030),.75); BARK=M('bark',(.09,.07,.055),.95)
WAT=M('water',(.026,.058,.050),.05); bs(WAT).inputs['IOR'].default_value=1.33
a1=bmp(WAT,noi(WAT,pos(WAT,(1.,.45,1)),.55,4,.5),.30,.10); a2=bmp(WAT,noi(WAT,pos(WAT,(1.,.55,1)),2.6,4,.55),.22,.022); lk(WAT,a1.outputs[0],a2.inputs['Normal']); a3=bmp(WAT,noi(WAT,pos(WAT,(.35,.10,1)),.16,3,.5),.35,.30); lk(WAT,a3.outputs[0],a1.inputs['Normal']); lk(WAT,a2.outputs[0],bs(WAT).inputs['Normal'])
# old painted boat wood
def wood(name,c,paint=None,ax=(9,1.0,9)):
    m=M(name,c,.7); c=np.array(c); g=rmp(m,noi(m,pos(m,ax),2.2,9,.7),[(.30,tuple(c*.45)),(.52,tuple(c)),(.75,tuple(np.minimum(1,c*1.35)))])
    if paint is not None:
        p=np.array(paint); pc=rmp(m,noi(m,pos(m,(3,1.2,3)),2.,8,.65),[(.35,tuple(p*.7)),(.65,tuple(p*1.12))]); f=rmp(m,noi(m,pos(m,(6,2.2,6)),2.6,10,.72),[(.545,(0,0,0)),(.575,(1,1,1))]); n=nd(m,'ShaderNodeMix',data_type='RGBA'); lk(m,f,n.inputs[0]); lk(m,pc,n.inputs[6]); lk(m,g,n.inputs[7]); g=n.outputs[2]
    lk(m,g,bs(m).inputs['Base Color']); lk(m,bmp(m,noi(m,pos(m,ax),5,8,.7),.5,.006).outputs[0],bs(m).inputs['Normal']); return m
WD=wood('plank',(.21,.165,.12)); HULL=wood('hull',(.23,.18,.13),(.050,.170,.245)); GUN=wood('gun',(.24,.185,.13),(.42,.415,.38)); ROPE=M('rope',(.34,.29,.20),.95); lk(ROPE,bmp(ROPE,noi(ROPE,co(ROPE,(1,1,1)),160,3),.8,.004).outputs[0],bs(ROPE).inputs['Normal'])
# ---------- shapes
def mk(name,v,f,m,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,q)) for q in v],[],[tuple(map(int,q)) for q in f]); me.validate(); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); col.objects.link(o); return o
class Bin: # many boxes and bars in one mesh
    def __init__(s): s.v=[];s.f=[]
    def box(s,c,z):
        k=len(s.v); x,y,w=c; a,b,h=z
        s.v+=[(x+i*a/2,y+j*b/2,w+l*h/2) for i in(-1,1) for j in(-1,1) for l in(-1,1)]; s.f+=[(k+a_,k+b_,k+c_,k+d_) for a_,b_,c_,d_ in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    def bar(s,p,q,w,h=None):
        p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.linalg.norm(d); d/=L; u=np.cross(d,(0,1,0) if abs(d[1])<.9 else (0,0,1)); u/=np.linalg.norm(u); v=np.cross(d,u); h=h or w; k=len(s.v)
        s.v+=[tuple(b+u*i*w/2+v*j*h/2) for b in(p,q) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; s.f+=[(k,k+1,k+2,k+3),(k+7,k+6,k+5,k+4)]+[(k+i,k+4+i,k+4+(i+1)%4,k+(i+1)%4) for i in range(4)]
    def cyl(s,c,ra,z0,z1,n=20,r1=None):
        k=len(s.v); r1=r1 or ra; s.v+=[(c[0]+q*math.cos(t),c[1]+q*math.sin(t),z) for z,q in((z0,ra),(z1,r1)) for t in np.linspace(0,6.283,n,endpoint=False)]; s.f+=[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for i in range(n)]+[tuple(range(k+n,k+2*n)),tuple(range(k+n-1,k-1,-1))]
    def out(s,name,m,sm=False): return mk(name,s.v,s.f,m,sm)
# water
mk('water',[(-400,-30,0),(400,-30,0),(400,2600,0),(-400,2600,0)],[(0,1,2,3)],WAT)
# banks: low walkway, railing, high wall, road, trees, buildings
B0=72.
for sx in(-1,1):
    A=Bin(); L_=Bin(); Rr=Bin(); T=2200
    A.box((sx*(B0+8),T/2-100,1.2),(16,T,3.6)); A.box((sx*(B0+.3),T/2-100,3.06),(.9,T,.14))
    for z in range(9): A.box((sx*(B0-.45*(z+1)),78,(2.75-.33*z-1.5)/2),(.9*(z+1),30,2.75-.33*z+1.5)) if sx<0 else None
    for y in np.arange(-80,1500,12.): A.box((sx*(B0+15.6),y,5.6),(.7,.9,5.4))
    A.box((sx*(B0+40),T/2-100,3.9),(48,T,8.2)); A.box((sx*(B0+16.2),T/2-100,8.2),(1.,T,.35)); A.out('bank',CONC)
    for y in np.arange(-60,900,2.2): Rr.box((sx*(B0+.5),y,3.65),(.07,.07,1.1))
    for z in(3.45,3.8,4.2): Rr.box((sx*(B0+.5),420,z),(.06,1000,.06))
    for y in np.arange(-60,900,2.2): Rr.box((sx*(B0+16.4),y,8.9),(.07,.07,1.1))
    Rr.box((sx*(B0+16.4),420,9.45),(.08,1000,.08))
    for y in np.arange(-20,1200,26.): Rr.cyl((sx*(B0+2.4),y),.09,3,9.4,8,.06); Rr.bar((sx*(B0+2.4),y,9.35),(sx*(B0+.9),y,9.6),.08); Rr.box((sx*(B0+.8),y,9.58),(.8,.26,.10))
    Rr.out('rail',RAIL)
# trees: three shapes, used many times
TR=[]
for t in range(4):
    n=17000; q=[]; 
    for i in range(16): th=i*2.4; u=r.uniform(.3,1.); q.append((2.9*u*math.cos(th),2.9*u*math.sin(th),5.6+r.uniform(-1.4,2.2)))
    q=np.array(q); c=q[r.integers(16,size=n)]+r.normal(0,1,(n,3))*[.86,.86,.60]; d=r.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; e=np.cross(d,r.normal(0,1,(n,3))); e/=np.linalg.norm(e,axis=1)[:,None]; S=r.uniform(.055,.125,(n,1))
    v=np.stack([c-d*S,c+e*S*.6,c+d*S,c-e*S*.6],1).reshape(-1,3); f=(np.arange(n)[:,None]*4+np.arange(4)); me=mk('tree',v,f,LEAF); b=Bin(); b.cyl((0,0),.20,0,4.4,9,.12); [b.bar((0,0,3.2+.1*i),tuple(q[i]*.85),.10) for i in range(9)]; k=b.out('trunk',BARK); me.location=k.location=(0,-500,0); TR.append((me,k))
def tree(x,y,z,k): 
    t=TR[int(r.integers(4))]; a=r.uniform(0,6.28)
    for o in t: n=bpy.data.objects.new('t',o.data); n.location=(x,y,z); n.scale=(k,k,k*r.uniform(.9,1.15)); n.rotation_euler=(0,0,a); col.objects.link(n)
for sx in(-1,1):
    for y in np.arange(10,760,8.5):
        if r.random()<.80: tree(sx*(B0+20+r.uniform(-1,3)),y+r.uniform(-2,2),8.1,r.uniform(1.05,1.75))
    for y in np.arange(16,420,21): (tree(sx*(B0+11),y+r.uniform(-3,3),3.0,r.uniform(.62,.95)) if r.random()<.75 else None)
# city
for sx in(-1,1):
    y=-20
    while y<1700:
        w=r.uniform(14,34); h=r.choice([9,12,15,18,24,30,38],p=[.15,.22,.22,.18,.12,.07,.04])*(1.0 if y<500 else 1.25); d=r.uniform(14,24); b=Bin(); x=sx*(B0+36+d/2+r.uniform(0,16)); b.box((x,y+w/2,8+h/2),(d,w,h)); b.out('city',FAC[int(r.integers(5))]); c=Bin(); c.box((x,y+w/2,8+h+.5),(d+.4,w+.4,1.)); c.box((x+r.uniform(-3,3),y+w*.4,8+h+2.4),(4,5,3)); [c.cyl((x+r.uniform(-d*.4,d*.4),y+r.uniform(2,w-2)),.8,8+h+1,8+h+2.9,12) for _ in range(2)]; c.out('roof',CONC2); y+=w+r.uniform(1,9)
b=Bin(); x=-420
while x<420: w=r.uniform(16,40); h=r.uniform(14,60)*(1 if r.random()<.8 else 1.5); b.box((x+w/2,1800+r.uniform(0,150),h/2),(w,30,h)); x+=w+r.uniform(-3,8)
b.out('far',FAC[3])
# the old steel bridge: bow shaped trusses on pairs of round piers
def bridge(y0,z0,span,n,rise,wid):
    S=Bin(); P=Bin(); x0=-span*n/2; m=12
    for i in range(n+1):
        x=x0+i*span
        for dy in(-wid/2+.6,wid/2-.6): P.cyl((x,y0+dy),1.35,-3,z0-1.5,26,1.2); P.cyl((x,y0+dy),1.6,z0-1.5,z0-1.0,26)
        P.box((x,y0,z0-2.6),(1.0,wid-2,1.5))
    for dy in(-wid/2,wid/2):
        y=y0+dy; S.box((0,y,z0-.45),(span*n,.45,.9))
        for i in range(n):
            a=x0+i*span; X=[a+.5+(span-1.)*k/m for k in range(m+1)]; Z=[z0+.2+rise*(1-(2*k/m-1)**2) for k in range(m+1)]
            for k in range(m):
                S.bar((X[k],y,Z[k]),(X[k+1],y,Z[k+1]),.50,.42)
                if k: S.bar((X[k],y,z0),(X[k],y,Z[k]),.24,.20)
                if 0<k<m-1: S.bar((X[k],y,Z[k]),(X[k+1],y,z0),.10); S.bar((X[k],y,z0),(X[k+1],y,Z[k+1]),.10)
    for i in range(n):
        a=x0+i*span
        for k in range(4,9): xx=a+.5+(span-1.)*k/m; zz=z0+.2+rise*(1-(2*k/m-1)**2); S.bar((xx,y0-wid/2,zz),(xx,y0+wid/2,zz),.22)
    for k in range(int(span*n/2.6)): S.box((x0+k*2.6,y0,z0-.55),(.22,wid,.5))
    P.box((0,y0,z0-.15),(span*n+10,wid-.6,.25)); S.out('steelwork',STEEL); P.out('piers',ST2)
    q=Bin(); [q.box((x0+k*1.5,y0-wid/2+.35,z0+.55),(.05,.05,1.1)) for k in range(int(span*n/1.5))]; q.box((0,y0-wid/2+.35,z0+1.1),(span*n,.07,.07)); q.box((0,y0-wid/2+.35,z0+.6),(span*n,.05,.05)); q.out('brail',RAIL)
bridge(150,9.6,29.,7,6.2,8.6)
# second, plain concrete bridge far behind
P=Bin(); P.box((0,520,11.5),(240,16,1.8)); [P.box((x,520,5),(2.6,13,13)) for x in np.arange(-100,101,25)]; P.box((0,512,12.9),(240,.3,1.)); P.out('far bridge',CONC2)
# ---------- our boat, only its front
nu,nv=60,26
def half(t): return .80*(1-t**2.7)**.72+.012   # half width along the boat, t 0..1
def sheer(t): return .50+.30*t**2.4
def keel(t): return -.12+.52*max(0,t-.72)**1.6/.28**1.6*.9
Y0,Y1=-.6,3.75
def hull(off,mm,name):
    v=[];f=[]
    for i in range(nu):
        t=i/(nu-1); y=Y0+(Y1-Y0)*t; h=max(.006,half(t)-off); zt=sheer(t); zk=keel(t)+off
        for j in range(nv): u=j/(nv-1)*2-1; a=abs(u); v.append((math.copysign(h*(1-(1-a)**2.4) if a>0 else 0,u),y+.20*t*(zt-0)*0,zk+(zt-zk)*a**2.6))
    for i in range(nu-1):
        for j in range(nv-1): k=i*nv+j; f.append((k,k+1,k+nv+1,k+nv))
    return mk(name,v,f,mm,True)
hull(0,HULL,'hull'); hull(.035,wood('inside',(.20,.155,.115),(.13,.225,.235)),'inside')
g=Bin()
for sx in(-1,1):
    p=[(sx*half(t),Y0+(Y1-Y0)*t,sheer(t)+.012) for t in np.linspace(0,1,70)]; [g.bar(p[i],p[i+1],.075,.040) for i in range(69)]
g.out('gunwale',GUN)
b=Bin() # ribs, floor boards, front deck and seat
for t in np.linspace(.12,.80,8):
    y=Y0+(Y1-Y0)*t; q=[]
    for a in np.linspace(.18,.97,9): q.append((a,)); 
    for sx in(-1,1):
        L=[(sx*(half(t)-.045)*(1-(1-a)**2.4),y,keel(t)+.045+(sheer(t)-keel(t)-.05)*a**2.6) for a in np.linspace(.30,.98,10)]; [b.bar(L[i],L[i+1],.040,.032) for i in range(9)]
for i in range(5): x=-.40+i*.20; b.box((x,.95,-.045+.0*i),(.185,2.9,.022))
b.box((0,1.05,.335),(1.44,.25,.035)); b.out('boards',WD)
dk=Bin()
for i in range(7):
    t0=.795+.0285*i; t1=t0+.0265; y0,y1=[Y0+(Y1-Y0)*t for t in(t0,t1)]; k=len(dk.v); a,c=half(t0)-.02,half(t1)-.02; z=sheer((t0+t1)/2)-.030; dk.v+=[(-a,y0,z),(a,y0,z),(c,y1,z),(-c,y1,z),(-a,y0,z-.025),(a,y0,z-.025),(c,y1,z-.025),(-c,y1,z-.025)]; dk.f+=[(k,k+1,k+2,k+3),(k+4,k+5,k+1,k),(k+5,k+6,k+2,k+1),(k+7,k+4,k,k+3)]
dk.out('deck',WD); po=Bin(); po.box((0,3.70,.79),(.075,.10,.26)); po.cyl((-.02,3.22),.036,.60,.80,16); po.cyl((-.02,3.22),.046,.80,.822,16); po.out('post',GUN)
def tube(P,ra,m,n=8):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=ra; c.bevel_resolution=3; sp=c.splines.new('POLY'); sp.points.add(len(P)-1)
    for q,p in zip(sp.points,P): q.co=(*map(float,p),1)
    c.materials.append(m); o=bpy.data.objects.new('tube',c); col.objects.link(o); return o
tube([( (.085+.017*(k/34))*math.cos(k*.42)+.21,3.07+(.085+.017*(k/34))*math.sin(k*.42),.622+.020*(k//15)) for k in range(62)]+[(.10,3.17,.655),(.03,3.215,.70)],.0095,ROPE); tube([(-.02+.043*math.cos(a),3.22+.043*math.sin(a),.70+.012*a/6.28) for a in np.linspace(0,19,60)],.0085,ROPE)
o=Bin(); o.bar((.47,-.4,.40),(.36,2.05,.44),.040); o.bar((.36,2.05,.44),(.33,2.62,.52),.13,.018); o.out('oar',GUN)
# two small boats tied near the left bank
for x,y,a in((-63,52,.10),(-64.5,62,-.05),(60,84,.06)):
    v=[];f=[]; 
    for i in range(24):
        t=i/23*2-1; w=.95*(1-abs(t)**2.6)**.7+.01
        for j in range(9): u=j/8*2-1; v.append((x+u*w+a*t*3.2,y+t*3.3,.05+.62*abs(u)**2.2+.35*abs(t)**3))
    for i in range(23):
        for j in range(8): k=i*9+j; f.append((k,k+1,k+10,k+9))
    mk('smallboat',v,f,HULL,True)
# birds
bd=Bin()
for i in range(9):
    x,y,z=-22+r.normal(0,7),120+r.normal(0,12),27+r.normal(0,2.6); k=len(bd.v); a=r.uniform(.05,.5); bd.v+=[(x,y,z),(x-.62,y+.1,z+a),(x-.36,y-.16,z+a*.7),(x+.62,y+.1,z+a),(x+.36,y-.16,z+a*.7),(x,y-.34,z-.03)]; bd.f+=[(0+k,1+k,2+k),(0+k,3+k,4+k),(k,k+2,k+5),(k,k+4,k+5)]
bd.out('birds',M('bird',(.03,.03,.035),.9))
# ---------- morning mist: every surface fades with its distance, more near the water
for m in bpy.data.materials:
    if not m.use_nodes: continue
    n=m.node_tree.nodes; out=[q for q in n if q.type=='OUTPUT_MATERIAL'][0]; g=nd(m,'ShaderNodeNewGeometry'); d=nd(m,'ShaderNodeVectorMath',operation='DISTANCE'); d.inputs[1].default_value=CAM; lk(m,g.outputs['Position'],d.inputs[0]); z=nd(m,'ShaderNodeSeparateXYZ'); lk(m,g.outputs['Position'],z.inputs[0])
    h=nd(m,'ShaderNodeMapRange'); h.inputs['From Min'].default_value=0; h.inputs['From Max'].default_value=34; h.inputs['To Min'].default_value=1/300.; h.inputs['To Max'].default_value=1/640.; lk(m,z.outputs[2],h.inputs['Value']); p=nd(m,'ShaderNodeMath',operation='MULTIPLY'); lk(m,d.outputs['Value'],p.inputs[0]); lk(m,h.outputs[0],p.inputs[1]); pw=nd(m,'ShaderNodeMath',operation='POWER'); lk(m,p.outputs[0],pw.inputs[0]); pw.inputs[1].default_value=1.25; ng=nd(m,'ShaderNodeMath',operation='MULTIPLY'); lk(m,pw.outputs[0],ng.inputs[0]); ng.inputs[1].default_value=-1; ex=nd(m,'ShaderNodeMath',operation='EXPONENT'); lk(m,ng.outputs[0],ex.inputs[0]); em=nd(m,'ShaderNodeEmission'); em.inputs[0].default_value=(*FOG,1); mx=nd(m,'ShaderNodeMixShader'); lk(m,ex.outputs[0],mx.inputs[0]); lk(m,em.outputs[0],mx.inputs[1]); lk(m,bs(m).outputs[0],mx.inputs[2]); lk(m,mx.outputs[0],out.inputs[0])
# ---------- pale sky with a weak white sun
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; tc=t.nodes.new('ShaderNodeTexCoord'); sp=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'],sp.inputs[0]); rp=t.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e.new(.18); e.new(.5)
for q,(pp,c) in zip(e,((0.,FOG),(.10,(.555,.625,.665)),(.38,(.37,.48,.565)),(1.,(.27,.36,.45)))): q.position=pp; q.color=(*c,1)
t.links.new(sp.outputs[2],rp.inputs[0]); SUN=Vector((.42,1,.235)).normalized(); dt=t.nodes.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; dt.inputs[1].default_value=SUN; t.links.new(tc.outputs['Generated'],dt.inputs[0]); 
def wm(op,x,y): n=t.nodes.new('ShaderNodeMath'); n.operation=op; [t.links.new(v,n.inputs[i]) if hasattr(v,'node') else setattr(n.inputs[i],'default_value',v) for i,v in enumerate((x,y))]; return n.outputs[0]
dd=wm('MAXIMUM',dt.outputs['Value'],0.); disc=t.nodes.new('ShaderNodeMapRange'); disc.interpolation_type='SMOOTHSTEP'; disc.inputs['From Min'].default_value=.99976; disc.inputs['From Max'].default_value=.99984; t.links.new(dd,disc.inputs['Value'])
SM=wm('ADD',wm('ADD',wm('MULTIPLY',wm('POWER',dd,45.),.13),wm('MULTIPLY',wm('POWER',dd,900.),.22)),wm('MULTIPLY',disc.outputs[0],1.6)); r2=t.nodes.new('ShaderNodeCombineColor'); [t.links.new(wm('MULTIPLY',SM,k),r2.inputs[i]) for i,k in enumerate((1.,.965,.88))]
cl=t.nodes.new('ShaderNodeTexNoise'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,7); t.links.new(tc.outputs['Generated'],mp.inputs[0]); t.links.new(mp.outputs[0],cl.inputs['Vector']); cl.inputs['Scale'].default_value=1.7; cl.inputs['Detail'].default_value=8; r3=t.nodes.new('ShaderNodeValToRGB'); r3.color_ramp.elements[0].position=.40; r3.color_ramp.elements[0].color=(.93,.94,.95,1); r3.color_ramp.elements[1].position=.70; r3.color_ramp.elements[1].color=(1.16,1.15,1.14,1); t.links.new(cl.outputs[0],r3.inputs[0])
m1=t.nodes.new('ShaderNodeMix'); m1.data_type='RGBA'; m1.blend_type='MULTIPLY'; m1.inputs[0].default_value=1; t.links.new(rp.outputs[0],m1.inputs[6]); t.links.new(r3.outputs[0],m1.inputs[7]); m2=t.nodes.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='ADD'; m2.inputs[0].default_value=1; t.links.new(m1.outputs[2],m2.inputs[6]); t.links.new(r2.outputs[0],m2.inputs[7]); t.links.new(m2.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1.
l=bpy.data.lights.new('sun','SUN'); l.energy=1.9; l.angle=.035; l.color=(1,.97,.91); lo=bpy.data.objects.new('sun',l); lo.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler(); col.objects.link(lo)
c=bpy.data.cameras.new('c'); c.lens=26 if W>H else 24; c.clip_end=5000; co_=bpy.data.objects.new('c',c); co_.location=CAM; co_.rotation_euler=(math.radians(90.5 if W>H else 92),0,0); col.objects.link(co_); s.camera=co_
s.render.filepath=OUT; s.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
