"""OP_Landmarks: church and the five factories, same footprints and gates as WM-01."""
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).parent))
import json
from common import *
from homes import lamp
from shops import disc
P=here.parents[1]/'wm01';UP=Path.home()/'RobloxUploads'
net=json.loads((P/'network.json').read_text())
MATL=dict(Glass='Glass',Copper='Metal',Metal='Metal')
def aw(u,z,w,h,**k):return dict(k='arch',r=(u,z,w,h),**k)
def church(k):
    W,Q='White','Butter'
    with k.at(0,1):
        ws=[aw(u,1.9,1.5,4.9,mull=(0,),bars=(.33,.6)) for u in(-5,-1.7,1.6,4.9)]
        k.body(12,14,0,8.2,W,[],ws,[aw(-4.7,2.4,1.1,3.4,mull=(0,)),aw(4.7,2.4,1.1,3.4,mull=(0,))],[dict(o,r=(-o['r'][0],*o['r'][1:])) for o in ws],4.6,'y',plinth=.9)
        with k.at(0,0,0,90):k.gable('Tile',14,12,8.2,4.6,.6,.45,9,gutter='Slate')
        for q in(-1,1):
            for y in(-6.6,-3.35,-.05,3.25,6.6):
                x=q*6;s=(lambda p:p) if q>0 else (lambda p:p[::-1])
                # Buttress with a sloped cap
                k.box(W,x+q*.3,y,0,.6,.7,5.6,'tb'+('w' if q>0 else 'e'))
                a,b=x+q*.6,x;k.poly('Stone',s([(a,y-.4,5.6),(a,y+.4,5.6),(b,y+.4,6.5),(b,y-.4,6.5)]))
                k.poly('Stone',s([(b,y-.4,5.55),(a,y-.4,5.55),(a,y-.4,5.6),(b,y-.4,6.5)]));k.poly('Stone',s([(a,y+.4,5.55),(b,y+.4,5.55),(b,y+.4,6.5),(a,y+.4,5.6)]))
                k.box('Stone',x+q*.36,y,0,.72,.86,.94,'b'+('w' if q>0 else 'e'))
            k.box('White',q*6.1,0,7.72,.2,14,.24,'w' if q>0 else 'e')
        # apse
        A=[(3.4,6.95),(3.4,7.6),(1.7,9.1),(-1.7,9.1),(-3.4,7.6),(-3.4,6.95)]
        for i,(a,b) in enumerate(zip(A,A[1:])):
            k.wall(W,a,b,0,5.6,[aw(0,2.2,1.1,2.6,mull=(0,))] if i in(1,2,3) else [],0,.9)
        o=[(x*1.1,y+(.25 if y>7 else 0),5.6) for x,y in A]
        for a,b in zip(o,o[1:]):
            c=lambda p:(p[0]*.25,7,7.9);k.poly('Tile',[a,b,c(b),c(a)]);k.poly('Slate',[(a[0],a[1],5.4),(b[0],b[1],5.4),b,a])
        k.poly('White',[(x,y,5.4) for x,y,_ in o][::-1])
    # tower
    with k.at(0,-6):
        for i,op in enumerate(([dict(aw(0,.35,2.3,3.9,c='Brown',mull=(0,),bars=(.36,.62),sill=0),trim='Gold'),aw(0,6.1,1.1,2.6,mull=(0,))],[aw(-1.1,5.4,.9,2.4,mull=(0,))],[],[aw(1.1,5.4,.9,2.4,mull=(0,))])):
            with k.at(0,0,0,90*i):k.wall(Q,(-2.5,-2.5),(2.5,-2.5),0,10,op,0,.9 if i else 0)
        for x in(-1.9,1.9):k.box('Stone',x,-2.53,0,1.2,.06,.9,'nb')
        def ring(r,z,h,c='White'):k.rings(c,[[(sx*e,sy*e,zz) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for e,zz in((2.5,z),(r,z+h*.45),(r,z+h),(2.5,z+h+.12))],'')
        ring(2.78,9.8,.4);ring(2.95,15.1,.5)
        for i in range(4):
            with k.at(0,0,0,90*i):
                k.wall(Q,(-2.5,-2.5),(2.5,-2.5),10,15.6,[aw(0,11.5,1.5,1.5,c='Dark',slats=3,sur='White')] if i!=2 else [])
                with k.at(0,-2.5,14.12):
                    n=16;disc(k,'Gold',.86,-.12,0,n);disc(k,'White',.74,-.16,-.12,n)
                    for j in range(4):
                        t=tau*j/4;k.box('Dark',.6*cos(t),-.17,.6*sin(t)-.06,.09,.02,.12,'n')
                    k.beam('Dark',(0,-.19,0),(0,-.19,.55),.07);k.beam('Dark',(0,-.19,0),(.36,-.19,.14),.08)
                for q in(-1,1):
                    for z in(1.0,2.6,4.2,5.8,7.4,8.8,10.7,12.3,13.9):k.box('White',q*2.18,-2.53,z,.62 if int(z*5)%2 else .5,.06,.72,'nb')
        # onion: square eave, octagonal drum, 16-sided bulb, lantern, spire
        k.rings('Copper',[[(sx*e,sy*e,z) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for e,z in((3.05,15.6),(3.05,15.75),(2.2,16.5),(1.75,17.0))],'')
        k.poly('White',[(3.05,-3.05,15.6),(-3.05,-3.05,15.6),(-3.05,3.05,15.6),(3.05,3.05,15.6)])
        N=16;prof=[(1.7,16.85),(1.62,17.15),(1.75,17.3),(2.18,17.75),(2.42,18.3),(2.45,18.85),(2.25,19.45),(1.82,20.0),(1.3,20.45),(.92,20.8),(.74,21.1)]
        k.lathe('Copper',0,0,prof,N,'')
        k.lathe('Copper',0,0,[(.74,21.1),(.98,21.15),(.98,21.3),(.62,21.34)],N,'')
        for j in range(8):
            t=tau*j/8;k.box('White',.55*cos(t),.55*sin(t),21.3,.14,.14,1.0,'tb',degrees(t))
        k.cyl('Dark',0,0,21.3,.4,1.0,8,cap='')
        k.lathe('Copper',0,0,[(.6,22.3),(.86,22.3),(.86,22.42),(.92,22.6),(.8,22.95),(.45,23.3),(.2,23.7),(.08,25.0)],N,'')
        k.lathe('Gold',0,0,[(.03,24.95),(.2,25.08),(.24,25.22),(.2,25.36),(.03,25.5)],10,'')
        k.box('Gold',0,0,25.45,.1,.1,1.15,'b');k.box('Gold',0,0,26.05,.66,.1,.1,'')
    # steps, path, garden
    k.box('Stone',0,-9.0,0,3.4,.95,.32,'bn');k.box('Stone',0,-9.62,0,4,.32,.16,'bn')
    for q in(-1,1):
        k.box('Hedge',q*7,-9.3,0,6,.8,.8,'b')
        k.cyl('Brown',q*8.6,-5.4,0,.14,1.2,6,cap='');k.lathe('Hedge',q*8.6,-5.4,[(.4,.9),(1.05,1.5),(1.0,2.9),(.5,4.3),(.08,5.4)],8,'')
        k.box('Oak',q*4.6,-7.6,.42,1.7,.45,.08);[k.box('Slate',q*4.6+s*.65,-7.6,0,.1,.38,.42,'tb') for s in(-1,1)]
    return [((0,1,6),(12,14,12)),((0,-6,8),(5,5,16))]
def gear(k,c,n=8):
    for i in range(n):a=tau*i/n;k.beam(c,(.4*cos(a),-.15,.4*sin(a)),(.68*cos(a),-.15,.68*sin(a)),.18,cap='t')
    disc(k,c,.5,-.2,-.1,12)
def factory(k,i,seed):
    r=random.Random(seed);h=[7.5,9,9.5,8,9][i%5];A=['Blue','Teal','Tile','Gold','Teal'][i%5];M='Metal' if i%2 else 'White';O=['Clay','Cream','Sky','Butter','Clay'][i%5];saw=seed%2
    cx,cy=-3,4;w,d=36,26;T='Slate';gx=[-14+8.5*j for j in range(4)]
    band=[]
    top=lambda n,L:[glass(-L/2+L*(j+.5)/n,h-2.75,L/n-1.25,1.45,mull=(1/3,2/3)) for j in range(n)]
    with k.at(cx,cy):
        gates=[dict(k='gate',c='White' if M!='White' else 'Metal',r=(x,1.0,4.2,4.0),deep=.45,ribs=6,lite=1,trim='Dark') for x in gx[:4] if x<11]
        # front: band above the dock canopies (top 5.68), last window ends before the office wing
        fz=max(h-2.75,5.8);front=[glass(u,fz,w_,min(1.45,h-1-fz),mull=(1/3,2/3)) for u,w_ in((-13.5,7.75),(-4.5,7.75),(4.5,7.75),(12.35,5.5))]
        k.wall(M,(-18,-13),(18,-13),0,h,gates+front,0,1.0,trim=T,pc=T)
        # right side: the office wing stands before u -13 to -2 up to 6.96, windows only above or beside it
        side=[glass(1.1,h-2.75,5.2,1.45,mull=(1/3,2/3)),top(3,26)[2]]+([glass(-26/3,7.2,7.4,1.0,mull=(1/3,2/3))] if h>9.2 else [])
        for a,b,o in(((18,-13),(18,13),side),((-18,13),(-18,-13),top(3,26))):k.wall(M,a,b,0,h,o,0,1.0,trim=T,pc=T)
        k.wall(M,(18,13),(-18,13),0,h,top(4,36)+[door(15.2,A,1.02 if 0 else .3,1.3,2.3)],0,1.0,trim=T,pc=T)
        # corner posts, piers, coloured crown
        for q in(-1,1):
            for s in(-1,1):k.box(T,q*17.95,s*12.95,0,.5,.5,h+.0,'tb')
            for j in range(1,3):k.box(T,q*18.0,-13+26*j/3,1.0,.24,.34,h-1.9,'tb')
            for j in range(1,4):
                if q>0:k.box(T,-18+9*j,q*13.02,1.0,.34,.24,h-1.9,'tb')
        e=.16
        k.rings(A,[[(sx*(18+o),sy*(13+o),z) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for o,z in((.02,h-.95),(.24,h-.88),(.24,h+(.0 if saw else .35)),(-.12,h+(.05 if saw else .35)),(-.12,h-.3))],'')
        if saw:
            for j in range(4):
                x=-13.5+9*j
                a,b=x-4.5,x+4.5
                for y,s in((-12.95,1),(12.95,-1)):
                    f=[(a,y,h-.1),(b,y,h-.1),(b,y,h+3)];k.poly(M,f if s>0 else f[::-1])
                k.poly('Slate',[(a,-13.05,h),(b,-13.05,h+3.1),(b,13.05,h+3.1),(a,13.05,h)])
                for y,s in((-13.05,1),(13.05,-1)):
                    f=[(a,y,h-.18),(b,y,h+2.9),(b,y,h+3.1),(a,y,h)];k.poly(A,f if s>0 else f[::-1])
                    f=[(a,y+.1*s,h-.18),(b,y+.1*s,h+2.9),(b,y,h+2.9),(a,y,h-.18)];k.poly(A,f[::-1] if s>0 else f)
                for t in range(1,7):
                    y=-13+26*t/7;k.beam('Slate',(a+.1,y,h+.07),(b,y,h+3.15),.12,.1)
                k.wall('White',(b,-13),(b,13),h+.02 if j<3 else h-.1,h+2.95,[glass(-13+26*(t+.5)/6,h+.6,3.7,2.0,mull=(1/3,2/3)) for t in range(6)],0,0,trim=T)
                k.box(T,b+.06,0,h+2.95,.4,26.3,.2)
        else:
            k.poly('Stone',[(-17.88,-12.88,h-.3),(17.88,-12.88,h-.3),(17.88,12.88,h-.3),(-17.88,12.88,h-.3)])
            for j in range(4):
                x=-13.5+9*j
                for y in(-5.5,4.5):
                    k.box('White',x,y,h-.3,3.4,6.4,.7,'b')
                    k.extrude('Glass',[(x-1.5,h+.4),(x+1.5,h+.4),(x+.8,h+1.0),(x-.8,h+1.0)],y-3,y+3)
                    for t in(-1,0,1):k.box(T,x,y+t*1.5,h+.98,1.7,.1,.08,'b')
            for x in(-9,0,9):
                k.box('Metal',x,10.6,h-.3,2.6,1.8,1.5,'b');k.cyl('Dark',x-.6,10.6,h+1.2,.45,.12,10);k.cyl('Dark',x+.6,10.6,h+1.2,.45,.12,10)
        # dock doors
        for x in [g['r'][0] for g in gates]:
            y=-13
            k.box('Stone',x,y-.75,0,5.2,1.5,.98,'bn')
            for q in(-1,1):
                k.box('Dark',x+q*1.7,y-1.6,.3,.5,.22,.6,'n');k.cyl('Gold',x+q*3.3,y-1.9,0,.15,1.15,8);k.cyl('Dark',x+q*3.3,y-1.9,.62,.158,.2,8,cap='')
                k.beam(T,(x+q*2.3,y-2,5.75),(x+q*2.3,y-.1,6.6 if h>8 else 6.15),.1)
            k.box(A,x,y-1.05,5.42,5.6,2.1,.26,'n');k.box('White',x,y-1.02,5.36,5.3,1.96,.06,'n')
            lamp(k,x,y,5.3)
        # wall signs without lettering
        with k.at(12.4,13.0,h-4.9,180):disc(k,A,1.2,-.12,0,16);gear(k,'White')
        for q in(-1,1):
            k.beam(T,(q*17.2,13.12,h-.9),(q*17.2,13.12,.1),.16)
    # office wing
    ox,oy,W2,D2=19,-6,13,16;H=6.8
    with k.at(ox,oy):
        f=lambda z:[glass(-4.3,z,3.4,1.9,mull=(1/3,2/3)),glass(4.3,z,3.4,1.9,mull=(1/3,2/3))]
        sd=[glass(u,z,3.2,1.9,mull=(1/3,2/3)) for z in(1.1,4.2) for u in(-5.6,-1.9,1.9,5.6)]
        k.body(W2,D2,0,H,O,f(1.1)+f(4.2)+[glass(0,.32,3.4,2.75,mull=(.25,.5,.75)),glass(0,4.2,3.4,1.9,mull=(1/3,2/3))],sd,[],[glass(-5.6,1.1,3,1.9,mull=(.5,)),glass(-5.6,4.2,3,1.9,mull=(.5,))][:0],plinth=.5,trim=T,pc=T)
        k.box('White',0,-D2/2-.07,3.45,W2+.14,.14,.4,'n');k.box('White',W2/2+.07,0,3.45,.14,D2,.4,'w')
        k.flat(T,W2,D2,H,T,'Stone',.25,.22)
        k.box('Metal',2,3,H-.25,3,2.2,1.6,'b');k.cyl('Dark',2,3,H+1.35,.8,.12,12)
        k.box('Metal',-3,4,H-.25,1.4,1.4,1.0,'b')
        # entrance
        y=-D2/2;k.box('Stone',0,y-1.3,0,5,2.6,.27,'bn');k.box('Stone',0,y-2.78,0,5.6,.36,.14,'bn')
        k.box(A,0,y-1.25,3.12,5.4,2.5,.28,'n')
        for q in(-1,1):k.box(T,q*2.4,y-2.25,.27,.16,.16,2.85,'tb')
        with k.at(0,y-.0,H+1.05):
            for q in(-1,1):k.box(T,q*.75,.1,-1,.14,.14,.6)
            disc(k,'White',1.25,-.12,.08,16);disc(k,A,1.12,-.15,-.12,16);k.extrude(A,[(1.25*cos(t*tau/16),1.25*sin(t*tau/16)) for t in range(16)],.08,.1,'b')
            with k.at(0,-.04):gear(k,'White')
        for q in(-1,1):
            k.box('Stone',q*4.6,y-1.0,0,3,1.1,.5,'b');k.box('Hedge',q*4.6,y-1,.5,2.8,.9,.5,'b')
    # process plant at the rear right
    for j in range(2):
        x=18.6+5.4*j;y=11
        if seed%3==0:
            H2=19-1.5*j
            k.lathe('Stone',x,y,[(1.75,0),(1.75,.9),(1.55,1.0),(1.45,H2*.5)],16,'')
            z=H2*.5;R=1.45
            for t in range(6):
                k.lathe('Tile' if t%2 else 'White',x,y,[(R,z),(R-.04,z+H2/12)],16,'');z+=H2/12;R-=.04
            k.lathe('Dark',x,y,[(R,z),(R+.22,z+.05),(R+.22,z+.4),(R-.15,z+.4),(R-.15,z-.6)],16,'t')
            k.lathe('Slate',x,y,[(1.5,H2*.5-.3),(2.05,H2*.5-.25),(2.05,H2*.5-.1),(1.5,H2*.5-.1)],16,'')
            for t in range(8):a=tau*t/8;k.box('Slate',x+1.98*cos(a),y+1.98*sin(a),H2*.5-.1,.06,.06,.9,'tb')
            k.lathe('Slate',x,y,[(2.02,H2*.5+.78),(2.02,H2*.5+.85),(1.95,H2*.5+.85),(1.95,H2*.5+.78)],16,'')
        else:
            for t in range(4):a=tau*(t+.5)/4;k.beam(T,(x+1.75*cos(a),y+1.75*sin(a),0),(x+1.75*cos(a),y+1.75*sin(a),3.1),.24)
            k.lathe('Metal',x,y,[(.45,1.1),(2.3,3.1),(2.3,12)],16,'b');k.lathe('Metal',x,y,[(2.42,12),(2.42,12.18),(.6,13.3),(.6,13.7)],16,'t')
            for z in(3.1,6,9,11.8):k.lathe(A if z in(3.1,11.8) else 'Slate',x,y,[(2.3,z),(2.4,z+.03),(2.4,z+.27),(2.3,z+.3)],16,'')
            k.poly('Metal',[(x+2.42*cos(-tau*t/16),y+2.42*sin(-tau*t/16),12) for t in range(16)])
        if j==0:
            for q in(-.25,.25):k.box(T,x+q,y-2.62 if seed%3 else y-1.98,.2,.07,.07,11.6 if seed%3 else 8.8,'b')
            for t in range(18 if seed%3 else 14):k.box(T,x,y-2.62 if seed%3 else y-1.98,.6+t*.62,.44,.05,.05,'ew')
    if seed%3:k.beam('Metal',(15.0,11,h-.6),(18.6,11,h-.6),.6) if 0 else k.beam(A,(14.9,9.2,3.9),(16.6,10.2,3.9),.45)
    # yard
    for x,n in((-24.5,3),(-26.3,2),(-24.5,1)):
        y=-3 if n!=1 else -5
        for t in range(n):
            k.box('Oak',x,y,.0+t*1.02,1.3,1.1,.14,'');k.box('Cream',x,y,.14+t*1.02,1.16,.96,.86,'b')
    for j in range(3):
        k.box(('Teal','Slate','Blue')[j],-25,2+j*1.7,.1,1.5,1.3,1.15,'b');k.box('Dark',-25,2+j*1.7,1.25,1.6,1.4,.12,'')
    k.box('Hedge',26.8,-6,0,.9,15,1.0,'b');k.box('Hedge',19,17.5,0,12,.9,1.0,'b')
    s=h+(1.5 if saw else 0)
    return [((-3,4,s/2),(36.2,26.2,s)),((19,-6,H/2),(13,16,H)),((21.3,11,6),(9.8,4.6,12))]
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True);man=dict(asset='OP_Landmarks',sha256='',frame='world',objects={},collision=[],replaces=[]);sc=bpy.context.scene
    fi=0;cells={}
    for i,(kind,x,y,a) in enumerate(net['sites']):
        if kind not in('church','factory'):continue
        k=Kit()
        with k.at(x,y,y*.028,a):
            b=church(k) if kind=='church' else factory(k,fi,i+9)
            for j,(c,s) in enumerate(b):man['collision'].append(dict(name=f'{kind.title()}{i:02}_{j}',site=i,center=[round(v,4) for v in k.pt(c)],size=list(s),yaw=round((k.yaw()+180)%360-180,3)))
        fi+=kind=='factory'
        f=flicker(k);print(kind,i,count(k),'coplanar',len(f),[(p,q,[round(v,2) for v in t]) for p,q,t in f[:4]])
        c,q=math.cos(math.radians(a)),math.sin(math.radians(a));lim=(11.5,10.5) if kind=='church' else(29.5,22.5)
        for fs in k.faces.values():
            for face in fs:
                for p in face:
                    u,w=(p[0]-x)*c+(p[1]-y)*q,-(p[0]-x)*q+(p[1]-y)*c;assert abs(u)<lim[0] and abs(w)<lim[1] and p[2]>=y*.028-1e-6,(kind,u,w)
        col=bpy.data.collections.new(kind+str(i));sc.collection.children.link(col)
        for o in objects(k,f'{kind.title()}{i:02}_{math.floor(x/128)+5:02}_{math.floor(y/128)+4:02}'):
            col.objects.link(o);me=o.data
            import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005);bm.to_mesh(me);bm.free()
            for p in me.polygons:p.use_smooth=True
            me.set_sharp_from_angle(angle=math.radians(32));me.update()
            me.calc_loop_triangles();n=len(me.loop_triangles)
            pt=[o.location+v.co for v in me.vertices];lo=[min(t) for t in zip(*pt)];hi=[max(t) for t in zip(*pt)];h=C[o['pal']]
            man['objects'][o.name]=dict(file='OP_Landmarks.glb',center=[round((p+q)/2,5) for p,q in zip(lo,hi)],size=[round(q-p,5) for p,q in zip(lo,hi)],color=[int(h[t:t+2],16) for t in(0,2,4)],transparency=0,material=MATL.get(o['pal'],'SmoothPlastic'),triangles=n);del o['pal']
    man['replaces']=sorted(n for r in json.loads((P/'manifest.json').read_text()).values() for n in r['objects'] if n.startswith('Village') and n.split('_')[1] in('Church','Factory'))
    f=UP/'OP_Landmarks.glb';bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',export_apply=True,export_animations=False)
    man['sha256']=hashlib.sha256(f.read_bytes()).hexdigest();(here/'landmarks_manifest.json').write_text(json.dumps(man,indent=1))
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(here/'Landmarks.blend'),compress=True)
    print('meshes',len(man['objects']),'tris',sum(o['triangles'] for o in man['objects'].values()),'replaces',len(man['replaces']))
main()
