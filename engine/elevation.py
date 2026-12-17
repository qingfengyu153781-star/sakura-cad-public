"""Viewer on the interior side. All inputs in mm; insets are styling only."""
from model import *
from sheet import Sheet

def front_on_left(front,wall):
    # Project a unit step toward the front on the viewer's right axis.
    dx,dy=dict(N=(0,1),E=(1,0),S=(0,-1),W=(-1,0))[front]
    return dict(N=dx,E=-dy,S=-dx,W=dy)[wall]<0

def draw_item(s,f,g,wall):
    x,X=g['u'];y,Y=g['z'];W=X-x;H=Y-y;k=f['kind'];front=f['front']
    mode=('back','side','front','side')[(SIDES.index(front)-SIDES.index(wall))%4]
    flip=front_on_left(front,wall)
    def pt(u,v):return (x+(1-u if flip else u)*W,y+v*H)
    def line(a,b,c,d,kind='OBJECT'):s.line(pt(a,b),pt(c,d),kind)
    def solid(points):
        ps=[pt(*p) for p in points];s.m.add_wipeout(ps);s.poly(ps,close=True)
    def box(a,b,c,d):solid([(a,b),(c,b),(c,d),(a,d)])
    def fabric(a,b,c,d):
        u=min((c-a)*.1,(d-b)*.15*H/W);v=u*W/H
        solid([(a+u,b),(c-u,b),(c,b+v),(c,d-v),(c-u,d),(a+u,d),(a,d-v),(a,b+v)])
        line(a+u,b+v,c-u,b+v,'FIN')
    def grain(a,b,c,d):
        count=max(2,min(32,int(W*(c-a)/52)))
        for i in range(count):
            s.poly([pt(a+(c-a)*(i+.5+.13*math.sin(j*.38+i)+.045*math.sin(j*1.43))/count,b+(d-b)*j/32) for j in range(33)],'FIN')
    def legs(top):
        for u in [.06,.88]:solid([(u+.012,0),(u+.05,0),(u+.06,top),(u,top)])
    if 'asset' in f:
        from assets import CAT,draw_view
        key=f['asset'];entry=CAT[key];over=f.get('soft_overhang',0);u=(x+X-entry['width'])/2
        require(nums([over],1) and 0<=over<=150 and (not over or k=='bed'),f['id']+': overhang')
        if mode=='front' and 0<=u and u+entry['width']<=s.width and -.01<=entry['width']-W<=2*over+.01 and abs(entry['height']-H)<=.01:
            draw_view(s,key,(x+X)/2,y);g['asset_used']=dict(name=key,source=entry['source'],u=[u,u+entry['width']]);return mode
        g['fallback']='orientation' if mode!='front' else 'size mismatch'
    if k=='plant':
        for i in range(9):
            u=.5+.49*math.cos(math.pi*i/8);v=1-.29*abs(u-.5)*2
            line(.5,.18,u,v);solid([(u,v),(.51+(u-.5)*.85,v-.15),(.5+(u-.5)*.59,v-.29),(.46+(u-.5)*.84,v-.09)])
        solid([(.18,.32),(.26,0),(.74,0),(.82,.32)]);box(.15,.29,.85,.34)
    elif k in ('desk','dining','tea','stool','bench'):
        legs(.92);box(.03,.8,.97,.94)
        if k=='desk' and mode=='front':
            for a in [.04,.51]:
                box(a,.79,a+.45,.94);line(a+.18,.86,a+.27,.86)
        if k in ('bench','stool'):
            fabric(0,.76,1,1)
            for u in [.25,.5,.75]:s.circle(*pt(u,.90),min(H,W)*.012)
        else:box(0,.94,1,1)
    elif k in ('chair','sofa'):
        seat=.51;legs(.44)
        if mode=='side':
            solid([(0,.17),(.05,1),(.19,.99),(.28,seat),(.95,seat),(1,.42),(1,.17)])
            fabric(.1,.36,.87,.66);line(.19,.91,.25,.66)
        elif mode=='back':
            fabric(.02,.35,.98,1);box(0,.15,1,.38);line(.08,.46,.92,.46,'FIN')
            for u in [.25,.5,.75]:s.circle(*pt(u,.72),H*.012)
        else:
            box(0,.15,1,seat);N=3 if k=='sofa' else 1
            for i in range(N):
                a=.06+i*.88/N;b=a+.88/N;fabric(a,.48,b,1);fabric(a,.36,b,.53)
                line(a+.03,.9,b-.03,.9,'FIN')
            for a in [0,.91]:fabric(a,.21,a+.09,.7)
    elif k=='bed':
        box(.04,0,.96,.29)
        if mode=='back':box(0,0,1,1);grain(.01,.02,.99,.98)
        elif mode=='side':
            box(.025,0,.95,.29);box(0,0,.04,1);fabric(.04,.25,1,.56);fabric(.04,.55,.34,.83);fabric(.27,.23,1,.61)
        else:
            box(.035,.21,.965,1);grain(.05,.75,.95,.99)
            for a in [.09,.51]:fabric(a,.48,a+.4,.88);line(a+.03,.83,a+.09,.73,'FIN')
            fabric(0,.21,1,.59);fabric(.015,.51,.985,.63)
            for i in range(16):line(.06+i*.058,.27,.08+i*.058,.44,'FIN')
    elif k in ('wardrobe','base','island','nightstand','shelf'):
        box(0,0,1,1);grain(.018,.03,.982,.985)
        if mode=='front':
            if k=='shelf':
                tiers=max(1,round(H/380));bays=max(1,round(W/820));th=min(.04,20/H)
                for j in range(tiers):
                    z=j/tiers+th;box(0,z-th,1,z)
                    for b in range(bays):
                        left=b/bays;right=(b+1)/bays
                        if (b+j)%3==0:
                            for i in range(3):fabric(left+.16/bays,z+i*.17/tiers,right-.16/bays,z+(i+1)*.17/tiers)
                        else:
                            for i in range(10):
                                a=left+(.055+i*.077)/bays;top=z+(.53+.15*math.sin(i*2+j)**2)/tiers;box(a,z,a+.074/bays,top);line(a,top-.08/tiers,a+.074/bays,top-.08/tiers,'FIN')
                for i in range(1,bays):box(i/bays-9/W,0,i/bays+9/W,1)
                box(0,1-th,1,1)
            elif k=='wardrobe':
                line(.48,0,.48,1)
                for z in [.23,.48,.73]:box(0,z,.48,z+.012)
                for j in range(4):
                    for i in range(3):fabric(.06,.02+.25*j+i*.045,.38,.065+.25*j+i*.045)
                box(.48,.82,1,.834)
                for i in range(5):
                    u=.55+.09*i;z=.11+.16*(i%2);line(u,.82,u,.76);solid([(u-.025,.77),(u+.025,.77),(u+.052,.71),(u+.047,z),(u-.05,z),(u-.055,.71)]);line(u,.74,u,z+.03,'FIN')
            elif k=='nightstand':
                line(0,.5,1,.5)
                for v in [.27,.72]:line(.4,v,.6,v)
            else:
                N=max(1,round(W/500));box(0,.95,1,1);box(0,0,1,.12)
                for j in range(N):
                    a=j/N;b=(j+1)/N;line(a,.12,a,.95);line(a+.35/N,.81,b-.35/N,.81)
    elif k in ('mirror','screen'):
        box(0,0,1,1)
        if mode=='front':
            box(.04,.025,.96,.975)
            for u in [.15,.3]:line(u,.4,u+.45,.7,'FIN')
    else:raise ValueError(k)
    return mode

def make_elevation(p,r,wall):
    ref=r['views'][wall];w=span(r,wall);h=r['height'];t=p['wall_mm'];title=r['name']+' · '+dict(N='北',E='东',S='南',W='西')[wall]+'立面图'
    s=Sheet(p,ref,title,(-t,-t,w+t,h+t));k=s.scale
    for a,b,c,d in [(-t,-t,w+t,0),(-t,h,w+t,h+t),(-t,0,0,h),(w,0,w+t,h)]:
        s.box(a,b,c,d,'WALL');hat=s.m.add_hatch(color=8,dxfattribs={'layer':'A-FIN'});hat.set_pattern_fill('ANSI31',scale=24,color=8);hat.paths.add_polyline_path([(a,b),(c,b),(c,d),(a,d)],is_closed=True)
    if r.get('skirting'):s.line((0,r['skirting']),(w,r['skirting']),'FIN')
    ops=[o for o in r['openings'] if o['wall']==wall];edges={0,w}
    for o in ops:
        a,b=o['u'];z,Z=o['z'];edges.update([a,b]);kind=o['kind'];s.box(a,z,b,Z,'DOOR',True)
        if kind=='passage':continue
        margin=min(40,(b-a)/10,(Z-z)/10);s.box(a+margin,z+margin,b-margin,Z-margin,'GLAZ')
        if kind=='swing':
            x=b-margin*2 if o['hinge']=='left' else a+margin*2;s.circle(x,z+.47*(Z-z),margin*.42,'DOOR')
        if kind in ('slide','window'):
            s.line(((a+b)/2,z),((a+b)/2,Z),'GLAZ')
            for x in [a+.14*(b-a),a+.64*(b-a)]:
                for y in [.45,.53]:s.line((x,z+y*(Z-z)),(x+.16*(b-a),z+(y+.14)*(Z-z)),'FIN')
    axis=sorted(edges)
    if len(edges)>2:
        for a,b in zip(axis,axis[1:]):s.dim((a,0),(b,0),-t-9*k)
    s.dim((0,0),(w,0),-t-21*k);s.dim((0,0),(0,h),-t-10*k)
    levels=sorted({0,h,*[v for o in ops for v in o['z']]})
    for a,b in zip(levels,levels[1:]):s.dim((w,a),(w,b),t+11*k)
    s.text(-t-11*k,h+5*k,'+%.3f'%(h/1000),k*2.6);s.text(-t-11*k,-5*k,'±0.000',k*2.6)
    s.width=w
    from assets import draw_props
    s.picks=[];depth=size(r)[int(wall in 'NS')];cut=r.get('cuts',{}).get(wall,depth*.68);require(0<cut<=depth,ref+' cut')
    for f in sorted(r['items'],key=lambda o:projected(r,wall,o['box'])[3]):
        a,t0,b,T=projected(r,wall,f['box']);g={'id':f['id'],'u':[a,b],'z':f['z'],'depth':[t0,T]};s.picks.append(g)
        if (t0+T)/2>=cut:g['mode']='behind';continue
        g['mode']=draw_item(s,f,g,wall)
        draw_props(s,r,f,wall,g)
    s.review=[]
    for g in s.picks:
        if 'fallback' in g:s.review.append(dict(sheet=ref,item=g['id'],code='ASSET_FALLBACK',reason=g['fallback']))
        for a in g.get('accessories',[]):
            if a['mode']!='original-front':s.review.append(dict(sheet=ref,item=a['id'],code='ACCESSORY_VIEW',reason=a['mode']))
    seen=[g for g in s.picks if g['mode']!='behind']
    if not seen:s.review.append(dict(code='EMPTY_SCENE',sheet=ref,reason='仅有墙面或洞口，重新选择视向或补有依据的物件'))
    if not r.get('cuts',{}).get(wall):s.review.append(dict(code='AUTO_CUT',sheet=ref,reason='默认观察线，核实被排除的前景'))
    s.note(f'观察线距墙 {cut:g} mm，按物件中心筛选。家具及饰面试排，不作加工依据。');return s
