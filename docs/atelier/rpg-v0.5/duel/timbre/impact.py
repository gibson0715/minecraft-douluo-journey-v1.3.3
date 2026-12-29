"""Synthesize short non-musical impacts from band envelopes and independent noise.
No original audio, samples, Fourier phases, or clip decoder are required here.
Run separately to design variants. The reviewed public timbres are bundled.
"""
from pathlib import Path
from array import array
import json, sys, wave, math, random
import numpy as np
HERE=Path(__file__).resolve().parent
RATE=48000
BANDS=[0,92,154,226,322,445,584,742,925,1133,1364,1638,1940,2286,2666,3080,3500,3975,4525,5110,5750,6450,7200,8050,9000,10200,12000,14500]

def create(key,shape):
    n=shape["ms"]*48
    idx=np.arange(n)
    t=idx/RATE
    rng=random.Random("melt/steel/0.5/"+key)
    # A fresh, deterministic mix of coloured noise, material resonances and air.
    metal=key.startswith(('iron','catch','parry'))
    body=key.startswith('flesh')
    strike=metal or body
    white=np.fromiter((rng.uniform(-1,1) for _ in range(n)),dtype=np.float64,count=n)
    bins=np.fft.rfftfreq(n,1/RATE)
    noise=np.fft.rfft(white)
    y=np.zeros(n)
    for b,(dom,curve) in enumerate(shape['band']):
        lo=BANDS[b]; hi=BANDS[b+1]
        center=(lo+hi)*.5
        bw=hi-lo
        tilt=1
        if metal:tilt=1.025 if center<3100 else .967 if center<7100 else .92
        if body:tilt=1.035 if 300<center<3200 else .97
        if lo>9500:tilt*=.8
        # Broad-band brush noise with a small asymmetric skirt.
        band=np.exp(-.5*((bins-center)/(.35*bw))**4)
        band[0]=0
        broad=np.fft.irfft(noise*band,n=n)
        broad/=np.sqrt(np.mean(broad*broad)+1e-20)
        hz=max(58,dom+rng.uniform(-.022,.022)*bw)
        q=(.67 if metal else .13) if center>550 else (.27 if not body else .49)
        if center>8600:q=.09
        if 1900<center<6400 and metal:q=.79 if key.startswith("parry") else .69
        # Split the principal mode into neighbouring partials with independent phases.
        phi=rng.uniform(.05,1.83)
        mode=(np.sin(math.tau*hz*t+phi)+
              .54*np.sin(math.tau*(hz+min(42,bw*.108))*t-1.3*phi)+
              .22*np.sin(math.tau*(hz-min(27,bw*.083))*t+2*phi))*1.218
        envelope=np.interp(idx,np.arange(len(curve))*384,10**(np.array(curve)/20))
        y+=tilt*envelope*(broad*math.sqrt(1-q*q)+mode*q)
    # Conserve local loudness and close noise at the end without extending tails.
    anchor=np.arange(len(shape['pulse']))*144+72
    target=10**(np.array(shape['pulse'])/20)
    p=np.pad(y*y,(240,240),mode='reflect')
    integ=np.cumsum(p)
    measure=np.sqrt((integ[anchor+438]-integ[anchor+36])/402+1e-11) if anchor[-1]+438<len(integ) else np.sqrt(np.convolve(y*y,np.ones(407)/407,'same')[anchor.clip(max=n-1)]+1e-12)
    a=np.clip(target/np.maximum(measure,1e-8),.035,2.6)
    y*=np.interp(idx,anchor,a**.68)
    if strike:
        y+=.13*white*np.exp(-t/.00145)
        y[0]=.024
        y[1:9]*=np.linspace(.68,1,8)
    else:
        y[:210]*=np.linspace(0,1,210)
    y[-370:]*=np.cos(np.linspace(0,np.pi/2,370))**2
    y-=np.mean(y)
    peak=shape['peak']/1000
    target=shape['rms']/1000
    for _ in range(4):
        y*=target/np.sqrt(np.mean(y*y))
        y=np.clip(y,-peak,peak)
    # Round to signed 16-bit PCM. Each cue ends at zero.
    y[-1]=0
    return np.rint(y*32767).clip(-32767,32767).astype('<i2').tobytes()

def design(profiles,dest):
    if dest.exists()and any(dest.iterdir()):raise ValueError('Choose a new directory')
    dest.mkdir(parents=True,exist_ok=True)
    for key,row in json.loads(profiles.read_text('utf8')).items():
        if not key.isidentifier():raise ValueError('bad cue key')
        with wave.open(str(dest/(key+'.wav')),'wb') as f:
            f.setparams((1,2,RATE,0,'NONE',''))
            f.writeframes(create(key,row))
if __name__=='__main__':
    design(HERE/'profiles.json',Path(sys.argv[1]))
