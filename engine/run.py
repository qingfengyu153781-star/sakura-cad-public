"""Standalone entry. All actions write only to a newly created output directory."""
import argparse,sys,json,traceback,hashlib,subprocess,shutil
from pathlib import Path
from model import load,require,validate
ROOT=Path(__file__).resolve().parent.parent

def save(file,data):file.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
def publish(out,report):
 save(out/'report.json',report)
 with (out/'native.log').open('wb') as stream:
  result=subprocess.run([sys.executable,'-B','-E','-s',str(ROOT/'engine/native.py'),str(out)],stdout=stream,stderr=subprocess.STDOUT)
 require(result.returncode==0,'native failed: see native.json / native.log')
 report.update(status='review',archive='rebuilt.zip',book='review.pdf');return 0

def run(action,file,out,prior=None,allowed=None):
 out.mkdir(parents=True,exist_ok=False)
 report={'action':action,'output':str(out.resolve()),'status':'starting','manual_review_required':True,'sheets':{},'issues':[]}
 try:
  if action in ('publish','revise'):
   import os
   acc=Path(os.environ.get('SAKURA_ACCORE',''))
   require(acc.is_absolute() and acc.is_file() and acc.name.lower()=='accoreconsole.exe','Set SAKURA_ACCORE to absolute accoreconsole.exe path')
  if action=='init':
   for source,target in [('examples/qingchuan.json','project.json'),('assets/index.json','catalog.json'),('README.md','README.md')]:
    shutil.copyfile(ROOT/source,out/target)
   report['status']='template';return 0
  require(file and file.is_file(),'project JSON required');require(file.stat().st_size<2000000,'project limit 2MB')
  p=load(file);report['input_sha256']=hashlib.sha256(file.read_bytes()).hexdigest();result=validate(p);report.update(result)
  if result['errors']:report['status']='blocked';return 1
  if action=='check':report['status']='inspected';return 0
  import plans,elevation
  save(out/'project.json',p);sources=out/'source';sources.mkdir()
  jobs=[('E-10'+str(i),lambda i=i:plans.make(p,i)) for i in range(1,5)]
  jobs.extend((n,lambda r=r,w=w:elevation.make_elevation(p,r,w)) for r in p['rooms'] for w,n in r['views'].items())
  for n,generate in jobs:
   try:
    s=generate();f=s.save(sources);review=getattr(s,'review',[]);report['issues'].extend(review)
    report['sheets'][n]={'file':f.relative_to(out).as_posix(),'scale':s.scale,'items':getattr(s,'picks',[]),'review':review}
    for dim in s.m.query('DIMENSION'):
     label,=s.d.blocks.get(dim.dxf.geometry).query('MTEXT');require(abs(float(label.text)-dim.get_measurement())<.051,n+' dimension mismatch '+dim.dxf.handle)
   except Exception as exc:
    report['issues'].append(dict(code='DRAW',sheet=n,severity='error',detail=str(exc)));report['errors']+=1
  if report['errors']:report['status']='blocked';return 1
  if action=='revise':
   from revision import prepare
   prepare(out,report,prior,allowed)
   if report['errors']:report['status']='blocked';return 1
   return publish(out,report)
  if action=='publish':return publish(out,report)
  if action=='preview':
   import fitz
   doc=fitz.open();toc=[]
   for n,row in report['sheets'].items():
    for suffix in ['.png','.pdf']:
     proc=subprocess.run([sys.executable,str(ROOT/'engine/_ra3.py'),str(out/row['file']),str(out/(n+suffix))],timeout=90,capture_output=True)
     require(proc.returncode==0,n+': '+proc.stderr.decode(errors='replace')[-400:])
    part=fitz.open(out/(n+'.pdf'));require(n in part[0].get_text(),n+' missing title');doc.insert_pdf(part);toc.append([1,n,len(doc)])
   doc.set_toc(toc);doc.save(out/'review.pdf')
  report['status']='review';return 0
 except Exception as ex:
  report['issues'].append(dict(code='INPUT_OR_ENGINE',severity='error',detail=str(ex)));report['status']='blocked';report['errors']=report.get('errors',0)+1;return 1
 finally:
  save(out/'report.json',report);print(json.dumps(dict(status=report['status'],report=str(out/'report.json'),sheets=list(report['sheets']),errors=report.get('errors',0),issues=len(report['issues']),diagnostics=[x for x in report['issues'] if x.get('severity')=='error'][:8]),ensure_ascii=True))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('action',choices=['init','check','generate','preview','publish','revise']);ap.add_argument('output',type=Path);ap.add_argument('--project',type=Path);ap.add_argument('--prior',type=Path);ap.add_argument('--allow',nargs='+');args=ap.parse_args();sys.exit(run(args.action,args.project,args.output,args.prior,args.allow))
