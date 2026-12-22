"""Cycles coating and substrate library. Object coordinates are in metres."""
def texture(m,kind,hi=False):
    tree=m.node_tree
    put=tree.nodes.new
    link=tree.links.new
    shader=tree.nodes['Principled BSDF']
    rough=shader.inputs['Roughness'].default_value
    shader.inputs['Coat Roughness'].default_value=.146 if kind=='paint' else .208
    coords=put('ShaderNodeTexCoord');coords.location=(-1220,-300)
    vector=coords.outputs['Object']
    bump=put('ShaderNodeBump');bump.location=(-315,-250)
    bump.inputs['Strength'].default_value=.28
    if kind=='weave':
        map=put('ShaderNodeMapping');map.location=(-960,-360)
        map.inputs['Rotation'].default_value=(.16,.69,.055)
        link(vector,map.inputs['Vector'])
        check=put('ShaderNodeTexChecker');check.location=(-738,-320)
        check.inputs['Scale'].default_value=1410
        link(map.outputs['Vector'],check.inputs[0])
        factor=check.outputs['Fac']
        amount=.000017
        var=.088
    else:
        scale,amount,var={'paint':(6100,.000003,.038),'tire':(2720,.000104,.14),
            'textile':(3550,.000144,.18),'metal':(4430,.000009,.087),'brushed':(2610,.000021,.16),
            'rubber':(3480,.000056,.095),'powder':(4100,.000025,.102),'turn':(3080,.000009,.12),
            'floor':(1190,.000089,.098)}[kind]
        if kind=='turn':
            grain=put('ShaderNodeTexWave');grain.location=(-778,-320)
            grain.wave_type='RINGS';grain.rings_direction='Y'
            grain.inputs['Scale'].default_value=scale*.27
            grain.inputs['Distortion'].default_value=.125
            link(vector,grain.inputs['Vector'])
        else:
            if kind=='brushed':
                map=put('ShaderNodeMapping');map.location=(-1020,-360)
                map.inputs['Rotation'].default_value=(0.,-.524,0.)
                map.inputs['Scale'].default_value=(.117,1,1)
                link(vector,map.inputs['Vector']);vector=map.outputs['Vector']
            grain=put('ShaderNodeTexNoise');grain.location=(-784,-320)
            grain.inputs['Scale'].default_value=scale
            grain.inputs['Detail'].default_value=2.4
            link(vector,grain.inputs['Vector'])
        factor=grain.outputs['Fac']
    control=put('ShaderNodeMapRange')
    control.location=(-508,102)
    control.inputs['To Min'].default_value=max(.055,rough-var)
    control.inputs['To Max'].default_value=rough+var
    link(factor,control.inputs['Value']);link(control.outputs[0],shader.inputs['Roughness'])
    bump.inputs['Distance'].default_value=amount
    link(factor,bump.inputs['Height'])
    if hi and kind in ['metal','paint','brushed','powder','turn']:
        bevel=put('ShaderNodeBevel');bevel.location=(-576,-570);bevel.samples=3
        bevel.inputs['Radius'].default_value=.000112 if kind=='metal' else .000158
        link(bevel.outputs['Normal'],bump.inputs['Normal'])
    link(bump.outputs['Normal'],shader.inputs['Normal'])

def coating(key,h):
    k=key[:3]
    if k in ['A01','B01']:return '热熔胎','#1f1f1e',.015,.592,0.,'tire'
    if k in ['A02','B02']:return '锻造轮辋','#10151b',.76,.24,.18,'metal'
    if k in ['A03','B03'] and key!='B03L':return '制动盘','#9c9d9e',.91,.34,0.,'turn'
    if k in ['C07','J01','J06','K01','K02','L04']:return '碳纤维斜纹','#1b1c21',.36,.35,.171,'weave'
    if key in ['G01','G04L','G04R']:return '座垫和止滑皮','#15161a',.012,.657,0.,'textile'
    if k in ['D10','S03']:return '握把橡胶','#141416',.018,.532,.01,'rubber'
    if k in ['D04','C05']:return '制动卡钳','#817c6e',.87,.265,.06,'metal'
    if k in ['D02','D03']:return '氮化前叉','#b67a2f',.82,.21,.24,'metal'
    if k in ['C01','L05','L07','D01','F03']:return '机加工铝合金','#adb1b7',.87,.27,.04,'metal'
    if k in ['G03','D07','D06','E02','E01','C02']:return '黑色阳极氧化','#212329',.564,.327,.078,'powder'
    if k in ['L01','L02','F05']:return '回火钛管','#655f58',.87,.284,.015,'brushed'
    if k in ['L06','B04','A04','C06','F01','F04','B03']:return '氧化钢','#363739',.82,.314,0,'metal'
    if key=='L03':return '拉丝钛合金','#bdbcb9',.89,.312,.025,'brushed'
    if k in ['S01','C04']:return '烤漆','#a50a12',.31,.285,.38,'paint'
    if h=='#759db6':return h,h,0,.065,0,''
    if h=='#102864':return '蓝色号码','#09297a',.102,.303,.11,'powder'
    if h=='#aeb6c0':return '镀层钢','#aaacb1',.92,.195,.035,'metal'
    if h=='#505664':return '枪灰','#353637',.82,.32,.05,'powder'
    if h=='#1c222a':return '亚光黑','#0c1014',.53,.32,.025,'powder'
    col={'#dd1725':'#d60c15','#0095df':'#007bc1','#f3f6f7':'#f7f7f3','#102864':'#0a1e67'}.get(h,h)
    return h,col,.205 if h=='#dd1725' else .065,.235,.54,'paint'

def simplify_for_gltf():
    # Preserve the swatches and mean roughness in other viewers.
    import bpy as b
    for m in b.data.materials:
        if not m.use_nodes:continue
        tree=m.node_tree
        p=tree.nodes.get('Principled BSDF')
        if not p:continue
        for port in ['Roughness','Normal']:
            for edge in list(p.inputs[port].links):tree.links.remove(edge)
