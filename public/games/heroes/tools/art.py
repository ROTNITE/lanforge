# Original procedural fallback art, generated locally. Not extracted from Heroes III.
from PIL import Image,ImageDraw,ImageFilter
import numpy as np, random, math, os
from pathlib import Path
O=Path('assets/generated');O.mkdir(exist_ok=True,parents=True)
R=random.Random(7419); N=np.random.default_rng(7419)
def mix(c,a):return tuple(max(0,min(255,int(v+a))) for v in c[:3])
def tex(w,h,col,scale=3):
    n=N.normal(0,scale,(h,w,1)); low=Image.fromarray(np.uint8(np.clip(N.normal(128,25,(max(3,h//18),max(3,w//18))),0,255))).resize((w,h),Image.Resampling.BICUBIC); n=n+(np.asarray(low).astype(float)-128)[:,:,None]*.32
    return Image.fromarray(np.uint8(np.clip(np.array(col)[None,None,:]+n,0,255)),'RGB')
def shape(w,h):
    im=Image.new('RGBA',(w,h));return im,ImageDraw.Draw(im)
def poly(d,xy,c,outline=None,width=1):d.polygon(xy,fill=c);d.line(xy+[xy[0]],fill=outline,width=width,joint='curve') if outline else None
def save(im,name):im.save(O/(name+'.png'))
# Soft earth textures and hand-scattered vegetation
for biome,c in {'grass':(61,83,42),'snow':(173,184,179),'sand':(162,134,86),'swamp':(63,76,45),'water':(44,88,103),'road':(132,115,82)}.items():
 for v in range(4):
    im=tex(128,128,c,9);d=ImageDraw.Draw(im)
    for i in range(3000 if biome=='grass' else 1300):
        x,y=R.randrange(128),R.randrange(128); base=im.getpixel((x,y));co=mix(base,R.randint(-23,25));
        if biome in ('grass','swamp'):d.line((x,y,x+R.randrange(-2,3),y-R.randrange(1,5)),fill=co)
        elif biome=='water':d.line((x,y,x+R.randrange(2,15),y),fill=co)
        else:d.point((x,y),fill=co)
    save(im.resize((64,64),Image.Resampling.LANCZOS),f'{biome}{v}')
# Conifers, broadleaf crowns and boulders. Painted shading from upper-left.
def tree(kind='pine',seed=0):
 r=random.Random(seed);im,d=shape(144,188);d.ellipse((18,161,142,185),fill=(0,0,0,85));d.polygon([(67,174),(81,174),(79,74),(69,74)],fill='#4e3520');d.line((71,171,73,91),fill='#a08049',width=4)
 if kind=='pine':
  for y,w in [(136,59),(109,54),(82,45),(55,32),(30,19)]:
   x=73;points=[(x,y-48),(x-w,y+26),(x-w*.7,y+16),(x-w*.45,y+25),(x,y+18),(x+w*.5,y+26),(x+w,y+15),(x+w*.55,y+4)];poly(d,points,(24,48,30),(15,30,18));poly(d,[(x,y-43),(x-w+5,y+19),(x-7,y+10),(x+8,y-7)],(48,85,44));
   for _ in range(140):
    yy=r.randint(y-33,y+18);ww=max(4,w*(yy-y+47)/75);xx=x+r.uniform(-ww,ww);col=(r.randint(37,76),r.randint(66,108),r.randint(24,49),255);d.line((xx,yy,xx+r.choice([-1,1])*r.randint(2,7),yy+3),fill=col,width=2)
 else:
  for j in range(55):
   a=r.random()*math.tau;rr=r.random()**.5;xx=72+math.cos(a)*rr*49;yy=85+math.sin(a)*rr*58;sz=r.randrange(15,35);base=(r.randint(30,65),r.randint(63,103),r.randint(24,51));d.ellipse((xx-sz,yy-sz,xx+sz,yy+sz),fill=base,outline=mix(base,-15));d.arc((xx-sz,yy-sz,xx+sz,yy+sz),185,310,fill=mix(base,25),width=3)
  for _ in range(1300):
   x,y=r.randrange(144),r.randrange(188);p=im.getpixel((x,y));
   if p[3]==255 and p[1]>p[0]:d.line((x,y,x+3,y-2),fill=mix(p,r.randrange(-20,25))+(255,),width=2)
 return im
for i in range(4):save(tree('pine' if i%2==0 else 'oak',i+30).resize((72,94),Image.Resampling.LANCZOS),'tree'+str(i))
im,d=shape(144,110);d.ellipse((8,87,140,109),fill=(0,0,0,75));
for x,y,s in [(25,62,45),(82,46,53),(112,77,30)]:
 pts=[(x-s*.6,y+s*.5),(x-s*.67,y),(x-s*.28,y-s*.65),(x+s*.22,y-s*.75),(x+s*.6,y-s*.12),(x+s*.75,y+s*.48)];poly(d,pts,'#6d6c60','#373c34');poly(d,[pts[1],pts[2],pts[3],(x,y),pts[0]],'#a1a091');poly(d,[(x,y),pts[3],pts[4],pts[5]],'#4f554c');
 for _ in range(90):
  xx,yy=R.randrange(max(0,int(x-s*.6)),min(144,int(x+s*.6))),R.randrange(max(0,int(y-s*.6)),min(110,int(y+s*.4)));p=im.getpixel((xx,yy));
  if p[3]==255:d.line((xx,yy,xx+2,yy-2),fill=mix(p,R.randint(-24,24))+(255,))
save(im.resize((72,55),Image.Resampling.LANCZOS),'rock')
# A miniature castle with patterned stonework, battlements, timber roofs, gold flags.
def building(kind='castle',f='castle',seed=1):
 r=random.Random(seed);im,d=shape(320,278);d.ellipse((5,238,315,274),fill=(0,0,0,90));stone={'castle':(172,162,135),'rampart':(127,121,81),'necropolis':(111,107,115)}[f];roof={'castle':'#4d536e','rampart':'#63502d','necropolis':'#483a50'}[f];flag={'castle':'#b68b36','rampart':'#6d8d45','necropolis':'#78394a'}[f]
 def wall(x,y,w,h,top=16):
  d.rectangle((x,y,x+w,y+h),fill=stone,outline=mix(stone,-70),width=2);poly(d,[(x+w,y),(x+w+top,y-9),(x+w+top,y+h-9),(x+w,y+h)],mix(stone,-44),mix(stone,-65));
  for yy in range(y+5,y+h,9):
   d.line((x+1,yy,x+w-1,yy),fill=mix(stone,-29),width=1)
   for xx in range(x+((yy//9)%2)*8,x+w,16):d.line((xx,yy,xx,yy+8),fill=mix(stone,-24))
  for yy in range(y+10,y+h,20):
   for xx in range(x+6,x+w-4,17):
    if r.random()<.30:d.rectangle((xx,yy,xx+4,yy+2),fill=mix(stone,r.randrange(-28,19)))
 def tower(x,y,w,h,peak=False):
  wall(x,y,w,h,12);d.rectangle((x-3,y-6,x+w+3,y+6),fill=mix(stone,13),outline=mix(stone,-50),width=2)
  if peak:poly(d,[(x-9,y),(x+w/2,y-w*1.1),(x+w+9,y),(x+w/2,y+7)],roof,'#292822',2);d.line((x+w/2,y-w*1.1,x+w/2,y+7),fill='#b1a383',width=2)
  else:
   for xx in range(x-3,x+w+3,13):d.rectangle((xx,y-15,xx+7,y-3),fill=mix(stone,6),outline=mix(stone,-60))
  for yy in range(y+21,y+h-10,32):
   d.rounded_rectangle((x+w*.38,yy,x+w*.62,yy+14),radius=5,fill='#34322d',outline=mix(stone,22),width=2)
  d.line((x+w/2,y-14,x+w/2,y-41),fill='#b6a36c',width=2);poly(d,[(x+w/2,y-40),(x+w/2+27,y-35),(x+w/2+19,y-22),(x+w/2,y-24)],flag,'#3e2e24')
 if kind=='castle':
  wall(70,139,174,99);tower(132,67,48,159,True);tower(73,98,39,141,True);tower(212,104,39,132,True);wall(55,181,212,59);tower(31,157,48,88,f!='castle');tower(248,150,44,89,f!='castle');d.rounded_rectangle((133,179,187,245),radius=25,fill='#332a23',outline=mix(stone,31),width=6);d.rectangle((135,211,185,246),fill='#32251b');
  for xx in range(137,188,7):d.line((xx,200,xx,245),fill='#7c613c',width=2)
  for xx in range(83,241,20):d.rectangle((xx,173,xx+10,185),fill=mix(stone,9),outline=mix(stone,-35))
 else:
  wall(78,156,150,84,21);poly(d,[(60,161),(145,90),(247,151),(170,181)],roof,'#352b20',3);poly(d,[(145,90),(235,112),(247,151),(170,181)],mix((98,69,41),-5),'#352b20');
  for yy in range(118,168,7):d.line((100,yy,228,yy-7),fill='#473d2d',width=2)
  for xx in range(82,222,25):d.line((xx,165,xx,237),fill='#473322',width=5)
  d.rectangle((146,198,177,242),fill='#423225',outline='#a68b57',width=3);d.rectangle((95,180,120,199),fill='#c39a4e',outline='#4c3724',width=4);d.rectangle((191,180,215,199),fill='#c39a4e',outline='#4c3724',width=4);d.rectangle((191,109,204,143),fill=mix(stone,-12),outline='#403c30')
  if kind=='mine':d.rounded_rectangle((120,190,195,247),radius=18,fill='#201b16',outline='#6c563b',width=6);d.line((122,247,90,274),fill='#977c54',width=4);d.line((190,247,226,274),fill='#977c54',width=4)
  if kind=='mill':
   d.ellipse((130,102,180,152),fill='#7b654a',outline='#352718',width=3)
   for a in range(0,360,90):
    q=math.radians(a+32);u=(math.cos(q),math.sin(q));v=(-u[1],u[0]);points=[(155+u[0]*15+v[0]*5,126+u[1]*15+v[1]*5),(155+u[0]*106+v[0]*12,126+u[1]*106+v[1]*12),(155+u[0]*106-v[0]*8,126+u[1]*106-v[1]*8),(155+u[0]*15-v[0]*4,126+u[1]*15-v[1]*4)];poly(d,points,'#d7c7a2','#775b3b',2)
 # surface noise
 a=np.array(im);mask=a[:,:,3]==255;noise=N.normal(0,3.8,(278,320,1));a[:,:,:3]=np.uint8(np.clip(a[:,:,:3].astype(float)+noise*mask[:,:,None],0,255));return Image.fromarray(a)
for f in ['castle','rampart','necropolis']:
 save(building('castle',f),f+'town');save(building('house',f),f+'house')
for name in ['mine','mill']:save(building(name),name)
# Objects and resources, drawn as physical objects.
for name,col in [('gold','#d2a52c'),('wood','#895a33'),('ore','#8b8e86'),('mercury','#9cbed4'),('sulfur','#cbbb43'),('crystal','#b75e8b'),('gems','#5db5bb')]:
 im,d=shape(96,76);d.ellipse((10,56,89,73),fill=(0,0,0,95));
 if name=='gold':
  for i in range(24):
   x,y=R.randrange(17,77),R.randrange(31,62);d.ellipse((x,y,x+13,y+8),fill=col,outline='#6e4a14',width=2);d.arc((x+2,y+1,x+11,y+6),180,320,fill='#fff0a0',width=2)
 elif name=='wood':
  for i in range(5):
   x=18+i*9;y=22+i*6;poly(d,[(x,y),(x+48,y+21),(x+44,y+34),(x-5,y+12)],col,'#432d1b',2);d.ellipse((x+35,y+19,x+49,y+36),fill='#c49960',outline='#654523',width=2);d.line((x,y+5,x+36,y+22),fill='#b4844e',width=2)
 elif name=='mercury':
  d.rounded_rectangle((32,17,64,61),radius=10,fill='#7e9ba8',outline='#30444c',width=3);d.rectangle((39,8,57,23),fill='#b5b7a3',outline='#555a58',width=2);d.ellipse((39,25,48,44),fill='#cbe9ed')
 else:
  for i in range(5):
   x=15+i*13;y=45+R.randrange(-8,9);h=R.randrange(16,35);pts=[(x,y),(x+5,y-h),(x+14,y-h-5),(x+22,y-4),(x+13,y+8)];poly(d,pts,col,'#4e4b40',2);poly(d,[pts[0],pts[1],pts[2],(x+10,y-2)],mix(tuple(int(col[k:k+2],16) for k in (1,3,5)),40));poly(d,[pts[2],pts[3],pts[4],(x+10,y-2)],mix(tuple(int(col[k:k+2],16) for k in (1,3,5)),-28))
 save(im,name)
im,d=shape(96,76);d.ellipse((10,55,89,73),fill=(0,0,0,85));poly(d,[(14,28),(63,21),(83,32),(82,62),(33,68),(14,56)],'#7f4e27','#2d2119',3);d.rounded_rectangle((13,20,65,41),radius=10,fill='#ae7838',outline='#3a271b',width=3);poly(d,[(65,22),(82,32),(82,47),(65,40)],'#66401f','#382817');d.rectangle((24,23,30,64),fill='#cba75a');d.rectangle((52,23,58,65),fill='#b89450');d.rectangle((39,36,49,49),fill='#dec47c',outline='#513a1a',width=2);save(im,'chest')
im,d=shape(96,100);d.ellipse((12,73,85,96),fill=(0,0,0,75));d.ellipse((21,49,74,83),fill='#777c71',outline='#333e38',width=3);d.ellipse((28,50,67,72),fill='#255c6d',outline='#b8b2a1',width=4);d.line((22,59,22,18,70,18,70,59),fill='#5a4430',width=6);poly(d,[(12,21),(45,2),(81,21),(48,31)],'#70462d','#3a2a1d',2);d.line((46,24,46,55),fill='#a88e52',width=2);save(im,'well')
# Human and creature silhouettes, layered shaded armour, cloth, wings, and weapon detail.
def unit(kind,variant=0):
 im,d=shape(180,200);shadow=(0,0,0,75);d.ellipse((22,171,163,195),fill=shadow);steel='#a7adb0';dark='#414851';highlight='#e3e1cd';gold='#b69850';cloth={'spear':'#7b2630','archer':'#775b36','knight':'#854132','mage':'#5e537c','angel':'#eadab1','elf':'#496c3c','dwarf':'#7e492d','vampire':'#793749','zombie':'#606742','lich':'#72576e','ghost':'#a0b6aa','skeleton':'#bbb397','tree':'#5c5a37'}.get(kind,'#514b3c');dy=0
 def limb(points,co,w=10):d.line(points,fill='#24241f',width=w+4,joint='curve');d.line(points,fill=co,width=w,joint='curve');d.line([(x-2,y-2) for x,y in points],fill=mix(tuple(int(co[k:k+2],16) for k in (1,3,5)),30),width=max(2,w//4),joint='curve')
 def wing(x,y,side,color):
  pts=[(x,y),(x+side*22,y-51),(x+side*52,y-72),(x+side*68,y-63),(x+side*59,y-24),(x+side*45,y+15),(x+side*28,y+30)];poly(d,pts,color,'#4e4a3e',2)
  for k in range(8):
   xx=x+side*(20+k*5);yy=y-37-k*3;poly(d,[(x+side*7,y-2),(xx,yy),(xx+side*9,yy+2),(xx+side*6,yy+43),(x+side*18,y+20)],color,'#9b9686' if color=='#d5d5c1' else '#4e4a3e',1)
 def horse(color='#815b3a',winged=False):
  if winged:wing(79,98,-1,'#d5d5c1');wing(103,91,1,'#d5d5c1')
  for x,y,shift in [(48,128,-12),(76,135,0),(117,128,6),(137,122,10)]:limb([(x,y),(x+shift,153),(x+shift-4,181)],color,11);d.rectangle((x+shift-8,178,x+shift+5,186),fill='#302b26')
  d.ellipse((35,91,133,145),fill=color,outline='#382e27',width=3);d.ellipse((42,94,122,114),fill=mix(tuple(int(color[k:k+2],16) for k in (1,3,5)),30));poly(d,[(114,133),(104,104),(113,65),(137,57),(150,84),(143,111)],color,'#322c26',3);d.ellipse((124,64,158,94),fill=color,outline='#322c26',width=2);d.ellipse((144,72,148,77),fill='#161915');poly(d,[(123,67),(116,48),(131,62)],color,'#332a22');d.line((38,103,19,123,17,155),fill='#4b3b2c',width=10);d.line((115,70,108,97,103,111),fill='#4a382c',width=9);d.line((132,84,154,83),fill='#ad925c',width=3)
 def dragon(bone=False):
  c='#a7a48a' if bone else '#426c42';wing(74,92,-1,'#a5a08a' if bone else '#80935d');wing(105,83,1,'#a5a08a' if bone else '#74894f');d.line((72,132,48,146,20,138,10,113),fill=c,width=18);d.line((72,130,48,143,20,135),fill='#657c52' if not bone else '#d3cdb3',width=5);d.ellipse((55,103,129,161),fill=c,outline='#303f2a',width=3);poly(d,[(103,129),(112,84),(132,50),(151,64),(136,117)],c,'#334331',3);poly(d,[(128,50),(149,45),(168,57),(164,71),(143,78),(125,65)],c,'#2d392c',3);d.ellipse((148,54,154,60),fill='#e8a94b');poly(d,[(134,51),(132,35),(145,50)],'#c6b591','#3f4134');
  for x in [71,116]:limb([(x,141),(x-10,163),(x+3,180)],c,16);d.line((x,180,x+15,183),fill='#b9ac86',width=4)
  for i in range(10):d.arc((66+i*4,111,85+i*4,143),-70,95,fill='#a4aa78' if not bone else '#e4dfc4',width=2)
  d.line((148,69,166,64),fill='#392e20',width=2)
 if kind in ('dragon','bonedragon'):dragon(kind=='bonedragon')
 elif kind in ('unicorn','pegasus'):horse('#d3cdb8',kind=='pegasus');
 elif kind=='griffin':
  wing(67,94,-1,'#91734b');wing(102,88,1,'#a98c5d');d.ellipse((42,102,132,154),fill='#a3814d',outline='#453826',width=3);d.ellipse((110,66,156,115),fill='#c5b99c',outline='#5d5547',width=2);poly(d,[(143,82),(171,88),(148,97)],'#c69d43','#5e4720',2);d.ellipse((140,79,146,85),fill='#1d211c');
  for x in [54,83,122,141]:limb([(x,142),(x-4,166),(x+7,183)],'#a3814d' if x<100 else '#ad995d',10)
 elif kind=='tree':
  for x in [65,106]:limb([(x,116),(x-7,150),(x+4,181)],'#6a5538',20)
  limb([(68,89),(39,112),(23,94),(15,78)],'#6d5537',18);limb([(105,89),(139,104),(155,72)],'#6d5537',19);poly(d,[(60,48),(114,45),(125,99),(108,151),(68,149),(54,101)],'#685538','#3d3829',3)
  for i in range(50):
   x,y=R.randrange(45,133),R.randrange(24,83);r=R.randrange(8,18);d.ellipse((x-r,y-r,x+r,y+r),fill=R.choice(['#53683b','#3e5732','#6e8047','#76844a']),outline='#394a2b')
  d.ellipse((70,83,78,91),fill='#d5bc63');d.ellipse((100,83,108,91),fill='#d5bc63')
 else:
  mounted=kind in ('horse','darkhorse','centaur');
  if mounted:horse('#4b423d' if kind=='darkhorse' else '#846146');dy=-37
  if kind=='angel':wing(74,99,-1,'#d5d5c1');wing(106,99,1,'#d5d5c1')
  if kind=='vampire':poly(d,[(72,49),(39,119),(27,177),(86,160),(142,182),(133,111),(109,49)],'#4b2735','#231b24',3)
  h=26 if kind=='dwarf' else 0;dy+=h
  if kind=='ghost':
   poly(d,[(69,64),(112,57),(136,104),(114,154),(129,184),(95,169),(75,190),(45,158),(60,110),(42,92)],(145,171,164,205),(59,93,87,220),2);d.ellipse((76,27,105,66),fill='#a3bab0',outline='#536f66',width=2);d.ellipse((79,43,85,49),fill='#273e3b');d.ellipse((94,43,100,49),fill='#273e3b');
  else:
   armor=kind in ('spear','knight','horse','darkhorse','skeleton','angel'); skin='#b99b77' if kind not in ('zombie','skeleton','lich') else '#a7ab83';skin='#c8c0a3' if kind=='skeleton' else skin
   if not mounted:
    for x,sh in [(73,-5),(101,6)]:limb([(x,126+dy),(x+sh,153+dy*.3),(x+sh+2,177)],steel if armor else '#514b35',12 if kind!='skeleton' else 7);poly(d,[(x+sh-8,171),(x+sh+6,172),(x+sh+15,183),(x+sh-8,184)],dark,'#282922')
   poly(d,[(63,69+dy),(108,68+dy),(121,105+dy),(108,131+dy),(72,131+dy),(58,105+dy)],steel if armor else cloth,'#302d25',3);poly(d,[(63,69+dy),(86,65+dy),(86,128+dy),(72,131+dy),(58,105+dy)],highlight if armor else mix(tuple(int(cloth[k:k+2],16) for k in (1,3,5)),28),'#4b493c');poly(d,[(86,67+dy),(108,68+dy),(121,105+dy),(108,131+dy),(86,128+dy)],dark if armor else cloth,'#4b493c');d.rectangle((65,113+dy,112,123+dy),fill='#59422b',outline='#27281f',width=2);d.rectangle((85,112+dy,96,123+dy),fill=gold,outline='#5b4520')
   limb([(65,75+dy),(47,94+dy),(39,120+dy)],steel if armor else cloth,13);limb([(108,75+dy),(127,97+dy),(142,82+dy)],steel if armor else cloth,13);d.ellipse((33,114+dy,46,127+dy),fill=skin,outline='#5f4b39');d.ellipse((136,76+dy,149,89+dy),fill=skin,outline='#5f4b39')
   d.ellipse((73,34+dy,104,72+dy),fill=skin,outline='#382d24',width=2);d.polygon([(78,50+dy),(87,55+dy),(81,61+dy)],fill='#86684d');d.line((81,49+dy,87,49+dy),fill='#292923',width=2);d.line((94,49+dy,99,49+dy),fill='#292923',width=2)
   if armor:poly(d,[(70,51+dy),(71,37+dy),(85,26+dy),(101,30+dy),(109,44+dy),(103,57+dy),(94,45+dy),(74,46+dy)],steel,'#41474a',2);d.line((79,34+dy,91,29+dy,101,36+dy),fill=highlight,width=3);d.line((91,43+dy,91,59+dy),fill=dark,width=3)
   elif kind in ('mage','lich','elf','vampire'):poly(d,[(68,55+dy),(69,36+dy),(87,20+dy),(108,36+dy),(109,56+dy),(100,43+dy),(78,43+dy)],cloth,'#302924',2)
   if kind=='dwarf':poly(d,[(74,56+dy),(106,56+dy),(98,82+dy),(85,89+dy),(73,69+dy)],'#ba9a66','#6b4b2d',2)
   if kind in ('archer','elf','centaur'):
    d.arc((114,28+dy,169,132+dy),-85,85,fill='#aa8650',width=5);d.line((142,30+dy,142,129+dy),fill='#d7c69a',width=1);d.line((111,80+dy,170,80+dy),fill='#d7c6a5',width=2);poly(d,[(170,77+dy),(177,80+dy),(170,83+dy)],steel)
   elif kind in ('mage','lich'):d.line((143,13+dy,143,154+dy),fill='#765330',width=6);d.ellipse((132,10+dy,154,33+dy),fill='#91b6b5',outline=gold,width=3);d.ellipse((137,14+dy,143,20+dy),fill='#e9e9c7')
   else:
    d.line((141,95+dy,141,12+dy),fill='#8f7350',width=4);poly(d,[(135,26+dy),(141,1+dy),(147,26+dy),(141,39+dy)],highlight,dark,2);d.line((132,88+dy,151,88+dy),fill=gold,width=4)
    if armor:poly(d,[(28,92+dy),(54,88+dy),(58,125+dy),(43,143+dy),(28,125+dy)],'#777b75','#302f29',3);poly(d,[(31,96+dy),(53,92+dy),(55,120+dy),(43,136+dy)],cloth,'#b19b68',2);d.line((43,97+dy,43,127+dy),fill=gold,width=3)
 if kind=='unicorn':poly(d,[(133,63),(148,32),(141,66)],'#e5d2a3','#796b50',1)
 if kind=='skeleton':
  for yy in range(78,111,7):d.line((74,yy,101,yy),fill='#c8c0a3',width=3)
 # grain, colour variation without changing silhouette
 arr=np.array(im);mask=arr[:,:,3]==255;noise=N.normal(0,3,(200,180,1));arr[:,:,:3]=np.uint8(np.clip(arr[:,:,:3].astype(float)+noise*mask[:,:,None],0,255));return Image.fromarray(arr)
for k in ['spear','archer','griffin','knight','mage','horse','angel','centaur','dwarf','elf','pegasus','tree','unicorn','dragon','skeleton','zombie','ghost','vampire','lich','darkhorse','bonedragon']:
 save(unit(k),k)
# A layered painted panorama, with misty mountains and high-detail terrain foreground.
def landscape(biome='grass',town=None,menu=False):
 w,h=1280,720;sky=np.zeros((h,w,3));top=np.array([35,62,91] if not menu else [32,38,53]);bottom=np.array([196,194,163] if not menu else [189,133,80]);
 for y in range(h):sky[y,:,:]=top*(1-min(1,y/420))+bottom*min(1,y/420)
 sky=np.uint8(np.clip(sky+N.normal(0,1.8,(h,w,1)),0,255));im=Image.fromarray(sky).convert('RGBA');d=ImageDraw.Draw(im)
 sun=Image.new('RGBA',(w,h));sd=ImageDraw.Draw(sun);sd.ellipse((865,62,1000,197),fill=(255,219,146,180));sun=sun.filter(ImageFilter.GaussianBlur(23));im.alpha_composite(sun)
 clouds=Image.new('RGBA',(w,h));cd=ImageDraw.Draw(clouds)
 for i in range(50):
  x=R.randrange(-150,w);y=R.randrange(40,235);rx=R.randrange(45,210);ry=R.randrange(8,34);cd.ellipse((x,y,x+rx,y+ry),fill=(211,211,194,R.randrange(10,55)))
 im.alpha_composite(clouds.filter(ImageFilter.GaussianBlur(11)));d=ImageDraw.Draw(im)
 for j,co in enumerate([(105,119,124),(79,97,105),(57,76,77),(47,67,48)]):
  base=310+j*36;pts=[(-20,base+40)];x=-20
  while x<w+30:
   pts.append((x,base-R.randrange(20,105-j*10)));x+=R.randrange(24,90)
  pts.extend([(w,h),(0,h)]);poly(d,pts,co)
  if j<2:
   for i in range(1,len(pts)-3):
    x,y=pts[i];p=pts[i+1];d.polygon([(x,y),(p[0],p[1]),(x+30,y+48)],fill=mix(co,19))
 terrain={'grass':(81,99,52),'snow':(154,169,168),'sand':(155,128,81),'swamp':(64,78,46)}[biome];ground=tex(w,440,terrain,8).convert('RGBA');im.alpha_composite(ground,(0,280));d=ImageDraw.Draw(im)
 for j in range(18000):
  y=R.randrange(290,h);x=R.randrange(w);p=im.getpixel((x,y));v=R.randrange(-22,25);length=int(2+(y-280)/100);d.line((x,y,x+R.randrange(-2,3),y-length),fill=mix(p,v)+(255,),width=1)
 for i in range(85):
  x=R.randrange(-40,w);y=R.randrange(270,350);sc=.22+(y-270)/200;tr=tree('pine',i+100).resize((int(144*sc),int(188*sc)),Image.Resampling.LANCZOS);im.alpha_composite(tr,(x,y-tr.height))
 if town or menu:
  # winding river and cobblestone approach
  d=ImageDraw.Draw(im);poly(d,[(0,490),(170,445),(330,480),(520,440),(700,400),(880,420),(1120,340),(1280,350),(1280,390),(1110,388),(870,460),(700,445),(520,490),(330,530),(170,490),(0,550)],'#547e86','#b0aa83',3)
  for _ in range(650):
   x=R.randrange(w);y=R.randrange(330,552);p=im.getpixel((x,y));
   if p[2]>p[0] and p[1]>p[0]:d.line((x,y,x+R.randrange(3,14),y),fill=mix(p,14)+(255,))
  poly(d,[(540,720),(704,720),(764,585),(700,477),(690,423),(653,423),(668,484),(685,573)],'#9b8762','#685a43',2)
  for _ in range(6000):
   x=R.randrange(530,770);y=R.randrange(420,720);p=im.getpixel((x,y));
   if p[:3]==(155,135,98):d.ellipse((x,y,x+5,y+3),fill=mix(p,R.randrange(-30,20)))
  f=town or 'castle';b=building('castle',f,10).resize((560,486),Image.Resampling.LANCZOS);im.alpha_composite(b,(360,29 if menu else 28))
  for x,y,sc in [(30,520,1.13),(990,503,1),(835,610,1.1),(180,653,1.4),(1080,685,1.25),(22,680,.9),(450,645,.72)]:
   b=building('house',f,R.randrange(100)).resize((int(320*sc),int(278*sc)),Image.Resampling.LANCZOS);im.alpha_composite(b,(x,y-b.height))
  for x,y,sc in [(0,370,1.0),(1175,425,1.3),(55,650,1.2),(1180,720,1.5),(350,580,.65),(940,450,.7),(0,720,1.3)]:
   tr=tree('oak' if f=='rampart' else 'pine',R.randrange(1000)).resize((int(144*sc),int(188*sc)),Image.Resampling.LANCZOS);im.alpha_composite(tr,(x,y-tr.height))
 # subtle vignette and grain
 a=np.array(im.convert('RGB')).astype(float);yy,xx=np.mgrid[:h,:w];v=1-.19*((xx-w/2)/(w/2))**2-.09*((yy-h/2)/(h/2))**2;a*=v[:,:,None];return Image.fromarray(np.uint8(np.clip(a,0,255)))
for b in ['grass','snow','sand','swamp']:landscape(b).save(O/('battle-'+b+'.webp'),quality=88)
for f in ['castle','rampart','necropolis']:landscape('grass' if f!='necropolis' else 'swamp',f).save(O/('town-'+f+'.webp'),quality=88)
landscape('grass','castle',True).save(O/'menu.webp',quality=91)
# leather material
tex(256,256,(62,40,28),12).save(O/'leather.webp',quality=88)
print('Generated',len(list(O.iterdir())),'original fallback textures and illustrations')
