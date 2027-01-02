"""Controlla giornata.json prima di generare. Uso: python3 controlla.py giornata.json"""
import json,sys,os,re,difflib
from urllib.parse import urlparse
from comune import *
TIPI={'etichetta':['luogo'],'esplosione':['luogo'],'missili':['da','a'],'aerei':['da','a'],'rotta':['da','a'],'onde':['luogo'],'mirino':['luogo'],'bandiera':['paese','luogo'],'simbolo':['icona'],'numero':['valore','testo'],'dato':['valore','testo'],'nota':['testo']}
def parole(s): return [nparola(w) for w in s['voce'].replace('*','').split() if nparola(w)]
def controlla(G):
  E=[];A=[]
  for k in('data','apertura','chiusura','notizie'):
    if not G.get(k): E.append(f'manca "{k}"')
  if E: return E,A
  if not re.fullmatch(r'\d{4}-\d\d-\d\d',G['data']): E.append('data: usa AAAA-MM-GG')
  ids=[n.get('id') for n in G['notizie']]
  if len(set(ids))!=len(ids): E.append('id ripetuti')
  if not 3<=len(G['notizie'])<=6: A.append(f"{len(G['notizie'])} notizie: l'ideale è da 4 a 5")
  tot=0
  for n in G['notizie']:
    N=f"[{n.get('id')}] "; manca=[k for k in('id','tag','paese','ora_locale','titolo','voce','fonti','punti','inquadrature') if not n.get(k)]
    if manca: E.append(N+'mancano: '+', '.join(manca)); continue
    W=parole(n); tot+=len(W)
    if not re.fullmatch(r'[a-z0-9-]+',n['id']) or n['id'] in('apertura','chiusura'): E.append(N+'id: solo minuscole, cifre e trattini')
    if len(W)>45: A.append(N+f'voce di {len(W)} parole: meglio entro 40')
    if n['voce'].count('*')%2: E.append(N+'asterischi dispari nella voce')
    if re.search(r'[%€$&]|https?:',n['voce']): A.append(N+'voce: scrivi i simboli a parole (8 per cento)')
    if len(n['titolo'])>68: A.append(N+f"titolo di {len(n['titolo'])} caratteri: meglio entro 62")
    dom=set()
    for f in n['fonti']:
      u=urlparse(f.get('url','')); 
      if u.scheme!='https' or not u.netloc: E.append(N+f"fonte senza link https: {f.get('nome')}")
      dom.add(u.netloc.removeprefix('www.'))
    if len(dom)<2: E.append(N+'servono almeno due fonti di testate diverse')
    if len(n['punti'])!=3: E.append(N+'servono 3 punti')
    def q(o,k,dove):
      v=o.get(k)
      if v in(None,'inizio','fine'): return
      w,_,i=v.partition('#'); i=int(i or 1)
      if W.count(nparola(w))<i: E.append(N+f'{dove}: la parola "{v}" non è nella voce')
    def l(v,dove):
      try: luogo(v)
      except (ValueError,KeyError) as e: E.append(N+f'{dove}: {e}')
    def paese(c,dove):
      if c not in paesi()[1]: E.append(N+f'{dove}: codice Paese "{c}" sconosciuto (due lettere minuscole)')
    paese(n['paese'],'paese')
    for p in n['punti']:
      q(p,'quando','punti')
      if len(p['nome'])+len(p['testo'])>44: A.append(N+f"punto lungo: {p['nome']}: {p['testo']}")
    try: __import__('zoneinfo').ZoneInfo(n['ora_locale']['fuso'])
    except Exception: E.append(N+'ora_locale: {"nome":"Teheran","fuso":"Asia/Tehran"}')
    B=n.get('bandiere',[])
    if len(B)>3: E.append(N+'massimo 3 bandiere sulla mappa')
    for c in B: paese(c,'bandiere')
    for i,c in enumerate(n['inquadrature']):
      if i: q(c,'quando','inquadrature')
      for v in c.get('luoghi',[]) or E.append(N+'inquadratura senza luoghi') or []: l(v,'inquadrature')
    for e in n.get('elementi',[]):
      t=e.get('tipo')
      if t not in TIPI: E.append(N+f'elemento sconosciuto "{t}"; possibili: {", ".join(TIPI)}'); continue
      for k in TIPI[t]:
        if k not in e: E.append(N+f'{t}: manca "{k}"')
      q(e,'quando',t); q(e,'fino',t)
      for k in('luogo','da','a'):
        for v in(e[k] if isinstance(e.get(k),list) else [e[k]] if k in e else []): l(v,t)
      if t=='bandiera' and 'paese' in e: paese(e['paese'],t)
      if e.get('icona') and not os.path.exists(f"{QUI}/node_modules/@tabler/icons/icons/outline/{e['icona']}.svg"):
        L=[x[:-4] for x in os.listdir(QUI+'/node_modules/@tabler/icons/icons/outline')]
        E.append(N+f'icona "{e["icona"]}" inesistente. Simili: {", ".join(difflib.get_close_matches(e["icona"],L,6) or [x for x in L if e["icona"].split("-")[0] in x][:6])}')
  if tot>190: A.append(f'{tot} parole in tutto: il video supera circa 95 secondi')
  return E,A
if __name__=='__main__':
  E,A=controlla(json.load(open(sys.argv[1])))
  for a in A: print('AVVISO',a)
  for e in E: print('ERRORE',e)
  print('ERRORI:',len(E)); sys.exit(bool(E))
