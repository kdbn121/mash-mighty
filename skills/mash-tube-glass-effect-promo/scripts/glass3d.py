"""Real glass, rendered in Blender Cycles. Run by glassfilm.py, or by hand:
  python glass3d.py MODE OUT_FOLDER [--title "LINE 1|LINE 2"] [--font X.ttf] [--frames 32] [--size 1120x630] [--samples 14] [--gpu] [--only 0]
  blender -b -P glass3d.py -- MODE OUT_FOLDER ...        (with an installed Blender instead of pip install bpy)
MODE: structure, border, shield, blocks, rings, title.   Credit: MASHWOOD CREATIONS. MIT"""
import bpy, math, random, sys, time, argparse, numpy as np
from pathlib import Path
from mathutils import Vector, Euler
ap=argparse.ArgumentParser(); ap.add_argument('mode',choices=['structure','border','shield','blocks','rings','title']); ap.add_argument('out'); ap.add_argument('--title',default='GLASS'); ap.add_argument('--font',default=str(Path(__file__).resolve().parents[1]/'player'/'archivo-title.ttf'))
ap.add_argument('--frames',type=int,default=32); ap.add_argument('--size',default='1120x630'); ap.add_argument('--samples',type=int,default=14); ap.add_argument('--gpu',action='store_true'); ap.add_argument('--only',type=int); ap.add_argument('--seed',type=int,default=7)
A=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
mode={'structure':'full','border':'frame','blocks':'tiles','rings':'ring','title':'word'}.get(A.mode,A.mode); W,H=map(int,A.size.split('x')); SPP,N,WORD=A.samples,A.frames,A.title; f0,f1=(0,N) if A.only is None else (A.only,A.only+1)
Path(A.out).mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles
c.device='CPU'
if A.gpu:
    p=bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX','CUDA','HIP','ONEAPI','METAL'):
        try: p.compute_device_type=kind; p.get_devices()
        except TypeError: continue
        if any(d.type==kind for d in p.devices):
            for d in p.devices: d.use=d.type==kind
            c.device='GPU'; print('GPU',kind); break
c.samples=SPP; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
c.max_bounces=12; c.transmission_bounces=10; c.glossy_bounces=6; c.transparent_max_bounces=8
c.caustics_refractive=False; c.caustics_reflective=False; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
S.render.resolution_x=W; S.render.resolution_y=H; S.render.use_persistent_data=True
S.render.image_settings.file_format='PNG'; S.view_settings.view_transform='Standard'
R=random.Random(A.seed)
# studio light painted into the sky: ice white boxes, cyan and electric blue on navy black
def env():
    h,w=512,1024; y,x=np.mgrid[0:h,0:w]; u=x/w; v=y/h
    im=np.zeros((h,w,4),np.float32); im[...,3]=1
    base=np.array([.003,.012,.035]); im[...,:3]=base*(1+2*v[...,None])
    def box(u0,v0,du,dv,col,p,tilt=0,soft=.012):
        d=((u-u0+.5)%1-.5); vv=v-v0; d2=d+tilt*vv
        m=np.clip((du-abs(d2))/soft,0,1)*np.clip((dv-abs(vv))/soft,0,1)
        im[...,:3]+=m[...,None]*np.array(col)*p
    box(.10,.72,.05,.17,(.80,.95,1),9); box(.32,.6,.012,.3,(.55,.9,1),14,.35)
    box(.55,.7,.09,.10,(.10,.62,1),7,.2); box(.78,.62,.02,.26,(.9,.98,1),12,-.4)
    box(.90,.45,.05,.12,(.05,.95,.85),5); box(.45,.35,.04,.14,(.04,.25,1),7,.3)
    box(.65,.32,.10,.05,(.10,.55,1),4); box(.22,.3,.05,.08,(.02,.5,1),5); box(.02,.4,.008,.3,(.7,.95,1),9,.2)
    i=bpy.data.images.new('env',w,h,float_buffer=True); i.pixels.foreach_set(im.ravel()); i.update(); return i
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear()
e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=env(); bg=nt.nodes.new('ShaderNodeBackground'); o=nt.nodes.new('ShaderNodeOutputWorld')
lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMixShader'); b2=nt.nodes.new('ShaderNodeBackground')
b2.inputs[0].default_value=(.16,.30,.47,1) if mode=='full' else (.003,.012,.035,1)
nt.links.new(e.outputs[0],bg.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(bg.outputs[0],mx.inputs[1]); nt.links.new(b2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
def glass(name,col,metal=0,rough=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['IOR'].default_value=1.5
    b.inputs['Transmission Weight'].default_value=1-metal; b.inputs['Metallic'].default_value=metal
    return m
mats=[glass('ice',(.62,.90,1)),glass('aqua',(.22,.78,.95)),glass('blue',(.10,.42,.95)),glass('navy',(.03,.14,.42)),glass('mirror',(.45,.68,.85),1,.02),glass('dark',(.05,.12,.22),1,.04)]
def add(verts,faces,m,bev=.012):
    me=bpy.data.meshes.new('m'); me.from_pydata(verts,[],faces); me.update(); ob=bpy.data.objects.new('o',me); S.collection.objects.link(ob); me.materials.append(m)
    q=ob.modifiers.new('b','BEVEL'); q.width=bev; q.segments=2; return ob
def shard(L,B,T,k):
    n=R.choice([3,4,4,5]); pts=[]
    for i in range(n):
        t=2*math.pi*(i+R.uniform(-.28,.28))/n+.6; pts.append((math.cos(t)*L*R.uniform(.7,1),math.sin(t)*B*R.uniform(.7,1)))
    v=[(x,y,-T) for x,y in pts]+[(x,y,T) for x,y in pts]
    f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return add(v,f,k)
def beam(L,B,T,k):
    v=[(x,y,z) for z in(-T,T) for x,y in((-L,-B),(L,-B),(L,B),(-L,B))]
    return add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
obs=[]
diag=math.radians(42); CLEAR=mode=='frame'
def put(ob,p,r,k=1):
    ob.location=p; ob.rotation_euler=r; obs.append((ob,Vector(p),Euler(r),R.uniform(0,6.28),R.uniform(.03,.10)*k*.6,1))
def tone(): return R.choice([mats[0],mats[0],mats[1],mats[1],mats[2],mats[2],mats[3],mats[4],mats[4]])
def rim():
    s=R.uniform(0,1)
    if s<.36: return R.uniform(-4.6,4.6),R.choice([-1,1])*R.uniform(2.25,2.9)
    return R.choice([-1,1])*R.uniform(4.0,4.9),R.uniform(-2.6,2.6)
ribs=None
if mode in('word','tiles','shield','ring'):
    w2,h2=1024,512; y,x=np.mgrid[0:h2,0:w2]; u=x/w2; v=y/h2
    n=34; q=u*n; cell=np.floor(q); fr=q-cell; uu=(cell+.5+(fr-.5)*-1.6)/n
    wave=.5+.22*np.sin(uu*5.2+.6); g=np.exp(-((v-wave)/.20)**2)*(.25+.75*np.exp(-((uu-.42)/.33)**2)); g=g*(.35+.65*(1-fr)**1.3)
    im=np.zeros((h2,w2,4),np.float32); im[...,3]=1
    for i,(cv,p) in enumerate([(.02,2.2),(.40,1.35),(1.0,1.0)]): im[...,i]=(g**p)*cv*(1.1 if i==2 else .9)
    im[...,0]+=g**5*.5; im[...,1]+=g**4*.4; im[...,:3]+=np.array([.001,.006,.02])
    ti=bpy.data.images.new('ribs',w2,h2,float_buffer=True); ti.pixels.foreach_set(im.ravel()); ti.update()
    m=bpy.data.materials.new('glow'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e2=t.nodes.new('ShaderNodeTexImage'); e2.image=ti; em=t.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value=1.5; oo=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e2.outputs[0],em.inputs[0]); t.links.new(em.outputs[0],oo.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,-4)); ribs=bpy.context.object; ribs.scale=(16,9,1); ribs.data.materials.append(m)
if mode=='full':
    for i in range(120):
        z=R.uniform(-7,.6); f=(9-z)/9; ob=shard(R.uniform(.8,2.4),R.uniform(.4,1.3),R.uniform(.02,.07),tone())
        put(ob,(R.uniform(-4.6,4.6)*f,R.uniform(-2.7,2.7)*f,z),(R.uniform(-.8,.8),R.uniform(-.8,.8),diag+R.choice([0,0,0,math.pi/2])+R.uniform(-.35,.35)))
    for i in range(42):
        z=R.uniform(-4,2.2); f=(9-z)/9; ob=beam(R.uniform(1.4,4.4),R.uniform(.03,.13),R.uniform(.03,.10),R.choice([mats[4],mats[4],mats[0],mats[5],mats[1]]))
        put(ob,(R.uniform(-4.6,4.6)*f,R.uniform(-2.7,2.7)*f,z),(R.uniform(-.5,.5),R.uniform(-.4,.4),diag+R.choice([0,0,math.pi/2])+R.uniform(-.2,.2)))
if mode in('frame','word','shield'):
    k=1 if CLEAR else .75
    for i in range(int(66*k)):
        x,y=rim(); put(shard(R.uniform(.5,1.35),R.uniform(.28,.72),R.uniform(.02,.05),tone()),(x,y,R.uniform(-1.3,.7)),(R.uniform(-.8,.8),R.uniform(-.8,.8),diag+R.choice([0,0,0,math.pi/2])+R.uniform(-.35,.35)))
    for i in range(int(30*k)):
        x,y=rim(); put(beam(R.uniform(.7,1.7),R.uniform(.02,.07),R.uniform(.02,.06),R.choice([mats[4],mats[4],mats[0],mats[1]])),(x,y,R.uniform(-.6,1)),(R.uniform(-.5,.5),R.uniform(-.4,.4),diag+R.choice([0,0,math.pi/2])+R.uniform(-.2,.2)))
clear=glass('clear',(.93,.985,1))
lit=glass('lit',(.60,.90,1),0,.04); lb=lit.node_tree.nodes['Principled BSDF']; lb.inputs['Emission Color'].default_value=(.06,.50,1,1); lb.inputs['Emission Strength'].default_value=.42
tick=glass('tick',(.1,.95,.8),0,.05); lb=tick.node_tree.nodes['Principled BSDF']; lb.inputs['Emission Color'].default_value=(.02,1,.62,1); lb.inputs['Emission Strength'].default_value=.75
if mode=='word':
    fo=bpy.data.fonts.load(A.font); L=WORD.split('|')
    for i,l in enumerate(L):
        cu=bpy.data.curves.new('t','FONT'); cu.body=l; cu.font=fo; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.17; cu.bevel_depth=.035; cu.bevel_resolution=3; cu.size=1
        ob=bpy.data.objects.new('t',cu); S.collection.objects.link(ob); cu.materials.append(lit); bpy.context.view_layer.update()
        sc=min(6.3/ob.dimensions.x,(1.75 if len(L)<2 else 1.45)/ob.dimensions.y); cu.size=sc; cu.offset=.0
        put(ob,(0,(len(L)-1)*.85-i*1.7,.3),(-.06,.12 if i%2 else -.1,0),.55)
if mode=='tiles':
    for i in range(7):
        bpy.ops.mesh.primitive_cube_add(size=1); ob=bpy.context.object; ob.scale=(2.1,2.1,.42); bpy.ops.object.transform_apply(scale=True); ob.data.materials.append(clear if i%2 else mats[0])
        q=ob.modifiers.new('b','BEVEL'); q.width=.2; q.segments=6; bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_torus_add(major_radius=.5,minor_radius=.09,major_segments=64,minor_segments=16); to=bpy.context.object; to.data.materials.append(mats[4]); bpy.ops.object.shade_smooth()
        p=((i-3)*1.55,(3-i)*.52,(i-3)*.42); r=(-.35,.95,-.25); put(ob,p,r); obs.append((to,)+obs[-1][1:])
if mode=='ring':
    for i,(r1,m) in enumerate([(2.7,mats[2]),(2.1,clear),(1.55,mats[1]),(1.0,clear),(.5,mats[0])]):
        bpy.ops.mesh.primitive_cylinder_add(radius=r1,depth=.34,vertices=128); ob=bpy.context.object; ob.data.materials.append(m); q=ob.modifiers.new('b','BEVEL'); q.width=.09; q.segments=4; q.limit_method='ANGLE'; bpy.ops.object.shade_smooth_by_angle()
        put(ob,(1.0+i*.28,-.3+i*.12,-1+i*.42),(.55,-.62,0),.5)
if mode=='shield':
    P=[(0,2.0),(.5,1.72),(1.0,1.55),(1.6,1.45)]+[(1.6*(1-t**2.3),1.45-3.4*t) for t in [k/14 for k in range(2,15)]]
    full=P+[(-x,y) for x,y in P[::-1] if abs(x)>1e-6]; n=len(full)
    v=[(x,y,-.2) for x,y in full]+[(x,y,.2) for x,y in full]; put(add(v,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mats[0],.09),(0,.1,0),(0,-.28,0),1)
    for x,y,l,r in[(-.42,-.25,.42,-.8),(.32,.12,.85,.9)]: put(beam(l,.15,.13,tick),(x,y,.45),(0,-.28,r),.01)
S.render.film_transparent=CLEAR
if CLEAR: S.cycles.film_transparent_glass=True; S.render.image_settings.color_mode='RGBA'
cam=bpy.data.cameras.new('c'); cam.lens=38; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co
cam.dof.use_dof=mode=='full'; cam.dof.focus_distance=9.5; cam.dof.aperture_fstop=.9
for f in range(f0,f1):
    p=2*math.pi*f/N; t0=time.time()
    for ob,L,E,ph,am,k in obs:
        ob.location=L+Vector((math.sin(p*k+ph),math.cos(p*k+ph*1.7),math.sin(p*k+ph*2.3)))*am*1.6
        ob.rotation_euler=(E.x+math.sin(p*k+ph)*am*1.8,E.y+math.cos(p*k+ph)*am*1.8,E.z+math.sin(p+ph)*am*.4)
    co.location=(.5*math.sin(p),.3*math.cos(p),9); co.rotation_euler=(-math.atan(co.location.y/10),math.atan(co.location.x/10),0)
    S.render.filepath=str(Path(A.out).resolve()/f'{f:04d}.png'); bpy.ops.render.render(write_still=True); print(f'picture {f+1} of {N}, {time.time()-t0:.0f} s',flush=True)
