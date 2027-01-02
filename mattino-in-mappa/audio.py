"""Unisce voce, effetti e sottofondo (tutto generato qui, senza diritti)."""
import json,sys,numpy as np,subprocess,wave
O=sys.argv[1];sr=48000;D=json.load(open(O+'/regia.json'));N=int(D['tot']*sr);rg=np.random.default_rng(3)
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,'f4').astype(float)
v=np.zeros(N);fx=np.zeros(N)
def put(b,t,a,g=1):
  i=int(t*sr); 
  if i<0:a=a[-i:];i=0
  n=min(len(a),N-i); b[i:i+n]+=a[:n]*g
def band(n,lo,hi):
  F=np.fft.rfft(rg.standard_normal(n));f=np.fft.rfftfreq(n,1/sr);F*=np.exp(-((np.log(f+1)-np.log((lo*hi)**.5))/(np.log(hi/lo)/2))**2);a=np.fft.irfft(F,n);return a/abs(a).max()
def whoosh(d=1.1):
  n=int(d*sr);t=np.linspace(0,1,n);return (band(n,200,900)*(1-t)+band(n,700,4000)*t)*np.sin(np.pi*t**1.4)**2
def thud(): t=np.arange(int(1.3*sr))/sr;return np.sin(2*np.pi*(42*t+9*(1-np.exp(-t*9))))*np.exp(-t*4)+.25*band(len(t),60,500)*np.exp(-t*6)
def tick(): t=np.arange(int(.25*sr))/sr;return (np.sin(2*np.pi*1320*t)+.4*np.sin(2*np.pi*1980*t))*np.exp(-t*24)
for s in D['scene']:
  put(v,s['t0']+s['lead'],dec(f"{O}/{s['id']}.mp3"))
  if s['t0']: put(fx,s['t0']-.45,whoosh(),.13)
  for p in s.get('punti',[]): put(fx,s['t0']+p['t'],tick(),.05)
  for e in s.get('elementi',[]):
    if e['tipo']=='esplosione': put(fx,s['t0']+e['t'],thud(),.2)
t=np.arange(N)/sr;bed=np.zeros(N);ch=[(110,130.8,164.8,220),(87.3,130.8,174.6,220),(98,146.8,196,246.9),(82.4,123.5,164.8,196)]
L=6.0
for k in range(int(D['tot']/L)+1):
  n=int((L+2)*sr);u=np.arange(n)/sr;e=np.clip(u/2,0,1)*np.clip((L+2-u)/2,0,1);a=sum(np.sin(2*np.pi*f*d*u+rg.random()*6)/(1+i*.5) for i,f in enumerate(ch[k%4]) for d in(.998,1.002));put(bed,k*L,a*e)
bed/=abs(bed).max();pu=np.exp(-((t%1.0))*9)*np.sin(2*np.pi*55*t);bed=bed*.06+pu*.035
bed*=np.clip(t/1.5,0,1)*np.clip((D['tot']-t)/1.8,0,1)
m=v/abs(v).max()*.8+fx+bed;m=np.tanh(m*1.05)
with wave.open(O+'/audio.wav','wb') as w: w.setparams((1,2,sr,0,'NONE',''));w.writeframes((m/abs(m).max()*.95*32767).astype('<i2').tobytes())
