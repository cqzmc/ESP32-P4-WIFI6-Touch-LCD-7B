"""Review images rendered from the current, printable CAD solids."""
from pathlib import Path
import math,os
import cadquery as cq
from PIL import Image,ImageDraw,ImageFont
from render_cad import render
from primitives import box,rr
from stand import to_print,PARAMETERS as STAND
from speaker import SKIN
from interface import SPEC
from wall_mount import to_print as wall_to_print
from fit_reference import assembled_screen_component,component

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/current';DEST=OUT/'previews'
read=lambda n:cq.Shape.importBrep(str(OUT/'verification'/f'{n}.brep'))
body=read('shell');pod=read('speaker');stand=read('stand');wall_mount=read('wall_mount')
GRAY=(.48,.54,.56);DARK=(.26,.32,.35);BG='#f4f7f9';INK='#203743';MUTED='#607681'
FONT=os.environ.get('CAD_CJK_FONT')
if not FONT:
    candidates=['/System/Library/Fonts/STHeiti Medium.ttc',
                '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                'C:/Windows/Fonts/msyh.ttc','C:/Windows/Fonts/simhei.ttf']
    FONT=next((p for p in candidates if Path(p).is_file()),None)
if not FONT:
    raise SystemExit('No CJK font found. Set CAD_CJK_FONT to a .ttf or .ttc path.')
font=lambda n:ImageFont.truetype(FONT,n)
a=math.radians(20);up=(0,math.cos(a),-math.sin(a))
glass=[(assembled_screen_component(1337),(.06,.08,.10)),
       (box(154.58,86.42,.025,1.79,2.855,.005),(.075,.14,.19))]
POD=(.35,.46,.53)
items=[(body,GRAY),(pod,POD),(stand,DARK)]+glass
print('Assembly review',flush=True)
render(items,DEST/'front.png',camera=(-220,110,-320),up=up,size=(1600,1200))
render(items,DEST/'rear.png',camera=(156,185,350),up=up,size=(1600,1200),scale=90)
render([(pod,POD)],DEST/'speaker.png',camera=(107,105,260),focus=(0,14,33),
       up=(0,1,0),size=(1800,1020),scale=46)
render([(body,GRAY)]+glass+[(pod.translate((0,12,45)),POD),
       (stand.translate((0,-18,60)),DARK)],DEST/'exploded.png',
       camera=(250,140,300),up=up,size=(1600,1200),scale=130)
sp=to_print(stand)
b=sp.BoundingBox();sp=sp.translate((0,-(b.ymin+b.ymax)/2,-b.zmin))
render([(sp,(.32,.46,.54))],DEST/'stand.png',camera=(135,210,137),up=(0,0,1),size=(1800,1200),scale=72)

print('Mounting aperture concealment',flush=True)
crop=box(160,32,32,0,-32,8)
im=Image.new('RGB',(1800,1370),BG);d=ImageDraw.Draw(im)
d.text((45,25),'安装后，下排底座挂槽完整隐藏',font=font(44),fill=INK)
d.text((45,90),'遮孔面与底座是一体的；无需额外盖片、插销或紧固件。',font=font(28),fill=MUTED)
for i in range(2):
    its=[(body.intersect(crop),GRAY)]
    if i:its.append((stand.intersect(crop),DARK))
    path=DEST/f'mount_detail_{i}.png'
    render(its,path,camera=(0,-32,300),focus=(0,-32,24),up=(0,1,0),size=(1800,450),scale=23)
    im.paste(Image.open(path),(0,220+520*i))
    d.text((45,165+520*i),'装配前 · 主壳下排两个挂槽' if i==0 else '装配后 · 上端贴合面遮住整条挂槽',font=font(30),fill=INK)
d.text((45,1285),'几何检查包含挂槽轮廓外扩 1 mm 的遮挡范围；麦克风声路从两侧让开。',font=font(27),fill=MUTED)
im.save(DEST/'mounts.png')

print('Print orientations',flush=True)
im=Image.new('RGB',(2000,1560),BG);d=ImageDraw.Draw(im)
d.text((45,24),'当前设计 · 四个一体件 · 保持方向，关闭支撑',font=font(43),fill=INK)
wm_p=wall_to_print(wall_mount)
shapes=[body.rotate((0,0,0),(1,0,0),180).translate((0,0,22)),
        pod.rotate((0,0,0),(1,0,0),180).translate((0,0,SKIN)),
        sp, wm_p]
titles=['主壳：背面贴床（减薄背板 + 内部加强筋）','喇叭盒：网孔底贴床',
        '桌面底座：平整底盘贴床','壁挂底板：墙面底贴床（挂钩朝上免支撑）']
for i,shape in enumerate(shapes):
    b=shape.BoundingBox();shape=shape.translate((0,-(b.ymin+b.ymax)/2,-b.zmin))
    plate=box(b.xlen+10,b.ylen+10,1,z=-1)
    path=DEST/f'print_{i}.png'
    cam=(180,-150,170) if i!=3 else (170,-135,165)
    render([(shape,DARK),(plate,(.78,.82,.85))],path,camera=cam,up=(0,0,1),size=(940,560))
    x=25+i%2*1000;y=130+i//2*660
    im.paste(Image.open(path),(x,y+50))
    d.text((x+18,y),titles[i],font=font(28),fill=INK)
d.text((45,1455),'四件均为一体实体、关闭支撑打印；桌面底座与壁挂底板共用下排重力挂槽。',font=font(28),fill=INK)
d.text((45,1505),'屏幕尺寸已打样确认。新喇叭盒、双翼底座、摄像头外罩、减重主壳与壁挂底板需实物复测。',font=font(26),fill=MUTED)
im.save(DEST/'print_orientation.png')

# Show the actual grip recess floors, not mock pads installed on the hook.
joint=stand.intersect(box(20,15,12,62.5,-28,15))
floors=[];rest=[]
depth=SPEC['face_z']+STAND['grip_recess_depth']
for face in joint.Faces():
    b=face.BoundingBox()
    (floors if max(abs(b.zmin-depth),abs(b.zmax-depth))<1e-5 else rest).append(face)
assert len(floors)==2
render([(cq.Compound.makeCompound(rest),(.32,.46,.54)),
        (cq.Compound.makeCompound(floors),(.98,.58,.21))],DEST/'detail_grip.png',
       camera=(89,-57,-150),focus=(62.5,-28,21),up=(0,1,0),size=(1200,900),scale=11.6)
im=Image.new('RGB',(2000,1500),BG);d=ImageDraw.Draw(im)
d.text((45,24),'弧形格栅喇叭盒与双翼底座',font=font(45),fill=INK)
d.text((45,93),'喇叭盒向外凸出 27.8 mm     /     屏幕后仰 20°     /     各自一体打印',font=font(29),fill=MUTED)
for i,(name,label) in enumerate([('speaker.png','喇叭盒 · 分段弧形格栅，两端局部挂耳'),
                               ('rear.png','整机背面 · 上下两排挂槽均已遮住'),
                               ('stand.png','底座 · 双翼直承，平肩挂钩，渐宽钩根'),
                               ('detail_grip.png','挂钩局部 · 橙色为可选防滑贴浅槽，先不贴试装')]):
    x=25+i%2*1000;y=155+i//2*615
    pic=Image.open(DEST/name).convert('RGB');pic.thumbnail((950,510))
    im.paste(pic,(x+(950-pic.width)//2,y+(510-pic.height)//2))
    d.text((x+18,y+527),label,font=font(27),fill=INK)
d.text((45,1440),'实际 CAD 渲染。主机下放 8 mm 落座，反向上提即可拆卸。移动整机请同时托住底座。',font=font(27),fill=MUTED)
im.save(DEST/'overview.png')

print('Prototype corrections: actual sections and internal routing',flush=True)
detail_specs=[]
screen_crop=box(1.2,12,8,50,-49,-1)
detail_specs.append(('edge',[(body.intersect(screen_crop),GRAY),
    (component(1337).intersect(screen_crop),(.10,.17,.19)),
    (component(1338).intersect(screen_crop),(.68,.72,.73))],
    dict(camera=(-150,-65,7),focus=(50,-49,2.5),up=(0,0,1),scale=6)))
fpc_crop=box(55,14,15,.5,-47.5,-1)
fpc_detail=body.intersect(fpc_crop).rotate((0,0,0),(1,0,0),180).translate((0,0,22))
detail_specs.append(('fpc',[(fpc_detail,GRAY)],
    dict(camera=(65,-50,65),focus=(.5,48.5,17),up=(0,0,1),scale=19)))
joint_crop=box(16,1.2,14,-62.5,-25,14)
detail_specs.append(('hook',[(body.intersect(joint_crop),GRAY),
    (stand.intersect(joint_crop),(.83,.46,.15))],
    dict(camera=(-62.5,-150,20),focus=(-62.5,-25,20),up=(0,0,1),scale=8)))
route_crop=box(75,48,10,-24,30,15.5)
route_detail=body.intersect(route_crop)
floor_faces=[];other_faces=[]
for face in route_detail.Faces():
    b=face.BoundingBox()
    is_floor=any(abs(b.zmin-z)<1e-5 and abs(b.zmax-z)<1e-5 for z in [20.9,21.0])
    (floor_faces if is_floor else other_faces).append(face)
detail_specs.append(('route',[(cq.Compound.makeCompound(other_faces),GRAY),
    (cq.Compound.makeCompound(floor_faces),(.86,.48,.15))],
    dict(camera=(-90,95,-160),focus=(-24,30,20),up=(0,1,0),scale=35)))
im=Image.new('RGB',(2000,1520),BG);d=ImageDraw.Draw(im)
d.text((45,24),'实物反馈修正 · 实际 CAD 剖面与内侧结构',font=font(42),fill=INK)
labels=[('屏幕短边 · 护边高出玻璃 0.60 mm','保留原玻璃座，前沿圆角 R0.45。新护边待试装。'),
        ('LCD 排线入口 · 直通屏幕面','30.6 mm 局部开口；去掉前端挡边及斜顶。'),
        ('底座平肩 · 前后总余量 0.06 mm','贴合间隙 0.03 mm，宽头 8.6 mm，主壳挂槽保持原尺寸。'),
        ('内收插头凹位 + 内侧走线槽','橙色为凹位和槽底；距内壁留 1.5 mm 完整实心边。')]
for i,(name,its,kwargs) in enumerate(detail_specs):
    path=DEST/f'detail_{name}.png'
    render(its,path,size=(940,500),**kwargs)
    x=25+i%2*1000;y=115+i//2*650
    im.paste(Image.open(path),(x,y))
    d.text((x+18,y+515),labels[i][0],font=font(29),fill=INK)
    d.text((x+18,y+566),labels[i][1],font=font(23),fill=MUTED)
d.text((45,1455),'已完成几何与参考切片检查；插头配合和修正后的松紧仍需实物复测。',font=font(27),fill=MUTED)
im.save(DEST/'fit_details.png')

print('Front-open camera notch',flush=True)
camera_crop=box(42,23,24,0,53,-1)
camera_shell=body.intersect(camera_crop)
camera_glass=component(1337).intersect(camera_crop)
im=Image.new('RGB',(2000,1250),BG);d=ImageDraw.Draw(im)
d.text((45,25),'顶部摄像头 · 双弧肩线与边框相切',font=font(43),fill=INK)
d.text((45,95),'肩部总宽 28 mm，顶部平段 8 mm，抬高 8 mm。外侧圆弧自然接入边框，背坡过渡至后壳倒角。',font=font(26),fill=MUTED)
specs=[('assembly',[(camera_shell,GRAY),(camera_glass,(.10,.17,.19))],
        dict(camera=(55,110,-70),focus=(0,55,7),up=(0,1,0),scale=21)),
       ('print',[(camera_shell.rotate((0,0,0),(1,0,0),180).translate((0,0,22)),GRAY)],
        dict(camera=(65,-110,80),focus=(0,-54,14),up=(0,0,1),scale=21))]
for i,(name,its,kwargs) in enumerate(specs):
    path=DEST/f'detail_camera_{name}.png'
    render(its,path,size=(940,760),**kwargs)
    x=25+i*1000;im.paste(Image.open(path),(x,180))
    d.text((x+18,965),['装配方向 · 黑色为实际屏幕局部','打印方向 · 外罩朝前，罩体免支撑'][i],font=font(29),fill=INK)
d.text((45,1050),'从玻璃面向后量，顶部槽宽 10 mm、深 10 mm，罩内净空 10 × 6 × 12 mm，内顶角 R1。',font=font(29),fill=INK)
d.text((45,1110),'已用 8.5 × 8.5 mm 机头包络检查入口。镜头视野、实际定位和排线折弯需装机确认。',font=font(27),fill=MUTED)
im.save(DEST/'camera_clearance.png')

print('Display bezel and side access',flush=True)
# Views use the same physical shell and vendor solids as the fit checks.
metal=(.38,.46,.51)
trim=(.62,.68,.71)
ink=(.10,.15,.18)
accent=(.94,.52,.18)
keys_crop=box(14,33,26,-82,33,-2)
key_parts=[(component(i),accent) for i in [735,736]]
connectors=[(component(i),metal) for i in [707,729,1331]]
switch=[(component(1203),accent)]
# Keep the distant inner wall dark so the viewer can distinguish through-holes
# from the socket faces in the orthographic view.
from check_controls import installed
fixed,thumb=installed(body,0.0)
seated=body
near=[];far=[]
for face in seated.Faces():
    (near if face.BoundingBox().xmax>83 else far).append(face)
port_shell=[(cq.Compound.makeCompound(near),trim),(cq.Compound.makeCompound(far),ink)]
# Illustrate the estimated head only in the main view. The crown detail
# and all exported manufacturing models leave the opening empty.
head=[(rr(8.5,8.5,.9,1.3,4.,0,54.335),(.09,.11,.13)),
      (cq.Solid.makeCylinder(3.55,1.2,cq.Vector(0,54.335,.1)),metal),
      (cq.Solid.makeCylinder(3.15,.35,cq.Vector(0,54.335,-.25)),(.025,.04,.05)),
      (cq.Solid.makeCylinder(1.65,.05,cq.Vector(0,54.335,-.30)),(.09,.21,.28))]
tab_crop=box(10,27,25,83,34.,-1)
camera_crop=box(42,23,24,0,53,-1)
shell_views=[
    ('face',[(seated,trim)]+glass+key_parts+connectors+switch+head+[(component(0),ink)],
     dict(camera=(168,112,-350),focus=(0,3,7),up=(0,1,0),scale=72),(1000,766),(30,30)),
    ('slider',[(seated.intersect(tab_crop),trim),(component(0).intersect(tab_crop),ink)]+switch,
     dict(camera=(200,71,-20),focus=(83,34,10),up=(0,0,-1),scale=12.8),(610,330),(1050,30)),
    ('keys',[(body.intersect(keys_crop),trim),(component(0).intersect(keys_crop),ink)]+key_parts,
     dict(camera=(-200,53,-21),focus=(-83,33,10),up=(0,0,-1),scale=12.8),(610,330),(1050,461)),
    ('ports',port_shell+[(component(0),ink)]+connectors+switch+glass,
     dict(camera=(600,0,10),focus=(83,0,10),up=(0,0,-1),scale=14.1),(1630,389),(30,889))]
im=Image.new('RGB',(1690,1360),'white')
d=ImageDraw.Draw(im)
for name,its,kwargs,size,pos in shell_views:
    path=DEST/f'detail_shell_{name}.png'
    render(its,path,size=tuple(2*n for n in size),**kwargs)
    im.paste(Image.open(path).resize(size,Image.Resampling.LANCZOS),pos)
for x,y,label in [(48,808,'装屏效果  /  一体侧键与拨片，镜头为尺寸示意'),
                  (1060,380,'左侧  /  沿长边上下拨动'),
                  (1060,810,'右侧  /  两个凸起可独立按压'),
                  (48,1294,'左侧接口  /  USB-A  16.4 × 9.2 mm      ·      两个 USB-C  12.4 × 6.45 mm      ·      单边导角 0.25 mm')]:
    d.text((x,y),label,font=font(28),fill=INK)
im.save(DEST/'shell.png')

print('Actuator sections and socket faces',flush=True)
im=Image.new('RGB',(1620,1170),'white')
d=ImageDraw.Draw(im)
d.text((36,22),'侧键与接口   /   装配剖面',font=font(38),fill=INK)
d.text((36,85),'灰色为一体打印件，橙色为开发板原有开关，深灰为接口。两侧均采用床面 XY 平面柔顺梁，自由装屏零预弯。',font=font(23),fill=MUTED)
c1=box(13.0,.9,24,-81.0,38.225,-1)
c2=box(8.,14.,.52,83.5,34.4,9.54)
c3=box(12,21,23,82,.1,-.8)
c4=box(12,33,23,82,-26.28,-.8)
details=[
    ('key_cut',[(body.intersect(c1),trim),(component(735).intersect(c1),accent),
                (component(0).intersect(c1),ink)],(-81.0,-95,11),(-81.0,38,11),(1,0,0),6.8,
     '右键  /  8 mm 床面弹板 + 1.2 mm 按片，静态间隙约 0.25 mm'),
    ('slider_cut',[(seated.intersect(c2),trim),(component(1203).intersect(c2),accent)],
     (83.5,34.4,110),(83.5,34.4,9.8),(1,0,0),4.6,
     '左拨片  /  3.85 mm 居中叉口零预弯，14 mm 床面扭弯梁'),
    ('usb_a',[(seated.intersect(c3),trim),(component(1331),metal),(component(0).intersect(c3),ink)],
     (190,.1,12),(83,.1,12),(0,0,-1),6.4,'USB-A  /  内侧面距金属端面 0.55 mm'),
    ('usb_c',[(seated.intersect(c4),trim),(component(707),metal),(component(729),metal),
              (component(0).intersect(c4),ink)],(190,-26.28,10.47),(83,-26.28,10.47),(0,0,-1),9.35,
     'USB-C  /  内侧面距金属端面约 0.87 mm')]
for i,(name,its,cam,focus,updir,scale,label) in enumerate(details):
    path=DEST/f'detail_{name}.png'
    render(its,path,camera=cam,focus=focus,up=updir,scale=scale,size=(1530,832))
    x=30+(i%2)*795
    y=143+(i//2)*507
    im.paste(Image.open(path).resize((765,416),Image.Resampling.LANCZOS),(x,y))
    d.text((x+10,y+434),label,font=font(24),fill=INK)
im.save(DEST/'side_controls.png')

print('Wall mount & ribbed shell review',flush=True)
wm_p_c=wall_to_print(wall_mount)
wb=wm_p_c.BoundingBox();wm_p_c=wm_p_c.translate((0,-(wb.ymin+wb.ymax)/2,-wb.zmin))
shell_in=body.rotate((0,0,0),(1,0,0),180).translate((0,0,22))
sb=shell_in.BoundingBox();shell_in=shell_in.translate((0,-(sb.ymin+sb.ymax)/2,-sb.zmin))
wm_specs=[
    ('wm_plate',[(wm_p_c,GRAY)],
     dict(camera=(130,-145,165),focus=(0,0,6),up=(0,0,1),scale=66)),
    ('wm_asm',[(body,GRAY),(wall_mount,DARK)]+glass,
     dict(camera=(235,-115,240),focus=(0,-2,18),up=(0,1,0),scale=86)),
    ('wm_rear',[(body,GRAY),(wall_mount,DARK)],
     dict(camera=(0,-2,320),focus=(0,-2,24),up=(0,1,0),scale=68)),
    ('shell_ribs',[(shell_in,GRAY)],
     dict(camera=(145,-165,180),focus=(0,0,10),up=(0,0,1),scale=78)),
]
wm_labels=[
    ('薄型 T 筋壁挂背板 · 5.4 mm 厚 + 中央 Ø42 穿墙孔','VESA 75×75 / 86 暗盒 / 100 mm 葫芦挂孔 / 6 处卡扣扎带槽，用料降 42%。'),
    ('壁挂装配 · 贴墙仅 5.4 mm + 右侧 USB 线导槽','主机下放 8 mm 挂入下排挂槽，电源线可从中央 Ø42 穿墙或底部 20×4.4 mm 引出。'),
    ('壁挂背面 · 挂槽完整遮挡 + 双麦声路避让','下排挂槽外扩 1 mm 完整遮挡，底部双角 45° 避让 Ø3.2 mm 双麦克风，平整可贴背胶。'),
    ('主壳内侧 · 1.2 mm 减薄背板 + 6.2 mm 加强筋','非功能区减薄并加高 T 型加强筋，用料与切片时间显著降低，刚度增强。'),
]
im=Image.new('RGB',(2000,1520),BG);d=ImageDraw.Draw(im)
d.text((45,24),'壁挂底板与主壳轻量化加强结构 · 实际 CAD 渲染',font=font(42),fill=INK)
for i,(name,its,kwargs) in enumerate(wm_specs):
    path=DEST/f'detail_{name}.png'
    render(its,path,size=(940,520),**kwargs)
    x=25+i%2*1000;y=115+i//2*660
    im.paste(Image.open(path),(x,y))
    d.text((x+18,y+535),wm_labels[i][0],font=font(28),fill=INK)
    d.text((x+18,y+584),wm_labels[i][1],font=font(22),fill=MUTED)
d.text((45,1460),'壁挂底板墙面贴床免支撑打印，不挂原外置喇叭盒；桌面底座与壁挂底板可随时互换。',font=font(26),fill=MUTED)
im.save(DEST/'wall_mount.png')
print('REVIEW_IMAGES_READY',flush=True)
