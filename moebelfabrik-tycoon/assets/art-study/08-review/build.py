from pathlib import Path
exec((Path(__file__).parent.parent/'03-line'/'factory.py').read_text(encoding='utf-8-sig'))

# Use the same editable source modules as the individual acceptance scenes.
def source(folder,start,end):
    src=(root.parent/folder/'build.py').read_text(encoding='utf-8-sig')
    return src[src.index(start):src.index(end,src.index(start))]
exec((root.parent/'03-line'/'motion.py').read_text(encoding='utf-8-sig'))
exec(source('03-line','def parts','for i in range(5):\n    station'))
exec(source('05-fleet','def wheel','def jack'))
exec(source('06-campus','def auto','def building'))
def block(*args):pass
base_module=module
def module(name,*args):
    return base_module(prefix+name,*args)
def shell(x):
    a=module('Hall',x,0,0)
    a('Concrete',0,0,-.12,26,15,.24,.035)
    for i in range(13):
        dx=-12+i*2
        a('Panel',dx,7.36,1.26,2,.28,2.52,.012)
        a('Glass',dx,7.36,3.54,2,.18,2.04)
        a('Steel',dx-.967,7.21,3.54,.066,.12,2.04)
        a('Steel',dx,7.36,4.69,2,.32,.26)
        a('Brand',dx,7.18,4.69,2,.04,.16)
        a('Steel',dx,7.14,2.55,2,.16,.12)
        a('Panel',dx,7.065,1.05,1.82,.31,2.1)
    for s in [-1,1]:
        a('Panel',s*12.88,2.31,.84,.24,9.82,1.68)
        a('Steel',s*12.88,2.31,1.78,.24,9.82,.20)
        for j in range(7):
            a('Paint',s*10.83,-5.7+j*1.72,.003,.085,.96,.006)
    for j in range(11):
        a('Paint',-10+j*2,-2.62,.003,1.36,.09,.006)
    for dx in [-12.4,12.4]:
        a('Steel',dx,6.96,2.5,.26,.26,5)
        a('Brand',dx,6.96,5.08,.32,.32,.16)
def racks(x):
    a=module('Rack',x,5.52,0)
    for j in range(4):
        for s in [-1,1]:a('Steel',-2.25+j*1.5,s*.4,1.27,.086,.086,2.54)
    for j in range(4):
        for i in range(3):
            u=-1.5+i*1.5
            z=.18+j*.64
            a('Panel',u,0,z-.045,1.414,.866,.09)
            a('Brand',u,-.445,z-.045,1.414,.024,.056)
            if (i+j)%3!=0:
                for s in [-1,1]:pack('Timber%d%d%d'%(i,j,s+1),x+u+s*.34,5.52,z)
exec((root/'conveyor.py').read_text(encoding='utf-8-sig'))
mat('Paint','ffffed')
views=[]
for stage,prefix in enumerate(['Start','Manual','Industrial']):
    x=(stage-1)*52
    shell(x)
    quad('Quad',x-8.5,False)
    # Move the assembled quad, its rotating wheel groups and package together.
    for name,(origin,_) in groups.items():
        if name.startswith(prefix+'Quad'):origin.y-=4.75
    for i in range(1 if stage==0 else 5):
        station(i,2 if stage==2 else 0,x-9+i*4.05,-.65)
    if stage==1:
        racks(x-7.5)
        for i in range(4):parcel('Box'+str(i),x+6+i*.55,5.2,0)
    if stage==2:
        auto('Conveyor',x,0,4.68,True)
        conveyor_details(x)
        for j in range(3):parcel('Output'+str(j),x+8.55+j*.62,4.68,.815)
    views.append((prefix+'View',(x+5,-30,18),(x,0,1.35),29.5))
prefix='Detail'
for i in range(5):
    output(i,'Sample'+str(i),-1.42+i*.71,-24,0)
a=module('Base',0,-24,0)
a('Concrete',0,0,-.063,4.2,1.25,.126)
views.extend([('Bridge',(54,-7,5),(52.5,4.68,1.58),9),('Product',(1,-31,4.6),(0,-24,.18),4.15),
              ('Machine',(50,-7,3.8),(51,-.65,1.28),6.5),
              ('Vehicle',(-11.78,-8.81,2.16),(-8.5,-4.75,.60),3.12)])
finish('Review',views,dict(offsets=[-52,0,52],frame=13))


sc.camera=b.data.objects['IndustrialView']
sc.render.image_settings.color_mode='BW'
sc.render.filepath=str(root/'Monochrome.png')
b.ops.render.render(write_still=True)
