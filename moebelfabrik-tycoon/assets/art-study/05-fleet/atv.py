"""AS-05 / AS-08 utility quad. Coordinates local to each assembly."""
from math import sin,cos,tau
for key,color,metal in [('Sand','c9b993',.13),('Graphite','292d31',.24),('Bumper','191e22',.32),('Rubber','252629',0),('Tread','191b1d',0),('Rim','484d52',.61),('Lens','d8f6ff',.1),('Amber','ff842b',.2),('Saddle','333539',0)]:
    mat(key,color,metal)
p=mats['Lens'].node_tree.nodes.get('Principled BSDF')
p.inputs['Emission Color'].default_value=(.74,.94,1,1)
p.inputs['Emission Strength'].default_value=1.6

class Parts:
    def __init__(self,n,x,y,z):
        self.add=module(n,x,y,z)
        self.mesh=groups[next(reversed(groups))][1]
    def shell(self,k,rings,closed=False,smooth=False):
        if k not in self.mesh:self.mesh[k]=bmesh.new()
        bm=self.mesh[k]
        uv=bm.loops.layers.uv.verify()
        rows=[[bm.verts.new(p) for p in ring] for ring in rings]
        fs=[]
        if not closed:fs.extend([bm.faces.new(rows[0]),bm.faces.new(rows[-1][::-1])])
        for i in range(0 if closed else 1,len(rows)):
            for j in range(len(rows[0])):
                fs.append(bm.faces.new([rows[i-1][j-1],rows[i-1][j],rows[i][j],rows[i][j-1]]))
        bmesh.ops.recalc_face_normals(bm,faces=fs)
        bm.normal_update()
        for f in fs:
            f.smooth=smooth
            order=sorted(range(3),key=lambda j:abs(f.normal[j]))
            for loop in f.loops:loop[uv].uv=tuple(loop.vert.co[j] for j in order[:2])
    def tube(self,k,r,*pts,N=8):
        pts=list(map(Vector,pts))
        rings=[]
        for i,p in enumerate(pts):
            d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            u=d.orthogonal().normalized() if i==0 else (u-u.dot(d)*d).normalized()
            v=d.cross(u)
            rings.append([p+r*(cos(tau*j/N)*u+sin(tau*j/N)*v) for j in range(N)])
        self.shell(k,rings)
    def body(self,k,sections):
        rings=[]
        for y,w,bot,top in sections:
            c=min((top-bot)*.23,w*.20)
            rings.append([(x,y,z) for x,z in [(-w+c,bot),(w-c,bot),(w,bot+c),(w,top-c),(w-c,top),(-w+c,top),(-w,top-c),(-w,bot+c)]])
        self.shell(k,rings)

def tyre(n,x,y,s):
    t=Parts(n,x,y,.311)
    def ring(key,profile,smooth=False):
        t.shell(key,[[(s*u,r*sin(tau*i/32),r*cos(tau*i/32)) for u,r in profile] for i in range(32)],True,smooth)
    ring('Rubber',[(-.10,.146),(-.116,.177),(-.12,.242),(-.104,.275),(-.081,.293),(.081,.293),(.104,.275),(.12,.242),(.116,.177),(.10,.146)],True)
    ring('Rim',[(-.105,.119),(-.105,.15),(.099,.15),(.119,.155),(.12,.14),(.084,.116)])
    ring('Bumper',[(.05,.059),(.05,.13),(.082,.13),(.082,.059)])
    t.add('Graphite',0,0,0,.177,.155,.155,.004,0)
    t.add('Rim',s*.095,0,0,.022,.09,.09,.003,0)
    for i in range(6):
        a=tau*i/6
        t.tube('Nickel',.0095,(s*.08,.059*sin(a),.059*cos(a)),(s*.101,.059*sin(a),.059*cos(a)),N=6)
        t.tube('Graphite',.019,(s*.082,.076*sin(a),.076*cos(a)),(s*.095,.132*sin(a+.18),.132*cos(a+.18)),N=6)
    for i in range(24):
        for side in (-1,1):
            a=tau*i/24+(.025 if side==1 else 0)
            rows=[]
            for u,da,rad in [(.004,0,.311),(.076,.124,.311),(.108,.105,.292),(.125,.082,.249)]:
                rows.append([(u*side,r*sin(a+da+d),r*cos(a+da+d)) for d,r in [(-.053,rad-.026),(.053,rad-.026),(.045,rad),(-.045,rad)]])
            t.shell('Tread',rows)

def quad(n,x,small):
    q=Parts(n,x,0,0)
    a=q.add
    q.body('Bumper',[(-.92,.17,.35,.594),(-.77,.223,.23,.63),(-.29,.21,.205,.59),(.37,.204,.205,.57),(.89,.227,.39,.61)])
    q.body('Graphite',[(-.935,.25,.48,.692),(-.78,.31,.52,.755),(-.38,.29,.45,.799),(-.12,.197,.306,.733),(.39,.19,.31,.647),(.93,.26,.45,.664)])
    q.body('Saddle',[(-.224,.139,.724,.789),(-.077,.184,.662,.776),(.22,.196,.635,.773),(.39,.222,.648,.813),(.48,.204,.662,.798)])
    q.body('Sand',[(-.901,.242,.685,.731),(-.67,.284,.689,.764),(-.39,.264,.668,.801),(-.207,.194,.62,.792),(-.15,.154,.596,.747)])
    for s in (-1,1):
        for end in (-1,1):
            yc=end*.619
            tyre(n+('L' if s<0 else 'R')+('Back' if end>0 else 'Front'),x+s*.416,yc,s)
            # Moulded arch with a rolled outer edge and lower splash guards.
            for k,offset in [('Sand',0),('Bumper',-.036)]:
                rings=[]
                for y,z,w in [(.246,.383,.464),(.29,.554,.501),(.388,.683,.546),(.515,.737,.55),(.727,.746,.545),(.887,.716,.514),(.954,.653,.475)]:
                    z+=offset
                    rings.append([(s*u,end*y,h) for u,h in [(.19,z-.015),(w-.035,z-.033),(w,z-.057),(w,z-.018),(w-.033,z+.008),(.19,z+.008)]])
                q.shell(k,rings)
            q.tube('Bumper',.023,(s*.174,yc,.247),(s*.39,yc,.311))
            q.tube('Rim',.021,(s*.183,yc-.105,.285),(s*.385,yc,.318),(s*.19,yc+.116,.285))
            q.tube('Nickel',.017,(s*.209,yc,.595),(s*.30,yc,.348))
            spring=[]
            for j in range(46):
                ang=tau*j/7.5
                spring.append((s*(.212+.00185*j+.034*cos(ang)),yc+.034*sin(ang),.571-j*.0046))
            q.tube('Rim',.006,*spring,N=5)
        a('Bumper',s*.337,0,.292,.321,.56,.052,.012)
        for i in range(7):a('Rim',s*.375,-.204+i*.068,.327,.20,.027,.018,.003)
        q.tube('Graphite',.025,(s*.482,-.334,.485),(s*.493,-.24,.301),(s*.493,.244,.301),(s*.464,.35,.52))
        q.tube('Bumper',.041,(s*.208,-.236,.624),(s*.213,-.086,.383),(s*.213,.241,.414))
        a('Rim',s*.213,.07,.492,.036,.218,.173,.006)
        for i in range(5):a('Graphite',s*.237,.07,.429+.032*i,.016,.239,.014)
        # Recessed headlight assemblies, tail and marker lights
        a('Bumper',s*.326,-.916,.618,.273,.072,.126,.024)
        for j in [-1,1]:
            a('Rim',s*.326+.052*j,-.958,.632,.075,.016,.075,.003,1)
            a('Lens',s*.326+.052*j,-.97,.632,.053,.008,.053,.002,1)
        q.tube('Lens',.008,(s*.226,-.956,.585),(s*.39,-.956,.585),(s*.422,-.956,.611))
        a('Amber',s*.255,-.945,.461,.032,.029,.063,.006)
        a('Stop',s*.318,.946,.602,.175,.025,.048,.006)
        q.tube('Bumper',.023,(s*.165,-.797,.267),(s*.211,-.956,.425),(s*.242,-.966,.702),(s*.374,-.853,.779))
        q.tube('Bumper',.019,(s*.21,-.968,.497),(s*.436,-.957,.556),(s*.494,-.91,.643),(s*.422,-.882,.743),(s*.23,-.928,.74))
    for j in range(6):a('Graphite',0,-.948,.416+.048*j,.368,.043,.023,.005)
    for z in [.49,.728]:q.tube('Bumper',.021,(-.23,-.971,z),(0,-.979,z),(.23,-.971,z))

    for sign,cy,z in [(-1,-.688,.83),(1,.735,.824)]:
        a('Graphite',0,cy,z-.015,.73,.477,.03,.006)
        for s in [-1,1]:
            q.tube('Bumper',.015,(s*.424,cy-.212,z),(s*.424,cy+.212,z),(s*.383,cy+.237,z))
            q.tube('Bumper',.016,(s*.283,cy-.162,.687),(s*.283,cy-.162,z-.029),(s*.283,cy+.172,z-.029),(s*.283,cy+.172,.686))
            for t in [-1,1]:
                a('Bumper',s*.388,cy+t*.162,z-.015,.046,.032,.03)
        q.tube('Bumper',.015,(-.383,cy+.237,z),(.383,cy+.237,z))
        q.tube('Bumper',.015,(-.424,cy-.212,z),(-.38,cy-.237,z),(.38,cy-.237,z),(.424,cy-.212,z))
        for i in range(-3,4):a('Bumper',i*.102,cy,z+.006,.046,.434,.012,.003)
    # steering column, instrument pod, brake levers and mirrors
    q.tube('Graphite',.057,(0,-.353,.71),(0,-.233,.968))
    q.body('Graphite',[(-.413,.119,.852,.917),(-.33,.163,.843,.988),(-.21,.134,.87,1.012),(-.176,.108,.90,.97)])
    for s in [-1,1]:
        q.tube('Rim',.016,(0,-.227,.944),(s*.12,-.227,.953),(s*.256,-.218,1.019),(s*.438,-.174,1.019))
        q.tube('Rubber',.023,(s*.289,-.21,1.019),(s*.448,-.172,1.019))
        a('Bumper',s*.27,-.211,1.021,.057,.086,.084,.013)
        q.tube('Nickel',.007,(s*.269,-.24,1.009),(s*.31,-.282,1.02),(s*.421,-.258,1.022))
        q.tube('Bumper',.009,(s*.265,-.234,1.05),(s*.303,-.274,1.12),(s*.385,-.286,1.16))
        a('Graphite',s*.408,-.284,1.163,.135,.041,.074,.016)
        a('Nickel',s*.408,-.261,1.163,.112,.005,.054,.001)
        q.tube('Rubber',.007,(s*.251,-.251,.999),(s*.161,-.313,.899),(s*.133,-.242,.799))
    if small is True:
        for i in [-1,1]:pack(n+'Small'+str(i),x+i*.15,.735,.836,False)
    elif small is False:pack(n+'Large',x,.735,.836)

