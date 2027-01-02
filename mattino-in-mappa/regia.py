"""Trasforma giornata.json e i tempi della voce in lavoro/regia.json: inquadrature, etichette e istanti esatti."""
import json,sys,math
from datetime import datetime
from zoneinfo import ZoneInfo
from comune import *
GI='Lunedì Martedì Mercoledì Giovedì Venerdì Sabato Domenica'.split();ME='gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()
STOP=set("a e è i il lo la gli le di in un una uno per con da del dello della dei delle degli nel nella nei sul sulla al alla ai alle dal dalla dalle che su ha cè hanno sono sua suo sarà ogni più stati regno nuova san si non più tra fra ma o se".split())
CY=610;rad=math.pi/180
def proietta(c,lon,lat):
  l=(lon-c[0])*rad;p=lat*rad;q=c[1]*rad;R=c[2]
  return 540+R*math.cos(p)*math.sin(l),c[3]-R*(math.cos(q)*math.sin(p)-math.sin(q)*math.cos(p)*math.cos(l)),math.sin(q)*math.sin(p)+math.cos(q)*math.cos(p)*math.cos(l)
def inquadra(c,basso=False):
  P=[]
  for v in c['luoghi']:
    L=luogo(v)
    if 'bbox' in L: a,b,d,e=L['bbox'];P+=[(x,y) for x in(a,(a+d)/2,d) for y in(b,(b+e)/2,e)]
    else: P.append((L['lon'],L['lat']))
  # centro come media sulla sfera, poi corretto sui bordi
  V=[sum(f(x*rad,y*rad) for x,y in P) for f in(lambda x,y:math.cos(y)*math.cos(x),lambda x,y:math.cos(y)*math.sin(x),lambda x,y:math.sin(y))]
  lon=math.atan2(V[1],V[0])/rad;lat=math.atan2(V[2],math.hypot(V[0],V[1]))/rad
  for _ in range(12):
    Q=[proietta((lon,lat,1,0),*p) for p in P]; x0,x1=min(q[0] for q in Q)-540,max(q[0] for q in Q)-540;y0,y1=min(q[1] for q in Q),max(q[1] for q in Q)
    lon+=(x0+x1)/2/rad/max(.2,math.cos(lat*rad))*.8;lat=max(-80,min(80,lat-(y0+y1)/2/rad*.8))
  R=min(780/max(x1-x0,1e-6),(300 if basso else 420)/max(y1-y0,1e-6),3600 if len(P)==1 else 7000)
  return [lon,lat,max(640,R*c.get('zoom',1)),CY+(110 if basso else 0)]
def vista(c):
  h=min(1,(540/c[2]));s=math.asin(h)/rad if h<1 else 90;cs=max(.15,math.cos(min(84,abs(c[1])+s*.6)*rad));su=math.asin(min(1,CY/c[2]))/rad;gi=math.asin(min(1,1310/c[2]))/rad
  return [max(-180,c[0]-s/cs-1),max(-88,c[1]-gi-1),min(180,c[0]+s/cs+1),min(88,c[1]+su+1)]
def spezza(W,dur):
  ch=[];c=[]
  for x in W:
    if c and len(' '.join(y['w'] for y in c+[x]))>19:
      mv=[]
      while len(c)>1 and c[-1]['n'] in STOP: mv.insert(0,c.pop())
      ch.append(c);c=mv
    c.append(x)
    if x['w'][-1] in '.,:;!?': ch.append(c);c=[]
  if c: ch.append(c)
  for i,y in enumerate(ch): y[0]['fine']=ch[i+1][0]['t'] if i+1<len(ch) else dur
  return ch
def main(g,out):
  G=json.load(open(g));VO=json.load(open(out+'/voce.json'));d=datetime.strptime(G['data']+' '+G.get('ora','8:30'),'%Y-%m-%d %H:%M').replace(tzinfo=ZoneInfo('Europe/Rome'))
  S=[dict(id='apertura',voce=G['apertura'])]+G['notizie']+[dict(id='chiusura',voce=G['chiusura'])];t=0;O=[];K=[];flags=[]
  for n in G['notizie']: flags+=[c for c in n.get('bandiere',[])[:2] if c not in flags]
  primo=inquadra(G['notizie'][0]['inquadrature'][0]);lo,la=primo[0],max(-35,min(45,primo[1]))
  for s in S:
    i=s['id'];lead={'apertura':1.2}.get(i,.45);R=VO['tempi'][i];tok=s['voce'].split();W=[];f=False
    for w,(a,b) in zip(tok,R):
      if '*' in w and not f: f=True;w=w.replace('*','',1)
      W.append(dict(t=round(a+lead,3),d=round(b,3),w=w.replace('*',''),n=nparola(w),f=f))
      if '*' in w: f=False
    dur=round(W[-1]['t']+W[-1]['d']+{'chiusura':1.9}.get(i,.7),3)
    def at(v,base=0):
      if v in(None,'inizio'): return base
      if v=='fine': return dur
      w,_,k=v.partition('#');return [x['t'] for x in W if x['n']==nparola(w)][int(k or 1)-1]
    o=dict(id=i,t0=round(t,3),dur=dur,lead=lead,ch=spezza(W,dur),flags=flags[:3])
    if 'titolo' in s:
      z=s['ora_locale'];h=d.astimezone(ZoneInfo(z['fuso']));o.update(tag=s['tag'].upper(),paese=s['paese'],ora=f"{z['nome']} {h.hour}:{h.minute:02d}",titolo=s['titolo'].replace("'",'’'),fonti=', '.join(dict.fromkeys(x['nome'] for x in s['fonti'])),flags=s.get('bandiere',[]),
        punti=[dict(nome=p['nome'],testo=p['testo'],t=at(p.get('quando'),.6)) for p in s['punti']])
      C=[]
      for k,c in enumerate(s['inquadrature']): C.append([0 if k==0 else max(.1,at(c['quando'])-.4),c])
      C.sort(key=lambda c:c[0]);td=[at(e.get('quando'),.5) for e in s.get('elementi',[]) if e['tipo']=='dato']
      C=[[a,inquadra(c,any(a<=x<(C[k+1][0] if k+1<len(C) else 1e9) for x in td))] for k,(a,c) in enumerate(C)]
      for k,(a,c) in enumerate(C): K.append([t+a,1.6 if k==0 else 1.3,*c])
      V=[vista(c) for _,c in C if c[2]>900];o['box']=[min(v[0] for v in V),min(v[1] for v in V),max(v[2] for v in V),max(v[3] for v in V)] if V else None
      EL=[];post={}
      for e in s.get('elementi',[]):
        e=dict(e);a=at(e.get('quando'),.5)+e.get('ritardo',0);pross=[c[0] for c in C if c[0]>a+.01];e['t']=round(a,3);e['f']=round(at(e['fino']) if e.get('fino') else (pross[0]+.15 if pross else dur),3)
        for k in('luogo','da','a'):
          if k in e: e[k]=[luogo(v) for v in(e[k] if isinstance(e[k],list) else [e[k]])];[l.pop('bbox',0) for l in e[k]]
        EL.append(e)
      # sistemazione automatica: etichette e simboli senza sovrapposizioni
      occ=[]
      def sov(r,a,b): return sum(max(0,min(r[2],q[2])-max(r[0],q[0]))*max(0,min(r[3],q[3])-max(r[1],q[1])) for q,x,y in occ if x<b and a<y)+4*(max(0,40-r[0])+max(0,r[2]-1040)+max(0,345-r[1])+max(0,r[3]-880))*50
      def cam(a): return [c for x,c in C if x<=a+.5][-1]
      for e in EL:
        if e['tipo']=='nota': occ.append(([90,796,990,872],e['t'],e['f']))
        if e['tipo']=='dato': occ.append(([110,365,970,550],e['t'],e['f']))
        for l in e.get('luogo',[]):
          x,y,_=proietta(cam(e['t']),l['lon'],l['lat']);r=60 if e['tipo'] in('simbolo','bandiera') else 16;occ.append(([x-r,y-r,x+r,y+r],e['t'],e['f']))
      for e in EL:
        if e['tipo']=='etichetta' and not e.get('lato'):
          l=e['luogo'][0];x,y,_=proietta(cam(e['t']),l['lon'],l['lat']);w=len(e.get('testo') or l['nome'])*18+34
          M={'r':[x+22,y-26,x+22+w,y+26],'l':[x-22-w,y-26,x-22,y+26],'u':[x-w/2,y-80,x+w/2,y-28],'d':[x-w/2,y+28,x+w/2,y+80]};e['lato']=min(M,key=lambda k:sov(M[k],e['t'],e['f']));occ.append((M[e['lato']],e['t'],e['f']))
      for e in EL:
        if e['tipo'] in('simbolo','numero') and not e.get('luogo'):
          M=[(905,460),(905,710),(175,460),(175,710),(905,585),(175,585)];P=min(M,key=lambda p:sov([p[0]-112,p[1]-112,p[0]+112,p[1]+112],e['t'],e['f']));e['xy']=P;occ.append(([P[0]-112,P[1]-112,P[0]+112,P[1]+112],e['t'],e['f']))
      o['elementi']=EL
    elif i=='apertura': K+=[[0,0,lo-32,la-3,560,1180],[.1,t+dur,lo,la,600,1180]]
    else: K.append([t-.3,2.4,lo-10,la,600,1180])
    O.append(o);t+=dur
  json.dump(dict(giorno=GI[d.weekday()],data=f'{d.day} {ME[d.month-1]} {d.year}',nome=G.get('nome','MATTINO IN MAPPA'),voce=VO['voce'],tot=round(t,3),scene=O,camera=K),open(out+'/regia.json','w'),ensure_ascii=False);print('DURATA',round(t,1))
if __name__=='__main__': main(*sys.argv[1:3])
