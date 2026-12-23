from pathlib import Path
exec((Path(__file__).parent.parent/'03-line'/'factory.py').read_text(encoding='utf-8-sig'))
source=(root.parent/'04-stock'/'build.py').read_text(encoding='utf-8-sig')
exec(source[source.index('def pallet'):source.index('def stock')])

def wheel(n,x,y,r,w):
    a=module(n,x,y,r)
    a('Seal',0,0,0,w,2*r,2*r,.025,0)
    for s in [-1,1]:
        a('Nickel',s*(w/2+.009),0,0,.018,r*1.14,r*1.14,.003,0)
        a('Steel',s*(w/2+.026),0,0,.016,r*.61,r*.61,.003,0)
exec((root.parent/'05-fleet'/'atv.py').read_text(encoding='utf-8-sig'))
def jack(n,x,electric):
    a=module(n,x,-.78,0)
    a('Steel',0,0,.106,.69,.19,.118)
    for s in [-1,1]:
        a('Brand',s*.265,.55,.067,.145,.91,.05)
        a('Seal',s*.265,.784,.021,.132,.042,.042,.002,0)
    if electric:
        a('Brand',0,-.33,.509,.74,.47,.922,.05)
        a('Steel',0,-.83,.092,.78,.53,.096,.014)
        for s in [-1,1]:
            a('Steel',s*.263,0,1.103,.073,.12,1.876)
            a('Nickel',s*.19,0,1.103,.045,.045,1.876,.004,2)
            a('Steel',s*.34,-.62,.56,.05,.11,.84)
        a('Steel',0,0,2.079,.6,.138,.076)
        a('Seal',0,-.35,1.003,.63,.36,.066,.012)
        a('Steel',0,-.44,1.1,.07,.07,.128)
        a('Brand',0,-.44,1.19,.408,.072,.052,.01)
    else:
        a('Brand',0,0,.231,.39,.189,.132)
        a('Nickel',0,0,.625,.067,.067,.656,.004,2)
        a('Seal',0,0,.977,.388,.058,.048)
        for s in [-1,1]:a('Steel',s*.17,0,1.081,.047,.05,.16)
        a('Seal',0,0,1.19,.39,.064,.058,.01,0)
    if not electric:a('Steel',0,-.18,.192,.098,.26,.032)
    wheel(n+'Drive',x,-.78-(.32 if electric else .18),.088,.18)
    pallet(n+'Load',x,-.16,0)
def truck(n,x,y,w,l,h,count):
    a=module(n,x,y,0)
    r=.33 if not count else .43
    floor=r*2+.10
    for s in [-1,1]:
        for t in [-1,1]:wheel(n+str(s)+str(t),x+s*(w/2-.17),y+t*l*.31,r,.245)
        a('Panel',s*w*.33,-l/2-.016,floor+.21,.29,.032,.14)
        a('Brand',s*(w/2-.041),1,floor+(h-floor)/2,.082,l-2,h-floor)
    for t in [-1,1]:
        a('Steel',0,t*l*.31,r,w-.653,.12,.12,.004,0)
        a('Steel',0,t*l*.31,(r+floor-.18)/2,.4,.10,floor-.30-r)
    a('Steel',0,0,floor-.144,w-.69,l,.192)
    a('Panel',0,0,floor-.024,w,l,.048)
    a('Brand',0,1-l/2,floor+.34,w,2,.68)
    a('Glass',0,1-l/2,floor+1.052,w-.12,1.88,.744)
    a('Panel',0,1-l/2,floor+1.48,w,2,.112)
    if n!='Pickup':a('Panel',0,1,h+.042,w,l-2,.084)
    for j in range(count):
        pallet(n+'Pallet'+str(j),x,y+l/2-.5-j*.94,floor)
        for t in [-1,1]:
            for s in [-1,1]:pack(n+'Load%d%d%d'%(j,t+1,s+1),x+s*.3,y+l/2-.5-j*.94+t*.2,floor+.144)
    if count:
        assert w-.164>1.2+.20 and l-2>count*.94 and h-floor>.648+.12
        for j in reversed(range(count)):
            # Discharge nearest the opening first, then reverse without turning.
            depth=.5+(count-1-j)*.94
            assert depth+.4<=l-2
for i in range(2):quad('Quad'+str(i),-4.5+i*1.7,i==0)
jack('Manual',-.85,False)
jack('Electric',.58,True)
for args in [('Pickup',-5,6,1.87,4.7,1.19,0),('Van',-2.43,6,2,5.22,2.5,0),('Small',.47,6,2.36,5.82,3,1),('Large',3.65,6,2.55,7.88,3.35,3)]:truck(*args)
a=module('Dock',3.65,11.49,0)
a('Concrete',0,0,.48,3.23,3,.96)
for s in [-1,1]:a('Steel',s*1.45,0,2.39,.15,.23,2.86)
a('Brand',0,0,3.91,3.05,.23,.18)
a=module('Forklift',3,0,0)
a('Brand',0,-.44,.567,1.06,1.56,.686,.04)
a('Seal',0,-.45,1.014,.56,.5,.208)
for s in [-1,1]:
    for t in [-1,1]:wheel('ForkWheel%d%d'%(s+1,t+1),3+s*.644,-.44+t*.59,.28,.20)
    a('Steel',s*.36,.414,1.15,.095,.148,2.24)
    a('Steel',s*.265,1.038,.067,.145,1.1,.05)
    a('Steel',s*.44,-.91,1.51,.091,.091,1.2)
for t in [-1,1]:a('Nickel',0,-.44+t*.59,.28,1.02,.08,.08,.005,0)
a('Steel',0,-.317,2.157,1.15,1.38,.094)
module('Lot')('Concrete',0,5,-.06,14,17,.12)
def fork_ok(x,z):return .07<x-.0725 and x+.0725<.46 and .022<z-.025 and z+.025<.1
assert fork_ok(.265,.067) and not fork_ok(.05,.067) and not fork_ok(.265,.095)
assert .30+.28<.692-.027 and .38<.53
finish('Fleet',[('Fleet',(15,-19,18),(0,5.3,.96),30),('Handling',(2,-9,4),(-1,0,.69),11.45),('Quad',(-5.4,2.6,4.35),(-3.65,0,.55),5.08),('Unload',(7,15,7),(2.3,8.5,1.4),10)],dict(fork_width=.145,fork_top=.092,opening_top=.100,pallet_counts=[1,3]))


