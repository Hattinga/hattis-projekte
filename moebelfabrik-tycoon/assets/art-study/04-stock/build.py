from pathlib import Path
exec((Path(__file__).parent.parent/'03-line'/'factory.py').read_text(encoding='utf-8-sig'))

def pallet(name,x,y,z):
    a=module(name,x,y,z)
    for i in [-1,0,1]:
        a('OakDark',0,i*.333,.011,1.2,.134,.022)
        for j in [-1,0,1]:a('Oak',j*.53,i*.333,.061,.14,.134,.078)
        a('OakDark',i*.53,0,.111,.14,.8,.022)
    for i in range(-2,3):a('Oak',0,.166*i,.133,1.2,.136,.022)
def stock():
    for i in range(3):
        x=(i-1)*2.1
        a=module('Shelf'+str(i),x,2,0)
        for s in [-1,1]:
            for t in [-1,1]:
                a('Steel',s*.8,t*.301,1.06,.08,.08,2.12)
                for k in range(10):a('Nickel',s*.8,t*.301-.043,.15+k*.20,.014,.006,.014,.001,1)
        for j in range(4):
            h=.19+.53*j
            a('Panel',0,0,h-.031,1.52,.68,.062)
            a('Brand',0,-.343,h-.031,1.51,.006,.038)
            for s in [-1,1]:
                if (2*j+(s+1)//2)<4*i:pack('ShelfPack%d%d%d'%(i,j,s+1),x+s*.37,2,h)
    for i in range(3):pallet('Pallet'+str(i),-2+2*i,.56,0)
    for i in [-1,1]:
        for j in [-1,1]:
            for k in range(3):
                pack('Load%d%d%d'%(i+1,j+1,k),i*.30,.56+j*.20,.144+k*.168)
    parcel('MixedBox',1.72,.56,.144)
    stool('MixedChair',2.30,.56,.144,True,True)
    pack('Small',-3,-.67,0,False)
    pack('Large',-2.42,-.67,0)
    a=module('Screws',-1.78,-.67,0)
    a('Brand',0,0,.046,.38,.32,.092)
    for i in range(5):
        for j in range(4):
            a('Nickel',-.13+i*.065,-.09+j*.06,.135,.022,.022,.086,.002,2)
            a('Steel',-.13+i*.065,-.09+j*.06,.188,.043,.043,.02,.002,2)
    a=module('Lacquer',-1.24,-.67,0)
    a('Nickel',0,0,.17,.27,.27,.34,.004,2)
    a('Finish',0,0,.35,.29,.29,.02,.003,2)
    a=module('Wrap',-.63,-.67,0)
    for i in range(4):a('Carton',0,0,.018+.036*i,.60,.4,.036)
    a('Tape',0,0,.19,.16,.16,.092,.004,2)
    for i in range(2):
        a=module('Parts'+str(i),.06+i*.67,-.67,0)
        a('Panel' if i else 'Steel',0,0,.015,.59,.45,.03)
        a('Oak',-.08,0,.0425,.4,.4,.025,.006 if i else .001)
        for j in range(4):
            a('OakDark',.142+j*.037,0,.0475,.035,.425,.035)
            a('Oak',-.22+j*.076,0,.065,.06,.29,.02,.004 if i else .001)
    stool('Raw',1.35,-.67,0)
    stool('Painted',1.96,-.67,0,True)
    parcel('Box',2.64,-.67,0)
    stool('Chair',-2.62,-1.82,0,True,True)
    parcel('Flat',-1.05,-1.82,0,1.87,.64,.19)
    a=module('Sofa',1.52,-1.82,0)
    a('Fabric',0,0,.2,2,.81,.4,.081)
    a('Fabric',0,.305,.632,2,.20,.464,.047)
    for s in [-1,1]:
        a('Fabric',s*.90,-.1,.535,.20,.61,.27,.045)
        a('Fabric',s*.4,-.1,.464,.80,.61,.128,.03)
    a('Glass',0,0,.435,2.012,.824,.87,.045)
    for s in [-1,1]:
        for t in [-1,1]:
            a('Tape',s*.64,t*.415,.435,.047,.006,.87)
            a('Tape',s*.64,0,.873,.047,.824,.006) if t==1 else None
    module('Base')('Concrete',0,0,-.07,7.4,5.5,.14)
    def fits(w,d,h):return w<=.60 and d<=.4 and h+.10<.53-.062 and w+.12<=.74
    assert fits(.58,.38,.168) and not fits(.61,.38,.168) and not fits(.58,.38,.4)
    finish('Stock',[('Stock',(3,-12,8),(0,0,.84),10.85),('Pallets',(1,-8,4),(0,.56,.42),6.1),('Goods',(1,-10,5),(0,-1.29,.21),7.4)],dict(pack_pitch=[.60,.40,.168],layers=3,clearance_above_m=.30,slots=[0,4,8]))
if __name__=='__main__':stock()

