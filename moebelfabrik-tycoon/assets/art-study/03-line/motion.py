"""AS-03 rigid slide axes and flexible service lines. Frame 13 = reference pose."""
from math import sin,cos,tau
if 'Parts' not in globals():
    src=(root.parent/'05-fleet'/'atv.py').read_text(encoding='utf-8-sig')
    exec(src[src.index('class Parts'):src.index('def tyre')])
for key,h,m in [('Hose','141b22',0),('Alloy','8a9ba8',.72),('Copper','c47740',.42),('Air','1576aa',.18),('Motor','354256',.42)]:
    mat(key,h,m)
motion_axes={}
def services(n,i,x,y,z):
    p=Parts(n+'Plant',x,y,0)
    a=p.add
    # Electrical enclosure, keypad and conduit
    a('Motor',-.719,-.483,1.295,.237,.146,.422,.012)
    a('Panel',-.719,-.565,1.295,.207,.018,.394)
    a('Seal',-.719,-.581,1.37,.169,.014,.124)
    for j in range(3):a('Air',-.751+.012*j,-.59,1.399-.026*j,.062+.025*j,.004,.009)
    for j,k in enumerate(['Stop','Run']):a(k,-.765+j*.092,-.593,1.201,.048,.038,.048,.003,1)
    for j in range(2):
        xx=-.764+.09*j
        p.tube('Hose',.012,(xx,-.507,1.087),(xx,-.507,1.017),(xx-.047,-.51,.984),(xx-.17,-.47,.986),(xx-.22,-.37,1.14),(xx-.22,-.35,1.67+j*.07),(xx-.17,-.35,1.76+j*.07),(-.83,-.35,1.76+j*.07))
        a('Alloy',xx,-.507,1.071,.041,.041,.033,.003,2)
    # Ribbed motor and filters on roof
    a('Motor',-.30,0,2.097,.662,.50,.074)
    a('Air',-.334,0,2.252,.449,.237,.237,.011,0)
    for j in range(7):a('Motor',-.51+j*.057,0,2.252,.022,.283,.283,.004,0)
    for s in [-1,1]:a('Alloy',-.334+s*.242,0,2.252,.035,.23,.23,.005,0)
    a('Motor',.443,.025,2.105,.48,.54,.09)
    for j in range(2):
        xx=.34+.21*j
        h=[.43,.34,.23,.46,.25][i]-.063*j
        a('Alloy',xx,0,2.15+h/2,.154,.154,h,.01,2)
        for t in [0,h-.049]:a('Motor',xx,0,2.175+t,.17,.17,.049,.004,2)
        p.tube('Copper',.019,(xx,0,2.15+h),(xx,0,2.24+h),(xx,.078,2.27+h),(xx,.305,2.27+h),(xx,.352,2.21+h),(xx,.352,2.06))
        p.tube('Air',.017,(xx,-.06,2.18),(xx,-.3,2.18),(xx,-.348,2.115),(xx,-.348,2.06))
    # Twin hard lines and elbow unions down the left maintenance side
    for j,k in enumerate(['Alloy','Copper']):
        yy=.10+j*.156
        p.tube(k,.036,(-.475,yy,2.06),(-.475,yy,2.165),(-.61,yy,2.235),(-.846,yy,2.235),(-.932,yy,2.151),(-.932,yy,1.004),(-.902,yy,.851),(-.83,yy,.851),N=12)
        for h in [1.046,1.81,2.093]:a('Motor',-.932,yy,h,.095,.095,.059,.004,2)
        for h in [1.06,1.82]:a('Motor',-.874,yy,h,.102,.056,.028)
    if i<2:
        # Extraction duct and vacuum intake
        p.tube('Alloy',.082,(-.071,.005,2.252),(.052,.005,2.252),(.124,.09,2.252),(.124,.273,2.252),(.124,.312,2.192),(.124,.312,2.06),N=12)
        for j in range(5):a('Motor',.124,.095+j*.04,2.252,.174,.012,.174,.001,1)
    if i==3:
        for j in range(2):
            a('Finish',.451,.01,.605+j*.05,.258,.25,.033)
    # Linear carriage and hydraulic ram. Lower joint follows the tool.
    for yy in [-.226,.002]:a('Alloy',0,yy,1.804,1.337,.039,.039,.002,0)
    slide=Parts(n+'Slide',x,y,0)
    slide.add('Brand',0,-.12,1.799,.24,.307,.123,.009)
    slide.add('Motor',0,-.12,1.687,.152,.167,.101)
    moving=Parts(n+'Ram',x,y,z)
    length=1.69-z-.148
    moving.add('Alloy',0,-.12,.148+length*.5,.087,.087,length,.004,2)
    moving.add('Motor',0,-.12,.176,.144,.146,.056,.005)
    for j in range(2):
        feed=Parts(n+'Flex'+str(j),x,y,0)
        s=1 if j else -1
        feed.tube('Hose' if j==0 else 'Air',.017,(s*.474,-.14,1.88),(s*.474,-.14,1.67),(s*.43,-.15,1.588),(s*.354,-.151,1.547),(s*.27,-.157,1.551),(s*.174,-.16,z+.218),(s*.065,-.16,z+.178),N=8)
        a('Alloy',s*.474,-.14,1.843,.068,.068,.074,.006,2)
    motion_axes[next(reversed(groups)).split('Flex1')[0]]=(i,z)
    if i==0:
        disc=Parts(n+'Rotor',x,y-.12,z+.074)
        disc.add('Nickel',0,0,0,.148,.018,.148,.002,1)
        for j in range(8):
            ang=j*tau/8
            disc.add('Motor',.055*sin(ang),-.011,.055*cos(ang),.015,.004,.015,.001,1)
    if i==3:
        roller=Parts(n+'Rotor',x,y-.12,z+.029)
        roller.add('Finish',0,0,0,.21,.058,.058,.002,0)
        roller.add('Copper',0,-.029,0,.206,.003,.006)
    if i==4:
        roll=Parts(n+'Rotor',x,y-.12,z+.074)
        roll.add('Tape',0,0,0,.148,.068,.148,.003,1)
        roll.add('Carton',0,-.036,0,.063,.004,.063,.002,1)
        roll.add('Motor',0,-.039,.02,.012,.002,.012,.001,1)


def animate_machines():
    sc.frame_start=1
    sc.frame_end=48
    sc.render.fps=24
    for name,(i,z) in motion_axes.items():
        for ob in sc.objects:
            if not ob.name.startswith(name):continue
            role=ob.name[len(name):].split('_')[0]
            if role not in ('Tool','Ram','Slide','Rotor','Flex0','Flex1'):continue
            start=ob.location.copy()
            amp=[.224,.168,0,.148,.136][i]
            flex=role.startswith('Flex')
            if flex:
                ob.shape_key_add(name='Basis')
                deform=ob.shape_key_add(name='Travel')
                deform.slider_min=-1
                for v in deform.data:
                    w=min(1,max(0,(.46-abs(v.co.x))/.27))
                    v.co.x+=w*amp
                    if i==2:v.co.z+=w*.083
            for frame in range(1,50):
                phase=tau*(frame-13)/48
                step=sin(phase*(3 if i==1 else 1))
                lift=(1-cos(phase))*.5 if i==2 else 0
                if flex:
                    deform.value=lift if i==2 else step
                    deform.keyframe_insert(data_path='value',frame=frame)
                else:
                    ob.location=start+Vector((amp*step,0,.083*lift if role!='Slide' else 0))
                    ob.keyframe_insert(data_path='location',frame=frame)
                    if role=='Rotor':
                        axis=0 if i==3 else 1
                        ob.rotation_euler[axis]=phase*5 if i==0 else -step*amp/(.029 if i==3 else .074)
                        ob.keyframe_insert(data_path='rotation_euler',frame=frame)
    sc.frame_set(13)
    b.context.view_layer.update()

