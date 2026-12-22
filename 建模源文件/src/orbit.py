"""Render the complete kit on its stand, one turn in twelve seconds."""
from pathlib import Path
import bpy as b
from math import sin,cos,pi
from mathutils import Vector
import sys
base=Path(__file__).resolve().parent.parent
folder=base/'work'/'orbit'
folder.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.open_mainfile(filepath=str(base/'kit'/'ZXMOTO-53.blend'),load_ui=False,use_scripts=False)
s=b.context.scene
assert s['拆解']==0
assert len([o for o in s.objects if 'part_id' in o and not o.hide_render])==123
if 'metal' in args:
    prefs=b.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='METAL'
    prefs.refresh_devices()
    for device in prefs.devices:device.use=device.type=='METAL'
    if any(d.use for d in prefs.devices):s.cycles.device='GPU'
# Use the geometric edge radii and keep the full surface textures.
for m in b.data.materials:
    if m.node_tree:
        for n in list(m.node_tree.nodes):
            if n.type=='BEVEL':m.node_tree.nodes.remove(n)
cam=s.objects['gallery']
s.camera=cam
s.cycles.samples=7
s.cycles.use_denoising=True
s.cycles.seed=23
s.cycles.use_animated_seed=False
s.render.use_persistent_data=True
s.render.resolution_x=1440
s.render.resolution_y=960
s.render.resolution_percentage=100
s.render.fps=24
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=20
total=288
for i in range(0,total,36 if 'proof' in args else 1):
    path=folder/f'{i:04d}.png'
    if 'resume' in args and path.exists():continue
    theta=2*pi*(i/total-.125)
    x,y=cos(theta),sin(theta)
    center=Vector((.109,0,.09-.016*x*x))
    radius=Vector((1.07*x,1.07*y,.233+.022*y*y))
    cam.location=center+radius
    cam.rotation_euler=(-radius).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=36*radius.length/(.408+.036*max(-x,0)**3)
    s.render.filepath=str(path)
    b.ops.render.render(write_still=True)

