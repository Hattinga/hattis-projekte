import sys; sys.path.insert(0,__file__.rsplit('\\',1)[0].rsplit('/',1)[0])
from kit import *
reset()
W,D,H=1.68,.94,.90
group('Bench')
# Top: glued staves with a shadow line, end caps, tool well at the back
z=H-.045
for i in range(6):
    w=.122; box('Oak',(0,-.47+w/2+i*w,z),(1.50,w-.0025,.09),.005)
for s in(-1,1): box('OakDark',(s*.795,-.104,z),(.088,.732,.094),.007,grain=1)
for s in(-1,1):
    for y in(-.36,-.10,.16): cyl('Steel',(s*.838,y,z),(s*.8415,y,z),.011,12)
box('Oak',(0,.36,H-.075),(1.66,.19,.022),.003)               # tool well floor
box('OakDark',(0,.458,H-.045),(1.68,.024,.094),.005)
for s in(-1,1): box('OakDark',(s*.827,.355,H-.045),(.024,.18,.094),.005,grain=1)
for x in(-.62,-.44,-.26,.30,.46,.62): cyl('Seal',(x,-.40,H-.002),(x,-.40,H+.0006),.0105,14) # dog holes
# Steel frame with real joints
for sx in(-1,1):
    for sy in(-1,1):
        x,y=sx*.70,sy*.345
        box('Steel',(x,y,.43),(.092,.092,.76),.007)
        box('Seal',(x,y,.014),(.115,.115,.028),.008); cyl('Nickel',(x,y,.026),(x,y,.055),.022,16)
        for z_ in(.77,.70): bolt((x-.022,y+sy*.046,z_),(0,sy,0)); bolt((x+.022,y+sy*.046,z_),(0,sy,0))
for sy in(-1,1): box('Steel',(0,sy*.345,.765),(1.31,.05,.085),.005); box('Steel',(0,sy*.345,.205),(1.31,.04,.06),.005)
for sx in(-1,1): box('Steel',(sx*.70,0,.765),(.05,.60,.085),.005); box('Steel',(sx*.70,0,.205),(.04,.60,.06),.005)
for sx in(-1,): # gusset plate, front
    with at((sx*.654,-.3745,.7225),(0,0,0),False):
        prism('Brand',[(0,0),(-sx*.13,0),(-sx*.13,-.02),(-sx*.02,-.13),(0,-.13)],-.006,.006,'xz',.002)
        bolt((-sx*.10,-.006,-.014),(0,-1,0),.007); bolt((-sx*.015,-.006,-.10),(0,-1,0),.007)
# Slatted shelf
for i in range(5): box('Panel',(0,-.27+i*.135,.246),(1.29,.122,.022),.005)
# Drawer under the top, blue front
box('Panel',(-.20,-.10,.655),(.50,.46,.115),.004)
box('Brand',(-.20,-.385,.655),(.53,.022,.135),.007)
tube('Nickel',[(-.29,-.396,.655),(-.29,-.425,.655),(-.11,-.425,.655),(-.11,-.396,.655)],.0065,8,.014)
# Front vise on the right with guide rods and T-handle
box('OakDark',(.50,-.496,.80),(.34,.052,.17),.012,3)
box('OakDark',(.50,-.547,.80),(.34,.045,.17),.012,3)
for x in(.39,.61): cyl('Nickel',(x,-.40,.775),(x,-.60,.775),.012,16,b_=.002)
cyl('Nickel',(.50,-.52,.775),(.50,-.625,.775),.017,18); cyl('Steel',(.50,-.567,.775),(.50,-.584,.775),.036,20,b_=.004)
cyl('Steel',(.50,-.61,.775),(.50,-.655,.775),.026,18,b_=.005,bs=2)
cyl('Nickel',(.40,-.634,.775),(.60,-.634,.775),.0085,12)
for x in(.40,.60): ball('Brand',(x,-.634,.775),.0165,seg=12)
# Work: board held by an F-clamp, cut started, dust below
group('BenchWork')
box('OakDark',(-.10,-.22,H+.012),(.60,.13,.022),.003); 
box('Oak',(-.232,-.21,H+.043),(.336,.17,.04),.004); box('Oak',(.128,-.21,H+.043),(.36,.17,.04),.004)
box('Oak',(-.058,-.19,H+.036),(.02,.125,.025),.0,grain=1)   # uncut remainder
for i in range(12):
    a,b=rnd.gauss(0,.045),abs(rnd.gauss(0,.05)); s=rnd.uniform(.003,.008)
    ball('Dust',(-.056+a,-.33-b*.55,H+.0015),s,(1.5,1,.45),5)
ball('Dust',(-.056,-.322,H),.04,(1.3,.7,.22),10)
# Holdfast: bent bar in a dog hole, pad pressing on the board
cyl('Seal',(.23,-.085,H-.001),(.23,-.085,H+.004),.024,14)
tube('Brand',[(.23,-.085,H-.02),(.23,-.085,H+.21),(.23,-.215,H+.17),(.23,-.225,H+.078)],.0125,10,.07,5)
cyl('Steel',(.23,-.225,H+.063),(.23,-.225,H+.082),.030,16,b_=.004)
# Pencil, try square, mallet and chisels
with at((.60,-.10,H+.006),(0,0,.55)):
    cyl('Safety',(-.075,0,0),(.06,0,0),.0055,6); cyl('Oak',(.06,0,0),(.082,0,0),.0055,6,.0008)
with at((-.60,-.07,H),(0,0,-.35)):
    box('OakDark',(0,0,.012),(.028,.17,.022),.004); box('Nickel',(.135,-.066,.012),(.26,.036,.003),.0008)
with at((.52,.355,H-.017),(0,0,.0)):
    cyl('Oak',(-.25,0,0),(.05,0,0),.0145,12,b_=.004); cyl('OakDark',(.09,-.070,0),(.09,.070,0),.046,20,b_=.007,bs=2)
for i in range(3): # chisels lie side by side in the tool well
    with at((-.62+.02*i,.305+i*.048,H-.0505),(0,0,.04*(i-1))):
        cyl('Brand',(-.075,0,0),(.02,0,0),.0125,12,b_=.004,bs=2); cyl('Nickel',(.02,0,0),(.03,0,0),.010,12)
        box('Nickel',(.085,0,-.002),(.12,.012+.006*i,.004),.001)
# Hand saw: tapered blade with cut teeth, closed handle
group('BenchTool',(-.058,-.20,H+.10))
with at((-.058,-.235,H+.062),(-.20,0,0)):
    teeth=[]; n=34; y0,y1=.32,-.13
    for i in range(n):
        y=y0+(y1-y0)*i/n; teeth+=[(y,0),(y+(y1-y0)/n*.5,-.0065)]
    prism('Nickel',teeth+[(-.13,.0),(-.13,.125),(.315,.052)],-.0013,.0013,'yz')
    out=[(-.115,.135),(-.10,.03),(-.135,-.012),(-.19,-.022),(-.235,.0),(-.232,.03),(-.215,.055),(-.226,.095),(-.258,.128),(-.235,.158),(-.18,.152)]
    inn=[(-.140,.108),(-.136,.045),(-.155,.022),(-.182,.018),(-.194,.036),(-.186,.062),(-.194,.095),(-.190,.115),(-.165,.122)]
    # handle ring from outline to grip hole
    import mathutils
    def rs(p,n):
        q=[V((a,b,0)) for a,b in p]; q.append(q[0]); L=[0]
        for a,b in zip(q,q[1:]): L.append(L[-1]+(b-a).length)
        o=[]
        for i in range(n):
            t=L[-1]*i/n; j=max(j for j in range(len(L)-1) if L[j]<=t); f=(t-L[j])/(L[j+1]-L[j]); a=q[j].lerp(q[j+1],f); o.append(a)
        return o
    A,B=rs(out,44),rs(inn,44)
    c=sum(B,V())/44; key=lambda v:math.atan2(v.y-c.y,v.x-c.x)
    A.sort(key=key); B.sort(key=key); t=.0125
    rings=[[V((h,p.x,p.y)) for p in R] for R,h in((A,-t*.55),(A,t*.55),([a.lerp(b,.22) for a,b in zip(A,B)],t),([a.lerp(b,.78) for a,b in zip(A,B)],t),(B,t*.55),(B,-t*.55),([a.lerp(b,.78) for a,b in zip(A,B)],-t),([a.lerp(b,.22) for a,b in zip(A,B)],-t))]
    loft('Brand',rings+[rings[0]],cap=False)
    for y,z_ in((-.122,.05),(-.122,.095)):
        for s in(-1,1): cyl('Nickel',(s*.006,y,z_),(s*.0145,y,z_),.0075,12,b_=.0015)
# Timber bundle on the shelf
group('BenchSupply',(0,0,.257))
for l in range(4):
    for i in range(3):
        dx=rnd.uniform(-.005,.005); box('Oak' if (l+i)%3 else 'OakDark',(dx,-.123+i*.123,.2745+l*.0325),(.60,.119,.030),.003)
for x in(-.18,.18):
    pts=[(x,-.187,.2575),(x,-.187,.391),(x,.187,.391),(x,.187,.2575)]
    with at((0,0,0)):
        box('Brand',(x,0,.3905),(.026,.374,.003),.001); 
        for s in(-1,1): box('Brand',(x,s*.1855,.325),(.026,.003,.134),.001)
        box('Nickel',(x,-.06,.3935),(.036,.03,.006),.002)
# Output table with roller strip and three trays
group('BenchOut')
for sx in(.98,2.62):
    for sy in(-.30,.30): box('Steel',(sx,sy,.35),(.06,.06,.65),.005); box('Seal',(sx,sy,.012),(.08,.08,.024),.006)
    box('Steel',(sx,0,.18),(.035,.56,.045),.004)
for sy in(-.30,.30): box('Steel',(1.80,sy,.645),(1.60,.04,.065),.004)
box('Steel',(1.80,0,.18),(1.62,.035,.045),.004)
box('Panel',(1.80,0,.7075),(1.85,.76,.065),.016,3)
for i in range(3): box('Brand',(1.185+i*.615,-.3805,.7075),(.53,.008,.034),.003)
for i in range(3):
    x=1.185+i*.615
    group(f'BenchSlot{i}',(x,0,.74))
    box('Steel',(x,0,.7455),(.54,.44,.011),.003)
    for s in(-1,1):
        box('Steel',(x+s*.263,0,.763),(.014,.44,.046),.004); box('Steel',(x,s*.213,.757),(.52,.014,.034),.004)
        box('Seal',(x+s*.271,0,.774),(.002,.11,.014),.0005)
    box('Oak',(x-.115,0,.762),(.25,.385,.022),.004,grain=1)      # seat panel
    box('Oak',(x-.115,0,.7845),(.25,.385,.022),.004,grain=1)
    for j in range(4): box('OakDark',(x+.055+j*.049,0,.7745),(.041,.38,.041),.005,grain=1) # legs
    for j in range(3): box('Oak',(x-.185+j*.07,0,.804),(.05,.34,.017),.004,grain=1)  # rails
finish('Bench'); save('Bench')
