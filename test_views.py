from pathlib import Path
import sys,subprocess,json,fitz
from PIL import Image
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'engine'))
from elevation import *
def test_views():
 p=load(root/'examples/qingchuan.json');v=validate(p);lookup={}
 for r in p['rooms']:
  for w in r['views']:
   sh=make_elevation(p,r,w);lookup[sh.ref]=sh.picks
   if sh.ref=='E-603':require(any(q['code']=='EMPTY_SCENE' for q in sh.review),'empty not flagged')
   for e in sh.m.query('DIMENSION'):
    txt,=sh.d.blocks.get(e.dxf.geometry).query('MTEXT');require(abs(float(txt.text)-e.get_measurement())<.051,txt.text)
   for g in sh.picks:
    q,=[f for f in v['projection'][sh.ref] if f['id']==g['id']];require(all(q[a]==g[a] for a in ('u','z','depth')),g)
 for n,key,mode in [('E-601','desk','front'),('E-603','books','behind'),('E-602','sofa','front'),('E-605','bed','front'),('E-608','closet','front')]:require(any(g['id']==key and g['mode']==mode for g in lookup[n]),key)
 require(front_on_left('W','N') and not front_on_left('S','E'),'sofa west, bed south')
 for wall in SIDES:
  for front in SIDES:
   dx,dy=dict(N=(0,1),E=(1,0),S=(0,-1),W=(-1,0))[front];r=p['rooms'][0]
   require(front_on_left(front,wall)==(project(r,wall,500+dx,500+dy)[0]<project(r,wall,500,500)[0]),(front,wall))
 return lookup
if __name__=='__main__':
 out=Path(sys.argv[1]);out.mkdir(exist_ok=True);lookup=test_views();(out/'views.json').write_text(json.dumps(lookup,indent=2));book=fitz.open();im=Image.new('RGB',(1520,1512),'white');p=load(root/'examples/qingchuan.json')
 for r in p['rooms']:
  for w in r['views']:
   f=make_elevation(p,r,w).save(out);pdf=f.with_suffix('.pdf');subprocess.run([sys.executable,str(root/'engine/_ra3.py'),str(f),str(pdf)],check=True);d=fitz.open(pdf);i=len(book);book.insert_pdf(d);z=d[0].get_pixmap(clip=fitz.Rect(78,132,1118,651));im.paste(Image.frombytes('RGB',(z.width,z.height),z.samples).resize((756,377)),(760*(i%2),378*(i//2)))
 book.save(out/'views.pdf');im.save(out/'views.png')
