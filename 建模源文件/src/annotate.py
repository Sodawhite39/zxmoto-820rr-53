"""Render Chinese chapter typography over the camera views of the moving subassemblies."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys,json,csv,functools,collections,hashlib
import numpy as np
root=Path('work')
k=Path('kit')
timeline=json.loads((root/'timeline.json').read_text())
records=timeline['steps']
w,h=1728,972
navy='#0d213d';ice='#eff4f8';ink='#152f4d';hint='#44627f'
pink='#ff533a';muted='#afc4d9'
def read(path):
    with path.open(encoding='utf-8-sig')as f:return list(csv.reader(f))[1:]
parts={a[0]:a for a in read(k/'零件清单.csv')}
guide=read(k/'预览/逐件拆装时间表.csv')
assert len(guide)==130 and all(g[5].split()==a['move'] for a,g in zip(records,guide))
blocks={19:'后减震组件',30:'后轮总成',58:'前轮总成',65:'前叉与前轮总成',75:'驻车架总成',101:'前号码组件',103:'车头总成'}
actions={'E01':'圆筒朝向车头','C03':'细长的一端朝上','B01R':'轮胎平面朝内','A01R':'轮胎平面朝内','D05':'长弧跨前轮','S02':'横放在两轨之间','H01':'先放稳头罩','H02':'从正面看号码'}
specific={1:'托住主梁下方',19:'从下托入后耳',30:'从车尾向前送入',58:'从下方托入前叉',65:'从前上方合拢',66:'沿斜孔向下穿',67:'从前上方插入',75:'向上托住摇臂',99:'对准凹位压入',100:'对准凹位压入',101:'垂直号码座压入',102:'扶住两脚下压',103:'从车头向后合拢',124:'先从骑手右侧送入',125:'沿斜轴向前下方'}
extra={0:'先认车头与车尾，所有左右均按骑手坐姿判断。',1:'三根排气管的接口朝前，双孔面朝下。',4:'六角头留在右侧，让轴尾槽竖直。',5:'两根下排轴都穿好，再从上方装锁片。',10:'这一根从左侧穿入，给外饰件留出空间。',15:'三根管端同时进入发动机前下方的孔。',18:'套到圆肩上，保留上端露出的细杆。',19:'让芯轴的细杆对准主梁后耳。',20:'托住减震，给左侧链条留出位置。',21:'暂时扶稳右摇臂，左侧留空。',26:'带齿的一片放在左侧。',27:'带散热孔的一片放在右侧。',30:'扶住左右隔套，对准右摇臂后孔。',31:'大环靠近后轮，小圆盘朝向车头。',32:'两根柱穿过链条支座，插入 C02。',37:'油管朝前，钳体向下。',38:'长弧朝车尾。就位后试转后轮。',44:'转向孔朝车尾，上下联板方向一致。',47:'两块联板之间要能容纳转向套筒。',48:'带储液壶的夹把装在右侧。',58:'托住隔套与胎圈，左右轴孔需同心。',59:'让轴尾锁槽处于竖直方向。',65:'保持车把居中，套筒进入两块联板之间。',66:'六角头在上，底端的锁槽朝前。',67:'宽头留在车头方向，试着轻拨转向。',75:'一手扶车身，两边叉口同时托住摇臂。',76:'翘起的一端朝向车尾。',82:'较高、较窄的一端靠近尾罩。',83:'前柱较长，两处一起对正再按压。',86:'有凹槽的一面朝上。',87:'先在桌上拼好 15 件车头，再整体装车。',88:'仪表显示面朝向骑手。',98:'先分开拼号码座。两个数字装好后再接回头罩。',101:'面朝车头读作 53，沿安装面法线压入。',102:'H06 和 H06S 二选一。轻握根部，双脚同步。',103:'两侧固定孔先留空，用手托住车头。',104:'沿机体向后延伸，末端圆孔留给 L02。',105:'四个耳座朝上，先用手托住底板。',106:'前端双柱对准 H01，底部两柱对准 J06。',107:'各柱位压平，遇到阻力先退回检查。',122:'三角尖端指向后下方，双柱插入 K01R。',123:'短柱先接 L01，双柱对正 C01R。',124:'对准 L02 斜轴，再往前下方推约 10 mm，避开 L07。',125:'斜切口的长边向上。拆卸时先取下尾嘴。'}
notes={1:'先平放扶稳，避免没有锁轴的侧梁滑脱。',2:'锁片大头朝上，插到肩部接触轴杆为止。',3:'同时对正两个定位柱，握住根部再压入。',4:'上、下支座保持同轴。簧套只用于展示。',5:'对正轮辐。隔套的宽边朝内，窄端朝摇臂。',6:'装好通轴再松手。锁片从上方进入轴槽。',7:'叉腿平行，轴孔同心。握住粗段，避开细杆。',8:'轮辐对齐。按住盘心，避开浮动盘边缘。',9:'两侧隔套都保留。安装卡钳时避开油管。',10:'把手回正。试转时遇到阻力就停。',11:'底轨共面，小叉开口朝上。',12:'先对正全部柱位，别抓住尾翼的细尖。',13:'试转车把，确保与油箱之间留有余量。',14:'先按近安装柱的位置。薄边和灯眉不能用来撬动。',15:'定位好整流罩两侧架之前，托住车头和底板。',16:'留出接缝和销孔。左侧号码在正面读作 53。',17:'让颜色交界处对齐，侧面数字可单独拔下。',18:'踏柱朝外，细杆朝向车头。请按压根部。'}
@functools.lru_cache(None)
def font(s,typ):
    f={'b':'STHeiti Medium.ttc','m':'STHeiti Light.ttc','a':'Supplemental/Arial Bold.ttf','t':'Supplemental/Arial Bold Italic.ttf','x':'Supplemental/Arial Black.ttf'}
    return ImageFont.truetype('/System/Library/Fonts/'+f[typ],s)
def canvas():
    global draw,page
    page=Image.new('RGB',(w,h),'white')
    draw=ImageDraw.Draw(page)
    draw.rectangle((0,0,447,h),navy)
    draw.polygon([(35,46),(48,46),(37,81),(24,81)],fill=pink)
    put(54,64,'53',52,'t','white')
    put(137,62,'ZXMOTO',32,'t','white')
    put(292,63,'820RR',29,'a',muted)
def put(x,y,text,size,ty='b',color=ink,width=None,anchor='lm'):
    f=font(size,ty)
    length=draw.textlength(text,font=f)
    if width and length>width:
        size=max(1,int(size*width/length))
        f=font(size,ty)
    assert not width or draw.textlength(text,font=f)<width+2,(text,width)
    draw.text((x,y),text,fill=color,font=f,anchor=anchor)
def board(i):
    canvas()
    a=records[i]
    g=guide[i]
    step=a['step']
    n=a['move'][0]
    group=len(a['move'])>1
    assert group==(i in blocks)
    name=blocks[i] if group else parts[n][1]
    tag='整组' if group else n
    mark=a['direction']
    action=specific.get(i)
    if action is None:
        if not a['distance_mm']:action=actions[n]
        elif mark[2]>.9:action='从骑手右侧装入'
        elif mark[2]<-.9:action='从骑手左侧装入'
        elif mark[1]>.99:action='从上向下装入'
        elif mark[1]<-.99:action='从下向上装入'
        elif mark[0]>.99:action='从车头方向装入'
        elif mark[0]<-.99:action='从车尾方向装入'
        else:
            assert mark[1]>.9
            action='沿叉管向下套入'
    put(38,184,'本次安装' if a['distance_mm'] else '先放好这一件',25,'m',muted)
    put(33,279,tag,108 if not group else 80,'x' if not group else 'b','white',372)
    put(39,384,name,41,'b','white',374)
    draw.line([(38,449),(410,449)],'#38516b',2)
    put(39,508,'已拼好的组件' if group else '打印盘   /   底色',24,'m',muted)
    put(38,570,(str(len(a['move']))+' 件一起装') if group else parts[n][3][:2]+'     '+parts[n][4],36,'b','white',367)
    draw.rectangle([39,681,67,709],pink)
    put(86,696,'装入方向' if a['distance_mm'] else '摆放方向',26,'m',muted)
    put(37,768,action,38,'b','white',374)
    put(38,907,'左右以骑手坐姿为准',25,'m',muted)
    draw.rectangle((448,126,w-1,845),ice)
    draw.rectangle((450,0,w-1,124),'white')
    put(493,62,f'{step:02d}',47,'x','#db361f')
    put(577,62,g[2],41,'b',ink,758)
    put(1684,62,'手册   '+str(step+5)+'   页',27,'b',hint,249,'rm')
    put(492,898,extra.get(i,notes[step]),31,'b',ink,968)
    put(1684,898,f'{i+1:03d}   /   130',25,'a',hint,174,'rm')
    for t in range(18):
        x=493+t*66
        draw.rectangle((x,942,x+58,948),fill=pink if t==step-1 else hint if t<step else '#d2dfea')
    return page
def chapter_map():
    import itertools
    q=[';FFMETADATA1','title=张雪机车 820RR 53 号  ·  逐件组装','comment=1∶6 桌面模型演示。按骑手方向判断左右。']
    groups=[list(rows)for _,rows in itertools.groupby(records,lambda v:v['step'])]
    for i,rows in enumerate(groups):
        first=rows[0]['start'] if i else 0
        last=rows[-1]['end']+1 if i!=17 else timeline['last']+1
        title=next(r[2]for r in guide if r[0]==str(i+1))
        q+=['[CHAPTER]','TIMEBASE=1/24',f'START={first}',f'END={last}',f'title={i+1:02d}  '+title]
    (root/'assembly.ffmeta').write_text('\n'.join(q)+'\n')
def shot(board,view):
    frame=board.copy()
    im=Image.open(view)
    assert im.size==(1280,720) and im.mode=='RGBA'
    frame.paste(im,(448,126),im)
    return frame
def sample():
    for i,a in enumerate(records):
        base=board(i)
        if i in (6,30,66,102,124):
            q=root/'motion-frames'/f'{i:03d}_02.png'
            if not q.exists():q=root/'shots'/q.name
            shot(base,q).save(root/f'board-{i}.png')
    chapter_map()
if __name__=='__main__' and 'sample' in sys.argv:sample()

def preface(last=False):
    canvas()
    draw.rectangle([448,0,w,h],navy)
    put(38,215,'完工检查' if last else '逐件组装',70,'b','white',378)
    put(39,306,'1∶6   /   53 号赛车',32,'b',muted)
    draw.line([(39,392),(403,392)],'#38516b',2)
    if last:
        notes=['先托稳车架','轻转前后轮','试转向，检查锁片']
    else:
        notes=['赛车和支架共 123 件','18 步，建议暂停跟装','橙红色为当前零件']
    for j,t in enumerate(notes):
        draw.rectangle([38,489+86*j,56,507+86*j],pink)
        put(84,499+86*j,t,32,'b','white',338)
    put(38,909,'手册第 24、25 页' if last else '左右以骑手坐姿为准',26,'m',muted)
    return page
def studio_frame(template,num):
    dest=template.copy()
    im=Image.open(root/'orbit'/f'{num:04d}.png').convert('RGB')
    dest.paste(im.resize((1280,854),Image.Resampling.LANCZOS),(448,59))
    return dest.tobytes()
def encode():
    chapter_map()
    target=k/'预览/53号-分步组装.mp4'
    temp=root/'assembly-review.mp4'
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1728x972','-framerate','24','-i','pipe:0','-f','ffmetadata','-i',str(root/'assembly.ffmeta'),'-map','0:v','-map_metadata','1','-map_chapters','1','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','15','-preset','fast','-threads','5','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart','-an',str(temp)]
    n=0
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as child:
        screen=preface()
        for a in range(48):
            child.stdin.write(studio_frame(screen,a))
            n+=1
        for i,a in enumerate(records):
            assert n==a['start']
            base=board(i)
            end=a['end']-a['start']
            if end==23:times=[2]
            elif end==71:times=[2,*range(6,32),35,*range(41,64),67]
            else:times=[2,*range(6,end-7),end-2]
            for index,t in enumerate(times):
                filename=root/'motion-frames'/f'{i:03d}_{t:02d}.png'
                stops=times[index+1] if index<len(times)-1 else end+1
                data=shot(base,filename).tobytes()
                for j in range(t if index else 0,stops):
                    child.stdin.write(data)
                    n+=1
            assert n==a['end']+1
            if i%10==9:print('Encoded',i+1,'motions',n,'frames',flush=True)
        screen=preface(True)
        for a in range(240,288):
            child.stdin.write(studio_frame(screen,a))
            n+=1
        child.stdin.close()
        assert child.wait()==0
    assert n==timeline['last']+1==4842
    temp.replace(target)
    print(n,target,target.stat().st_size,flush=True)
if __name__=='__main__' and 'encode' in sys.argv:encode()
