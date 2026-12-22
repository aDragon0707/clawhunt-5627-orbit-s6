"""Read-only data checks. Invoke on a relocated copy with --disable-autoexec."""
import bpy as b, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=b.context.scene
def named(prefix):
    return [o for o in s.objects if o.name.startswith(prefix)]
def one(prefix):
    a=named(prefix)
    assert len(a)==1,(prefix,len(a))
    return a[0]
def ext(o,axis,fn):
    return fn((o.matrix_world @ Vector(v))[axis] for v in o.bound_box)
def xyz(o):
    return o.matrix_world.translation
root=one('S6   |')
pads=named('Silicone contact')
probe=one('Rubber contact')
play=one('Play symbol')
feet=named('Isolator')
rig=one('Pick rig')
assert len(pads)==len(feet)==2 and len(rig.pose.bones)==4
assert s.camera.animation_data.action and rig.animation_data.action and root.animation_data.action
assert s.render.image_settings.color_depth=='16' and s.render.image_settings.file_format=='PNG'
print('OUTPUT',s.render.filepath)
assert s.render.filepath.replace(chr(92),'/')=='//../04_render/S01/S01_'
assert (s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y)==(1,240,24,1280,720)
assert not b.data.libraries
external=list(b.utils.blend_paths(absolute=False,packed=False))
print('UNPACKED_PATHS',external)
assert not external
assert all(o.data for o in s.objects if o.type in ['MESH','CURVE','ARMATURE','CAMERA'])
assert not any(m.type in ('CLOTH','FLUID','PARTICLE_SYSTEM','NODES','SOFT_BODY') for o in s.objects for m in o.modifiers)
print('SCENE',b.app.version_string,s.name,len(s.objects),'objects',len(b.data.materials),'materials',len(rig.pose.bones),'bones',len(b.data.actions),'actions')
err=[]
margin=[]
seat=[]
button=[]
lift=[]
jaw=[]
sleeve=one('Acoustic sleeve')
for f in range(1,241):
    s.frame_set(f)
    center=xyz(root)
    z=min(ext(o,2,min) for o in feet)
    if f<=24 or f>=79:seat.append(abs(z-(.064 if f>=79 else 0)))
    if 24<=f<=79:
        lift.append(z)
        for o in pads:
            err.append((xyz(o)-center-Vector((.336 if xyz(o).x>0 else -.336,0,.052))).length)
            lip=max((a.matrix_world @ v.co).x for a in named('Passive radiator') if xyz(a).x>0 for v in a.data.vertices)
            jaw.append(abs(min(abs((o.matrix_world @ v.co).x) for v in o.data.vertices)-lip))
    # The body must already clear the platform when its back crosses the leading edge.
    if center.y+.058>-.258 and f<79:assert z>.063999,(f,z)
    if 109<=f<=120:
        button.append(abs(ext(probe,2,min)-ext(play,2,max)))
    if f<86 or f>188:
        for x in [-.33,.33]:
            for y in [-.058,.058]:
                for h in [.005,.099]:
                    p=world_to_camera_view(s,s.camera,center+Vector((x,y,h)))
                    margin.append(min(p.x,p.y,1-p.x,1-p.y))
    if f in [1,23,54,79,109,113,116,120,142,197,240]:
        print('FRAME',f,'base',tuple(round(v,6) for v in center),'probe_gap_mm',round((ext(probe,2,min)-ext(play,2,max))*1000,4),'lit_bars',sum(x.location.y<-.0595 for x in named('Spectrum ')))
print('MEASURE',json.dumps(dict(grip_center_error_mm=1000*max(err),jaw_ring_axial_gap_mm=1000*max(jaw),feet_error_mm=1000*max(seat),button_error_mm=1000*max(button),lift_mm=1000*max(lift),wide_frame_min_margin=min(margin))))
assert max(err+seat+button+jaw)<.00002 and min(margin)>0
print('SCENE_CHECK_OK 240 frames')

# At the lift apex, check evaluated meshes, including the bevel.
from mathutils.bvhtree import BVHTree
s.frame_set(54)
deps=b.context.evaluated_depsgraph_get()
def evaluated(o):
    ob=o.evaluated_get(deps)
    return [ob.matrix_world @ v.co for v in ob.data.vertices]
for pad in pads:
    mesh=pad.evaluated_get(deps).data
    surface=BVHTree.FromPolygons(evaluated(pad),[f.vertices[:] for f in mesh.polygons])
    ds=[surface.find_nearest(v)[3] for ring in named('Passive radiator') for v in evaluated(ring)]
    print('PAD_EVALUATED_NEAREST_MM',pad.name,min(ds)*1000)
    assert min(ds)<.000001
offsets=[]
for tick in range(109*32,120*32+1):
    s.frame_set(tick//32,subframe=tick%32/32)
    offsets.append(min(v.z for v in evaluated(probe))-max(v.z for v in evaluated(play)))
print('CONTACT_32X',len(offsets),'max_abs_mm',1000*max(map(abs,offsets)))
assert max(map(abs,offsets))<.000001
print('CONTACT_CHECK_OK')
