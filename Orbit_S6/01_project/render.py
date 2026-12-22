"""Run inside Blender after opening the shot. Optional range after -- is inclusive."""
import bpy as b, sys, time
from pathlib import Path
s=b.context.scene
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
prefs=b.context.preferences.addons['cycles'].preferences
gpu=[]
try:
    prefs.compute_device_type='OPTIX'
    devices=prefs.get_devices_for_type('OPTIX')
    for dev in devices:
        dev.use=dev.type=='OPTIX'
        if dev.use:gpu.append(dev.name)
except (TypeError,RuntimeError):
    gpu=[]
if gpu:s.cycles.device='GPU'
else:
    s.cycles.device='CPU'
    s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.denoising_use_gpu=False
print('RENDER',b.app.version_string,s.name,s.render.resolution_x,s.render.resolution_y,s.render.fps,s.cycles.samples,s.cycles.denoiser,gpu,flush=True)
# Keep original renders intact during manual review.
s.render.filepath='//../rerender/S01/S01_'
if args:s.frame_start,s.frame_end=map(int,args)
t=time.time()
b.ops.render.render(animation=True)
print('FINISHED',s.frame_start,s.frame_end,round(time.time()-t,2),flush=True)
