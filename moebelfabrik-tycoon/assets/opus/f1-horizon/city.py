"""F1 horizon: the big city north of the district. Faces that look away from the town do not exist."""
from math import *
from random import Random
from land import line_dist
WIN='9CC3D3'; GLASS='7FAFC4'
def city(b,z_at,roads,close,open_dist):
    r=Random(311); placed=[]; count=dict(suburb=0,midtown=0,tower=0,far=0)
    def free(x,y,w,d,yaw,gap):
        q=hypot(w,d)/2
        if any(hypot(x-a,y-c)<(q+e)*.86+gap for a,c,e in placed): return False
        k,s=cos(yaw),sin(yaw)
        for i in(-1,0,1):
            for j in(-1,0,1):
                p=(x+k*i*w/2-s*j*d/2,y+s*i*w/2+k*j*d/2)
                if close(*p) or open_dist(*p)>14 or min(line_dist(*p,l) for l in roads)<7.5: return False
        return True
    def face(c,x,y,yaw,side,w,d,u0,u1,z0,z1,out):
        """Quad on a wall: side 0 south, 1 east, 3 west; u across the wall."""
        k,s=cos(yaw),sin(yaw)
        def P(u,z):
            a,e=((u,-d/2-out),(w/2+out,u),None,(-w/2-out,-u))[side]; return (x+k*a-s*e,y+s*a+k*e,z)
        b.raw(c,[P(u0,z0),P(u1,z0),P(u1,z1),P(u0,z1)],[(0,1,2,3)])
    def sides(x): return (0,3) if x>120 else (0,1) if x<-60 else (0,1,3)
    def block(x,y,w,d,yaw,floors,wall,trim,roof,gable):
        z=z_at(x,y); f=3.1; h=floors*f+.8; b.box(wall,x,y,z-3,w,d,h+3,yaw,{2,'lo','hi'})
        if gable:
            k,s=cos(yaw),sin(yaw); g=lambda a,e,q:(x+k*a-s*e,y+s*a+k*e,z+q); t=d*.36
            b.prism(roof,[g(-w/2-.5,-d/2-.6,h-.2),g(-w/2-.5,d/2+.6,h-.2),g(-w/2-.5,0,h+t)],[g(w/2+.5,-d/2-.6,h-.2),g(w/2+.5,d/2+.6,h-.2),g(w/2+.5,0,h+t)])
        else: b.box(trim,x,y,z+h,w+.7,d+.7,.7,yaw,{2,'lo'}); b.box(roof,x+2,y+1,z+h+.7,w*.3,d*.35,2.2,yaw,{2,'lo'})
        for sd in sides(x):
            L=w if sd==0 else d; n=max(2,int(L/3.6))
            for i in range(floors):
                q=z+.9+i*f
                for j in range(n):
                    u=-L/2+L*(j+.5)/n; face(WIN,x,y,yaw,sd,w,d,u-.75,u+.75,q+.3,q+1.9,.09)
            if sd==0 and not gable:
                for j in range(1,n,3):
                    for i in range(1,floors): u=-L/2+L*(j+.5)/n; b.box(trim,x+cos(yaw)*u+sin(yaw)*(d/2+.6),y+sin(yaw)*u-cos(yaw)*(d/2+.6),z+.75+i*f,2.4,1.2,1.0,yaw,{2})
    WARM=[('EED9AE','F6F1E4'),('E3B98F','F6F1E4'),('C9D6CE','F6F1E4'),('F0E7D6','B9BDBB'),('D9A08A','F6F1E4'),('B8CAD6','F6F1E4')]
    def band(x): return 'City'+('W' if x<-60 else 'M' if x<130 else 'E')
    # suburb: houses and flats of three to seven floors, higher towards the city
    for y0,lo,hi in((303,2,3),(322,3,4),(343,4,5),(364,5,7),(384,6,8)):
        x=-300
        while x<400:
            low=hi<=3; w,d=(r.uniform(11,15),r.uniform(9,11)) if low else (r.uniform(17,27),r.uniform(12,14)); X,Y=x+w/2,y0+r.uniform(-3,3); yaw=r.uniform(-.09,.09)
            if free(X,Y,w,d,yaw,2.2 if low else 3):
                b.at(band(X)+'_Low'); c,t=r.choice(WARM); block(X,Y,w,d,yaw,r.randint(lo,hi),c,t,r.choice(('B5523F','4A5A6B')) if low or r.random()<.4 else '7D8A92',low or r.random()<.35); placed.append((X,Y,hypot(w,d)/2)); count['suburb']+=1; x+=w+r.uniform(3,9)
            else: x+=5
    def tower(x,y,w,d,h,yaw,main,trim,glass,style,step):
        z=z_at(x,y)-4 if y<790 else 4; top=z+h+4; b.box(main,x,y,z,w,d,h+4,yaw,{2,'lo'})
        sd=sides(x)
        for s in sd:
            L=w if s==0 else d
            if style==0:                                    # ribbon windows
                n=int((h-6)/step)
                for i in range(n): q=z+9+i*step; face(glass,x,y,yaw,s,w,d,-L/2+.8,L/2-.8,q,q+step*.52,.28)
            elif style==1:                                  # vertical strips
                n=max(3,int(L/4.6))
                for j in range(n): u=-L/2+L*(j+.5)/n; face(glass,x,y,yaw,s,w,d,u-L/n*.29,u+L/n*.29,z+8,top-3,.28)
            else:                                           # glass front with floor lines
                face(glass,x,y,yaw,s,w,d,-L/2+1.2,L/2-1.2,z+8,top-2.5,.28)
                for i in range(1,int((h-8)/(step*2))): q=z+8+i*step*2; face(trim,x,y,yaw,s,w,d,-L/2+1.2,L/2-1.2,q,q+.9,.5)
        b.box(trim,x,y,top,w+1,d+1,1.4,yaw,{2,'lo'}); top+=1.4
        if h>85:
            for q in(.72,.46): b.box(main,x,y,top,w*q,d*q,h*.07,yaw,{2,'lo'}); top+=h*.07; b.box(trim,x,y,top,w*q+.8,d*q+.8,1,yaw,{2,'lo'}); top+=1
            if r.random()<.6: b.rod(trim,(x,y,top),(x,y,top+h*.14),.8,4,.25,{'lo','hi'})
        else: b.box(trim,x-w*.12,y,top,w*.42,d*.4,3.2,yaw,{2,'lo'})
    MID=[('A9B9C2','E4E5DF'),('C7B9A4','EFE9DB'),('8CA3B1','D5DEE0'),('D7CFC0','F2EEE4')]; TOW=[('7C97A8','D5DEE0'),('A9B9C2','E4E5DF'),('8CA3B1','D5DEE0')]
    def rows(ys,gap,gen,name):
        for y0 in ys:
            x=-430+r.uniform(0,20)
            while x<540:
                w,d,h,yaw=gen(x); X,Y=x+w/2,y0+r.uniform(-5,5)
                if h>8 and free(X,Y,w,d,yaw,gap):
                    b.at(band(X)+'_High'); c,t=r.choice(MID if name=='midtown' else TOW); tower(X,Y,w,d,h,yaw,c,t,GLASS if r.random()<.6 else WIN,r.randrange(3),4.2 if name=='midtown' else 6); placed.append((X,Y,hypot(w,d)/2)); count[name]+=1; x+=w+r.uniform(3,10)
                else: x+=6
    core=lambda x: exp(-((x-55)/190)**2)
    rows((418,446),2,lambda x:(r.uniform(18,28),r.uniform(18,24),(20+34*core(x))*r.uniform(.75,1.3),r.uniform(-.07,.07)),'midtown')
    rows((484,520,560),3,lambda x:(r.uniform(20,31),r.uniform(20,28),(26+104*core(x))*r.uniform(.62,1.25),r.uniform(-.09,.09)),'tower')
    # landmarks
    # silhouettes far behind, one flat colour per depth, only the south faces and the roof line
    for n,(y0,c,k) in enumerate(((650,'9DB4C0',150),(745,'AEC3CC',205))):
        x=-430
        while x<540:
            w=r.uniform(20,44); g=core(x*.8+10); h=(24+k*g)*r.uniform(.5,1.12); b.at('City'+('W' if x<30 else 'E')+f'_Back{n}'); y=y0+r.uniform(-12,12)
            if open_dist(x,y)<14: b.box(c,x+w/2,y,4,w,16,h,0,{2,'lo'}); (h>70 and r.random()<.7) and b.box(c,x+w/2,y,4+h,w*.55,10,h*.13,0,{2,'lo'}); count['far']+=1
            x+=w+r.uniform(-4,10)
    return count,placed
