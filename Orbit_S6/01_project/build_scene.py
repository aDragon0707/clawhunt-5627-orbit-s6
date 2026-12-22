"""Build ORBIT S6 from scratch in Blender 5.0.0, with no external resources."""
import bpy as b, math, sys, time
from mathutils import Vector
from math import pi, radians as rad, sin, cos
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'rebuild'
if OUT.exists():raise FileExistsError('Move the previous rebuild before generating again')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='S01 • First play'
s.unit_settings.system='METRIC'
s.render.engine='CYCLES'
s.cycles.samples=20
s.cycles.use_denoising=True
s.cycles.denoiser='OPTIX'
s.cycles.denoising_use_gpu=True
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=1
s.cycles.glossy_bounces=2
s.cycles.use_adaptive_sampling=False
s.cycles.use_animated_seed=False
s.render.use_persistent_data=True
s.render.resolution_x=1280
s.render.resolution_y=720
s.render.resolution_percentage=100
s.render.fps=24
s.frame_start=1
s.frame_end=240
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_depth='16'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=32
s.render.filepath='//../04_render/S01/S01_'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - High Contrast'
s.view_settings.exposure=-.57
b.context.preferences.filepaths.save_version=0
s.world=b.data.worlds.new('Studio fill')
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.38,.46,.6,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.19
def group(name):
    global col
    col=b.data.collections.new(name)
    s.collection.children.link(col)
def put(o,name,p,par=None,m=None):
    o.name=name
    if col not in list(o.users_collection):
        col.objects.link(o)
        for c in list(o.users_collection):
            if c!=col:c.objects.unlink(o)
    if isinstance(par,tuple):
        o.parent,o.parent_bone=par
        o.parent_type='BONE'
        p=Vector(p)-Vector((0,.04,0))
    else:o.parent=par
    o.location=p
    if m:o.data.materials.append(m)
    return o
def empty(name,par=None,p=(0,0,0)):
    o=put(b.data.objects.new(name,None),name,p,par)
    o.empty_display_size=.02
    return o
def mat(name,c,met=0,r=.4,glow=0):
    m=b.data.materials.new(name)
    m.diffuse_color=(*c,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1)
    bs.inputs['Metallic'].default_value=met
    bs.inputs['Roughness'].default_value=r
    if glow:
        bs.inputs['Emission Color'].default_value=(*c,1)
        bs.inputs['Emission Strength'].default_value=glow
    return m
def finish(o,bev):
    if bev:
        mod=o.modifiers.new('Machined edge','BEVEL')
        mod.width=bev
        mod.segments=5
        mod.harden_normals=True
        o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return o
def box(name,p,d,m,par=None,bev=0):
    b.ops.mesh.primitive_cube_add(size=1)
    o=put(b.context.object,name,p,par,m)
    for v in o.data.vertices:
        v.co=Vector([v.co[i]*d[i] for i in range(3)])
    return finish(o,bev)
def cyl(name,p,r,h,m,par=None,bev=0,axis='Z',n=80):
    b.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h)
    o=put(b.context.object,name,p,par,m)
    o.rotation_euler={'Z':(0,0,0),'Y':(pi/2,0,0),'X':(0,pi/2,0)}[axis]
    for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
    return finish(o,bev)
def line(name,points,r,m,par=None,closed=False):
    c=b.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.bevel_depth=r
    c.bevel_resolution=3
    spl=c.splines.new('POLY')
    spl.points.add(len(points)-1)
    for v,p in zip(spl.points,points):v.co=(*p,1)
    spl.use_cyclic_u=closed
    return put(b.data.objects.new(name,c),name,(0,0,0),par,m)
def ring(name,p,r,w,m,par=None,axis='Z'):
    b.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=w,major_segments=96,minor_segments=12)
    o=put(b.context.object,name,p,par,m)
    o.rotation_euler={'Z':(0,0,0),'Y':(pi/2,0,0),'X':(0,pi/2,0)}[axis]
    for f in o.data.polygons:f.use_smooth=True
    return o
def k(o,path,frame,v):
    setattr(o,path,v)
    o.keyframe_insert(data_path=path,frame=frame)
def move(o,keys):
    for f,p in keys:k(o,'location',f,p)
def mesh(name,verts,faces,m,par):
    d=b.data.meshes.new(name)
    d.from_pydata(verts,[],faces)
    d.update()
    return put(b.data.objects.new(name,d),name,(0,0,0),par,m)
# Extruded rounded rectangle in YZ, with a short axial bevel.
def shell(name,x,length,w,h,r,m,par,z=.052,edge=.00065):
    pts=[]
    for u,v,a in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
        for i in range(13):
            t=rad(a+90*i/12)
            pts.append((u*(w/2-r)+r*cos(t),v*(h/2-r)+r*sin(t)))
    n=len(pts)
    vs=[(x+side*length/2,y,z+zz) for side in (-1,1) for y,zz in pts]
    fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=mesh(name,vs,fs+[tuple(reversed(range(n))),tuple(range(n,2*n))],m,par)
    uv=o.data.uv_layers.new(name='Sleeve')
    dist=0
    for i,f in enumerate(list(o.data.polygons)[:n]):
        f.use_smooth=True
        step=(Vector(pts[i])-Vector(pts[(i+1)%n])).length
        for l,coord in zip(f.loop_indices,[(0,dist),(0,dist+step),(length,dist+step),(length,dist)]):uv.data[l].uv=coord
        dist+=step
    return finish(o,edge)
case=mat('Midnight • anodized aluminium',(.025,.061,.08),.68,.29)
black=mat('Graphite elastomer',(.006,.011,.015),.03,.51)
glass=mat('Smoked lens',(.004,.012,.017),.17,.30)
brass=mat('Pale copper • lathed',(.71,.386,.175),.83,.265)
silver=mat('Satin steel',(.41,.51,.55),.88,.25)
ivory=mat('Porcelain enamel',(.82,.76,.63),.22,.28)
orange=mat('Vermilion',(.96,.115,.023),.28,.27)
white=mat('Bone inlay',(.96,.84,.61),.25,.32)
ice=mat('Phosphor • sea glass',(.035,.85,.69),.12,.27,3.8)
amber=mat('Phosphor • tangerine',(1,.24,.035),.04,.28,3.2)
grille=mat('Woven grille • micro perforations',(.04,.071,.084),.48,.39)
nt=grille.node_tree
def node(t,x,y):
    a=nt.nodes.new(t)
    a.location=x,y
    return a
def wire(val,p):
    if isinstance(val,(float,int,tuple)):p.default_value=val
    else:nt.links.new(val,p)
def op(t,a,d,x,y):
    q=node('ShaderNodeMath',x,y)
    q.operation=t
    wire(a,q.inputs[0])
    wire(d,q.inputs[1])
    return q.outputs[0]
xyz=node('ShaderNodeSeparateXYZ',-1450,50)
nt.links.new(node('ShaderNodeTexCoord',-1650,50).outputs['UV'],xyz.inputs[0])
wave=[]
for i,y in [(0,200),(1,-120)]:
    v=op('MULTIPLY',xyz.outputs[i],2*pi/.00255,-1240,y)
    wave.append(op('COSINE',v,0,-1050,y))
v=op('ADD',*wave,-850,130)
ramp=node('ShaderNodeValToRGB',-470,80)
wire(op('MULTIPLY_ADD',v,.5,-660,120),ramp.inputs[0])
ramp.color_ramp.elements[0].position=.1
ramp.color_ramp.elements[0].color=(.002,.004,.005,1)
ramp.color_ramp.elements[1].position=.23
ramp.color_ramp.elements[1].color=(.027,.055,.073,1)
bs=nt.nodes.get('Principled BSDF')
wire(ramp.outputs[0],bs.inputs['Base Color'])
bump=node('ShaderNodeBump',-205,-190)
bump.inputs['Distance'].default_value=.00033
bump.inputs['Strength'].default_value=.45
wire(ramp.outputs[0],bump.inputs['Height'])
wire(bump.outputs[0],bs.inputs['Normal'])
group('01   /   S6     •     enclosure')
root=empty('S6   |   travel')
shell('Monocoque',0,.63,.114,.092,.023,case,root)
shell('Acoustic sleeve',0,.607,.116,.094,.024,grille,root)
for side in [-1,1]:
    shell('Separator',side*.305,.003,.116,.094,.024,black,root)
    shell('Copper collar',side*.308,.003,.117,.095,.024,brass,root)
    shell('End block',side*.319,.021,.116,.094,.024,case,root,edge=.002)
    shell('End pad',side*.3295,.001,.108,.086,.021,black,root,edge=.00025)
    box('Isolator',(side*.241,0,.003),(.088,.071,.006),black,root,.0026)
    for r,w,m in [(.037,.001,brass),(.031,.002,case),(.024,.0007,silver)]:
        ring('Passive radiator',(side*.330,0,.052),r,w,m,root,'X')
    cyl('Diaphragm',(side*.330,0,.052),.022,.002,case,root,.0007,'X')
    for j in range(5):
        box('Cooling slot',(side*(.255+j*.0075),.007,.0991),(.003,.04,.0008),black,root,.00035)
# custom geometric letterforms set into the front of the grille
def arc(a,b,n=24):return [(.5+.5*cos(rad(a+(b-a)*i/n)),.5+.5*sin(rad(a+(b-a)*i/n))) for i in range(n+1)]
glyphs=[ [arc(0,360)], [[(0,0),(0,1),(.58,1),(.83,.95),(1,.8),(1,.68),(.83,.54),(.58,.5),(0,.5)],[(.43,.5),(1,0)]],
[[(0,0),(0,1),(.65,1),(.88,.94),(.98,.8),(.93,.63),(.72,.52),(0,.52)],[(.72,.52),(.95,.43),(1,.27),(.94,.1),(.72,0),(0,0)]],
[[(.5,0),(.5,1)]],[[(0,1),(1,1)],[(.5,1),(.5,0)]]]
for j,g in enumerate(glyphs):
    for path in g:line('ORBIT   /   engraving',[(-.282+j*.017+u*.0105,-.0588,.045+v*.014) for u,v in path],.00093,white,root)
# top deck and mechanical play key
group('02   /   Interface')
def pill(name,mid,r,h,p,rot):
    pts=[(side*mid+r*cos(rad(deg+i*180/40)),r*sin(rad(deg+i*180/40))) for side,deg in [(1,-90),(-1,90)] for i in range(41)]
    n=len(pts)
    vs=[(x,y,side*h/2) for side in (-1,1) for x,y in pts]
    fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=mesh(name,vs,fs+[tuple(reversed(range(n))),tuple(range(n,2*n))],glass,root)
    o.location=p
    o.rotation_euler.x=rot
    for f in list(o.data.polygons)[:n]:f.use_smooth=True
    finish(o,h*.42)
pill('Touch strip',.102,.0275,.003,(0,0,.0994),0)
for side in [-1,1]:

    cyl('Volume key',(side*.058,0,.101),.015,.0025,case,root,.001)
    box('Volume sign',(side*.058,0,.10234),(.013,.0017,.00028),white,root,.00012)
    if side==1:box('Volume sign',(side*.058,0,.10239),(.0017,.013,.00028),white,root,.00012)
ring('Key bezel',(0,0,.101),.022,.0013,brass,root)
key=empty('Play   |   2.4 mm throw',root)
cyl('Play switch',(0,0,.103),.0196,.0057,orange,key,.0015)
cyl('Play symbol',(.001,0,.106),.009,.0003,white,key,.0001,n=3).rotation_euler.z=-pi/2
move(key,[(1,(0,0,0)),(109,(0,0,0)),(113,(0,0,-.0024)),(116,(0,0,-.0024)),(120,(0,0,0))])
pill('Display lens',.100,.0215,.002,(0,-.05845,.052),pi/2)
# LED array sequenced to 120 bpm
for j in range(41):
    x=(j-20)*.005
    a=box('Spectrum %02d'%j,(x,-.05965,.052),(.00295,.00045,.031),ice if j<34 else amber,root,.0002)
    for f in [1,112]+list(range(114,228,3))+[230,240]:
        t=(f-114)/12
        h=.0001 if f<114 or f>=230 else min(1,(f-112)/7,(230-f)/11)*(.12+.46*(.5+.5*sin(.49*j-t*2.1))**2+.18*(1+cos(2*pi*t+j*.08))+.11*sin(4.3*j+3*t)**2)
        k(a,'scale',f,(1,1,max(.0001,h)))
    # Hide the face below the lens in standby.
    for f,y in [(1,-.058),(112,-.058),(114,-.0597),(227,-.0597),(230,-.058)]:
        k(a,'location',f,(x,y,.052))
for j in range(5):
    x=.248+j*.008
    cyl('Status port',(x,-.058,.052),.0026,.001,black,root,.0004,'Y')
    led=cyl('Status LED',(x,-.0586,.052),.00165,.0006,amber if not j else ice,root,.0002,'Y')
    if j:move(led,[(1,(x,-.057,.052)),(111+j*2,(x,-.057,.052)),(113+j*2,(x,-.0586,.052)),(226,(x,-.0586,.052)),(230,(x,-.057,.052))])
group('03   /   Robot     •     pick & play')
# Bone head at origin, tail at +Y 40 mm. Bone-parented parts use tail space.
rigdata=b.data.armatures.new('Servo system')
rig=put(b.data.objects.new('Pick rig',rigdata),'Pick rig',(0,0,0))
b.context.view_layer.objects.active=rig
rig.select_set(True)
b.ops.object.mode_set(mode='EDIT')
for name in ['Carrier','Jaw.L','Jaw.R','Probe']:
    a=rigdata.edit_bones.new(name)
    a.head=(0,0,0)
    a.tail=(0,.04,0)
    if name.startswith('Jaw'):a.parent=rigdata.edit_bones['Carrier']
b.ops.object.mode_set(mode='OBJECT')
bones=rig.pose.bones
path=[(1,(0,-.37,0)),(24,(0,-.37,0)),(40,(0,-.302,.138)),(54,(0,-.024,.186)),(69,(0,.194,.134)),(79,(0,.22,.064)),(86,(0,.22,.064)),(240,(0,.22,.064))]
move(root,path)
rig.parent=root
move(bones['Carrier'],[(1,(0,0,.37)),(15,(0,0,0)),(86,(0,0,0)),(102,(0,0,.58)),(240,(0,0,.58))])
for d,name in [(-1,'Jaw.L'),(1,'Jaw.R')]:
    j=(rig,name)
    move(bones[name],[(f,(d*x,0,0)) for f,x in [(1,.054),(15,.054),(23,0),(80,0),(86,.054)]])
    cyl('Silicone contact',(d*.336,0,.052),.032,.008,black,j,.00045,'X')
    cyl('Piston',(d*.346,0,.052),.023,.017,silver,j,.001,'X')
    box('Fork',(d*.366,0,.161),(.034,.067,.265),ivory,j,.012)
    cyl('Wrist',(d*.369,0,.052),.0335,.036,ivory,j,.003,'X')
    cyl('Hub',(d*.387,0,.052),.025,.004,case,j,.0015,'X')
    cyl('Pivot',(d*.389,0,.052),.016,.003,brass,j,.001,'X')
    cyl('Bearing',(d*.391,0,.052),.009,.002,black,j,.0008,'X',6)
    box('Safety band',(d*.366,0,.123),(.0346,.0676,.013),orange,j,.004)
    box('Telescoping shaft',(d*.366,0,.625),(.025,.048,.75),silver,j,.008)
    for z in [.161,.18,.199]:
        box('Vent',(d*.366,-.03345,z),(.013,.0008,.003),case,j,.00035)
probe=(rig,'Probe')
for name,z,r,h,m in [('Rubber contact',.005,.011,.01,black),('Probe tip',.02,.013,.026,brass),('Sleeve',.055,.018,.056,ivory),('Collar',.082,.019,.008,orange),('Shaft',.366,.012,.56,silver)]:
    cyl(name,(0,0,z),r,h,m,probe,.0015)
move(bones['Probe'],[(f,(0,0,z)) for f,z in [(1,.80),(100,.45),(105,.17),(109,.10615),(113,.10375),(116,.10375),(120,.10615),(127,.21),(138,.62)]])
# Keep the switch and tip on identical cubic curves during contact.
# The four keys of each curve share horizontal tangents and equal handle lengths.
for owner,channel in [(key,'location'),(rig,'pose.bones["Probe"].location')]:
    strip=owner.animation_data.action.layers[0].strips[0]
    bag=strip.channelbag(owner.animation_data.action_slot)
    curve=next(c for c in bag.fcurves if c.data_path==channel and c.array_index==2)
    for point in curve.keyframe_points:
        t,z=point.co
        if t not in (109,113,116,120):continue
        if t!=109:
            point.handle_left_type='FREE'
            point.handle_left=(t-(1 if t==116 else 4/3),z)
        if t!=120:
            point.handle_right_type='FREE'
            point.handle_right=(t+(1 if t==113 else 4/3),z)
    curve.update()
group('04   /   Set    •    terracotta + shell')
sand=mat('Warm limestone',(.67,.477,.32),0,.58)
cream=mat('Shell',(.83,.70,.53),.02,.48)
wall=mat('Clay',(.51,.24,.132),0,.63)
rust=mat('Burnished earth',(.32,.085,.034),.05,.46)
teal=mat('Night teal',(.018,.096,.102),.04,.48)
box('Sweep • floor',(0,0,-.045),(20,20,.09),sand)
cyl('Podium foot',(0,.22,.019),.456,.038,rust,None,.006,n=192)
cyl('Highlight',(0,.22,.033),.46,.005,brass,None,.001,n=192)
cyl('Turntable',(0,.22,.049),.478,.030,cream,None,.006,n=192)
for r in [.411,.42]:
    ring('Orbit inlay',(0,.22,.064),r,.00088,brass)
box('Backdrop',(0,1.52,1.45),(12,.12,3),wall)
cyl('Solar relief',(.31,1.438,.385),.49,.043,orange,None,.009,'Y',192)
cyl('Sun',(.31,1.407,.385),.468,.024,sand,None,.008,'Y',192)
for j in range(46):
    x=-.316-.034*j
    cyl('Acoustic baffle',(x,1.29,.84),.0168,1.68,teal,None,.002,n=32)
for j in range(7):
    box('Wing',(.89+.058*j,1.2,1),(.038,.33,2),rust,None,.007).rotation_euler.z=-.36
group('05   /   Cinematography')
def area(name,p,target,w,h,power,c):
    data=b.data.lights.new(name,'AREA')
    data.energy=power
    data.color=c
    data.shape='RECTANGLE'
    data.size=w
    data.size_y=h
    o=put(b.data.objects.new(name,data),name,p)
    o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    return o
area('Softbox • key',(-.78,-.69,1.48),(0,0,.04),1.0,.54,43,(1,.84,.68))
area('Softbox • rim',(.45,.94,1.05),(0,.12,.1),1.15,.18,43,(1,.77,.52))
area('Strip • cool',(.95,-.35,.65),(0,.05,.15),.22,1,20,(.63,.84,1))
area('Card • eye',(-.15,-1.5,.51),(0,0,.04),1.1,.5,7,(.83,.92,1))
area('Sun • slash',(-1.2,.2,1.06),(.35,.1,0),.14,.14,35,(1,.61,.31))
camdata=b.data.cameras.new('Dolly • 36 mm gate')
cam=put(b.data.objects.new('CAM_S01',camdata),'CAM_S01',(0,0,0))
s.camera=cam
camdata.dof.use_dof=True
camdata.dof.aperture_fstop=10.0
camdata.clip_start=.005
camdata.clip_end=30
target=empty('Aim')
camdata.dof.focus_object=target
con=cam.constraints.new('TRACK_TO')
con.target=target
con.track_axis='TRACK_NEGATIVE_Z'
con.up_axis='UP_Y'
# absolute camera position, target and focal length
for f,p,aim,lens in [
(1,(.63,-1.39,.50),(.045,-.37,.05),51),
(23,(.44,-1.55,.415),(.025,-.37,.084),48),
(46,(.03,-1.51,.418),(0,-.20,.23),49),
(65,(-.48,-1.13,.535),(-.026,.156,.21),51),
(81,(-.58,-.91,.497),(-.04,.22,.135),50),
(96,(-.35,-.52,.536),(-.02,.22,.126),55),
(110,(-.102,-.141,.48),(0,.213,.151),64),
(121,(-.012,-.117,.441),(0,.203,.147),65),
(142,(.086,-.289,.259),(0,.178,.124),61),
(168,(.329,-.625,.264),(.035,.2,.123),50),
(197,(.531,-.845,.37),(.042,.22,.138),52),
(240,(.414,-.963,.401),(.026,.22,.142),54)]:
    k(cam,'location',f,p)
    k(target,'location',f,aim)
    k(camdata,'lens',f,lens)
for f,name in [(1,'01   Approach'),(23,'02   Grip'),(54,'03   Transfer'),(79,'04   Dock'),(113,'05   Press'),(114,'06   Playback'),(230,'07   Standby')]:
    s.timeline_markers.new(name,frame=f)
s.timeline_markers[0].camera=cam
s.frame_set(1)
for screen in b.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA'
            a.spaces.active.overlay.show_overlays=False
            a.spaces.active.shading.color_type='MATERIAL'
b.ops.object.select_all(action='DESELECT')
b.context.view_layer.objects.active=cam
cam.select_set(True)
if 'save' in args:
    for folder in ['01_project','02_assets','03_cache','04_render/S01','05_edit','06_audio','07_output','08_preview']:
        (OUT/folder).mkdir(parents=True,exist_ok=True)
    b.ops.wm.save_as_mainfile(filepath=str(OUT/'01_project'/'Orbit_S6.blend'),compress=True,relative_remap=False)
if 'test' in args:
    p=b.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'
    p.get_devices_for_type('OPTIX')
    for d in p.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU'
    s.cycles.denoiser='OPTIX'
    s.cycles.denoising_use_gpu=True
    s.render.resolution_percentage=100 if 'bench' in args else 40
    s.cycles.samples=16 if 'bench' in args else 5
    for f in map(int,args[args.index('test')+1:]):
        s.frame_set(f)
        s.render.filepath=str(ROOT/'review'/('test_%03d.png'%f))
        b.ops.render.render(write_still=True)

