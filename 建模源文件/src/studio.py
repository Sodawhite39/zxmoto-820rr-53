"""Run in Blender 5 with --background --factory-startup --python src/studio.py -- side hero."""
import bpy as b,sys,math,json,numpy as np
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'src'))
from finishes import coating,texture
W=ROOT/'work'
K=ROOT/'kit'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['side']
final='final' in args
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
if 'metal' in args:
    pref=b.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='METAL';pref.refresh_devices()
    for d in pref.devices:
        d.use=d.type=='METAL'
        print('Device:',d.name,d.use,flush=True)
    if any(d.use for d in pref.devices):s.cycles.device='GPU'
s.cycles.samples=32 if final else 6
s.cycles.use_denoising=True
s.cycles.max_bounces=6
s.cycles.transparent_max_bounces=7
s.render.resolution_percentage=100
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='MILLIMETERS'
s.world=b.data.worlds.new('中性天光')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.76,.841,.987,1);bg.inputs[1].default_value=.124
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - High Contrast'
s.view_settings.exposure=-.084
idx='09'
factor=.48
camera_color=(.13,.153,.188,1) if 'dark' not in args else (.018,.023,.031,1)
world=s.world.node_tree
env=world.nodes.new('ShaderNodeTexEnvironment')
env.image=b.data.images.load(str(ROOT/'src'/('studio_small_'+idx+'_1k.hdr')))
env.image.pack()
env.image.filepath='//studio_small_'+idx+'_1k.hdr'
env.location=(-686,246)
mapping=world.nodes.new('ShaderNodeMapping')
mapping.location=(-980,310)
mapping.inputs['Rotation'].default_value[2]=2.91 if 'cross' not in args else .38
tex=world.nodes.new('ShaderNodeTexCoord');tex.location=(-1210,238)
world.links.new(tex.outputs['Generated'],mapping.inputs[0])
world.links.new(mapping.outputs[0],env.inputs[0])
sep=world.nodes.new('ShaderNodeLightPath');sep.location=(-700,-115)
mix=world.nodes.new('ShaderNodeMixRGB');mix.location=(-355,110)
world.links.new(env.outputs[0],mix.inputs[1]);world.links.new(sep.outputs[0],mix.inputs[0])
mix.inputs[2].default_value=(*[x/factor for x in camera_color[:3]],1)
world.links.new(mix.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=factor
def linear(x):
    return tuple(((int(x[j:j+2],16)/255+.055)/1.055)**2.4 for j in [1,3,5])
def material(name,c,metal=0,rough=.33,coat=0):
    m=b.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*linear(c),1)
    p=m.node_tree.nodes['Principled BSDF']
    for key,value in [('Base Color',m.diffuse_color),('Metallic',metal),('Roughness',rough),('Coat Weight',coat)]:
        p.inputs[key].default_value=value
    return m
def collection(name):
    g=b.data.collections.new(name)
    s.collection.children.link(g)
    return g
def move(o,g):
    for c in list(o.users_collection):c.objects.unlink(o)
    g.objects.link(o)
def aim(o,t):
    o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
base=collection('00 · 影棚')
names={'A':'前轮','B':'后轮','C':'后摇臂与传动','D':'前叉与转向','E':'主车架','F':'动力总成','S':'驻车架','G':'油箱与座垫','H':'车头','J':'整流罩','K':'车尾','L':'排气与脚踏'}
groups={k:collection(k+' · '+v) for k,v in names.items()}
dressed='bare' not in args
art=collection('Z · 贴花示意（纸质，非 STL）')
paint=json.loads((W/'paint.json').read_text()) if dressed else {}
data=json.loads((W/'scene.json').read_text())
b.ops.import_scene.gltf(filepath=str(W/('dressed.glb' if dressed else 'running.glb')),merge_vertices=False)
obs={o.name:o for o in s.objects if o.type=='MESH'}
assert set(obs)==set(data)|set(paint),(set(obs)-set(data)-set(paint))
marks={k:obs.pop(k) for k in paint}
paints={}
def accents(o,n):
    # Optional scale-model brushwork. Paint assigned only to faces of printable parts.
    if n[:3] not in ('H01','H03','H07','A03','B03','D10','D01','D04','D05','D07','D08','L01','L02','L03','L04','L05','L06',
        'L07','C01','C05','C06','C07','G03','J02','F03','G01','S03','A11','B11','C11','E11','E21','E31','E41','S11','J07','D11','E02','D02','D03'):return
    allfaces=o.data.polygons
    ctr=np.empty(len(allfaces)*3,np.float32)
    allfaces.foreach_get('center',ctr)
    a=np.array(o.matrix_world)
    p=(ctr.reshape(-1,3)@a[:3,:3].T+a[:3,3])[:,[0,2,1]]*[1000.,1000.,-1000.]
    x,y,z=p.T
    z=np.abs(z)
    face=np.zeros(len(allfaces),np.int32)
    def coat(mask,color,metal=.71,rough=.26):
        if not mask.any():return
        if color not in paints:paints[color]=material('补色 '+color,color,metal,rough,.1)
        o.data.materials.append(paints[color])
        face[mask]=len(o.data.materials)-1
    titanium='#1d2027'; brass='#bc8731'; alu='#cbc9c6'; iron='#56575c'
    k=n[:3]
    if k=='H03':
        coat((x<238.9)&(x>238.8),'#08090b',.15,.53)
        coat((x>239.68)&(x<239.76),'#444951',.55,.46)
    if k=='H07':
        led=(x>201.944)&(x<201.985)&(np.abs(y-158.21)<.315)&(z<7.35)
        coat(led&(z<2.5),'#7ad8b3',.28,.21)
        coat(led&(z>=2.5)&(z<5),'#ffd274',.25,.22)
        coat(led&(z>=5),'#ee392d',.28,.22)
    if k in ['S11','A11','B11','C11','E11','E21','E31','E41']:
        x0,y0={'S11':(-62,7.37),'A11':(1420/6,50),'B11':(0,54),'C11':(84,71),'E11':(88,109),'E21':(148,111),
              'E31':(104,85),'E41':(143,86)}[k]
        dist=np.hypot(x-x0,y-y0)
        coat(dist<=2.65,'#12161a',.91,.235)
        coat((dist>2.65)&(dist<5.62),'#73777a',.94,.205)
        if k[0] in 'ABCS':
            rim=z-{'A':26.5,'B':30.5,'C':30.65,'S':36.86}[k[0]]
            coat((dist>4.51)&(rim<1.69),'#292d31',.92,.265)
            coat((dist>2.22)&(rim>2.35),'#b7b8ba',.96,.216)
            coat((rim>1.05)&(dist<2.24),'#111318',.8,.28)
    if k in ['L01','L02','L03','L04']:
        t=-(x-39)*math.cos(math.pi/6)+(y-72.32)*.5
        rad=np.hypot((x-39)*.5+(y-72.32)*math.cos(math.pi/6),z-43.9)
        if k=='L03':
            coat((t<5.7)|(t>43.78),'#797573',.95,.24)
            coat(((t>5.4)&(t<8.88))|((t>40.23)&(t<43.7)),'#d2d3d6',.952,.19)
            coat((((t>6)&(t<8))|((t>41)&(t<43)))&(rad<11.24),iron)
        if k=='L04':
            coat((rad<6.68)&(t>45.6),'#5e5e62',.87,.234)
            coat(rad<4.28,'#10131b',.37,.535)
        if k=='L02':
            coat(t> -10.21,'#3f555f',.86,.21)
            coat((t> -7.47)&(t< -3.05),'#385783',.91,.253)
            coat((t> -3.5)&(t< -.19),'#504354',.87,.235)
            coat((t< -9)&(t> -16),'#7d6b54',.85,.237)
            coat((t< -16)&(t> -22.48),'#49586b',.92,.235)
            coat((rad>5.94)&(z>39)&(t> -8.3),'#baaea4',.91,.19)
            coat(z<37.1,titanium)
    if k=='S03':
        r=np.hypot(x-20.84,y-6.94)
        coat(r<5.08,alu)
        coat(r<1.78,titanium)
    if k=='L07':
        for a,b in [(45.01,119.86),(56.82,120.54),(22.22,92.63)]:
            coat(np.hypot(x-a,y-b)<1.27,titanium)
    if k=='L06':
        coat((z>39.28)&(x<68),'#b5b4b3',.887,.268)
        coat((z>40)&(x>80),'#171921',.18,.43)
        coat((z>41)&(np.hypot(x-62.8,y-68.52)<1.68),titanium)
    if k=='L05':
        coat((z>34.21)&(z<35.05),'#585a61')
        for a,b in [(84,94),(94,89),(68,80.52)]:
            coat((z>36.14)&(np.hypot(x-a,y-b)<3.6),'#73767e',.915,.204)
            coat((z>35.82)&(np.hypot(x-a,y-b)<1.65),titanium)
    if k=='C01':
        coat((z>27.64)&(z<28.7)&(x>15)&(x<51)&(y<62.5),'#25262d',.6,.38)
        coat((z>28.7)&(z<29.29)&(x<8.2),iron)
        coat((z>32.8)&(np.hypot(x-12,y-48)<4.18),titanium)
    if k=='C06':
        coat(z>21.0,'#816a42',.86,.264)
        coat(z>21.48,'#c4ad6c',.92,.212)
        coat((x>53)&(np.hypot(x-62,y-62)<9.32),iron)
    if k=='C05':
        coat(z>31.16,iron)
        coat((z>28.6)&(y<40.2)&(x<19.5),'#90846d',.92,.26)
        coat((x>25)&(y<50.3),'#16171b',.38,.37)
    if k=='F03':
        r=np.hypot(x-(116 if n[-1]=='R' else 118),y-61)
        coat((r>9.74)&(z>23.9),iron)
        coat((r>13.28)&(z>24.62),alu)
        coat((r<4.38)&(z>28),brass)
        coat((r<2.48)&(z>28.5),titanium)
    if k=='G03':
        r=np.hypot(x-123,z)
        coat((r>5.13)&(y>163.97),alu,.94,.214)
        coat((r<5.15)&(y>164.63),'#444953',.91,.23)
        coat((r>6.1)&(y<164.42),titanium)
    if n=='H01':
        d=np.stack([x-229.571,y-154.7,z-24.14],axis=1)
        axis=np.array([.62258,.62478,.47121])
        dist=d@axis
        r=np.linalg.norm(d-dist[:,None]*axis,axis=1)
        coat((dist> -1.32)&(dist<.4)&(r<2.38),titanium)
        coat((dist> -.2)&(dist<.21)&(r<1.47)&(r>.59),iron)
    if k in ('A03','B03') and n!='B03L':
        rad=np.hypot(x-(1420/6 if n[0]=='A' else 0),y-(50 if n[0]=='A' else 54))
        coat(rad<(22 if n[0]=='A' else 12.57),'#11151b',.787,.278)
        if n[0]=='A':
            theta=np.arctan2(y-50,x-1420/6)
            dt=theta%(np.pi/3)-np.pi/6
            dist=np.hypot(rad*np.cos(dt)-20.12,rad*np.sin(dt))
            coat((dist<2.67)&(z>11.52),'#d8d8d5',.95,.2)
            coat((dist<1.19)&(z>10.97),titanium)
            dist=np.hypot(rad*np.cos(dt)-10.44,rad*np.sin(dt)+6.24)
            coat((dist<2.28)&(z>11.63),'#b6b7b9')
            coat((dist<.96)&(z>11),titanium)
        elif n=='B03R':
            theta=np.arctan2(y-54,x)
            dt=(theta+np.pi/8)%(np.pi/4)-np.pi/8
            dist=np.hypot(rad*np.cos(dt)-10.28,rad*np.sin(dt)-1.47)
            coat((dist<2.21)&(z>17.45),'#a3a3a1',.91,.23)
            coat((dist<.79)&(z>16.9),titanium)
    if n[0]=='D':
        a=math.radians(24)
        u=(x-1420/6)*math.cos(a)+(y-50)*math.sin(a)
        v=(y-50)*math.cos(a)-(x-1420/6)*math.sin(a)
        if n[:3]=='D01':
            coat(v>123.9,brass)
            coat((v>124)&(np.hypot(u,z-21.75)<1.36),titanium)
            coat(v<11.4,'#9da2a8',.89,.223)
            coat((v>16.19)&(v<18.5),iron)
            coat((v>5.87)&(v<9.37)&(np.abs(u)<3.04)&(z>23.99),titanium)
            coat((v>11.34)&(v<15.8),'#bdbebd',.92,.205)
        if k=='D05':
            coat((z>21.6)&(v<39.06),'#525461',.94,.22)
        if k in ('D02','D03'):
            base=43.1 if k=='D02' else 82.15
            coat(v<base+2.09,'#714126',.88,.204)
            coat((v>base+2)&(v<base+3.05),titanium)
        if n[:3]=='D04':
            coat((v<21.5)&(u> -19.3)&(z>22.87),'#aaafb3',.89,.24)
            coat((v>21.48)&(v<67.6),'#111214',.031,.434)
            coat((v>67.5)|(v>19.64)&(v<22.91),iron)
            coat((z>27.55)&(u< -16.17),'#a89d8d',.8,.238)
            for aa,bb in [(-23.65,3.14),(-19.23,17.2),(-11,3),(-9,14)]:
                coat((z>25.3)&(np.hypot(u-aa,v-bb)<1.41),titanium)
        if n=='D08':
            coat(v>118.,iron)
            coat((v>119.48)&(np.hypot(u+14,z)<2.52),titanium)
        if n[:3]=='D10':
            coat((u>3.)&(z>39.)|(u> -1.7)&(z>42.)&(v<124),iron)
            coat((v>123.31)&(np.hypot(u-3.76,z-36.16)<2.59),brass)
            coat((u< -4.)&(z<38.47)&(z>32.47)&(v>126.37),'#af1720' if n.endswith('R') else iron,.22)
            coat((z>60.)&(z<62.)&(u< -6.3),titanium)
            coat((u< -5.95)&(v>118.3)&(z<31),'#141516',.17,.44)
            coat((z<11)&(v>119)&(u< -4),alu)
            if n=='D10R':
                coat((v>127.24)&(v<132.31)&(np.hypot(u+.14,z-38.67)<4.34),'#d3b582',.04,.35)
    allfaces.foreach_set('material_index',face)
materials={}
for key,o in obs.items():
    desc,h,group=data[key]
    o.name=key+' · '+desc
    o.data.name=key
    move(o,groups[group])
    if dressed:
        label,tint,metal,rough,coat,kind=coating(key,h)
    else:
        label,tint,metal,rough,coat,kind=h,h,.04,.45,.04,''
    if label not in materials:
        m=material(label,tint,metal,rough,coat)
        if kind:texture(m,kind,final and 'draw' not in args)
        if h=='#102864':m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.18
        materials[label]=m
    o.data.materials.clear()
    o.data.materials.append(materials[label])
    if dressed:accents(o,key)
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(36))
    o['part_id']=key
    o['print_file']='parts/'+key+'.stl'
    if key[1:3]!='01' or key[0] not in 'AB':
        bev=o.modifiers.new('边缘高光','BEVEL')
        bev.width=.00021
        bev.segments=3 if final else 2
        bev.harden_normals=True
        bev.angle_limit=math.radians(38)
        bev.use_clamp_overlap=True
        n=o.modifiers.new('平滑法线','WEIGHTED_NORMAL')
        n.keep_sharp=True
b.ops.object.select_all(action='DESELECT')
for o in obs.values():o.select_set(True)
b.context.view_layer.objects.active=next(iter(obs.values()))
b.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS')
b.ops.object.select_all(action='DESELECT')
ink={}
for mark,o in marks.items():
    key=mark.split('_')[1]
    if key=='G02L':key='G02'
    color=paint[mark]
    move(o,art)
    if color not in ink:ink[color]=material('贴花 '+color,color,.06,.268,.28)
    o.data.materials.clear();o.data.materials.append(ink[color])
    o.parent=obs[key]
    o.matrix_parent_inverse=obs[key].matrix_world.inverted()
if '#759db6' in materials and dressed:
    m=materials['#759db6']
    shader=m.node_tree.nodes['Principled BSDF']
    shader.inputs['Transmission Weight'].default_value=.992
    shader.inputs['Metallic'].default_value=.0
    shader.inputs['Roughness'].default_value=.061
    shader.inputs['IOR'].default_value=1.48
    shader.inputs['Base Color'].default_value=(.935,.97,1.,1)
b.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.0001))
ground=b.context.object
ground.name='无影台面'
surf=material('影棚地面','#989ea6' if 'dark' not in args else '#626975',.062,.519)
if 'draw' not in args:texture(surf,'floor')
if 'draw' not in args:
    tr=surf.node_tree
    out=tr.nodes['Material Output'];brdf=tr.nodes['Principled BSDF']
    fade=tr.nodes.new('ShaderNodeMapRange');fade.location=(-111,481)
    fade.inputs[1].default_value=.51
    fade.inputs[2].default_value=1.87
    geo=tr.nodes.new('ShaderNodeTexCoord');geo.location=(-748,602)
    length=tr.nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';length.location=(-384,597)
    tr.links.new(geo.outputs['Object'],length.inputs[0])
    tr.links.new(length.outputs['Value'],fade.inputs[0])
    em=tr.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=camera_color;em.location=(47,292)
    group=tr.nodes.new('ShaderNodeMixShader');group.location=(451,131);out.location=(703,112)
    tr.links.new(fade.outputs[0],group.inputs[0]);tr.links.new(brdf.outputs[0],group.inputs[1])
    tr.links.new(em.outputs[0],group.inputs[2]);tr.links.new(group.outputs[0],out.inputs[0])
ground.data.materials.append(surf)
move(ground,base)
def light(name,loc,power,size,ht,c):
    b.ops.object.light_add(type='AREA',location=loc)
    o=b.context.object
    o.name=name;o.data.energy=power*.49;o.data.shape='RECTANGLE'
    o.data.size=size;o.data.size_y=ht;o.data.color=c
    aim(o,(.12,0,.082));move(o,base)
    return o
light('主柔光箱',(.08,-.41,.636),4.45,.358,.224,(1,.963,.921))
light('后缘灯',(-.162,.211,.438),5.86,.52,.088,(.863,.941,1))
light('车头轮廓灯',(.429,.239,.27),3.18,.216,.12,(.95,.958,1))
light('前条灯',(.515,-.277,.245),1.47,.065,.36,(.928,.962,1))
light('轮缘灯',(-.346,-.06,.141),1.25,.079,.24,(1,.946,.873))
light('地面反射',(.079,-.357,.048),.186,.297,.032,(.968,.965,1))
fill=light('漫反射补光',(-.096,-.386,.296),2.88,.426,.254,(1,.981,.979))
fill.visible_glossy=False
fill.visible_transmission=False
views={
'trackside':((.248,-1.28,.17),.388,(.118,0,.093),1.692),
'quarter':((-.441,-.877,.323),.386,(.099,0,.083),1.536),
'gallery':((.702,-.724,.284),.369,(.132,0,.089),1.514),
'beauty':((.548,-.914,.262),.387,(.120,0,.095),1.6),
'catalog':((.27,-1.131,.196),.394,(.113,0,.092),1.676),
'drive':((-.225,-.546,.195),.191,(.042,0,.083),1.48),
'bearing':((.45,-.416,.11),.169,(.213,0,.072),1.312),
'chainwork':((-.24,.554,.178),.195,(.048,0,.076),1.52),
'line':((.117,-1.782,.096),.385,(.117,0,.096),1.68),
'headon':((.812,-.568,.288),.352,(.14,0,.089),1.37),
'vignette':((.557,-.66,.381),.284,(.195,0,.134),1.6),
'side':((.109,-1.65,.093),.412,(.109,0,.093),1.73),
'left':((.109,1.65,.093),.412,(.109,0,.093),1.73),
'mask':((1.35,0,.156),.14,(.22,0,.151),1.18),
'profile':((.214,-1.2,.152),.132,(.214,0,.151),1.24),
'visor':((.62,-.22,.314),.15,(.217,0,.151),1.27),
'race':((.685,-.142,.255),.213,(.221,0,.121),1.17),
'portrait':((.706,-.375,.294),.332,(.163,0,.092),1.30),
'hero':((.68,-.92,.38),.403,(.124,0,.091),1.6),
'back':((-.55,.91,.47),.421,(.113,0,.088),1.56),
'front':((1.55,0,.126),.231,(.12,0,.096),1),
'top':((.11,0,1.5),.407,(.11,0,.092),1.95),
'cockpit':((-.48,-.37,.53),.186,(.175,0,.145),1.5),
'frontleft':((.88,.87,.44),.39,(.118,0,.087),1.56),
'detail':((.46,-.56,.22),.216,(.188,0,.128),1.47)}
cams={}
for label,(loc,wide,at,ratio) in views.items():
    b.ops.object.camera_add(location=loc)
    o=b.context.object
    o.name=label;o.data.type='ORTHO';o.data.ortho_scale=wide;o.data.clip_start=.001
    if label in ['trackside','quarter','gallery','beauty','catalog','drive','bearing','chainwork','headon','vignette']:
        o.data.type='PERSP';o.data.lens=36*(o.location-Vector(at)).length/wide
    if label in ('portrait','race'):
        o.data.type='PERSP'
        o.data.lens=71.5 if label=='portrait' else 91.
    aim(o,at)
    move(o,base)
    cams[label]=o
drawings=json.loads((W/'views.json').read_text())
s.camera=cams['hero']
def to_blender(q):
    return Vector((q[0],-q[2],q[1]))*.001
vertices={}
for n,o in obs.items():
    xyz=np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',xyz)
    vertices[n]=xyz.reshape(-1,3)+np.array(o.location)
def fitview(name,spec,margin=1.09):
    loc=to_blender(spec['camera']).normalized()
    q=(-loc).to_track_quat('-Z','Y')
    mat=np.asarray(q.to_matrix())
    pts=np.vstack([vertices[n]+np.array(to_blender(off)) for n,off in spec['offsets'].items()])@mat
    low=pts.min(axis=0);high=pts.max(axis=0)
    t=Vector(mat@((low+high)/2))
    dim=high-low
    width=max(dim[0],dim[1]*spec['aspect'])*margin
    b.ops.object.camera_add(location=loc*1.6+t)
    cam=b.context.object
    cam.rotation_euler=q.to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=width;cam.data.clip_start=.001
    cam.name=name
    move(cam,base)
    return cam,dict(matrix=mat.tolist(),target=list(t),width=width)
exp_cam,_=fitview('exploded',drawings['exploded'])
s.render.resolution_x=2560
s.render.resolution_y=1600
if 'save' in args:
    s['拆解']=0.0
    s.id_properties_ui('拆解').update(min=0.,max=1.,soft_min=0.,soft_max=1.,description="0 整车，1 展开。切换到 exploded 相机可看全貌。中间值为示意。")
    plate_data=json.loads((W/'all.json').read_text())['parts']
    for n,o in obs.items():
        o['打印盘']=plate_data[n]['plate']
        for i,v in enumerate(to_blender(drawings['exploded']['offsets'][n])):
            if not v:continue
            d=o.driver_add('delta_location',i).driver
            a=d.variables.new()
            a.name='amount';a.type='SINGLE_PROP'
            target=a.targets[0]
            target.id_type='SCENE';target.id=s;target.data_path='["拆解"]'
            d.expression='amount * '+str(round(v,9))
    d=ground.driver_add('delta_location',2).driver
    a=d.variables.new();a.name='amount';a.type='SINGLE_PROP'
    a.targets[0].id_type='SCENE';a.targets[0].id=s;a.targets[0].data_path='["拆解"]'
    d.expression='amount * -0.255'
    b.context.view_layer.update()
    b.ops.object.select_all(action='DESELECT')
    for o in base.objects:o.hide_set(True)
    s.camera=cams['hero']
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                a=area.spaces.active
                a.clip_start=.0002
                a.overlay.show_overlays=False
                a.shading.color_type='MATERIAL'
                a.region_3d.view_rotation=cams['hero'].rotation_euler.to_quaternion()
                a.region_3d.view_location=(.115,0,.092)
                a.region_3d.view_distance=.34
                a.region_3d.view_perspective='ORTHO'
    b.context.preferences.filepaths.save_version=0
    s.render.filepath='//render/'
    b.ops.wm.save_as_mainfile(filepath=str(K/'ZXMOTO-53.blend'),compress=True)
for label in args:
    if label not in views:continue
    s.camera=cams[label]
    for n,o in obs.items():
        if n.startswith('S'):o.hide_render=label in ['trackside','quarter','gallery','beauty','line','headon','drive','chainwork','vignette','front','race','portrait','frontleft','back','cockpit','bearing']
    res=(3080 if label in ['trackside','quarter','gallery','beauty','catalog','headon'] else 2450) if final else 1160
    s.cycles.samples=(30 if label in ['trackside','quarter','gallery','beauty','catalog','headon'] else 18) if final else 6
    if label=='front':res=int(.72*res)
    s.render.resolution_x=res
    s.render.resolution_y=round(res/views[label][3])
    name=('plain-' if not dressed else '')+label
    if 'check' in args:name=idx+('R' if 'reverse' in args else '')+name
    s.render.filepath=str(W/(name+'.png'))
    b.ops.render.render(write_still=True)

if 'draw' in args:
    # Guides are rendered from the same objects. Projected anchors are calculated later.
    assert 'save' not in args
    s.render.film_transparent=True
    ground.hide_render=True
    s.render.image_settings.color_mode='RGBA'
    home={n:o.location.copy() for n,o in obs.items()}
    for name,spec in drawings.items():
        if 'every' not in args and name not in args:continue
        target=W/'diagrams'/name
        for n,o in obs.items():
            o.hide_render=n not in spec['offsets']
            if not o.hide_render:o.location=home[n]+to_blender(spec['offsets'][n])
        for n,o in marks.items():o.hide_render=name!='exploded' or o.parent.hide_render
        cam,pr=fitview('step-'+name,spec,1.08 if name=='exploded' else 1.045)
        s.camera=cam
        s.cycles.samples=(24 if name=='exploded' else 12) if final else 4
        s.render.resolution_x=(3400 if name=='exploded' else 1670) if final else 920
        s.render.resolution_y=round(s.render.resolution_x/spec['aspect'])
        pr.update(w=s.render.resolution_x,h=s.render.resolution_y)
        target.with_suffix('.json').write_text(json.dumps(pr,default=float))
        s.render.filepath=str(target.with_suffix('.png'))
        b.ops.render.render(write_still=True)
