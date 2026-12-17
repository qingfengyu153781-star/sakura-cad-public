import argparse,subprocess,zipfile,io,fitz,re
from model import require
from PIL import Image,ImageChops
from pathlib import Path
HERE=Path(__file__).resolve().parent
def render(src,target):
 result=subprocess.run([sys.executable,str(HERE/'_ra3.py'),str(src),str(target)],capture_output=True,timeout=90)
 require(result.returncode==0,result.stderr.decode(errors='replace')[-500:]);require(target.is_file(),'missing output '+target.name)
def same(a,b):
 x=a.get_pixmap();y=b.get_pixmap();return x.width==y.width and x.height==y.height and x.samples==y.samples

from pathlib import Path
from collections import Counter
import json,hashlib,ezdxf,sys,shutil,traceback
from ezdxf import bbox
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def sig(m):
 result=Counter()
 for e in m:
  a=e.dxf;t=e.dxftype();q=bbox.extents([e]);xy=tuple(round(v,3) for v in (*q.extmin,*q.extmax)) if q.has_data else ()
  if t=='DIMENSION':xy=tuple(round(v,3) for v in (*a.defpoint2,*a.defpoint3,e.get_measurement()))
  if t=='TEXT':xy=tuple(round(v,3) for v in e.get_placement()[1])
  result[(t,a.layer,xy,getattr(a,'text',''),a.name if t=='INSERT' else '')]+=1
 return result
def call(wd,source,script):
    (wd/'step.scr').write_text(script, encoding='ascii')
    run=subprocess.run([str(ACC),'/i',str(wd/source),'/s',str(wd/'step.scr')],cwd=wd,capture_output=True,timeout=40)
    if run.returncode:
        raise RuntimeError((run.returncode,run.stdout[-4000:].decode('utf-16-le','replace'),run.stderr[-1000:]))
    return run.stdout[-4000:].decode('utf-16-le','replace')
if not __debug__:raise RuntimeError('Do not run with -O')
import os
out=Path(sys.argv[1]).resolve()
ACC=Path(os.environ['SAKURA_ACCORE']).resolve()
require(ACC.is_file() and ACC.name.lower()=='accoreconsole.exe','SAKURA_ACCORE required')
source_dir=out/'source';dest=out/'sheets';dest.mkdir();meta=json.loads((out/'report.json').read_text(encoding='utf8'));ids=list(meta['sheets'])
require(ids and all(re.fullmatch('E-[16][0-9]{2}',n) for n in ids),'sheet ids')

book=fitz.open();toc=[];rows={};report={'engine':str(ACC),'mode':meta['action'],'sheets':rows,'errors':[],'manual_review_required':True};manifest=out/'native.json'
def save():manifest.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
for j,n in enumerate(ids,1):
 w=out/n;w.mkdir();src=source_dir/(n+'.dxf');print(j,n,flush=True);result={'manual':meta['sheets'][n].get('review',[])};rows[n]=result
 try:
  result['source']=sha(src)
  frozen=meta['sheets'][n].get('reuse')
  if frozen:
   require(meta['action']=='revise' and n in meta['revision']['frozen'],'unauthorized reuse')
   for ext,h in frozen.items():
    f=n+'.'+ext;shutil.copyfile(out/'locked'/f,dest/f);require(sha(dest/f)==h,n+' frozen mismatch')
   result.update(files=frozen,reused=True,baseline=meta['revision']['baseline']);book.insert_pdf(fitz.open(dest/(n+'.pdf')));toc.append([1,n,j]);save();continue
  if not (w/'input.dxf').exists():shutil.copyfile(src,w/'input.dxf')
  assert sha(w/'input.dxf')==sha(src)
  for source,cmd,target in [('input.dxf','_SAVEAS\n2018\nout.dwg','out.dwg'),('out.dwg','_DXFOUT\nout.dxf\n16','out.dxf')]:
   if not (w/target).exists():
    log=call(w,source,'_FILEDIA\n0\n_CMDDIA\n0\n'+cmd+'\n');(w/(target+'.log')).write_text(log,encoding='utf8',errors='replace');assert (w/target).exists()
  assert (w/'out.dwg').read_bytes()[:6]==b'AC1032'
  a=ezdxf.readfile(src);b=ezdxf.readfile(w/'out.dxf');assert not b.audit().errors
  for section,u,v in [('sheet',a.blocks.get('SHEET'),b.blocks.get('SHEET')),('paper',a.layouts.get('A3'),b.layouts.get('A3'))]:
   s,t=sig(u),sig(v);result[section]=[sum(s.values()),sum(t.values()),sum((s-t).values()),sum((t-s).values())]
   if s!=t:result[section+'diff']=[str(list((s-t).items())[:2]),str(list((t-s).items())[:2])]
  assert [e.dxf.text for e in b.layouts.get('A3').query('TEXT') if e.dxf.text==n]==[n]
  # Report rounded mismatch, verify raw vertices within 1e-8 and compare the rest exactly as before.
  def residual(m):return [e for e in m if not (e.dxftype()=='LWPOLYLINE')]
  am,bm=[x.blocks.get('SHEET') for x in (a,b)]
  assert result['paper'][2:]==[0,0] and sig(residual(am))==sig(residual(bm)),result
  diffs=[]
  for v,u in zip(am.query('LWPOLYLINE'),bm.query('LWPOLYLINE'),strict=True):
   assert v.closed==u.closed and v.dxf.layer==u.dxf.layer and v.dxf.elevation==u.dxf.elevation and v.dxf.extrusion==u.dxf.extrusion
   diffs.extend(abs(float(x-y)) for c,j in zip(v.get_points(),u.get_points(),strict=True) for x,y in zip(c,j,strict=True))
  if diffs:
   assert max(diffs)<1e-8
   result['polyline_raw']={'values':len(diffs),'max_abs':max(diffs)}
  else:assert result['sheet'][2:]==[0,0],result

  if n=='E-101':require(not any(e.dxf.layer.startswith('A-AXIS') for e in b.blocks.get('SHEET')),'axis grid')
  for m in [b.blocks.get('SHEET'),b.layouts.get('A3')]:
   for e in m.query('TEXT MTEXT'):
    refs=re.findall('E-[0-9]{3}',e.dxf.text);require(set(refs)<=set(ids),f'{e.dxf.handle} unresolved {refs}')
    if n=='E-102' and m.name=='SHEET':require(not refs,'body tag '+e.dxf.handle)
  f=dest/(n+'.dxf');shutil.copyfile(w/'out.dxf',f);shutil.copyfile(w/'out.dwg',f.with_suffix('.dwg'))
  render(src,w/'before.png');render(f,f.with_suffix('.png'));render(f,f.with_suffix('.pdf'))
  a1=Image.open(w/'before.png').convert('RGB');a2=Image.open(f.with_suffix('.png')).convert('RGB');require(a1.size==a2.size,'size');result['diff_box']=ImageChops.difference(a1,a2).getbbox();require(result['diff_box'] is None,'DWG roundtrip pixels')
  pdf=fitz.open(f.with_suffix('.pdf'));require(len(pdf)==1 and n in pdf[0].get_text() and '非施工发行版' in pdf[0].get_text(),'title or review stamp');result['files']={ext:sha(f.with_suffix('.'+ext)) for ext in ['dwg','dxf','pdf','png']};book.insert_pdf(pdf);toc.append([1,n,j])
 except Exception as ex:
  report['errors'].append({'sheet':n,'detail':traceback.format_exc()[-1200:]});print(n,repr(ex)[:300])
 save()
if report['errors']:raise SystemExit(1)
require(len(book)==len(ids),'pages');book.set_toc(toc);combined=out/'review.pdf';book.save(combined);proof=fitz.open(combined);require(proof.get_toc()==toc,'bookmarks')
for j,n in enumerate(ids):
 one=fitz.open(dest/(n+'.pdf'));require(same(one[0],proof[j]),n+' book');rows[n]['book_pixels_equal']=True
save();bundle=out/'rebuilt.zip'
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
 for n in ids:
  for ext in rows[n]['files']:z.write(dest/(n+'.'+ext),ext.upper()+'/'+n+'.'+ext)
 for f in [combined,manifest]:z.write(f,f.name)
with zipfile.ZipFile(bundle) as z:
 require(z.testzip() is None and len(z.namelist())==4*len(ids)+2,'zip');
 for n in ids:
  for ext,h in rows[n]['files'].items():require(hashlib.sha256(z.read(ext.upper()+'/'+n+'.'+ext)).hexdigest()==h,n)
print(len(ids)*4,'files',len(ids),'pages, archive verified')