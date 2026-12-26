import sys; sys.argv=['river.py','64','64','1','/tmp/x.png']; src=open('river.py').read()
src=src.replace("for y in np.arange(-60,900,2.2): Rr.box","for y in np.arange(-60,340,2.2): Rr.box")
SRC=src; I0=SRC.index("# ---------- morning mist"); I1=SRC.index("# ---------- pale sky"); I2=SRC.index("c=bpy.data.cameras.new('c')"); exec(SRC[:I0]); exec(SRC[I1:I2])
import json, struct, os
ID=dict(bank=0,rail=1,city=4,roof=0,far=5,steelwork=2,piers=3,brail=1)
P=[];N=[];C=[]; trees=[]; dg=bpy.context.evaluated_depsgraph_get()
def grab(o,idn,seed_=0,smooth=False):
    me=o.data
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=.7)
    me.calc_loop_triangles(); L=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',L); V=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',V); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); n=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',n); n=n.reshape(-1,3); return co[V],n[L],np.full(len(V),idn,np.uint8),np.full(len(V),seed_,np.uint8)
near=[[],[],[],[]]; far=[[],[],[],[]]; k=0
for o in list(bpy.data.objects):
    base=o.name.split('.')[0]
    if o.type!='MESH': continue
    if base=='t':
        i=[q[0].data for q in TR].index(o.data) if o.data in [q[0].data for q in TR] else -1
        if i>=0: trees.append([round(float(v),2) for v in (*o.location,o.scale[0],o.scale[2])]+[i])
    elif base in ID or base=='far bridge':
        k+=1; idn=ID.get(base,0); cv=int(FAC.index(o.data.materials[0])) if base=='city' else 0; q=grab(o,idn,cv*40+k%7,base=='piers'); [near[i].append(q[i]) for i in range(4)]
def save(name,G):
    p,n,i,s_=[np.concatenate(x) for x in G]; lo,hi=p.min(0),p.max(0); q=np.round((p-lo)/(hi-lo)*65535).astype('<u2'); nn=np.clip(np.round(n*127),-127,127).astype(np.int8)
    rec=np.zeros(len(p),dtype=[('p','<u2',3),('a','u1',2),('n','i1',3),('z','u1')]); rec['p']=q; rec['a'][:,0]=i; rec['a'][:,1]=s_; rec['n']=nn
    u,inv=np.unique(rec,return_inverse=True); open(f'web/dist/{name}.bin','wb').write(struct.pack('<II6f',len(u),len(inv),*map(float,lo),*map(float,hi))+u.tobytes()+inv.astype('<u4').tobytes()); print(name,len(u),'points',len(inv)//3,'triangles',os.path.getsize(f'web/dist/{name}.bin')//1024,'KB')
save('world',near); json.dump(trees,open('web/src/trees.json','w')); print(len(trees),'trees')
# a small boat, used many times
sb=[o for o in bpy.data.objects if o.name.startswith('smallboat')][0]
v=[];f=[]
for sh in(0,1):
    k0=len(v)
    for i in range(30):
        t=i/29*2-1; w=(.72*(1-abs(t)**2.7)**.7+.01)-(.03 if sh else 0); 
        for j in range(11): u=j/10*2-1; v.append((u*max(w,.004),t*2.6,-.14+(.05 if sh else 0)+(.52+.32*abs(t)**3-(.05 if sh else 0))*abs(u)**2.4+.30*abs(t)**6))
    for i in range(29):
        for j in range(10): k=k0+i*11+j; f.append((k,k+1,k+12,k+11) if not sh else (k,k+11,k+12,k+1))
o1=mk('sboat',v,f,HULL,True); g=Bin(); 
for sx in(-1,1):
    q=[(sx*(.72*(1-abs(t)**2.7)**.7+.01),t*2.6,-.14+.52+.32*abs(t)**3+.30*abs(t)**6+.01) for t in np.linspace(-1,1,31)]; [g.bar(q[i],q[i+1],.055,.035) for i in range(30)]
for y in(-.9,.7): g.box((0,y,.22),(1.30,.22,.03))
o2=g.out('sgun',GUN); q1=grab(o1,6); q2=grab(o2,7); save('small',[[q1[i],q2[i]] for i in range(4)])
import os
if os.environ.get('NOBAKE'): sys.exit()
# our boat: light and paint baked into one picture
for o in bpy.data.objects: o.select_set(False)
bo=[o for o in bpy.data.objects if o.name.split('.')[0] in('hull','inside','gunwale','boards','deck','post','tube','oar')]
for o in bo:
    if o.type=='CURVE': o.data.bevel_resolution=1
    o.select_set(True)

import bmesh
for o in bo:
    if o.type=='MESH' and o.name.split('.')[0] not in('hull','inside'): bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if o.name.startswith('inside'):
        c0=o.data.polygons[len(o.data.polygons)//2]
        if c0.normal.z<0: o.data.flip_normals()
    if o.name.startswith('hull'):
        c0=o.data.polygons[len(o.data.polygons)//2]
        if c0.normal.z>0: o.data.flip_normals()
bpy.context.view_layer.objects.active=[o for o in bo if o.type=='MESH'][0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); B=bpy.context.view_layer.objects.active; print('boat triangles',sum(len(p.vertices)-2 for p in B.data.polygons))
for m in B.data.materials:  # bake needs positions that stay in place
    pass
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.1,island_margin=.0015,area_weight=.35); bpy.ops.object.mode_set(mode='OBJECT')
for o in bpy.data.objects:
    if o.name.split('.')[0] in('t','city','far','roof','trunk','tree','birds','water') : o.hide_render=True
im=bpy.data.images.new('bk',1536,1536,float_buffer=False); im.colorspace_settings.name='sRGB'
for m in B.data.materials: n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
s.cycles.samples=40; s.cycles.use_denoising=True; s.render.bake.margin=6; bpy.ops.object.bake(type='COMBINED',pass_filter={'DIRECT','INDIRECT','DIFFUSE','COLOR','EMIT'}); im.filepath_raw='/home/claude/river/boat.png'; im.file_format='PNG'; im.save()
me=B.data; me.calc_loop_triangles(); L=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',L); V=np.empty(len(L),int); me.loop_triangles.foreach_get('vertices',V); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); M=np.array(B.matrix_world); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; p=co[V]; u=uv.reshape(-1,2)[L]; lo,hi=p.min(0),p.max(0)
rec=np.zeros(len(p),dtype=[('p','<u2',3),('u','<u2',3)]); rec['p']=np.round((p-lo)/(hi-lo)*65535); rec['u'][:,:2]=np.round(np.clip(u,0,1)*65535); un,inv=np.unique(rec,return_inverse=True); open('web/dist/boat.bin','wb').write(struct.pack('<II6f',len(un),len(inv),*map(float,lo),*map(float,hi))+un.tobytes()+inv.astype('<u4').tobytes()); print('boat',len(un),len(inv)//3,os.path.getsize('web/dist/boat.bin')//1024,'KB')
# tree pictures
for o in bpy.data.objects: o.hide_render=True
s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=1024; s.cycles.samples=16; cc=bpy.data.cameras.new('t'); cc.type='ORTHO'; cc.ortho_scale=9.6; oc=bpy.data.objects.new('tc',cc); col.objects.link(oc); oc.rotation_euler=(math.pi/2,0,0); s.camera=oc; s.view_settings.view_transform='Standard'; s.view_settings.look='None'
for i,(a_,b_) in enumerate(TR): a_.hide_render=b_.hide_render=False; a_.location=b_.location=(0,0,0); oc.location=(0,-30,4.6); s.render.filepath=f'/home/claude/river/tree{i}.png'; s.render.image_settings.color_mode='RGBA'; bpy.ops.render.render(write_still=True); a_.hide_render=b_.hide_render=True
