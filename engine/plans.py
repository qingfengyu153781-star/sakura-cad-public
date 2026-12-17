from model import *
from sheet import Sheet

def furniture(s,r,f):
 x,y,X,Y=f['box'];x+=r['box'][0];X+=r['box'][0];y+=r['box'][1];Y+=r['box'][1];k=f['kind'];a=f['front'];w=X-x;h=Y-y
 if a in 'EW':w,h=h,w
 def pt(u,v):
  i,j={'S':(u,v),'N':(1-u,1-v),'E':(1-v,u),'W':(v,1-u)}[a];return x+i*(X-x),y+j*(Y-y)
 def box(i,j,u,v):s.poly([pt(i,j),pt(u,j),pt(u,v),pt(i,v)],close=True)
 def line(i,j,u,v):s.line(pt(i,j),pt(u,v))
 def circ(i,j,d):s.circle(*pt(i,j),min(w,h)*d)
 if k=='plant':
  circ(.5,.5,.22)
  for i in range(13):
   t=i*math.tau/13;A=lambda d,b:pt(.5+d*math.cos(t+b),.5+d*math.sin(t+b));s.poly([A(.03,0),A(.24,.3),A(.49-i%3*.04,0),A(.24,-.3)],close=True)
  return
 if k=='shelf' and f['z'][0]>1200:
  for A,B in [((0,0),(1,0)),((0,0),(0,1)),((1,0),(1,1))]:
   u,v=pt(*A);U,V=pt(*B);n=max(2,round(math.hypot(U-u,V-v)/120))
   for i in range(n):s.line((u+(U-u)*i/n,v+(V-v)*i/n),(u+(U-u)*(i+.66)/n,v+(V-v)*(i+.66)/n))
  return
 box(0,0,1,1)
 if k=='bed':
  box(.02,.93,.98,.99);box(.035,.03,.965,.92);line(.035,.63,.965,.63);line(.035,.58,.965,.58)
  for u in [.09,.53]:box(u,.69,u+.38,.88);line(u,.69,u+.05,.73);line(u+.38,.88,u+.34,.84)
  for i in range(15):line(.05+.064*i,.035,.05+.064*i,.16)
 elif k in ('nightstand','desk'):
  line(.02,.1,.98,.1)
  if k=='desk':
   for a0 in (.28,.47):box(a0,.23,a0+.19,.7)
   for j in range(4):line(.31,.3+j*.09,.43,.3+j*.09);line(.51,.3+j*.09,.63,.3+j*.09)
 elif k in ('chair','sofa','bench','stool'):
  box(.055,.07,.945,.89);line(.055,.76,.945,.76)
  count={'sofa':3,'bench':2}.get(k,1)
  for i in range(count):box(.08+i*.84/count,.1,.08+(i+1)*.84/count-.014,.73)
 elif k=='wardrobe':
  line(0,.11,1,.11);line(.48,.11,.48,1);line(.48,.52,1,.52)
  for i in range(7):
   u=.52+i*.07;s.poly([pt(u,.16),pt(u+.035,.48),pt(u+.02,.92),pt(u+.045,.54)])
  for i in range(4):box(.05,.15+i*.202,.43,.29+i*.202)
 elif k in ('tea','dining','base','island'):
  box(.025,.04,.975,.96)
  if not f.get('props'):
   for u in (.19,.81):circ(u,.56,.09);circ(u,.56,.06)
 elif k=='shelf':
  for j in range(12):line(.05+.08*j,.09,.05+.08*j,.94)
 else:line(0,.5,1,.5)

def make(p,index):
 rs=p['rooms'];t=p['wall_mm'];x=min(r['box'][0] for r in rs);y=min(r['box'][1] for r in rs);X=max(r['box'][2] for r in rs);Y=max(r['box'][3] for r in rs)
 title=['原始结构','家具布置','地面铺装','顶棚布置'][index-1];s=Sheet(p,'E-10'+str(index),title+'平面图',(x-t,y-t,X+t,Y+t));drawn=set();labels=[]
 for r in rs:
  a,b,c,d=r['box'];w,h=size(r);obs=[]
  for xx,dx in [(a,-t),(c,t)]:
   for yy,dy in [(b,-t),(d,t)]:
    pts=[(xx,yy),(xx+dx,yy),(xx+dx,yy+dy),(xx,yy+dy)];key=tuple(sorted(pts))
    if key not in drawn:
     drawn.add(key);s.poly(pts,'WALL',True);s.m.add_hatch(color=8,dxfattribs={'layer':'A-WALL'}).paths.add_polyline_path(pts,is_closed=True)
  if index==3:
   pitch=r.get('pitch',150);require(50<=pitch<=2000,'pitch');i=1
   while a+pitch*i<c:s.line((a+pitch*i,b),(a+pitch*i,d),'FIN');i+=1
  if index==4:
   for u,v,D in r['lights']:
    s.circle(a+u,b+v,D/2,'LIGHT');obs.append((u-D,v-D,u+D,v+D))
    for dx,dy in [(D*.35,0),(0,D*.35)]:s.line((a+u-dx,b+v-dy),(a+u+dx,b+v+dy),'LIGHT')
  for wall in SIDES:
   def pt(u,v=0):
    i,j=inverse(r,wall,u,v);return a+i,b+j
   L=span(r,wall);ops=sorted([o for o in r['openings'] if o['wall']==wall],key=lambda o:o['u'][0]);last=0
   for op in ops+[None]:
    l,u=op['u'] if op else (L,L)
    if l>last:
     pts=[pt(last),pt(l),pt(l,-t),pt(last,-t)];key=tuple(sorted(pts))
     if key not in drawn:
      drawn.add(key);s.poly(pts,'WALL',True);hatch=s.m.add_hatch(color=8,dxfattribs={'layer':'A-WALL'});hatch.paths.add_polyline_path(pts,is_closed=True)
    last=u
    if not op:continue
    kind=op['kind'];gap=u-l
    if kind=='window':
     for v in (-t*.16,-t*.5,-t*.84):s.line(pt(l,v),pt(u,v),'GLAZ')
     if index==1:s.dim(pt(l,-t),pt(u,-t),s.scale*(9 if wall in 'NE' else -9))
    elif kind=='slide' and (not op.get('pair') or wall in 'NE'):
     mid=(l+u)/2;s.line(pt(l,-t*.35),pt(mid+20,-t*.35),'DOOR');s.line(pt(mid-20,-t*.65),pt(u,-t*.65),'DOOR')
    elif kind=='swing' and (op['swing']=='in' or not op.get('pair')):
     left=op['hinge']=='left';axis=l if left else u;sign=1 if left else -1;side=1 if op['swing']=='in' else -1
     s.line(pt(axis),pt(axis,gap*side),'DOOR');s.poly([pt(axis+sign*gap*math.cos(i*math.pi/60),side*gap*math.sin(i*math.pi/60)) for i in range(31)],'DOOR');obs.append((*map(min,zip(pt(l),pt(u,gap*side))),*map(max,zip(pt(l),pt(u,gap*side)))))
     q=obs[-1];obs[-1]=(q[0]-a,q[1]-b,q[2]-a,q[3]-b)
  if index==2:
   from assets import draw_plan
   for f in sorted(r['items'],key=lambda f:f['z'][0]):furniture(s,r,f);draw_plan(s,r,f);obs.append(f['box'])
  text=r['name'];sub=[f'{w*h/1e6:.1f} ㎡',f'{w*h/1e6:.1f} ㎡',r['floor'],r['ceiling']+f" +{r['height']/1000:.3f}"][index-1];k=s.scale;dx=max(len(text)*2.5,len(sub)*1.55,6)*k;dy=6*k
  candidates=sorted([(i*w/20,j*h/20) for i in range(1,20) for j in range(1,20)],key=lambda q:math.dist(q,(w/2,h/2)))
  for u,v in candidates:
   if dx<u<w-dx and dy<v<h-dy and all(not overlap((u-dx,v-dy,u+dx,v+dy),o) for o in obs):break
  else:raise ValueError('LABEL_CONFLICT '+r['id']+' '+s.ref)
  labels.append((a+u,b+v,text,sub,dx,dy))
 for u,v,text,sub,dx,dy in labels:
  if index==3:s.m.add_wipeout([(u-dx,v-dy),(u+dx,v-dy),(u+dx,v+dy),(u-dx,v+dy)])
  s.text(u,v+2*k,text,k*3.6);s.text(u,v-2.8*k,sub,k*2.45)
 s.dim((x,y),(X,y),-k*22-t);s.dim((x,y),(x,Y),-k*22-t)
 for r in rs:
  a,b,c,d=r['box']
  if b==y:s.dim((a,b),(c,b),-k*12-t)
 s.note(['按房间净面定位，尺寸单位 mm','虚线为上部投影，陈设为选型示意','铺装线示意，收口和起铺位置另核','灯位按输入中心绘制，开孔及安装另核'][index-1]);return s

if __name__=='__main__':
 import sys
 p=load(sys.argv[1]);out=Path(sys.argv[2]);report=validate(p);require(not report['errors'],str(report['issues']));out.mkdir(exist_ok=False,parents=True)
 for i in range(1,5):print(make(p,i).save(out))
