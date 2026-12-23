"""Distant metropolitan district, visible through the valley north of the industrial park."""
from random import Random
from math import *
def skyline(frame,box,post):
    rnd=Random(76)
    for row in range(4):
        for i in range(-8,9):
            x=36+i*32+rnd.uniform(-2,2)+row%2*12
            y=381+row*36+rnd.uniform(-4,4)
            w,d=rnd.uniform(17,26),rnd.uniform(18,26)
            height=(1.05-.058*abs(i))*rnd.uniform(45,99)*(.57 if row==0 else 1)
            if (i,row) in [(-2,1),(3,2),(0,3)]:height=[0,148,128,171][row]
            yaw=rnd.uniform(-6,6)
            assert -245<x-17 and x+17<325 and 350<y-17 and y+17<515
            frame(f'City{row}_{i//4+3}',x,y,0,yaw)
            main=rnd.choice(['567789','74889A','7C949E','496479','94A6AE','87919E'])
            trim=rnd.choice(['D5D5C9','A6B6BD','536879'])
            window=rnd.choice(['B4D8DD','8EB3C6','7BA0AD'])
            def b(c,u,v,z,a,l,h):box('Skyline',c,u,v,z,a,l,h)
            b(main,0,0,(height+22)/2,w,d,height+2)
            roof=height+12
            b(trim,0,0,roof,w+.72,d+.72,1.3)
            style=rnd.randrange(3)
            if style==0:
                for j in range(5):
                    b(trim,(j-2)*w*.233,-d/2,roof/2,1,.6,roof)
                b(window,0,-d/2,roof/2,w*.35,.7,roof)
            else:
                for j in range(19,int(roof-1),5 if style==1 else 8):
                    b(window,0,0,j,w+.24,d+.24,2.1 if style==1 else 4)
                for s in (-1,1):
                    b(trim,s*(w/2-.6),-d/2,roof/2,1.3,.55,roof)
            if height>80:
                for j in range(2):
                    b(main,0,0,roof+4,w*(.77-j*.27),d*(.8-j*.26),8)
                    roof+=8
                post('Skyline',trim,0,0,roof+7,.56,15,6)
            else:b(trim,0,0,roof+1.65,w*.6,d*.46,3.3)

