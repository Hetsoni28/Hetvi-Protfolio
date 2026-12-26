# the whole river: four bridges, the ghat, the city. Writes the packed shapes for the web page.
import sys; sys.argv=['river.py','64','64','1','/tmp/x.png']; src=open('river.py').read()
exec(src[:src.index("# banks: low walkway")])
import json,struct,base64,os
G=8                                  # where the big ghat is: right bank
GY0,GY1=648,728; B0=72.; TOP=1150
ID={}
def out(b,name,idn,m=None,sm=False,seed=0): o=b.out(name,m or CONC,sm); ID[o.name]=(idn,seed,sm); return o
class B2(Bin):
    def quad(s,a,b,c,d): k=len(s.v); s.v+=[a,b,c,d]; s.f+=[(k,k+1,k+2,k+3)]
    def lathe(s,c,prof,n=20):
        k=len(s.v); s.v+=[(c[0]+q*math.cos(t),c[1]+q*math.sin(t),c[2]+z) for q,z in prof for t in np.linspace(0,2*math.pi,n,endpoint=False)]; m=len(prof)
        s.f+=[(k+j*n+i,k+j*n+(i+1)%n,k+(j+1)*n+(i+1)%n,k+(j+1)*n+i) for j in range(m-1) for i in range(n)]
CH={}                                # shapes in groups, each group is one piece on the page
def group(name): global cur; cur=name; CH[name]=len(bpy.data.objects)
order=[]
def start(n): order.append([n,len(ID)])
LAMPS=[]
start('banks')
for sx in(-1,1):
    seg=[(-100,2100)] if sx<0 else [(-100,GY0),(GY1,2100)]
    A=B2(); R1=B2(); H=B2()
    for a,b in seg:
        m,l=(a+b)/2,b-a
        A.box((sx*(B0+8),m,1.2),(16,l,3.6)); A.box((sx*(B0+.3),m,3.06),(.9,l,.14)); A.box((sx*(B0+40),m,3.9),(48,l,8.2)); A.box((sx*(B0+16.2),m,8.2),(1.,l,.35))
        for y in np.arange(a+20,min(b,1500),12.): A.box((sx*(B0+15.6),y,5.6),(.7,.9,5.4))
        e=min(b,TOP); a2=max(a,-60); m2,l2=(a2+e)/2,e-a2
        for z in(3.45,3.8,4.2): R1.box((sx*(B0+.5),m2,z),(.06,l2,.06))
        R1.box((sx*(B0+16.4),m2,9.45),(.08,l2,.08))
    if sx<0:
        for z in range(9): A.box((sx*(B0-.45*(z+1)),78,(2.75-.33*z-1.5)/2),(.9*(z+1),30,2.75-.33*z+1.5))
    for y in np.arange(-20,TOP,26.):
        if sx>0 and GY0-3<y<GY1+3: continue
        R1.cyl((sx*(B0+2.4),y),.09,3,9.4,7,.06); R1.bar((sx*(B0+2.4),y,9.35),(sx*(B0+.9),y,9.6),.08); H.box((sx*(B0+.8),y,9.56),(.8,.30,.10)); LAMPS.append((sx*(B0+.8),float(y),9.5,0))
    out(A,'bank',0); out(R1,'rail',1); out(H,'lamp',8)
# trees keep the same pictures, only the places are written
r=np.random.default_rng(11); trees=[]
def tree(x,y,z,k): trees.append([round(float(v),2) for v in(x,y,z,k,k*r.uniform(.9,1.15))]+[int(r.integers(4))])
for sx in(-1,1):
    for y in np.arange(10,1180,8.5):
        if r.random()<(.80 if y<760 else .6): tree(sx*(B0+(20 if not(sx>0 and GY0-6<y<GY1+6) else 25)+r.uniform(-1,3)),y+r.uniform(-2,2),8.1,r.uniform(1.05,1.75))
    for y in np.arange(16,1000,21):
        if r.random()<.72 and not(sx>0 and GY0-8<y<GY1+8): tree(sx*(B0+11),y+r.uniform(-3,3),3.0,r.uniform(.62,.95))
r=np.random.default_rng(4); start('city'); k=0
for sx in(-1,1):
    y=-20
    while y<1700:
        w=r.uniform(14,34); h=r.choice([9,12,15,18,24,30,38],p=[.15,.22,.22,.18,.12,.07,.04])*(1.0 if y<500 else 1.2); d=r.uniform(14,24); x=sx*(B0+36+d/2+r.uniform(0,16)); b=B2(); b.box((x,y+w/2,8+h/2),(d,w,h)); k+=1; out(b,'city',4,seed=int(r.integers(5))*40+k%7)
        c=B2(); c.box((x,y+w/2,8+h+.5),(d+.4,w+.4,1.)); c.box((x+r.uniform(-3,3),y+w*.4,8+h+2.4),(4,5,3)); [c.cyl((x+r.uniform(-d*.4,d*.4),y+r.uniform(2,w-2)),.8,8+h+1,8+h+2.9,10) for _ in range(2)]; out(c,'roof',0); y+=w+r.uniform(1,9)
b=B2(); x=-420
while x<420: w=r.uniform(16,40); h=r.uniform(14,60)*(1 if r.random()<.8 else 1.5); b.box((x+w/2,1450+r.uniform(0,150),h/2),(w,30,h)); x+=w+r.uniform(-3,8)
out(b,'far',5)
P=B2(); P.box((0,1120,11.5),(260,14,1.8)); [P.box((x,1120,5),(2.6,11,13)) for x in np.arange(-112.5,113,25)]; P.box((0,1113,12.9),(260,.3,1.)); out(P,'fardeck',0); H=B2()
for x in np.arange(-108,109,12.): H.box((x,1113,17.4),(.8,.4,.14)); LAMPS.append((float(x),1113.,17.3,0)); 
out(H,'farlamp',8); H=B2(); [H.cyl((x,1113),.08,12,17.4,5,.06) for x in np.arange(-108,109,12.)]; out(H,'farpost',1)
# ---- bridge 1, old steel
start('b1'); i=src.index("def bridge(y0"); j=src.index("bridge(150,9.6"); n0=len(bpy.data.objects); exec(src[i:j]); before=set(bpy.data.objects); bridge(150,9.6,29.,7,6.2,8.6)
for o in bpy.data.objects:
    if o not in before: q=o.name.split('.')[0]; ID[o.name]=({'steelwork':2,'piers':3,'brail':1}[q],0,q=='piers')
# ---- bridge 2, stone arches, with ropes for the papers
start('b2'); y0=292.; sp=31.; n=7; x0=-sp*n/2; W2=11.; S=B2(); C=B2(); L=B2()
def arc(u): return 2.4+5.2*math.sqrt(max(0,1-(2*u-1)**2))
for i in range(n+1):
    x=x0+i*sp; S.box((x,y0,2.8),(3.,W2,11.6)); 
    for sy in(-1,1): C.cyl((x,y0+sy*W2/2),1.5,-3,5.6,22); C.cyl((x,y0+sy*W2/2),1.75,5.6,6.0,22); C.lathe((x,y0+sy*W2/2,6.0),[(1.5,0),(1.1,.5),(.5,.85),(.02,1.0)],22)
for i in range(n):
    a=x0+i*sp+1.5; w=sp-3.; m=22; X=[a+w*k/m for k in range(m+1)]; Z=[arc(k/m) for k in range(m+1)]
    for k in range(m):
        for sy in(-1,1):
            y=y0+sy*W2/2; q=[(X[k],y,Z[k]),(X[k+1],y,Z[k+1]),(X[k+1],y,8.6),(X[k],y,8.6)]; S.quad(*(q if sy<0 else q[::-1]))
            y2=y-.16 if sy<0 else y+.16; q=[(X[k],y2,Z[k]),(X[k+1],y2,Z[k+1]),(X[k+1],y2,Z[k+1]+.62),(X[k],y2,Z[k]+.62)]; C.quad(*(q if sy<0 else q[::-1])); C.quad((X[k],y2,Z[k]+.62),(X[k+1],y2,Z[k+1]+.62),(X[k+1],y,Z[k+1]+.62),(X[k],y,Z[k]+.62))
        S.quad((X[k],y0-W2/2-.16,Z[k]),(X[k],y0+W2/2+.16,Z[k]),(X[k+1],y0+W2/2+.16,Z[k+1]),(X[k+1],y0-W2/2-.16,Z[k+1]))
S.box((0,y0,8.8),(sp*n+14,W2,.6)); C.box((0,y0-W2/2-.12,8.75),(sp*n+14,.5,.32)); C.box((0,y0+W2/2+.12,8.75),(sp*n+14,.5,.32))
for sy in(-1,1):
    C.box((0,y0+sy*W2/2,10.05),(sp*n+14,.42,.20))
    for x in np.arange(x0-6,-x0+6.1,.62): S.box((x,y0+sy*W2/2,9.5),(.20,.20,1.0))
    for i in range(n+1): C.box((x0+i*sp,y0+sy*W2/2,9.6),(1.5,.75,1.6))
for i in range(n+1):
    x=x0+i*sp; L.cyl((x,y0-W2/2),.08,10.4,14.2,7,.06)
H=B2()
for i in range(n+1): x=x0+i*sp; H.lathe((x,y0-W2/2,14.2),[(.05,0),(.26,.12),(.30,.34),(.16,.56),(.02,.62)],10); LAMPS.append((x,y0-W2/2,14.5,0))
for a,b in((-15.5,15.5),(15.5,46.5)): 
    P_=[(a+(b-a)*t,y0-W2/2-1.55,5.75-.62*(1-(2*t-1)**2)) for t in np.linspace(0,1,25)]; [L.bar(P_[i],P_[i+1],.045) for i in range(24)]
out(S,'arch',10); out(C,'archtrim',11,sm=True); out(L,'rope',1); out(H,'globe',8)
# ---- bridge 3, wide road bridge for the cars
start('b3'); y0=434.; S=B2(); R1=B2(); C=B2(); sp=34.; W3=16.
for i in range(-3,3):
    x=(i+.5)*sp
    for sy in(-1,1): C.box((x,y0+sy*4.6,2.2),(2.0,3.0,10.4)); C.cyl((x,y0+sy*4.6-1.5),1.0,-3,7.4,18); C.cyl((x,y0+sy*4.6+1.5),1.0,-3,7.4,18)
    C.box((x,y0,6.9),(2.6,14.4,1.1))
for i in range(-4,4):
    m=14; X=[(i+.5)*sp+sp*k/m for k in range(m+1)]; Z=[6.9-1.15*(2*k/m-1)**4 +.35 for k in range(m+1)]
    for sy in(-5.4,-1.8,1.8,5.4):
        for k in range(m):
            for dy,fl in((-.5,1),(.5,0)): q=[(X[k],y0+sy+dy,Z[k]),(X[k+1],y0+sy+dy,Z[k+1]),(X[k+1],y0+sy+dy,8.1),(X[k],y0+sy+dy,8.1)]; S.quad(*(q if fl else q[::-1]))
            S.quad((X[k],y0+sy-.5,Z[k]),(X[k],y0+sy+.5,Z[k]),(X[k+1],y0+sy+.5,Z[k+1]),(X[k+1],y0+sy-.5,Z[k+1]))
S.box((0,y0,8.3),(sp*8,W3,.55)); [S.box((0,y0+sy*(W3/2+.1),8.30),(sp*8,.35,.78)) for sy in(-1,1)]
for sy in(-1,1):
    for z in(8.98,9.28,9.58): R1.box((0,y0+sy*(W3/2),z),(220,.055,.055))
    for x in np.arange(-110,111,2.): R1.box((x,y0+sy*W3/2,9.12),(.08,.08,.95))
H=B2()
for x in np.arange(-93.5,94,17.): R1.cyl((x,y0),.11,8.5,16.6,7,.07); [R1.bar((x,y0,16.4),(x,y0+sy*2.,17.0),.08) for sy in(-1,1)]; [H.box((x,y0+sy*2.3,17.0),(.34,.95,.11)) for sy in(-1,1)]; [LAMPS.append((float(x),y0+sy*2.3,16.95,0)) for sy in(-1,1)]
out(C,'pier3',3); out(S,'deck3',0); out(R1,'rail3',1); out(H,'lamp3',8)
# ---- bridge 4, two tall pylons with cables, and lamps that come on one by one
start('b4'); y0=576.; S=B2(); K=B2(); R1=B2(); H=B2(); W4=11.
S.box((0,y0,8.5),(220,W4,.7)); S.box((0,y0,7.9),(220,5.,.8)); [S.box((x,y0,7.95),(.4,W4-.6,.55)) for x in np.arange(-106,107,4.)]
for px in(-37,37):
    K.box((px,y0,-1.),(5.,17.,6.))
    for sy in(-1,1): K.bar((px,y0+sy*7.,1.5),(px,y0+sy*6.4,12.),2.0,1.7); K.bar((px,y0+sy*6.4,11.8),(px,y0+sy*1.3,33.),1.7,1.35)
    K.box((px,y0,6.9),(1.7,13.4,1.3)); K.box((px,y0,35.4),(1.7,3.4,6.6)); K.box((px,y0,21.6),(1.5,8.2,1.))
    for sx in(-1,1):
        for i in range(1,8):
            for sy in(-1,1): R1.bar((px+sx*.5,y0+sy*1.2,31.4+i*.8),(px+sx*(4+i*4.35),y0+sy*(W4/2-.3),8.9),.085)
for x in(-80,80): K.box((x,y0,2.4),(2.,8.,11.))
for sy in(-1,1):
    for z in(9.3,9.65,10.0): R1.box((0,y0+sy*W4/2,z),(220,.05,.05))
    for x in np.arange(-110,111,2.): R1.box((x,y0+sy*W4/2,9.4),(.07,.07,1.1))
    for x in np.arange(-78,78.1,6.): R1.cyl((x,y0+sy*(W4/2-.2)),.07,8.8,13.2,6,.05); H.lathe((x,y0+sy*(W4/2-.2),13.2),[(.05,0),(.27,.12),(.31,.34),(.17,.56),(.02,.62)],10); LAMPS.append((float(x),y0+sy*(W4/2-.2),13.5,1))
out(S,'deck4',0); out(K,'pylon',12); out(R1,'cable',13); out(H,'light4',9)
# ---- the ghat
start('ghat'); S=B2(); T_=B2(); D=B2(); m=(GY0+GY1)/2; l=GY1-GY0; st=[]
x=58.; z=-.35
for i in range(28):
    st.append((x,z)); S.box(((x+99)/2,m,(z-1.5)/2),(99-x,l,z+1.5)); x+=.86 if i!=11 else 7.5; z+=.31
S.box((100+16,m,3.9),(34,l,8.2))
for y in(GY0+1.2,GY1-1.2): S.box((79,y,2.6),(42,2.6,8.4)); S.box((63,y,1.0),(10,3.4,5.4)); T_.box((63,y,3.8),(10.6,4.,.3)); T_.box((84,y,6.95),(33,3.2,.3))
def chhatri(x,y,z,k=1.,n=8):
    S.cyl((x,y),2.5*k,z-.3,z+.45,n); T_.cyl((x,y),2.7*k,z+.45,z+.62,n)
    for t in np.linspace(0,2*math.pi,n,endpoint=False)+math.pi/n:
        c,s_=x+2.05*k*math.cos(t),y+2.05*k*math.sin(t); T_.cyl((c,s_),.24*k,z+.6,z+.95,8); T_.cyl((c,s_),.15*k,z+.9,z+3.2*k,8,.13*k); T_.cyl((c,s_),.16*k,z+3.2*k,z+3.45*k,8,.30*k)
    T_.cyl((x,y),2.45*k,z+3.4*k,z+3.75*k,n); T_.cyl((x,y),3.15*k,z+3.75*k,z+3.92*k,24,2.9*k); S.cyl((x,y),2.1*k,z+3.9*k,z+4.3*k,24)
    D.lathe((x,y,z+4.3*k),[(2.05*k,0),(2.16*k,.45*k),(2.0*k,1.05*k),(1.55*k,1.65*k),(.85*k,2.12*k),(.28*k,2.38*k),(.16*k,2.55*k),(.24*k,2.72*k),(.10*k,2.95*k),(.02*k,3.5*k)],24)
zp=st[11][1]; xp=st[11][0]+4.
for y in(m-27,m-9,m+9,m+27): chhatri(xp+.3,y,zp,.86)
for y in(m-34,m+34): chhatri(61.2 if 0 else 63.,y+(3.6 if y<m else -3.6)*0+(-4.8 if y<m else 4.8),3.95,.62)
out(S,'ghat',10); out(T_,'ghattrim',11); out(D,'dome',11,sm=True)
r=np.random.default_rng(5); DI=[]
for i in(2,3,5,7,9,10,13,15): 
    for y in np.arange(GY0+6,GY1-5,3.1):
        if r.random()<.85: DI.append([round(st[i][0]+.35+float(r.uniform(0,.2)),2),round(float(y+r.uniform(-1,1)),2),round(st[i][1]+.03,2)])
R1=B2(); H=B2()
for y in(m-18,m,m+18): R1.cyl((xp+3.6,y),.09,zp,zp+6.2,8,.06); H.lathe((xp+3.6,y,zp+6.2),[(.05,0),(.27,.12),(.31,.34),(.17,.56),(.02,.62)],10); LAMPS.append((xp+3.6,float(y),zp+6.5,0))
out(R1,'gpost',1); out(H,'glamp',8)
# ---- two cars
start('car0')
def car(prof,glass,wid,wb):
    # prof: side outline of the painted body; glass: outline of the cabin; both x,z
    C1=B2(); C2=B2(); C3=B2()
    def ext(b,p,w0,w1,zlo,zhi,cap=True):
        f=lambda z:w0+(w1-w0)*min(1,max(0,(z-zlo)/(zhi-zlo))); n_=len(p); a=[(x,-f(z)/2,z) for x,z in p]; c=[(x,f(z)/2,z) for x,z in p]
        for i in range(n_): j=(i+1)%n_; b.quad(a[i],c[i],c[j],a[j])
        k=len(b.v); b.v+=a; b.f.append(tuple(range(k+n_-1,k-1,-1))); k=len(b.v); b.v+=c; b.f.append(tuple(range(k,k+n_)))
    ext(C1,prof,wid,wid*.95,.3,.95); ext(C2,glass,wid*.92,wid*.72,.9,1.5)
    zt=max(z for _,z in glass); xs=[x for x,z in glass if z>zt-.05]; C1.box(((min(xs)+max(xs))/2,0,zt+.012),(max(xs)-min(xs)+.10,wid*.74,.05))
    gx=[x for x,z in glass]; 
    for sx in(-1,1):
        for (xa,za),(xb,zb) in zip(glass,glass[1:]):
            if abs(zb-za)>.2: C1.bar((xa,sx*wid*.455,za),(xb,sx*wid*.365,zb),.07)
        C1.bar(((min(xs)+max(xs))/2-.05,sx*wid*.455,.93),((min(xs)+max(xs))/2-.05,sx*wid*.367,zt),.08)
        for wx in(-wb/2,wb/2):
            k=len(C2.v); n_=16
            for yy in(sx*wid*.5+.015*sx,sx*(wid*.5-.22)): C2.v+=[(wx+.32*math.cos(t),yy,.32+.32*math.sin(t)) for t in np.linspace(0,2*math.pi,n_,endpoint=False)]
            q=[tuple(range(k,k+n_))]; C2.f+=q if sx<0 else [tuple(range(k+n_-1,k-1,-1))]; C2.f+=[(k+i,k+(i+1)%n_,k+n_+(i+1)%n_,k+n_+i)[::1 if sx>0 else -1] for i in range(n_)]
            k=len(C3.v); C3.v+=[(wx+.19*math.cos(t),sx*(wid*.5+.022),.32+.19*math.sin(t)) for t in np.linspace(0,2*math.pi,12,endpoint=False)]; C3.f+=[tuple(range(k,k+12)) if sx<0 else tuple(range(k+11,k-1,-1))]
    F=max(x for x,_ in prof); Bk=min(x for x,_ in prof); H1=B2(); H2=B2()
    for sy in(-1,1): H1.box((F-.10,sy*wid*.36,.66),(.16,.30,.13)); H2.box((Bk+.05,sy*wid*.40,.78),(.10,.18,.24))
    return C1,C2,C3,H1,H2
hatch=([(-1.85,.34),(1.80,.30),(1.90,.42),(1.88,.62),(1.70,.80),(1.05,.93),(-1.55,.98),(-1.86,.90),(-1.92,.62)],[(1.12,.91),(.42,1.44),(-1.10,1.50),(-1.62,1.38),(-1.80,.93)],1.70,2.45)
suv=([(-2.05,.40),(2.05,.36),(2.15,.52),(2.12,.82),(1.92,.98),(1.10,1.08),(-1.80,1.12),(-2.08,1.06),(-2.12,.70)],[(1.12,1.06),(.62,1.66),(-1.55,1.74),(-1.92,1.60),(-2.02,1.10)],1.82,2.65)
for i,a in enumerate((hatch,suv)):
    if i: start('car1')
    c=car(*a); [out(b,'car',t) for b,t in zip(c,(14,15,16,17,18))]
start('end')
# ---------- write
def grab(o,idn,seed_,smooth):
    me=o.data
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=.7)
    me.calc_loop_triangles(); L=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',L); V=np.empty(len(L),int); me.loop_triangles.foreach_get('vertices',V); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); n=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',n); return co.reshape(-1,3)[V],n.reshape(-1,3)[L],np.full(len(V),idn,np.uint8),np.full(len(V),seed_,np.uint8)
def pack(G):
    p,n,i,s_=[np.concatenate(x) for x in G]; lo,hi=p.min(0),p.max(0); q=np.round((p-lo)/(hi-lo)*65535).astype('<u2'); nn=np.clip(np.round(n*127),-127,127).astype(np.int8)
    rec=np.zeros(len(p),dtype=[('p','<u2',3),('a','u1',2),('n','i1',3),('z','u1')]); rec['p']=q; rec['a'][:,0]=i; rec['a'][:,1]=s_; rec['n']=nn; u,first,inv=np.unique(rec,return_index=True,return_inverse=True)
    o=np.argsort(first); back=np.empty(len(o),int); back[o]=np.arange(len(o)); return struct.pack('<II6f',len(u),len(inv),*map(float,lo),*map(float,hi))+u[o].tobytes()+back[inv].astype('<u4').tobytes(),len(inv)//3
names=list(ID); res={}
import bmesh
for (nm,a),(_,b) in zip(order,order[1:]):
    G=[[],[],[],[]]
    for q in names[a:b]:
        o=bpy.data.objects[q]
        if ID[q][0] in(10,11,12,14,15,16,17,18,9) and q.split('.')[0] not in('arch',): bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if q.split('.')[0] in('light4','dome') else None; bm.to_mesh(o.data); bm.free()
        g=grab(o,*ID[q]); [G[i].append(g[i]) for i in range(4)]
    d,t=pack(G); res[nm]=base64.b64encode(d).decode(); print(nm,t,'triangles',len(d)//1024,'KB')
json.dump(res,open('web/dist/world.json','w')); json.dump(dict(trees=trees,lamps=[[round(float(v),2) for v in q] for q in LAMPS],diya=DI,ghat=[GY0,GY1]),open('web/src/places.json','w')); print(os.path.getsize('web/dist/world.json')//1024,'KB',len(trees),'trees',len(LAMPS),'lamps',len(DI),'diyas',st[11])
