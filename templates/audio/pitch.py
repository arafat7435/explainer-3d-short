import json, subprocess, sys, numpy as np
SR=16000
def stats(file, words=None):
    raw=subprocess.run(["ffmpeg","-v","error","-i",file,"-af","highpass=f=90,lowpass=f=900","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
    x=np.frombuffer(raw,np.float32).astype(float); N=int(.04*SR); hop=160; f0=[]
    rms=np.sqrt(np.mean(x**2))
    for s in range(0,len(x)-N,hop):
        t=(s+N/2)/SR
        if words and not any(a<=t<=b for a,b in words): continue
        w=x[s:s+N]-x[s:s+N].mean()
        if np.sqrt(np.mean(w**2))<rms*.5: continue
        ac=np.fft.irfft(np.abs(np.fft.rfft(w,2048))**2)[:N]
        ac=ac/(ac[0]+1e-9)*(N/(N-np.arange(N)))
        lo,hi=SR//320,SR//70; seg=ac[lo:hi]; pk=seg.max()
        if pk<.6: continue
        idx=next(i for i in range(1,len(seg)-1) if seg[i]>=.9*pk and seg[i]>=seg[i-1] and seg[i]>=seg[i+1]) if any(seg[i]>=.9*pk and seg[i]>=seg[i-1] and seg[i]>=seg[i+1] for i in range(1,len(seg)-1)) else int(seg.argmax())
        f0.append(SR/(lo+idx))
    f=np.array(f0); p10,p50,p90=np.percentile(f,[10,50,90])
    return dict(median=round(float(p50)),low=round(float(p10)),high=round(float(p90)),range_semitones=round(float(12*np.log2(p90/p10)),1),frames=len(f))
