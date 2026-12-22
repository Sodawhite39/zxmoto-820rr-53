from pathlib import Path
import bpy as b,sys,json,time
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
w=root/'work'
art=w/'motion-frames'
art.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.fps=24
path=root/'kit/预览/53号-逐件拆装.glb'
assert 'FINISHED' in b.ops.import_scene.gltf(filepath=str(path))
info=json.loads((w/'timeline.json').read_text())
rows=json.loads((w/'order.json').read_text())[::-1]
pr={o.name:o for o in s.objects if not o.parent}
dec=[o for o in s.objects if o.parent]
assert len(pr)==123
s.render.engine='BLENDER_WORKBENCH'
s.display.render_aa='FXAA'
s.display.shading.light='STUDIO'
s.display.shading.color_type='OBJECT'
s.display.shading.studio_light='paint.sl'
s.display.shading.show_cavity=True
s.display.shading.cavity_type='SCREEN'
s.display.shading.curvature_ridge_factor=1.2
s.display.shading.curvature_valley_factor=1.3
s.display.shading.show_specular_highlight=True
s.display.shading.show_object_outline=False
s.display.shading.show_shadows=False
s.view_settings.view_transform='Standard'
s.render.film_transparent=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.image_settings.compression=15
s.render.resolution_x=1280
s.render.resolution_y=720
s.render.resolution_percentage=100
cam=b.data.cameras.new('装配检查')
cam.type='ORTHO'
cam.clip_start=.001
cam.clip_end=3.
s.camera=b.data.objects.new(cam.name,cam)
s.collection.objects.link(s.camera)
for o in dec:o.hide_render=True
def convert(p):
    x,y,z=p
    return Vector((x,-z,y))*.001
def pose(i):
    item=info['steps'][i]
    step=item['step']; take=item['move'];fixed=rows[i]['fixed']
    n=take[0];d=item['direction']
    group=len(take)>1
    sign=1 if n.endswith('R') else -1 if n.endswith('L') else -1 if d[2]<-.1 else 1
    if n in ('E42','E32','E22','A12','B12','C12','S12','C06'):sign=-1
    if n=='E12':sign=1
    a,h,z=.69,.46,sign
    if step==2:a,h=.96,.52
    if step==3 and n in ('F02','F05'):a,h=.81,-.46
    if step==4:a,h=-.94,-.29 if n in ('C02','C03') else .31
    if step in (5,8):a,h,z=1.,.32,.82*sign
    if step==6:a,h=-.9,.52
    if step==7:a,h=.84,.53
    if step==9:a,h=-.89,.37
    if step==10:a,h=.71,.35
    if n=='D08':a,h,z=.41,1.18,1.
    if n=='D09':a,h,z=1.45,-.12,.8
    if step==11:a,h=.85,.44
    if step==12:a,h=-.70,.51
    if step==13:a,h=.76,.62
    if step==14:
        a,h,z=1.12,.49,sign*.72
        if n=='H07':a,h=-.78,.46
        if n.startswith('H05'):h=-.52
        if n in ('H06','H02','H21','H22') or group:a,h,z=.85,.48,1.
    if step==15:
        a,h,z=.76,-.42 if n in ('L01','J06') else .32,sign
    if step in (16,17):a,h,z=-.56,.24,sign
    if step==18:a,h,z=-.72,.41,sign
    members=set(fixed+take)
    s.frame_set(item['end']-1)
    for key,o in pr.items():
        o.hide_render=key not in members
        o.color=(.94,.075,.027,1.) if key in take else (.31,.40,.53,1.)
    eye=Vector((a,-z,h)).normalized()
    turn=(-eye).to_track_quat('-Z','Y')
    inv=turn.inverted()
    def pts(k):
        o=pr[k]
        return [o.matrix_world@Vector(p)for p in o.bound_box]
    pp=[inv@(v+convert(off)) for key in take for v in pts(key) for off in item['path_mm']]
    world=[inv@v for key in members for v in pts(key)]
    def span(seq):
        low=Vector(tuple(min(p[j]for p in seq)for j in range(3)))
        high=Vector(tuple(max(p[j]for p in seq)for j in range(3)))
        dif=high-low
        return (low+high)*.5,max(dif.x,dif.y*1280/720)
    focus,w1=span(pp)
    whole,w2=span(world)
    if n=='D08':
        centre=focus
        width=w1*1.20
    elif w2*.97<w1*1.8:centre,width=span(pp+world);width*=1.10
    else:
        width=max(w1*1.36,min(.165,w2*1.03))
        centre=focus
        for j,axis in enumerate([1.,720/1280]):
            room=(width*axis*.88-(max(p[j]for p in pp)-min(p[j]for p in pp)))*.5
            centre[j]+=max(-room,min(room,(whole[j]-centre[j])*.7))
    cam.ortho_scale=width
    s.camera.location=turn@centre+eye
    s.camera.rotation_euler=turn.to_euler()
    return item
def render(i,offset):
    p=art/f'{i:03d}_{offset:02d}.png'
    if p.exists():return
    s.frame_set(info['steps'][i]['start']+offset)
    s.render.filepath=str(p)
    stamp=time.monotonic()
    b.ops.render.render(write_still=True)
    print('SHOTS',i,offset,round(time.monotonic()-stamp,4),flush=True)
mode=sys.argv[-1]
if mode=='test':
    for i in [66,67]:
        item=pose(i)
        for t in [2,33]:render(i,t)
else:
    for i,info1 in enumerate(info['steps']):
        item=pose(i)
        end=item['end']-item['start']
        if mode=='draft':times=[2,end-2]
        elif end==23:times=[2]
        elif end==71:times=[2,*range(6,32),35,*range(41,64),67]
        else:times=[2,*range(6,end-7),end-2]
        for t in times:render(i,t)
