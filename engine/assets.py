"""Case-owned loose CAD views. Never infer a side view from a front view."""
import hashlib,json,math
from pathlib import Path
from functools import lru_cache
if __package__:from .model import require,nums,projected,overlap
else:from model import require,nums,projected,overlap
ROOT=Path(__file__).resolve().parent.parent/'assets'
CAT=json.loads((ROOT/'index.json').read_text(encoding='utf8'))
@lru_cache(None)
def lines(key):
    require(key in CAT,'unknown asset '+str(key));path=ROOT/(key+'.json');raw=path.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==CAT[key]['sha256'],'asset changed: '+key)
    return json.loads(raw)

def props(f):
    x,y,X,Y=f['box'];top=f['z'][1]
    for i,p in enumerate(f.get('props',[])):
        k=p['asset'];require(k in CAT and CAT[k]['kind']=='prop',f['id']+': invalid accessory '+str(k))
        require(nums(p.get('center'),2) and nums([p.get('depth')],1) and p['depth']>0,f['id']+': need local center and depth')
        u,v=p['center'];a,b=CAT[k]['width']/2,p['depth']/2
        if f['front'] in 'EW':a,b=b,a
        box=[x+u-a,y+v-b,x+u+a,y+v+b];require(x<=box[0] and y<=box[1] and X>=box[2] and Y>=box[3],f['id']+': '+k+' outside top')
        yield dict(id=f['id']+':'+str(i),asset=k,box=box,z=[top,top+CAT[k]['height']],front=f['front'],source=CAT[k]['source'])

def check_assets(r):
    solids=r['items'][:];results=[]
    for item in r['items']:
        if 'asset' in item:
            key=item['asset'];require(key in CAT and CAT[key]['kind']==item['kind'],item['id']+': asset kind')
        for obj in props(item):
            require(obj['z'][1]<=r['height'],obj['id']+': above ceiling')
            for other in solids:
                if overlap(obj['box'],other['box']) and other['z'][0]<obj['z'][1] and other['z'][1]>obj['z'][0]:raise ValueError(obj['id']+': accessory collision '+other['id'])
            for o in r['openings']:
                a,t,b,_=projected(r,o['wall'],obj['box']);l,h=o['u']
                require(not(t==0 and l<b and a<h and o['z'][0]<obj['z'][1] and o['z'][1]>obj['z'][0]),obj['id']+': opening '+o['id'])
            solids.append(obj);results.append(obj)
    return results

def draw_view(s,key,cx,z):
    view=lines(key);x=cx-CAT[key]['width']/2
    edges=[(a,b) for l in view for a,b in zip(l,l[1:]) if a[1]!=b[1]]
    lo=[];hi=[]
    for t in range(0,math.ceil(CAT[key]['height']),3):
        xs=[u+(t+.001-v)*(U-u)/(V-v) for (u,v),(U,V) in edges if min(v,V)<=t+.001<max(v,V)]
        if len(xs)>=2:lo.append((x+min(xs),z+t));hi.append((x+max(xs),z+t))
    if len(lo)>2 and key not in ('rack','sofa'):s.m.add_wipeout(lo+hi[::-1])
    for l in view:s.poly([(x+u,z+v) for u,v in l])

def draw_props(s,r,f,wall,g):
    items=[]
    for p in props(f):
        u,t,v,T=projected(r,wall,p['box']);p.update(u=[u,v],depth=[t,T]);items.append(p)
    for obj in sorted(items,key=lambda p:p['depth'][1]):
        u,v=obj['u'];z,Z=obj['z'];key=obj['asset']
        if g['mode']=='front':draw_view(s,key,(u+v)/2,z);obj['mode']='original-front'
        elif key=='lamp':
            c=(u+v)/2;s.box(u+15,z,v-15,z+18,mask=True);s.line((c,z+18),(c,Z-105));s.line((c-5,z+18),(c-5,Z-105))
            ps=[(u,Z-150),(u+(v-u)*.22,Z),(v-(v-u)*.22,Z),(v,Z-150)];s.m.add_wipeout(ps);s.poly(ps,close=True);obj['mode']='lamp-symbol'
        else:obj['mode']='missing-side-or-back'
    if items:g['accessories']=items

def draw_plan(s,r,f):
    for obj in props(f):
        x,y,X,Y=obj['box'];a,b=r['box'][:2];cx=a+(x+X)/2;cy=b+(y+Y)/2;rad=min(X-x,Y-y)/2
        for t in [1,.56]:s.circle(cx,cy,t*rad)
        if obj['asset'] in ('flowers','fruit'):
            for i in range(6):s.circle(cx+rad*.65*math.cos(i*math.pi/3),cy+rad*.65*math.sin(i*math.pi/3),rad*.21)
        if obj['asset'] in ('cup','kettle'):s.m.add_arc((cx+rad*.9,cy),rad*.32,-105,105,dxfattribs={'layer':'A-OBJECT'})
