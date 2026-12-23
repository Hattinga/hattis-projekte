"""One audio sheet for all own sounds. Loops are periodic and continue PAD seconds beyond both ends, so a loose loop point is not heard.
Writes OP_Sounds.wav and regions.json (seconds). Run: python make.py"""
import json, os
import numpy as np
from scipy.io import wavfile
SR=44100; PAD=.4; GAP=.25; HERE=os.path.dirname(os.path.abspath(__file__))
rng=np.random.default_rng(7)
def t(s): return np.arange(int(s*SR))/SR
def noise(s,lo,hi,slope=0):
    # periodic noise: random phases on the grid of the loop length
    n=int(s*SR); f=np.fft.rfftfreq(n,1/SR); a=np.zeros(len(f)); m=(f>lo)&(f<hi)
    a[m]=(f[m]/lo)**slope*np.minimum(1,np.minimum((f[m]-lo)/(lo*.3),(hi-f[m])/(hi*.2)))
    x=np.fft.irfft(a*np.exp(2j*np.pi*rng.random(len(f))),n); return x/np.sqrt(np.mean(x**2))
def tone(s,f,parts,wob=0,rate=1):
    # whole number of cycles per loop
    x=t(s); f=round(f*s)/s; ph=2*np.pi*f*x+wob*np.sin(2*np.pi*round(rate*s)/s*x)
    return sum(a*np.sin(k*ph+k) for k,a in parts)
def level(x,rms): return x*rms/np.sqrt(np.mean(x**2))
L=4.0
def sand():
    x=t(L); sweep=.65+.35*np.sin(2*np.pi*1.5*x)
    return level(noise(L,900,7000,-.6)*sweep+.5*tone(L,176,[(1,1),(2,.6),(3,.4),(5,.2)],.3,9)*(.8+.2*sweep),.11)
def hum():
    x=t(L); beat=np.maximum(0,np.sin(2*np.pi*2*x))**12
    return level(tone(L,98,[(1,1),(2,.55),(3,.3),(4,.18)],.15,3)+.25*noise(L,250,1800,-1)+beat*noise(L,700,2600,-1)*.35,.10)
def engine():
    # short pulses, two uneven ones per turn, rounded by two resonances
    n=int(L*SR); f=22; y=np.zeros(n)
    for i in range(int(f*L)):
        for off,a in ((0,1),(.46,.72)):
            y[int(((i+off)/(f*L))*n)%n]+=a*(1+.12*rng.standard_normal())
    k=t(.12); body=np.exp(-k*42)*np.sin(2*np.pi*88*k)+.5*np.exp(-k*70)*np.sin(2*np.pi*190*k)+.12*np.exp(-k*160)*rng.standard_normal(len(k))
    y=np.fft.irfft(np.fft.rfft(y)*np.fft.rfft(body,n),n); return level(y+.02*noise(L,300,2500,-1),.13)
def lift():
    return level(tone(L,212,[(1,1),(2,.35),(3,.25),(7,.06)],.5,5)+.4*tone(L,318,[(1,1),(2,.2)],.3,3)+.22*noise(L,400,3000,-1),.09)
def tape():
    x=t(.85); e=np.minimum(1,x/.03)*np.where(x<.6,1,np.exp(-(x-.6)*30)); grain=(rng.random(len(x))<.02)*rng.standard_normal(len(x))*4
    return .5*np.tanh(level((noise(.85,1200,9000,-.3)*(.6+.4*x/.85)+grain)*e,.3))
def bells(notes,s,decay):
    x=t(s); y=np.zeros(len(x))
    for at,f,a in notes:
        k=x-at; on=k>=0; y+=on*a*np.minimum(1,np.maximum(k,0)/.003)*sum(b*np.sin(2*np.pi*f*r*k)*np.exp(-np.maximum(k,0)*decay*(1+r*.4)) for r,b in ((1,1),(2.01,.35),(3.02,.15)))
    return y/np.max(np.abs(y))
def sale(): return .55*bells([(0,1318.5,.8),(.085,1760,1),(.17,2637,.7)],1.0,5)
def done(): return .4*bells([(0,880,.8),(.1,1174.7,1)],.7,6)
def buy():
    x=t(.6); thud=np.exp(-x*17)*np.sin(2*np.pi*(150*x-90*x*x)); knock=np.exp(-x*75)*noise(.6,500,4000,-.5)*.35
    y=thud+knock; k=int(.13*SR); y[k:]+=.7*(np.exp(-x*22)*np.sin(2*np.pi*210*x)+np.exp(-x*90)*noise(.6,700,5000,-.5)*.3)[:-k]
    return .7*y/np.max(np.abs(y))
def click():
    x=t(.07); return .45*np.exp(-x*90)*(np.sin(2*np.pi*1250*x)+.4*np.sin(2*np.pi*2600*x))
out=[np.zeros(int(GAP*SR))]; at=GAP; regions={}
for f,loop in ((sand,1),(hum,1),(engine,1),(lift,1),(tape,0),(sale,0),(done,0),(buy,0),(click,0)):
    y=f(); n=len(y); start=at
    if loop: p=int(PAD*SR); y=np.concatenate([y[-p:],y,y[:p]]); start+=PAD
    fade=int(.004*SR); y=y.copy(); y[:fade]*=np.linspace(0,1,fade); y[-fade:]*=np.linspace(1,0,fade)
    assert np.max(np.abs(y))<1,(f.__name__,np.max(np.abs(y)))
    regions[f.__name__]=[round(start,3),round(start+n/SR,3),loop]; out+=[y,np.zeros(int(GAP*SR))]; at+=len(y)/SR+GAP
    if loop: print(f.__name__,"seam",round(float(abs(y[p]-y[p+n-1])),4))
w=np.concatenate(out); wavfile.write(os.path.join(HERE,"OP_Sounds.wav"),SR,(w*32767).astype(np.int16)); json.dump(regions,open(os.path.join(HERE,"regions.json"),"w"),indent=1)
print(round(len(w)/SR,2),"s",regions)
