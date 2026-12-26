"""Render nominal CAD to transparent PNGs. Blender 5.1 -b --factory-startup -P film.py -- mount or camera"""
from pathlib import Path
import bpy, math, json, sys, os, time, tempfile
import numpy as np
from mathutils import Vector
from math import sin, cos, radians, pi
args=sys.argv[sys.argv.index('--')+1:]
kind=args[0]
camonly=kind.startswith('camera')
FPS=24
N=15*FPS
base=Path(__file__).resolve().parent
out=Path(os.environ.get('R20_RENDER_DIR',tempfile.gettempdir()))/'r20-grille-movie'/kind
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
for renderer in ('OPTIX','CUDA'):
    try:
        prefs.compute_device_type=renderer
        prefs.get_devices()
        for d in prefs.devices:d.use=d.type==renderer
        if any(d.use for d in prefs.devices):
            sc.cycles.device='GPU'
            break
    except Exception:pass
sc.render.resolution_x=1920
sc.render.resolution_y=1080
sc.render.resolution_percentage=100
sc.render.film_transparent=True
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.image_settings.compression=7
sc.render.fps=FPS
sc.cycles.samples=int(os.environ.get('R20_SAMPLES','8'))
sc.cycles.use_denoising=True
sc.cycles.use_adaptive_sampling=False
sc.cycles.max_bounces=3
sc.cycles.transparent_max_bounces=8
sc.cycles.diffuse_bounces=1
sc.cycles.glossy_bounces=2
try:
    sc.cycles.denoiser='OPTIX'
    sc.cycles.denoising_use_gpu=True
except Exception: pass
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Softbox')
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.68,.77,.86,1)
bg.inputs[1].default_value=.62
camera=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'))
sc.collection.objects.link(camera)
sc.camera=camera
camera.data.type='ORTHO'
camera.data.clip_start=.01
camera.data.clip_end=120
def light(label,loc,power,size,col,sy=None):
    data=bpy.data.lights.new(label,'AREA')
    data.energy=power
    data.color=col
    data.shape='RECTANGLE'
    data.size=size
    data.size_y=sy or size
    obj=bpy.data.objects.new(label,data)
    sc.collection.objects.link(obj)
    obj.location=loc
    obj.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
light('Key',(-3.4,-4,5.5),560,4.3,(1,.94,.87),3)
light('Rim',(1,3.2,3.4),465,5,(.74,.89,1),1.15)
light('Edge',(4.3,-1,1),260,1.2,(.89,.95,1),5.2)
light('Bounce',(-3,2,-2.5),170,3.6,(.80,.9,1))
light('Face',(.8,-4,-1.5),100,3.2,(1,.93,.87))
def linear(x):
    c=int(x,16)/255
    return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
materials={}
def material(p):
    name=p.get('original',p['name'])
    code=int(name[:2])
    cube='original' in p
    col=p['color'].lstrip('#')
    metal=(cube and code in [1,6,9,31,33,34,37,41]) or (not cube and code in (2,8,9,10,11))
    gloss=cube and code in (3,7,15)
    if code==2 and not cube:col='a7b2bc'
    if not cube and code in (5,7):col='0a7875'
    if not cube and code==1:col='3b434a'
    key=col,metal,gloss
    if key in materials:return materials[key]
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    bs=tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=tuple(linear(col[i:i+2]) for i in (0,2,4))+(1,)
    bs.inputs['Roughness'].default_value=.28 if metal else (.17 if gloss else .39)
    bs.inputs['Metallic'].default_value=.79 if metal else .06
    if gloss:bs.inputs['Coat Weight'].default_value=.38
    if cube and code==3:
        bs.inputs['Alpha'].default_value=.095
    materials[key]=m
    return m
def camoffset(p):
    # Axial diagram offsets. Keep chips with their boards and bonded rings with their optics.
    n=p['original']
    i=int(n[:2])
    mean=sum(p['tri'][2::3])/len(p['tri'][2::3])-6.5875
    if i==5:
        if 'Window bond' in n:return -126
        if 'Rear bond' in n or 'Spreader seal' in n:return 84
        if 'Front seal' in n:return 0
        if 'Camera seat' in n:return 46
        if 'shoulder' in n or 'thermal bond' in n or 'heat spreader' in n or 'Spreader bond' in n:return -80
        return -48
    if i in (17,18):return -80 if mean<10 else (46 if mean>26 else -80)
    if i in (8,12,13,16) or 19<=i<=24:return 46
    if i==9:return 84 if mean>56 else 77
    if i in (10,11,25,26,27):return 84
    if i in (35,36,42):return 0
    if i>=28:return 65
    return {1:-48,2:0,3:-126,4:-106,6:-66,7:-66,14:-80,15:-80}.get(i,0)
items=[]
data=json.loads((base/'meshes.json').read_text(encoding='utf-8'))
for p in data:
    if p['variant']=='B' or (camonly and 'original' not in p):continue
    v=np.asarray(p['tri']).reshape(-1,3)
    v=v[:,[0,2,1]]*.01
    if camonly:v[:,1]-=.065875
    verts,ix=np.unique(v,axis=0,return_inverse=True)
    faces=ix.reshape(-1,3)[:,::-1]
    mesh=bpy.data.meshes.new(p['name'])
    mesh.from_pydata(verts.tolist(),[],faces.tolist())
    mesh.update()
    obj=bpy.data.objects.new(p.get('original',p['name']),mesh)
    sc.collection.objects.link(obj)
    obj.data.materials.append(material(p))
    if 'original' not in p or p.get('original','')[:2] in ['02','25','28','31','32','33','36','29','30']:
        mod=obj.modifiers.new('Edge highlight','BEVEL')
        mod.width=.004 if 'original' not in p and p['name'][:2] in ['01','02','05','07'] else .0013
        mod.segments=3
        mod.limit_method='ANGLE'
        mod.angle_limit=.55
        mod.harden_normals=True
        obj.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    delta=(camoffset(p) if camonly else p['shift'][2])*.01
    items.append((obj,delta,verts.min(axis=0),verts.max(axis=0)))
def ease(t):
    t=max(0,min(t,1))
    return t*t*(3-2*t)
def pose(t):
    # Full revolution over seconds 2.5 to 13.0 with the part spacing held constant.
    e=ease((t-.55)/1.95)*(1-ease((t-13)/1.85))
    a=max(0,min(1,(t-2.5)/10.5))
    turn=.8*a+.2*ease(a)
    theta=radians((33 if not camonly else 35) + (22 if not camonly else 24)*e + 360*turn)
    elev=radians(18+e*(5+5*sin(2*theta+.7)))
    direction=Vector((sin(theta)*cos(elev),-cos(theta)*cos(elev),sin(elev)))
    right=np.array([cos(theta),sin(theta),0])
    up=np.array([-sin(theta)*sin(elev),cos(theta)*sin(elev),cos(elev)])
    mid=[];radius=[]
    for obj,delta,lo,hi in items:
        obj.location=(0,delta*e,0)
        mid.append((lo+hi)/2+np.array(obj.location))
        radius.append((hi-lo)/2)
    basis=np.array([right,up]).T
    c=np.array(mid)@basis
    r=np.array(radius)@abs(basis)
    low=(c-r).min(axis=0)
    high=(c+r).max(axis=0)
    return basis@((low+high)/2),direction,max((high-low)*[1.14,1.42*16/9])
# Use a smooth envelope around frame extents to keep the orbit centered.
track=[pose(i/FPS) for i in range(N)]
def render(i):
    center,direction,scale=pose(i/FPS)
    indices=np.arange(-11,12)
    weights=np.exp(-.5*(indices/4.7)**2)
    weights/=sum(weights)
    near=[track[min(N-1,max(0,i+j))] for j in indices]
    center=sum(w*a[0] for w,a in zip(weights,near))
    scale=sum(w*a[2] for w,a in zip(weights,near))
    camera.location=Vector(center)+direction*12
    camera.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=scale
    sc.render.filepath=str(out/f'{i:04}.png')
    bpy.ops.render.render(write_still=True)
start=time.monotonic()
for i in (map(int,args[1:]) if len(args)>1 else range(N)):
    render(i)
    print('Frame',i,'elapsed',round(time.monotonic()-start,2),flush=True)
