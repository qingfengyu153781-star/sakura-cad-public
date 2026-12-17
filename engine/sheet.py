import math,ezdxf
from ezdxf.enums import TextEntityAlignment as Align
from ezdxf import bbox
from model import require

class Sheet:
 def __init__(self,p,ref,title,bounds):
  self.ref=ref;self.d=d=ezdxf.new('R2018',setup=True);d.units=4
  d.styles.add('HZ',font='simhei.ttf');self.m=d.blocks.new('SHEET');self.paper=paper=d.layouts.new('A3');paper.page_setup(size=(420,297),margins=(0,0,0,0),units='mm')
  for key,col,lw in [('WALL',7,35),('GLAZ',8,15),('DOOR',7,20),('FIN',9,9),('OBJECT',7,18),('TEXT',7,15),('DIM',8,13),('LIGHT',7,18),('FRAME',7,18)]:d.layers.new('A-'+key,dxfattribs={'color':col,'lineweight':lw})
  x,y,X,Y=bounds;self.scale=s=next(v for v in (10,15,20,25,30,40,50,60,75,100,125,150,200,250,500,1000) if (X-x)/v<=330 and (Y-y)/v<=164)
  paper.add_blockref('SHEET',(210-(x+X)/2/s,158-(y+Y)/2/s),dxfattribs={'xscale':1/s,'yscale':1/s,'zscale':1/s})
  self.poly([(9,9),(411,9),(411,288),(9,288)],'FRAME',True,paper)
  for a,b in [((9,36),(411,36)),((9,269),(411,269)),((265,9),(265,36)),((359,9),(359,36))]:self.poly([a,b],'FRAME',False,paper)
  for a,b,t,h in [(17,277,p['title'],4.6),(333,277,'审图校样 / 非施工发行版',3),(17,23,title,5),(270,24,'比例  1:'+str(s)+'    /    单位  mm',3.2),(270,14,'A3     420 × 297',2.6),(370,19,ref,5.4)]:self.text(a,b,t,h,paper)
 def poly(self,pts,kind='OBJECT',close=False,layout=None):
  return (self.m if layout is None else layout).add_lwpolyline(pts,close=close,dxfattribs={'layer':'A-'+kind})
 def line(self,a,b,k='OBJECT'):return self.poly([a,b],k)
 def box(self,x,y,X,Y,k='OBJECT',mask=False):
  pts=[(x,y),(X,y),(X,Y),(x,Y)]
  if mask:self.m.add_wipeout(pts)
  return self.poly(pts,k,True)
 def circle(self,x,y,r,k='OBJECT'):return self.m.add_circle((x,y),r,dxfattribs={'layer':'A-'+k})
 def text(self,x,y,t,h,layout=None):
  e=(self.m if layout is None else layout).add_text(t,height=h,dxfattribs={'style':'HZ','layer':'A-TEXT'})
  e.set_placement((x,y),align=Align.MIDDLE_CENTER if layout is None else Align.LEFT);return e
 def note(self,t):self.text(17,13,t,2.65,self.paper)
 def dim(self,a,b,offset):
  if a==b:return
  s=self.scale;vert=a[0]==b[0];base=(a[0]+offset,a[1]) if vert else (a[0],a[1]+offset)
  self.m.add_linear_dim(base=base,p1=a,p2=b,angle=90 if vert else 0,dimstyle='EZDXF',dxfattribs={'layer':'A-DIM'},override=dict(dimlfac=1,dimscale=s,dimtxt=2.4,dimexe=1.2,dimexo=1.2,dimasz=1.4,dimdec=1,dimzin=8,dimclrd=8,dimclre=8,dimclrt=7)).render()
 def save(self,path):
  b=bbox.extents(self.m);ref=self.paper.query('INSERT')[0].matrix44();a=ref.transform(b.extmin);c=ref.transform(b.extmax)
  require(a.x>=10 and a.y>=37 and c.x<=410 and c.y<=268,f'{self.ref}: overflow {a} {c}')
  f=path/(self.ref+'.dxf');self.d.layouts.set_active_layout('A3');self.d.saveas(f);require(not ezdxf.readfile(f).audit().errors,'audit '+self.ref);return f
