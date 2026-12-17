"""Local clear faces, mm, +X east +Y north. No inferred install dimensions."""
import json,math,re
from pathlib import Path
SIDES=('N','E','S','W')
TYPES={'bed','nightstand','chair','desk','wardrobe','shelf','bench','sofa','tea','dining','base','mirror','stool','plant','screen','island'}
def require(test,msg):
    if not test: raise ValueError(msg)
def nums(v,n):return isinstance(v,list) and len(v)==n and all(type(x) in (int,float) and math.isfinite(x) and abs(x)<1e6 for x in v)
def rect(v):return nums(v,4) and v[0]<v[2] and v[1]<v[3]
def overlap(a,b):return a[0]<b[2] and a[2]>b[0] and a[1]<b[3] and a[3]>b[1]
def size(r):
    x,y,X,Y=r['box'];return X-x,Y-y
def project(r,wall,x,y):
    # u from viewer left, t from viewed wall into room
    w,h=size(r);return {'N':(x,h-y),'S':(w-x,y),'E':(h-y,w-x),'W':(y,x)}[wall]
def inverse(r,wall,u,t=0):
    w,h=size(r);return {'N':(u,h-t),'S':(w-u,t),'E':(w-t,h-u),'W':(t,u)}[wall]
def projected(r,wall,b):
    x,y,X,Y=b;u,t=project(r,wall,x,y);v,s=project(r,wall,X,Y);return min(u,v),min(t,s),max(u,v),max(t,s)
def span(r,wall):return size(r)[int(wall in 'EW')]
def sector_hit(b,hinge,direction,radius):
    u,t,v,s=b
    if s<=0:return False
    a,z=sorted([(u-hinge)*direction,(v-hinge)*direction]);return z>0 and math.hypot(max(a,0),max(t,0))<radius

def validate(p):
    require(isinstance(p,dict) and p.get('units')=='mm' and p.get('version')==1,'version=1; units=mm')
    require(isinstance(p.get('title'),str) and 0<len(p['title'])<=30,'title')
    rooms=p.get('rooms');require(isinstance(rooms,list) and 1<=len(rooms)<=60,'rooms: 1..60')
    seen=set();issues=[];views={};geometry={};objects={}
    def unique(o):
        k=o.get('id');require(isinstance(k,str) and re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,47}',k) and k not in seen,f'id invalid/duplicate {k}');seen.add(k);return k
    for i,r in enumerate(rooms):
        rid=unique(r);require(r.get('name') and rect(r['box']),rid+': name/box')
        w,h=size(r);require(min(w,h)>=600 and nums([r['height']],1) and 1500<=r['height']<=9000,rid+': clear size')
        for other in rooms[:i]:require(not overlap(r['box'],other['box']),rid+': rooms overlap '+other['id'])
        for side,num in r['views'].items():
            require(side in SIDES and isinstance(num,str) and re.fullmatch('E-6[0-9]{2}',num) and num not in views,rid+': invalid/duplicate view '+str(num));views[num]=(rid,side)
        for k in ('floor','ceiling'):require(isinstance(r.get(k),str) and r[k].strip(),rid+': missing '+k)
        for light in r['lights']:require(nums(light,3) and light[2]>0 and light[2]/2<=light[0]<=w-light[2]/2 and light[2]/2<=light[1]<=h-light[2]/2,rid+': light')
        for j,o in enumerate(r['openings']):
            oid=unique(o);side=o['wall'];require(side in SIDES and o['kind'] in ['window','swing','slide','passage'],oid+': opening')
            a,b=o['u'];z,Z=o['z'];require(nums([a,b,z,Z],4) and 0<=a<b<=span(r,side) and 0<=z<Z<=r['height'],oid+': bounds')
            if o['kind']!='window':require(z==0,oid+': door sill')
            if o['kind']=='swing':require(o.get('hinge') in ('left','right') and o.get('swing') in ('in','out'),oid+': swing direction missing')
            for prev in r['openings'][:j]:
                if side==prev['wall']:require(b<=prev['u'][0] or a>=prev['u'][1],oid+': overlapping opening '+prev['id'])
        for j,f in enumerate(r['items']):
            fid=unique(f);objects[fid]=f;box=f['box'];z,Z=f['z'];require(rect(box) and nums([z,Z],2) and 0<=z<Z<=r['height'],fid+': footprint/z')
            require(f['kind'] in TYPES and f.get('front') in SIDES and f.get('basis') in ('measured','proposal'),fid+': kind/front/basis')
            require(box[0]>=0 and box[1]>=0 and box[2]<=w and box[3]<=h,fid+': through wall')
            def issue(code,detail,severity='error'):
                issues.append(dict(room=rid,item=fid,code=code,detail=detail,severity=severity,sheets=['E-102',*r['views'].values()],box=box))
            if f['basis']=='proposal':issue('PROPOSAL','选型试排，非安装依据','review')
            for other in r['items'][:j]:
                if overlap(box,other['box']) and z<other['z'][1] and Z>other['z'][0]:issue('SOLID_OVERLAP',other['id'])
            for o in r['openings']:
                side=o['wall'];u,t,v,s=projected(r,side,box);a,b=o['u'];kind=o['kind']
                if z>=o['z'][1] or Z<=o['z'][0]:continue
                if t<1 and u<b and v>a:issue('BLOCK_OPENING',o['id'])
                if kind=='swing' and o['swing']=='in':
                    left=o['hinge']=='left'
                    if sector_hit((u,t,v,s),a if left else b,1 if left else -1,b-a):issue('SWING_HIT',o['id'])
            for side,num in r['views'].items():
                a,t,b,T=projected(r,side,box);geometry.setdefault(num,[]).append(dict(id=fid,u=[a,b],depth=[t,T],z=[z,Z]))
    if __package__:from .assets import check_assets
    else:from assets import check_assets
    placements={r['id']:check_assets(r) for r in rooms}
    thick=p['wall_mm'];require(nums([thick],1) and 50<=thick<=600,'wall_mm')
    pairs={}
    for r in rooms:
        w,h=size(r)
        for zone in r.get('clear',[]):
            zid=unique(zone);q=zone['box'];require(rect(q) and 0<=q[0]<q[2]<=w and 0<=q[1]<q[3]<=h,zid+': clear zone')
            for f in r['items']:
                if overlap(q,f['box']) and f['z'][0]<zone.get('head',2000):
                    issues.append(dict(room=r['id'],item=f['id'],code='CLEAR_ZONE',detail=zid,severity='error',sheets=['E-102',*r['views'].values()],box=f['box']))
        for o in r['openings']:
            if 'pair' in o:pairs.setdefault(o['pair'],[]).append((r,o))
    def ends(r,o):
        return sorted((x+r['box'][0],y+r['box'][1]) for x,y in (inverse(r,o['wall'],u,-thick/2) for u in o['u']))
    for pair,linked in pairs.items():
        good=len(linked)==2
        if good:
            (r,a),(s,b)=linked
            good=(r is not s and a['wall']==dict(N='S',S='N',E='W',W='E')[b['wall']] and ends(r,a)==ends(s,b) and a['kind']==b['kind'] and a['z']==b['z'])
            if a['kind']=='swing':good=good and a['swing']!=b.get('swing') and a['hinge']!=b.get('hinge')
        if not good:
            for r,o in linked:issues.append(dict(room=r['id'],item=o['id'],code='PAIR_MISMATCH',detail=pair,severity='error',sheets=['E-101','E-102','E-103','E-104',*r['views'].values()],edge=ends(r,o)))
    require(views,'select at least one view')
    for items in geometry.values():items.sort(key=lambda x:x['depth'][1])
    return dict(accessories=placements,title=p['title'],views=views,projection=geometry,issues=issues,errors=sum(i['severity']=='error' for i in issues),manual=['外开门外侧及邻室联动','净距和五金行程','材质与设备选型','前后遮挡及标注纸样'])

def load(file):return json.loads(Path(file).read_text(encoding='utf-8-sig'))
