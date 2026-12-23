from pathlib import Path
exec((Path(__file__).parent.parent/'03-line'/'factory.py').read_text(encoding='utf-8-sig'))

mat('Pine','316950')
mat('Birch','79a85c')
mat('Paint','eeeeea')
def elev(x):
    return min(1.4,max(0,(x-82)*.05))
def earth(x,y):
    rise=max(0,abs(y)-132)*.25+max(0,abs(x)-228)*.16
    return elev(x)-.18+rise*(.83+.24*math.sin(x*.07+y*.04)+.16*math.cos(x*.17-y*.13))
def terrain(n,cx):
    a=module(n,cx,0,0)
    # Continuous top grid closed by a skirt and a triangulated fan underneath
    bm=bmesh.new()
    groups[n][1]['Grass']=bm
    xs=sorted(set(list(range(-270,271,6))+[82,110]))
    ys=sorted(set(list(range(-180,181,6))+[-132,132]))
    uv=bm.loops.layers.uv.verify()
    def face(points):
        f=bm.faces.new(points)
        axis=max(range(3),key=lambda j:max(v.co[j] for v in points)-min(v.co[j] for v in points))
        for loop in f.loops:
            x,y,z=loop.vert.co
            loop[uv].uv=(x+.6*z,y+.2*z)
    grid=[[bm.verts.new((x,y,earth(x,y))) for y in ys] for x in xs]
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            v,w,t,q=grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]
            face([v,w,t]);face([v,t,q])
    ring=[row[0] for row in grid]+grid[-1][1:]+[row[-1] for row in grid[-2::-1]]+grid[0][-2:0:-1]
    low=[bm.verts.new((v.co.x,v.co.y,-3)) for v in ring]
    origin=bm.verts.new((0,0,-3))
    for j in range(len(ring)):
        face([ring[j],ring[j-1],low[j-1],low[j]])
        face([low[j],low[j-1],origin])
    bm.normal_update()
def tree(n,a,x,y,h):
    z=earth(x,y)
    a('OakDark',x,y,z+h*.26,.38,.38,h*.52,.016,2)

    for i,(dx,dy,dz,r) in enumerate([(0,0,.62,.32),(.13,.04,.79,.223),(-.19,-.1,.69,.198)]):
        k=['Pine','Leaf','Birch'][i]
        batches=groups[n][1]
        if k not in batches:batches[k]=bmesh.new()
        mesh=batches[k]
        uv=mesh.loops.layers.uv.verify()
        verts=bmesh.ops.create_icosphere(mesh,subdivisions=2,radius=h*r)['verts']
        for v in verts:
            v.co.z*=1.14
            v.co+=Vector((x+h*dx,y+h*dy,z+h*dz))
            for loop in v.link_loops:loop[uv].uv=(v.co.x,v.co.y+.1*v.co.z)
        mesh.normal_update()
def slope(a,n,k,x1,x2,y,w,h,top=0):
    # Shear a closed prism to take both ends exactly to road height.
    old=len(groups[n][1][k].verts) if k in groups[n][1] else 0
    a(k,(x1+x2)/2,y,top-h/2,x2-x1,w,h,.001)
    bm=groups[n][1][k]
    bm.verts.ensure_lookup_table()
    for i in range(old,len(bm.verts)):
        v=bm.verts[i]
        v.co.z+=elev(v.co.x)
    bm.normal_update()
def unit(a,x,y,z,w,d):
    a('Panel',x,y,z+2.6,w,d,5.2,.06)
    a('Steel',x,y,z+5.33,w+.46,d+.46,.26)
    a('Brand',x,y-d/2-.16,z+4.74,w,.32,.6)
    for i in [-1,0,1]:
        a('Steel',x+w*.29*i,y-d/2-.08,z+1.91,w*.22,.16,3.82)
        a('Glass',x+w*.29*i,y-d/2-.18,z+3.18,w*.21,.04,.62)
layout=[(-143,57,0),(-5,57,0),(-96,-57,2),(28,-57,2),(178,73,3),(178,-66,3)]
exec((root/'corner.py').read_text(encoding='utf-8-sig'))
def build(n,cx,count):
    terrain(n+'Land',cx)
    a=module(n,cx,0,0)
    for x1,x2 in [(-220,82),(82,110),(110,221)]:
        slope(a,n,'Asphalt',x1,x2,0,10,.18)
    for s in [-1,1]:
        a('Asphalt',121,67.5*s,1.31,10,125,.18)
        for j in range(15):
            a('Paint',121,s*(11+j*8),1.406,.126,3.4,.012)
        for k in [-1,1]:
            if k==1 and count==6:
                center=abs(layout[4 if s==1 else 5][1]-24)
                for l,r in [(10,center-4),(center+4,130)]:
                    a('Concrete',121+k*5.75,s*(l+r)/2,1.37,1.5,r-l,.3)
            else:a('Concrete',121+k*5.75,70*s,1.37,1.5,120,.30)
    for x in range(-216,220,8):
        if abs(x-121)>11:slope(a,n,'Paint',x-1.6,x+1.6,0,.13,.012,.012)
    for s in [-1,1]:
        breaks=[(-220,-220),(111,131),(221,221)]
        for x,y,r in layout[:4]:
            if y*s>0:
                gate=x+24*s
                breaks.append((gate-4,gate+4))
        breaks.sort()
        for (_,l),(r,_) in zip(breaks,breaks[1:]):
            div=[l]+[v for v in [82,110] if l<v<r]+[r]
            for u,v in zip(div,div[1:]):
                slope(a,n,'Concrete',u,v,s*5.75,1.5,.30,.12)
                slope(a,n,'Panel',u,v,s*4.82,.13,.012,.012)
    corners(n)
    for i,(x,y,r) in enumerate(layout[:count]):
        z=elev(x)
        plot=module(n+'Plot'+str(i),cx+x,y,z)
        def local(k,u,v,h,w,d,t):
            for j in range(r):u,v,w,d=-v,u,d,w
            plot(k,u,v,h,w,d,t)
        local('Concrete',0,0,-.09,100,90,.18)
        local('Asphalt',24,-48.5,-.09,8,7,.18)
        local('Panel',-23,2,2.4,32,26,4.8)
        local('Steel',-23,2,4.98,32.6,26.6,.36)
        local('Brand',-23,-11.15,4.18,32,.30,.74)
        local('Steel',-12,-11.12,1.86,5,.24,3.72)
        for t in [-1,1]:local('Paint',24+t*3,-35,.007,.13,20,.014)
    for i in range(5):a('Paint',111.7,-4+i,1.407,2.5,.48,.014)
    for x in [65,77,92,107,135,150]:
        for s in [-1,1]:
            if x<112 or count==4:tree(n,a,x,9.35*s,4.5+(x%4)*.36)
            a('Steel',x,6.95*s,elev(x)+2.82,.18,.18,6,.01,2)
            a('Steel',x,5.9*s,elev(x)+5.93,.18,2.30,.22)
            a('Panel',x,4.99*s,elev(x)+5.76,.46,.88,.12)
    for q in range(11):
        tree(n,a,136+q*7,10.6,3.8+1.1*math.sin(q*2))
    unit(a,69,32,0,19,23)
    a('Concrete',69,32,-.09,24,32,.18)
    unit(a,96,-33,.7,15,20)
    a('Concrete',96,-33,.17,18,26,1.06)
    for j in range(31):
        for s in [-1,1]:
            x=-198+j*13
            if abs(x-121)>6 and x<130:tree(n,a,x,(119+2*math.sin(j))*s,6+j%5)
    for i in range(6):
        a('Steel',115.35,-12-i*2.7,1.995,.14,.14,.95,.01,2)
        a('Panel',115.35,-12-i*2.7,2.51,.16,.16,.08,.006,2)
build('Four',-360,4)
build('Six',360,6)
for i,(x,y,r) in enumerate(layout):
    w,d=(90,100) if r==3 else (100,90)
    for u,v,t in layout[:i]:
        a,h=(90,100) if t==3 else (100,90)
        assert abs(u-x)>=(w+a)/2 or abs(v-y)>=(d+h)/2
    assert abs(y)-d/2>=12 and (r==3 or x+w/2<=111)
    marker=np.array([v.co[:] for v in groups['SixPlot'+str(i)][1]['Asphalt'].verts])
    tip=marker.mean(axis=0)[:2]+[x,y]
    expected=[126+3.5,y-24] if r==3 else [x+(24 if r==0 else -24),math.copysign(8.5,y)]
    assert np.allclose(tip,expected,atol=.0001),(tip,expected)
    assert (x-45-7==126 if r==3 else abs(y)-45-7==5)
assert max(abs(elev(x+1)-elev(x)) for x in range(-220,220))<.051
views=[(name,(cx,-207,421),(cx,0,0),527) for name,cx in [('FourLots',-360),('SixLots',360)]]
views += [('Eye',(360+86,-3,1.86),(360+119,-2,2.54),1),('QuadRoad',(360+109,-2.5,2.65),(360+135,-1,2.24),1)]
finish('District',views,dict(lenses=dict(Eye=31,QuadRoad=26),centers=layout,grade=.05))




