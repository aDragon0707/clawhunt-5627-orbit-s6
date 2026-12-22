"""First Play. 48 kHz stereo, synthesis only, 120 bpm. No sample libraries."""
import numpy as np, wave, sys
from pathlib import Path
R=48000
N=10*R
fx=np.zeros((N,2))
music=np.zeros_like(fx)
rand=np.random.default_rng(5627)
tau=2*np.pi
def add(track,start,y,pan=0):
    i=round(R*start)
    n=min(len(y),N-i)
    track[i:i+n]+=y[:n,None]*np.sqrt([1-pan,1+pan])
def time(d):
    return np.arange(round(R*d))/R
def tick(frame,g,freq,pan=0):
    t=time(.23)
    y=.4*rand.normal(size=len(t))*np.exp(-t*290)
    for h,r,a in [(1,31,.6),(3.14,65,.25),(7.4,112,.12)]:
        y+=a*np.sin(tau*freq*h*t)*np.exp(-t*r)
    add(fx,(frame-1)/24,g*y,pan)
def servo(start,end,freq,g,pan):
    t=time((end-start)/24)
    env=np.sin(np.pi*t/t[-1])**1.15
    phase=np.cumsum(freq*(.65+.65*env))*tau/R
    noise=np.convolve(rand.standard_normal(len(t)),np.ones(19)/6,'same')
    add(fx,(start-1)/24,g*env*(.42*noise+.33*np.sin(phase)+.13*np.sin(phase*2.02)+.07*np.sin(phase*5)),pan)
for start,end,freq,g in [(1,15,196,.055),(15,23,356,.047),(24,79,112,.085),(80,86,312,.049),(86,101,231,.045),(99,109,368,.033),(120,133,394,.03)]:
    for pan in [-.6,.6]:servo(start,end,freq*(1+.009*pan),g,pan)
for f,g,p in [(15,.12,375),(23,.35,167),(24,.16,351),(79,.55,81),(80,.12,220),(86,.16,315),(112,.33,538),(113,.23,315),(120,.13,630)]:
    tick(f,g,p)
def pitch(midi):return 440*2**((midi-69)/12)
def note(at,midi,d,g,pan,soft=False):
    t=time(d)
    w=tau*pitch(midi)*t
    env=(1-np.exp(-t*(34 if soft else 440)))*np.exp(-t*(2.1 if soft else 5.4)/d)*np.minimum(1,(d-t)*24)
    y=np.sin(w+.42*np.sin(w*2)*np.exp(-t*9))+.24*np.sin(w*2.004)+.12*np.sin(w*3.001)
    add(music,at,g*env*y,pan)
start=113/24
for i,(base,chord) in enumerate([(38,[57,61,64,66]),(35,[54,57,61,62]),(31,[54,57,59,62]),(33,[52,57,59,61]),(38,[54,57,61,64,69])]):
    at=start+i
    for j,p in enumerate(chord):note(at+.013*j,p,.92,.05,(-1)**j*.53,True)
    note(at,base,.83,.23,0,True)
    if i<4:note(at+.625,base+12,.24,.135,0)
for beat,midi in [(0,78),(.75,81),(1.5,85),(2.5,83),(3,81),(4,78),(4.75,76),(5.5,74),(6.5,73),(7,76),(8,74),(8.125,81),(8.25,86)]:
    at=start+.5*beat
    note(at,midi,.62,.145,.18*np.sin(beat))
    note(at+.1875,midi,.42,.033,-.5)
for beat in range(9):
    at=start+beat*.5
    t=time(.32)
    add(music,at,.32*np.sin(tau*(51*t+1.42*(1-np.exp(-42*t))))*np.exp(-17*t))
    noise=np.diff(rand.normal(size=len(t)+1))
    if beat%2:add(music,at,.072*noise*np.exp(-27*t))
    if beat<8:add(music,at+.25,.046*noise*np.exp(-54*t),.34*(-1)**beat)
music*=np.clip((229/24-np.arange(N)/R)*4.8,0,1)[:,None]
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
gain=.87/np.abs(fx+music).max()
for name,y in [('Mechanism',fx),('Motif',music),('First_Play',fx+music)]:
    assert np.abs(y*gain).max()<1
    with wave.open(str(out/(name+'.wav')),'wb') as w:
        w.setparams((2,2,R,N,'NONE','PCM'))
        w.writeframes(np.round(y*gain*32767).astype('<i2').tobytes())
    print(name,R,N,'peak',round(np.abs(y*gain).max(),4))
