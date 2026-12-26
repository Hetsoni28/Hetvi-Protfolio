# River sound for the portfolio, all made here: soft strings and flute, water, morning birds, evening crickets
import numpy as np, subprocess
from scipy.signal import butter, sosfilt, lfilter, fftconvolve, sosfiltfilt
R=44100; r=np.random.default_rng(21); f=lambda m:440*2**((m-69)/12); flt=lambda x,c,k,o=2:sosfilt(butter(o,c,k,fs=R,output='sos'),x)
B=60/63; BARS=16; T=BARS*4*B; N=int((T+7)*R); X=np.zeros((2,N)); S=np.zeros((2,N))
def string(m,L,v,hard=.5,damp=.9962):
    p=R/f(m)-.5; n=int(L*R); D=int(p-.3); fr=p-D; ap=(1-fr)/(1+fr); e=lfilter([.38+.4*hard],[1,-(.62-.4*hard)],r.uniform(-1,1,D)); e=e-np.roll(e,int(D*.12))*.85; e-=e.mean(); ex=np.zeros(n); ex[:D]=e
    a=np.zeros(D+3); a[0]=1; a[1]+=ap; a[D]-=damp*.5*ap; a[D+1]-=damp*.5*(1+ap); a[D+2]-=damp*.5; y=lfilter([1,ap],a,ex); y=flt(y,[80,7500],'band'); y*=np.minimum(1,np.arange(n)[::-1]/(R*.08)); return y/np.abs(y).max()*v
def put(y,at,pan=0.,send=.3,g=1.):
    i=int(max(0,at)*R); y=y[:N-i]*g; l,q=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)
    for c,k in((0,l),(1,q)): X[c,i:i+len(y)]+=y*k; S[c,i:i+len(y)]+=y*k*send
def santoor(m,v,at,pan): # two strings hit almost together
    for d in(0,.011): put(string(m,3.2,v,.85,.9975)[:]+0,at+d+r.normal(0,.004),pan+d*14,.42,.17)
def flute(notes,at,v): # notes: pitch, length in beats. The pitch glides from one to the next
    ps=[];
    for m,l in notes: ps.append(np.full(int(l*B*R),float(m)))
    p=np.concatenate(ps); k=int(.075*R); w=np.hanning(k); p=np.convolve(np.r_[np.full(k,p[0]),p,np.full(k,p[-1])],w/w.sum(),'same')[k:-k]; n=len(p); t=np.arange(n)/R
    vib=.17*np.sin(6.283*(4.9*t+.12*np.sin(t*1.7)))*np.clip((t-.35)/.7,0,1); ph=np.cumsum(6.28318*f(p+vib)/R); br=flt(r.normal(size=n),[900,5200],'band')
    env=np.minimum(1,t/.14)*np.minimum(1,t[::-1]/.32)*(.86+.14*np.sin(6.283*.31*t+1)); y=(np.sin(ph)+.24*np.sin(2*ph+.4)+.10*np.sin(3*ph)+.045*br*(1+.6*np.sin(ph)))*env; put(flt(y,4800,'low'),at,.18,.62,v)
# five notes of raag Bhupali on D: D E F# A B
SC=[62,64,66,69,71]; n_=lambda i:SC[i%5]+12*(i//5)
for b in range(0,BARS,2): # slow low strings: Pa, Sa, Sa, low Sa
    for k,(m,at) in enumerate(((57,0),(62,1.6),(62,3.1),(50,4.6))): put(string(m,6.,.8,.25,.9984 if m<56 else .9976),(b*4+at)*B+r.normal(0,.01),-.35+.2*k,.35,.15)
PAT=[[0,2,3,4,5,4,3,2],[3,4,5,7,5,4,3,2],[2,3,4,5,4,3,2,1],[0,1,2,3,4,3,2,0]]
for b in range(BARS):
    P_=PAT[(b//2)%4]
    for k in range(8):
        if (b%4==3 and k>4) or r.random()<.16: continue
        santoor(n_(P_[k]+(5 if (b%4==2 and k>3) else 0)),(.62 if k%4==0 else .42)+r.uniform(-.06,.06),(b*4+k*.5+(.03 if k%2 else 0))*B,.42-.12*(k%3))
for b,ph in((2,[(66,1.5),(69,1),(71,1.5),(69,2.6)]),(5,[(74,2),(71,1),(69,1),(66,2.4)]),(8,[(69,1),(71,1),(74,2),(76,1.5),(74,2.4)]),(11,[(71,1.5),(69,.5),(66,1.5),(64,1),(62,2.6)]),(14,[(64,1),(66,1),(69,1.6),(66,2.0)])): flute(ph,(b*4+.5)*B,.085)
m=int(3.0*R); room=[]
for c in range(2): h=r.normal(size=m)*np.exp(-np.arange(m)/R*2.3); h=flt(h,[240,4600],'band'); h[:int(.014*R)]*=.1; room.append(h/np.sqrt((h**2).sum()))
Y=np.stack([X[c]+fftconvolve(S[c],room[c])[:N]*.75 for c in(0,1)]); K=int(T*R)
def loop(Y,K): M=Y[:,:K].copy(); q=Y.shape[1]-K; M[:,:q]+=Y[:,K:]; return M
def save(M,name,rms,br):
    M=M*rms/np.sqrt((M**2).mean()); M=np.tanh(M*1.1)/1.1; p=int(.25*R); a=np.concatenate([M[:,-p:],M,M[:,:p]],1); subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(R),'-ac','2','-i','-','-b:a',br,f'web/dist/sound/{name}.mp3'],input=a.T.astype(np.float32).tobytes(),check=True); print(name,round(M.shape[1]/R,1),'s peak',round(float(np.abs(M).max()),2),'join',round(float(np.abs(M[:,0]-M[:,-1]).max()),3))
save(loop(Y,K),'music',.085,'96k')
def circ(n,c,k): # noise that repeats without a seam
    x=np.concatenate([r.normal(size=n)]*3); return sosfiltfilt(butter(2,c,k,fs=R,output='sos'),x)[n:2*n]
n=int(17*R); t=np.arange(n)/R; W=np.zeros((2,n))
for c in(0,1): W[c]=circ(n,[180,900],'band')*(.45+.25*np.sin(6.283*3*t/17+c)+.18*np.sin(6.283*7*t/17+2*c))+.35*circ(n,[1200,4200],'band')*(.3+.2*np.sin(6.283*5*t/17+c*1.5))
for _ in range(120): # small laps against the wood
    i=int(r.uniform(0,n)); L=int(r.uniform(.05,.16)*R); q=np.arange(L)/R; fr=r.uniform(260,720); y=np.sin(6.283*(fr*q+r.uniform(600,1900)*q*q))*np.sin(np.pi*np.arange(L)/L)**2*r.uniform(.15,.8); pan=r.uniform(.2,.8); ix=(i+np.arange(L))%n; W[0,ix]+=y*(1-pan)*1.0; W[1,ix]+=y*pan*1.0
save(W,'water',.05,'80k')
n=int(23*R); V=np.zeros((2,n))
def bird(at,base,kind,pan,v):
    y=[]
    if kind==0: # a rising call
        for k in range(3): L=int(.22*R); q=np.linspace(0,1,L); fr=base*(1+.10*k+.22*np.sin(q*2.2)); y+=[np.sin(np.cumsum(6.283*fr/R))*np.sin(np.pi*q)**1.2,np.zeros(int(.10*R))]
    elif kind==1:
        for k in range(int(r.integers(5,9))): L=int(.055*R); q=np.linspace(0,1,L); fr=base*(1.25-.35*q); y+=[np.sin(np.cumsum(6.283*fr/R))*np.sin(np.pi*q)**1.5*.7,np.zeros(int(.055*R))]
    else: L=int(.5*R); q=np.linspace(0,1,L); fr=base*(1+.05*np.sin(q*60)); y=[np.sin(np.cumsum(6.283*fr/R))*np.sin(np.pi*q)**2*.6]
    y=np.concatenate(y)*v; ix=(int(at*R)+np.arange(len(y)))%n; V[0,ix]+=y*(1-pan); V[1,ix]+=y*pan
for _ in range(26): bird(r.uniform(0,23),r.choice([1900,2600,3100,3700]),int(r.integers(3)),r.uniform(.1,.9),r.uniform(.12,.6))
wet=np.stack([fftconvolve(np.r_[V[c],V[c]],room[c])[n:2*n] for c in(0,1)]); save(V*.5+wet*.55,'birds',.022,'64k')
n=int(13*R); t=np.arange(n)/R; C=np.zeros((2,n))
for fr,rt,pan,v in((4180,13*3,.25,.6),(4620,13*2,.75,.5),(3650,13*4,.55,.35)): # rt chirps in one loop
    g=(t*rt/13)%1; e=np.where(g<.36,np.sin(np.pi*g/.36)**.8*(.5+.5*np.sin(6.283*(g/.36)*4))**1.4,0); y=np.sin(6.283*round(fr*13)/13*t)*e*v; C[0]+=y*(1-pan); C[1]+=y*pan
C+=np.stack([circ(n,[250,1500],'band') for _ in(0,1)])*.05; save(C,'night',.016,'64k')
def pitch(m): g=string(m,2,.8,.8,.9975); s=np.abs(np.fft.rfft(g*np.hanning(len(g)),2**19)); a,b=[int(f(m)*k*2**19/R) for k in(.92,1.08)]; return round(1200*np.log2((np.argmax(s[a:b])+a)*R/2**19/f(m)),1)
print('cents off',[pitch(m) for m in(50,57,62,66,71,78)])
