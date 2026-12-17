"""Freeze the accepted output, never write into the prior version."""
import hashlib,shutil
from pathlib import Path
from model import require,load

def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def geometry(f):
    text=f.read_text(encoding='utf8')
    sections=[text.split('  2\n'+k+'\n',1)[1].split('  0\nENDSEC',1)[0] for k in ('TABLES','BLOCKS','ENTITIES')]
    return hashlib.sha256('\0'.join(sections).encode()).hexdigest()

def prepare(out,report,prior,allowed):
    require(prior and allowed,'revise requires --prior and --allow')
    prior=prior.resolve();old=load(prior/'native.json');prev=load(prior/'report.json')
    require(prev['action'] in ('publish','revise') and prev['status']=='review' and not old['errors'],'not a published project')
    ids=list(report['sheets']);require(ids==list(old['sheets']),'sheet set/order changed; create a new publication')
    require(set(allowed)<=set(ids),'unknown allowed sheet')
    result=report['revision']=dict(allowed=allowed,changed=[],frozen=[],baseline=digest(prior/'native.json'))
    for n in ids:
        r=old['sheets'][n];src=prior/'source'/(n+'.dxf');new=out/'source'/(n+'.dxf')
        require(digest(src)==r['source'],n+' prior source changed');require(set(r['files'])=={'pdf','png','dwg','dxf'},n+' missing format')
        for ext,h in r['files'].items():require(digest(prior/'sheets'/(n+'.'+ext))==h,n+' prior '+ext+' changed')
        if geometry(src)!=geometry(new):
            result['changed'].append(n)
            if n not in allowed:
                report['issues'].append(dict(code='FROZEN_CHANGE',sheet=n,severity='error',detail='联动变更超出授权范围，禁止打包'));report['errors']+=1
        else:result['frozen'].append(n)
    if report['errors']:return
    require(result['changed'],'no drawing changes')
    cache=out/'locked';cache.mkdir()
    for n in result['frozen']:
        r=old['sheets'][n];shutil.copyfile(prior/'source'/(n+'.dxf'),out/'source'/(n+'.dxf'))
        for ext,h in r['files'].items():
            f=n+'.'+ext;shutil.copyfile(prior/'sheets'/f,cache/f);require(digest(cache/f)==h,n+' copy mismatch')
        report['sheets'][n]['reuse']=r['files']
