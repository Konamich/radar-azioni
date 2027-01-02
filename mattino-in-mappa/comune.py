"""Luoghi, Paesi e utilità condivise."""
import json,os,re,unicodedata,difflib
from functools import lru_cache
QUI=os.path.dirname(os.path.abspath(__file__))
def piano(s): return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).strip()
def nparola(s): return re.sub(r"[^\w]","",s.lower())
# nomi italiani -> nome in Natural Earth (città)
ALIAS={k:v for k,v in (r.split('=') for r in """roma=Rome;milano=Milan;napoli=Naples;torino=Turin;firenze=Florence;venezia=Venice;genova=Genoa;parigi=Paris;londra=London;berlino=Berlin;monaco di baviera=Munich;francoforte=Frankfurt;bruxelles=Brussels;ginevra=Geneva;zurigo=Zurich;lisbona=Lisbon;atene=Athens;mosca=Moscow;san pietroburgo=St. Petersburg;kiev=Kyiv;kyiv=Kyiv;odessa=Odesa;leopoli=Lviv;kharkiv=Kharkiv;varsavia=Warsaw;praga=Prague;bucarest=Bucharest;belgrado=Belgrade;copenaghen=København;stoccolma=Stockholm;edimburgo=Edinburgh;dublino=Dublin;siviglia=Seville;barcellona=Barcelona;marsiglia=Marseille;lione=Lyon;nizza=Nice;strasburgo=Strasbourg;colonia=Cologne;amburgo=Hamburg;l aia=The Hague;anversa=Antwerpen;lussemburgo=Luxembourg;cracovia=Kraków;salisburgo=Salzburg;teheran=Tehran;isfahan=Esfahan;mashhad=Mashhad;qom=Qom;gerusalemme=Jerusalem;tel aviv=Tel Aviv-Yafo;haifa=Haifa;damasco=Damascus;aleppo=Aleppo;beirut=Beirut;il cairo=Cairo;cairo=Cairo;alessandria d egitto=Alexandria;tripoli=Tripoli;bengasi=Benghazi;tunisi=Tunis;algeri=Algiers;riad=Riyadh;gedda=Jeddah;la mecca=Makkah;dubai=Dubai;abu dhabi=Abu Dhabi;doha=Doha;mascate=Muscat;sanaa=Sanaa;kuwait city=Kuwait City;baghdad=Baghdad;amman=Amman;istanbul=Istanbul;ankara=Ankara;pechino=Beijing;shanghai=Shanghai;hong kong=Hong Kong;tokyo=Tokyo;seul=Seoul;pyongyang=Pyongyang;taipei=Taipei;nuova delhi=New Delhi;mumbai=Mumbai;islamabad=Islamabad;kabul=Kabul;giacarta=Jakarta;manila=Manila;singapore=Singapore;washington=Washington, D.C.;new york=New York;los angeles=Los Angeles;san francisco=San Francisco;filadelfia=Philadelphia;citta del messico=Mexico City;l avana=Havana;avana=Havana;caracas=Caracas;bogota=Bogota;brasilia=Brasilia;san paolo=Sao Paulo;rio de janeiro=Rio de Janeiro;buenos aires=Buenos Aires;santiago del cile=Santiago;citta del vaticano=Vatican City;khartum=Khartoum;addis abeba=Addis Ababa;mogadiscio=Mogadishu;citta del capo=Cape Town;johannesburg=Johannesburg;adelaide=Adelaide;sydney=Sydney""".split(';'))}
# luoghi che non sono città (lon, lat)
SPECIALI={'isfahan':(51.67,32.65),'odessa':(30.72,46.48),'bengasi':(20.07,32.12),'stretto di hormuz':(56.5,26.55),'canale di suez':(32.35,30.6),'mar rosso':(38.5,20.5),'bab el mandeb':(43.35,12.6),'golfo persico':(51.5,27),'golfo di oman':(58.5,24.8),'stretto di taiwan':(119.5,24.3),'mar cinese meridionale':(114,14),'mar nero':(34,43.2),'striscia di gaza':(34.4,31.42),'gaza':(34.46,31.5),'rafah':(34.25,31.29),'cisgiordania':(35.25,32),'crimea':(34.2,45.2),'donbass':(38,48.3),'kursk':(36.19,51.73),'zaporizhzhia':(35.14,47.84),'fordow':(50.99,34.88),'kharg':(50.32,29.24),'canale di panama':(-79.7,9.1),'groenlandia':(-42,70),'kashmir':(75.5,34.3),'puglia':(16.6,41),'sicilia':(14.1,37.6),'sardegna':(9,40.1),'pompei':(14.5,40.75),'monza':(9.27,45.58),'bce':(8.7,50.11),'wall street':(-74.01,40.71),'stretto di messina':(15.63,38.2),'lampedusa':(12.6,35.5),'maranello':(10.87,44.53),'bologna':(11.34,44.49),'bari':(16.87,41.12),'palermo':(13.36,38.12),'catania':(15.09,37.5),'verona':(10.99,45.44),'bergamo':(9.67,45.7),'lecce':(18.17,40.35),'parma':(10.33,44.8),'udine':(13.24,46.06),'como':(9.09,45.81),'cagliari':(9.11,39.22),'terranova':(-56,48.5)}
@lru_cache(None)
def paesi():
  F=json.load(open(QUI+'/geo/ita.geojson'))['features']; d={}
  for f in F:
    p=f['properties']; c=p.get('ISO_A2_EH') or p.get('ISO_A2') or ''
    if len(c)==2 and c!='-9': d.setdefault(c.lower(),f)
  return F,d
@lru_cache(None)
def nomi_paesi():
  d={}
  for c,f in paesi()[1].items():
    for k in('NAME_IT','NAME','ADMIN'): 
      if f['properties'].get(k): d.setdefault(piano(f['properties'][k]),c)
  d.update({'usa':'us','stati uniti':'us','regno unito':'gb','gran bretagna':'gb','olanda':'nl','emirati':'ae','emirati arabi uniti':'ae','corea del nord':'kp','corea del sud':'kr','palestina':'ps','cina':'cn','repubblica ceca':'cz','birmania':'mm'}); return d
@lru_cache(None)
def citta():
  d={}
  for f in json.load(open(QUI+'/geo/luoghi.geojson'))['features']:
    p=f['properties']
    for n in{p['name'],p['nameascii']}:
      k=piano(n)
      if k not in d or d[k][2]<p['pop_max']: d[k]=(p['longitude'],p['latitude'],p['pop_max'])
  return d
@lru_cache(None)
def poligoni(cod):
  """Terraferma principale del Paese: il poligono più grande e quelli vicini (niente Alaska o territori d'oltremare)."""
  g=paesi()[1][cod]['geometry']; P=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
  def bb(p): X=[c[0] for c in p[0]];Y=[c[1] for c in p[0]]; return min(X),min(Y),max(X),max(Y)
  def area(p): r=p[0]; return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:])))
  P=sorted(P,key=area,reverse=True); m=bb(P[0]); ok=[]
  for p in P:
    b=bb(p); x,y=(b[0]+b[2])/2,(b[1]+b[3])/2; d=6
    if m[0]-d<x<m[2]+d and m[1]-d<y<m[3]+d: ok.append(p)
  B=[bb(p) for p in ok]; return ok,(min(b[0] for b in B),min(b[1] for b in B),max(b[2] for b in B),max(b[3] for b in B))
def luogo(v):
  """-> dict(nome,lon,lat,paese?,bbox?). v: nome italiano oppure {"nome","lon","lat"}."""
  if isinstance(v,dict): return dict(nome=v['nome'],lon=float(v['lon']),lat=float(v['lat']))
  k=piano(v)
  if k in SPECIALI: a=SPECIALI[k]; return dict(nome=v,lon=a[0],lat=a[1])
  if k in nomi_paesi():
    c=nomi_paesi()[k]; b=poligoni(c)[1]; return dict(nome=v,lon=(b[0]+b[2])/2,lat=(b[1]+b[3])/2,paese=c,bbox=b)
  q=citta().get(piano(ALIAS.get(k,v)))
  if q: return dict(nome=v,lon=q[0],lat=q[1])
  s=difflib.get_close_matches(k,[*SPECIALI,*ALIAS,*nomi_paesi(),*citta()],4)
  raise ValueError(f'luogo sconosciuto "{v}". Simili: {", ".join(s) or "nessuno"}. Oppure usa {{"nome":"...","lon":..,"lat":..}}')
