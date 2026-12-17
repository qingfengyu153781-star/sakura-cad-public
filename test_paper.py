import sys,subprocess,fitz,ezdxf
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'engine'))
from plans import make,validate,load
from model import require

def test_plans():
 p=load(root/'examples/qingchuan.json');require(not validate(p)['errors'],'input')
 for i in range(1,5):
  sh=make(p,i);d=sh.d;m=sh.m
  for e in m.query('DIMENSION'):
   txt,=d.blocks.get(e.dxf.geometry).query('MTEXT');require(abs(float(txt.text)-e.get_measurement())<.051,txt.text)
  require(len(m.query('LWPOLYLINE[layer=="A-DOOR"]'))==4,'door duplicated')
  require(not any('AXIS' in e.dxf.layer for e in m),'axis')
if __name__=='__main__':
 test_plans();out=Path(sys.argv[1]);p=load(root/'examples/qingchuan.json');out.mkdir(exist_ok=False);doc=fitz.open();im=Image.new('RGB',(1600,872),'white')
 for i in range(1,5):
  f=make(p,i).save(out);pdf=f.with_suffix('.pdf');subprocess.run([sys.executable,str(root/'engine/_ra3.py'),str(f),str(pdf)],check=True);page=fitz.open(pdf);doc.insert_pdf(page);pix=page[0].get_pixmap(clip=fitz.Rect(128,190,1060,697));pic=Image.frombytes('RGB',(pix.width,pix.height),pix.samples);im.paste(pic.resize((798,434)),((i-1)%2*800,(i-1)//2*436))
 im.save(out/'paper.png');doc.save(out/'plans.pdf')