"""Legge i testi e salva audio e tempo di ogni parola. Uso: python3 voce.py giornata.json lavoro
Voce: Giuseppe (Microsoft, gratuita). Se non è raggiungibile passa da sola a Nicola (Kokoro, sul posto)."""
import asyncio,json,os,re,subprocess,sys,wave,time
from difflib import SequenceMatcher
from comune import *
def rete():
  import edge_tts.communicate as c
  ca=os.environ.get('SSL_CERT_FILE') or os.path.expanduser('~/.ccr/ca-bundle.crt')
  if os.path.isfile(ca):
    for n in('SSL_CTX','_SSL_CTX'):
      if getattr(c,n,None) is not None: getattr(c,n).load_verify_locations(cafile=ca)
  return os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy') or None
def allinea(tok,T):
  """Assegna un tempo a ogni parola del testo anche se la voce la legge divisa in modo diverso."""
  a=[nparola(x) for x in tok];b=[nparola(x[2]) for x in T];R=[None]*len(a)
  for i,j,k in SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
    for z in range(k): R[i+z]=[T[j+z][0],T[j+z][1]]
  fine=T[-1][0]+T[-1][1];i=0
  while i<len(R):
    if R[i]: i+=1; continue
    j=i
    while j<len(R) and not R[j]: j+=1
    t0=sum(R[i-1]) if i else 0; t1=R[j][0] if j<len(R) else max(fine,t0+.2); d=(t1-t0)/(j-i)
    for z in range(i,j): R[z]=[t0+d*(z-i),d*.9]
    i=j
  return R
async def giuseppe(testo,f):
  import edge_tts
  au=b'';T=[]
  async for m in edge_tts.Communicate(testo,'it-IT-GiuseppeMultilingualNeural',rate='+8%',boundary='WordBoundary',proxy=rete()).stream():
    if m['type']=='audio': au+=m['data']
    elif m['type']=='WordBoundary':
      p=m['text'].split(); o,d=m['offset']/1e7,m['duration']/1e7
      for i,q in enumerate(p): T.append([o+d*i/len(p),d/len(p),q])
  if not T or len(au)<2000: raise RuntimeError('risposta vuota')
  open(f,'wb').write(au); return allinea(testo.split(),T)
K=None
def prepara_nicola():
  global K
  if K: return K
  def pip(*a): subprocess.run([sys.executable,'-m','pip','install','--break-system-packages','-q',*a],check=True)
  try: import misaki,onnxruntime,phonemizer,espeakng_loader
  except ImportError: pip('onnxruntime','huggingface_hub','phonemizer-fork','espeakng-loader'); pip('--no-deps','misaki')
  os.environ['HF_HUB_DISABLE_XET']='1'
  import numpy as np,onnxruntime as ort,espeakng_loader
  from huggingface_hub import hf_hub_download as d
  from phonemizer.backend.espeak.wrapper import EspeakWrapper as W
  D=QUI+'/kokoro'; m=d('onnx-community/Kokoro-82M-v1.0-ONNX','onnx/model.onnx',local_dir=D);v=d('onnx-community/Kokoro-82M-v1.0-ONNX','voices/im_nicola.bin',local_dir=D);c=d('hexgrad/Kokoro-82M','config.json',local_dir=D)
  W.set_library(espeakng_loader.get_library_path());W.set_data_path(espeakng_loader.get_data_path())
  from misaki import espeak
  K=(np,ort.InferenceSession(m,providers=['CPUExecutionProvider']),json.load(open(c))['vocab'],espeak.EspeakG2P(language='it'),np.fromfile(v,dtype='f4').reshape(-1,1,256)); return K
def nicola(testo,f):
  np,S,V,G,st=prepara_nicola();P=[];R=[];t=0
  for fr in re.split(r'(?<=[.,:;!?])\s+',testo):
    ph=G(fr); ph=ph[0] if isinstance(ph,tuple) else ph; ids=[V[c] for c in ph if c in V][:510]
    a=np.asarray(S.run(None,{'input_ids':np.array([[0,*ids,0]],dtype='i8'),'style':st[len(ids)].astype('f4'),'speed':np.array([1.08],dtype='f4')})[0],dtype='f4').reshape(-1)
    s=np.nonzero(abs(a)>.01)[0]; a=a[max(0,s[0]-600):s[-1]+1500]; d=len(a)/24000; w=fr.split(); L=[len(x)+1.5 for x in w]; o=0
    for x,l in zip(w,L): R.append([t+d*o/sum(L),d*l/sum(L)*.95]); o+=l
    p=np.zeros(int(24000*(.14 if fr[-1]==',' else .38)),'f4'); P+=[a,p]; t+=d+len(p)/24000
  pcm=(np.clip(np.concatenate(P),-1,1)*32767).astype('<i2').tobytes()
  subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar','24000','-ac','1','-i','-','-b:a','96k',f],input=pcm,check=True); return R
def main(g,out):
  G=json.load(open(g)); L=[('apertura',G['apertura'])]+[(n['id'],n['voce']) for n in G['notizie']]+[('chiusura',G['chiusura'])]
  L=[(i,t.replace('*','')) for i,t in L]; forza=os.environ.get('VOCE')
  async def tutte():
    async def una(i,t):
      for k in range(4):
        try: return i,await asyncio.wait_for(giuseppe(t,f'{out}/{i}.mp3'),60)
        except Exception as e:
          if k==3: raise
          await asyncio.sleep(2*(k+1))
    return dict(await asyncio.gather(*[una(*x) for x in L]))
  try:
    if forza=='nicola': raise RuntimeError('scelta per la pubblicazione')
    R=asyncio.run(tutte()); v='Giuseppe'
  except Exception as e:
    print('Voce Nicola:',str(e)[:160]); R={i:nicola(t,f'{out}/{i}.mp3') for i,t in L}; v='Nicola'
  json.dump(dict(voce=v,tempi=R),open(out+'/voce.json','w')); print('VOCE',v)
if __name__=='__main__': main(*sys.argv[1:3])
