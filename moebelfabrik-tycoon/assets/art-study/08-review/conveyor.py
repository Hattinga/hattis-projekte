"""AS-08 service bridge and moving drive ends."""
def conveyor_details(cx):
    assembly=Parts('Bridge',cx,4.68,0)
    a=assembly.add
    for j,key in enumerate(['Alloy','Copper','Air']):
        y=.61-j*.21
        assembly.tube(key,.069-j*.012,(-6.5,y,1.77),(-6.5,y,2.88),(-6.31,y,3.07),(7.19,y,3.07),(7.38,y,2.88),(7.38,y,1.77),N=12)
        for k in range(1,4):
            x=-6.5+3.47*k
            h=2.44 if k==2 else 1.77
            assembly.tube(key,.047,(x,y,3.07),(x,y,h))
        for k in range(9):
            a('Motor',-5.62+1.50*k,y,3.07,.063,.17,.17,.004,0)
    for i in range(5):
        x=-6.5+i*3.47
        h=2.44 if i==2 else 1.77
        for j in range(2):
            a('Motor',x-.61+j*1.22,-.31,h+.167,.34,.49,.334,.026)
            for k in range(4):a('Alloy',x-.61+j*1.22,-.565,h+.066+.063*k,.25,.02,.025)
            xx=x+(1 if j else -1)*.86
            assembly.tube('Hose',.027,(xx,-.26,h),(xx,-.26,h+.25),(xx,-.36,h+.36),(xx,-.64,h+.34),(xx,-.97,h+.093),(xx,-.999,h-.125),(xx,-.893,h-.15))
        a('Rim',x,-.96,.79,.51,.092,.51,.012,1)
        fan=Parts('Fan'+str(i),cx+x,4.68-1.026,.79)
        fan.add('Bumper',0,0,0,.446,.04,.446,.007,1)
        for j in range(5):
            phi=tau*j/5
            fan.tube('Alloy',.036,(.054*cos(phi),-.034,.054*sin(phi)),(.174*cos(phi+.30),-.034,.174*sin(phi+.30)),N=6)
        fan.add('Brand',0,-.062,0,.138,.049,.138,.006,1)
        for j in range(3):a('Motor',x,-1.121,.69+.1*j,.464,.024,.021)
    for i in range(4):
        parcel('Transit'+str(i),cx-4.77+i*3.47,4.68,.815)
    for j in range(2):
        reel=Parts('Drive'+str(j),cx+8.69+.75*j,3.635,.60)
        reel.add('Rim',0,0,0,.37,.036,.37,.007,1)
        reel.add('Nickel',0,-.03,.095,.044,.024,.117,.004)
base_animation=animate_machines
def animate_machines():
    base_animation()
    for ob in sc.objects:
        if ob.name.startswith(('IndustrialTransit','IndustrialOutput')):
            x=ob.location.x
            for f in (1,13,49):
                ob.location.x=x+.012*(f-13)
                ob.keyframe_insert(data_path='location',frame=f)
        if ob.name.startswith(('IndustrialFan','IndustrialDrive')):
            for f in range(1,50):
                ob.rotation_euler.y=(f-13)*(.166 if 'Fan' in ob.name else .012/.26)
                ob.keyframe_insert(data_path='rotation_euler',frame=f)
    sc.frame_set(13)
    b.context.view_layer.update()

