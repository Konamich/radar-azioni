const W=1080,H=1920,c=document.getElementById('c'),x=c.getContext('2d'),AM='#FFB238',CO='#FF5A48',INK='#0B1228';
const g=document.createElement('canvas');g.width=W;g.height=H;const gl=g.getContext('webgl',{preserveDrawingBuffer:true});
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ez=v=>{v=cl(v);return v*v*(3-2*v)},eo=v=>1-Math.pow(1-cl(v),3),bk=v=>{v=cl(v);const k=1.5;return 1+(k+1)*Math.pow(v-1,3)+k*Math.pow(v-1,2)},rad=Math.PI/180;
let D,I={},U={},cam;
const FS=`precision highp float;uniform vec3 C;uniform float cy,k;uniform sampler2D w,z0,z1,f0,f1,f2,f3,f4,f5;uniform vec4 q0,q1,b0,b1,b2,b3,b4,b5;uniform vec3 al,ap;
vec3 fl(vec3 c,sampler2D s,vec4 b,float a,vec2 q){vec2 u=(q-b.xy)/(b.zw-b.xy);if(a<=0.||u.x<0.||u.y<0.||u.x>1.||u.y>1.)return c;vec4 t=texture2D(s,vec2(u.x,1.-u.y));return mix(c,t.rgb,t.a*a);}
float mk(vec4 b,vec2 q){vec2 u=(q-b.xy)/(b.zw-b.xy);float e=min(min(u.x,1.-u.x),min(u.y,1.-u.y));return b.z>b.x?smoothstep(0.,.03,e):0.;}
vec3 dz(sampler2D s,vec4 b,vec2 q){vec2 u=(q-b.xy)/(b.zw-b.xy);return texture2D(s,vec2(u.x,1.-u.y)).rgb;}
void main(){vec2 p=vec2(gl_FragCoord.x-540.,gl_FragCoord.y-(1920.-cy))/C.z;float r=length(p);vec3 bg=vec3(.018,.03,.075);
float e=(r-1.)*C.z/620.;vec3 glow=vec3(.25,.55,1.)*exp(-max(e,0.)*16.)*.85;
if(r>=1.){gl_FragColor=vec4(bg+glow,1.);return;}
float zz=sqrt(1.-r*r),la0=C.y,lo0=C.x;float la=asin(clamp(zz*sin(la0)+p.y*cos(la0),-1.,1.));float lo=lo0+atan(p.x,zz*cos(la0)-p.y*sin(la0));
vec2 q=vec2(lo,la)/0.017453292;q.x=mod(q.x+180.,360.)-180.;
vec3 c=texture2D(w,vec2((q.x+180.)/360.,(90.-q.y)/180.)).rgb;
float m0=mk(q0,q),m1=mk(q1,q);if(m0>0.)c=mix(c,dz(z0,q0,q),m0*(1.-k*(1.-m1)));if(m1>0.)c=mix(c,dz(z1,q1,q),m1*k);
c=fl(c,f3,b3,ap.x,q);c=fl(c,f4,b4,ap.y,q);c=fl(c,f5,b5,ap.z,q);c=fl(c,f0,b0,al.x,q);c=fl(c,f1,b1,al.y,q);c=fl(c,f2,b2,al.z,q);
float rim=pow(1.-zz,2.2);c=c*(1.-.55*rim)+vec3(.2,.5,1.)*rim*.75;c*=.9+.16*clamp(dot(normalize(vec3(p,zz)),normalize(vec3(-.4,.5,.8))),0.,1.);
gl_FragColor=vec4(mix(c,bg+glow,smoothstep(1.-1.5/C.z,1.,r)),1.);}`;
function sh(t,s){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(o);return o}
const img=u=>new Promise((r,j)=>{const i=new Image;i.onload=()=>r(i);i.onerror=j;i.src=u});
function tex(i,im){const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);for(const[a,b]of[[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,a,b);return t}
let FB,FT={},ZT={},K=[],O='lavoro';const NO=[0,0,0,0];
const ico=async n=>{const s=(await(await fetch(`node_modules/@tabler/icons/icons/outline/${n}.svg`)).text()).replace(/width="24"/,'width="192"').replace(/height="24"/,'height="192"').replace(/currentColor/g,'#F2F5FC').replace(/stroke-width="2"/,'stroke-width="1.9"');return img('data:image/svg+xml;utf8,'+encodeURIComponent(s))};
async function init(out){O=out;D=await(await fetch(O+'/regia.json')).json();FB=await(await fetch(O+'/bandiere.json')).json();K=D.camera;
 const P=gl.createProgram();gl.attachShader(P,sh(gl.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'));gl.attachShader(P,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS))throw gl.getProgramInfoLog(P);gl.useProgram(P);
 gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const la=gl.getAttribLocation(P,'a');gl.enableVertexAttribArray(la);gl.vertexAttribPointer(la,2,gl.FLOAT,false,0,0);
 ['w','z0','z1','f0','f1','f2','f3','f4','f5'].forEach((n,i)=>gl.uniform1i(gl.getUniformLocation(P,n),i));
 for(const n of['C','cy','k','q0','q1','b0','b1','b2','b3','b4','b5','al','ap'])U[n]=gl.getUniformLocation(P,n);
 tex(0,await img('geo/mondo.jpg'));const nero=tex(9,new ImageData(1,1));ZT._=nero;
 for(const s of D.scene){if(s.box)ZT[s.id]=tex(9,await img(`${O}/zona-${s.id}.jpg`));if(s.paese)I[s.paese]??=await img(`node_modules/flag-icons/flags/4x3/${s.paese}.svg`);
  for(const e of s.elementi||[]){if(e.icona)I['i:'+e.icona]??=await ico(e.icona);if(e.tipo=='bandiera')I['q:'+e.paese]??=await img(`node_modules/flag-icons/flags/1x1/${e.paese}.svg`)}}
 for(const k in FB)FT[k]=tex(9,await img(`${O}/f_${k}.png`));
 await Promise.all(['600 20px A','800 20px A','900 20px A','800 20px S'].map(f=>document.fonts.load(f,'aàè')));return D.tot}
function camAt(t){let v=[...K[0].slice(2)];for(const k of K){if(t<k[0])break;const p=ez((t-k[0])/(k[1]||.01)),dl=((k[2]-v[0]+540)%360)-180;v=v.map((a,i)=>i==0?a+dl*p:i==2?Math.exp(Math.log(a)*(1-p)+Math.log(k[4])*p):a+(k[2+i]-a)*p)}
 v[0]+=Math.sin(t*.35)*6/v[2]*8;return v}
function pj(lon,lat){const[l0,p0,R,cy]=cam,l=(lon-l0)*rad,p=lat*rad,q=p0*rad;return[540+R*Math.cos(p)*Math.sin(l),cy-R*(Math.cos(q)*Math.sin(p)-Math.sin(q)*Math.cos(p)*Math.cos(l)),Math.sin(q)*Math.sin(p)+Math.cos(q)*Math.cos(p)*Math.cos(l)>0]}
function rr(a,b,w,h,r,f){x.beginPath();x.roundRect(a,b,w,h,r);if(f){x.fillStyle=f;x.fill()}}
function tx(s,a,b,f,col,al='left'){x.font=f;x.fillStyle=col;x.textAlign=al;x.textBaseline='alphabetic';x.fillText(s,a,b)}
function pill(s,lon,lat,a,o={}){if(a<=0)return;const[X,Y]=pj(lon,lat);x.save();x.globalAlpha=cl(a);x.font='800 31px A';const w=x.measureText(s).width+34,s2=o.side||'r',px=s2=='r'?X+22:s2=='l'?X-22-w:X-w/2,py=s2=='u'?Y-80:s2=='d'?Y+26:Y-26,k=.8+.2*bk(a);
 x.beginPath();x.arc(X,Y,8,0,7);x.fillStyle=o.col||'#fff';x.fill();x.lineWidth=4;x.strokeStyle=INK;x.stroke();
 x.translate(px+w/2,py+26);x.scale(k,k);x.shadowColor='#0009';x.shadowBlur=14;rr(-w/2,-26,w,52,12,INK+'ee');x.shadowBlur=0;tx(s,0,11,'800 31px A',o.tc||'#fff','center');x.restore()}
function boom(lon,lat,t,o=1){if(t<0)return;const[X,Y]=pj(lon,lat);x.save();
 const f=Math.exp(-t*2.2)+.5*(1+.25*Math.sin(t*9+lon*5)),r=70*o*(.5+eo(t*3)*.6)*(1+.3*Math.exp(-t*3));let S=x.createRadialGradient(X,Y,0,X,Y,r*1.25);S.addColorStop(0,'rgba(45,15,5,.75)');S.addColorStop(.5,'rgba(60,20,8,.4)');S.addColorStop(1,'rgba(60,20,8,0)');x.fillStyle=S;x.beginPath();x.arc(X,Y,r*1.25,0,7);x.fill();const G=x.createRadialGradient(X,Y,0,X,Y,r);G.addColorStop(0,`rgba(255,240,200,${cl(f*1.7)})`);G.addColorStop(.3,`rgba(255,150,50,${cl(f*1.6)})`);G.addColorStop(1,'rgba(255,60,20,0)');x.fillStyle=G;x.beginPath();x.arc(X,Y,r,0,7);x.fill();
 x.globalCompositeOperation='source-over';for(let i=0;i<2;i++){const q=(t-i*.35)/1.1;if(q>0&&q<1){x.beginPath();x.arc(X,Y,20+110*o*eo(q),0,7);x.lineWidth=6*(1-q);x.strokeStyle=`rgba(255,120,70,${1-q})`;x.stroke()}}x.restore()}
function arcP(a,b,h,p){const[A,B]=pj(...a),[C2,E]=pj(...b),d=Math.hypot(C2-A,E-B),mx=(A+C2)/2,my=(B+E)/2-d*h,q=1-p;return[q*q*A+2*q*p*mx+p*p*C2,q*q*B+2*q*p*my+p*p*E]}
function missile(a,b,h,t,dur,stop=1){const p=cl(t/dur)*stop;if(t<=0)return;const fade=t>dur?cl(1-(t-dur)/.6):1;if(fade<=0)return;x.save();x.lineCap='round';const n=36,p0=Math.max(0,p-.55);
 for(let i=0;i<n;i++){const u=p0+(p-p0)*i/n,v=p0+(p-p0)*(i+1)/n,m=arcP(a,b,h,u),k=arcP(a,b,h,v);x.beginPath();x.moveTo(...m);x.lineTo(...k);x.lineWidth=2+7*i/n;x.strokeStyle=`rgba(255,${190+50*i/n|0},${120+100*i/n|0},${fade*.9*i/n})`;x.stroke()}
 if(t<dur){const m=arcP(a,b,h,p),k=arcP(a,b,h,Math.max(0,p-.02));x.translate(...m);x.rotate(Math.atan2(m[1]-k[1],m[0]-k[0]));x.shadowColor='#ffb060';x.shadowBlur=22;x.fillStyle='#fff';x.beginPath();x.moveTo(20,0);x.lineTo(6,-7);x.lineTo(-16,-7);x.lineTo(-16,7);x.lineTo(6,7);x.fill()}x.restore()}
function plane(a,b,h,p,s=1){if(p<=0||p>=1)return;const m=arcP(a,b,h,p),k=arcP(a,b,h,p-.01);x.save();x.globalAlpha*=cl(Math.min(p,1-p)*8);x.translate(...m);x.rotate(Math.atan2(m[1]-k[1],m[0]-k[0]));x.scale(s,s);x.shadowColor='#000a';x.shadowBlur=12;x.shadowOffsetY=14;x.fillStyle='#F4F6FA';x.beginPath();
 for(const[i,q]of[[40,0],[26,-5],[8,-6],[-12,-36],[-22,-36],[-10,-6],[-26,-5],[-36,-16],[-42,-16],[-36,0],[-42,16],[-36,16],[-26,5],[-10,6],[-22,36],[-12,36],[8,6],[26,5]])x.lineTo(i,q);x.fill();x.restore()}
function badge(X,Y,r,a,col,fn){if(a<=0)return;x.save();x.translate(X,Y);const k=bk(a);x.scale(k,k);x.globalAlpha=cl(a*2);x.shadowColor='#000a';x.shadowBlur=24;x.beginPath();x.arc(0,0,r,0,7);x.fillStyle=INK;x.fill();x.shadowBlur=0;x.lineWidth=7;x.strokeStyle=col;x.stroke();fn(r);x.restore()}
let T=0;
function note(s,a){if(a<=0)return;x.save();x.globalAlpha=cl(a);x.font='800 36px A';const w=x.measureText(s).width+48;rr(540-w/2,806+20*(1-eo(a)),w,62,14,INK+'f0');x.fillStyle=AM;x.fillRect(540-w/2,820+20*(1-eo(a)),7,34);tx(s,540,850+20*(1-eo(a)),'800 36px A','#fff','center');x.restore()}
function captions(s,t,Y){const ch=s.ch.find(q=>t>=q[0].t-.06&&t<q[0].fine-.06);if(!ch)return;x.font='900 82px A';const sp=22,ws=ch.map(w=>x.measureText(w.w).width);let tw=ws.reduce((a,b)=>a+b,0)+sp*(ch.length-1),k=Math.min(1,980/tw),X=540-tw*k/2;
 ch.forEach((w,i)=>{const a=eo((t-w.t+.06)/.16);x.save();x.translate(X+ws[i]*k/2,Y+14*(1-a));x.scale(k*(.92+.08*a),k*(.92+.08*a));x.globalAlpha=.28+.72*a;x.shadowColor='#000c';x.shadowBlur=20;x.shadowOffsetY=4;x.lineJoin='round';x.font='900 82px A';x.textAlign='center';x.lineWidth=10;x.strokeStyle='#060b1caa';x.strokeText(w.w,0,0);x.shadowBlur=0;x.fillStyle=w.f&&a>.3?AM:'#fff';x.fillText(w.w,0,0);x.restore();X+=(ws[i]+sp)*k})}
function wrap(s,f,m){x.font=f;const o=[];let l='';for(const w of s.split(' ')){if(x.measureText(l+' '+w).width>m&&l){o.push(l);l=w}else l=l?l+' '+w:w}o.push(l);return o}
function fit(s,f,z,m){while(x.font=f(z),x.measureText(s).width>m&&z>16)z-=1;return f(z)}
const CX=40,CW=850,CYY=912;
function card(s,t,out){const a=eo((t-.05)/.5)*(1-ez(out)),dy=70*(1-a);if(a<=0)return;x.save();x.globalAlpha=a;x.translate(0,dy);const X=CX,w=CW,Y=CYY;
 x.shadowColor='#000b';x.shadowBlur=40;x.shadowOffsetY=12;rr(X,Y,w,296,24,'#FFF8EC');x.shadowBlur=0;x.shadowOffsetY=0;x.beginPath();x.roundRect(X,Y,w,64,[24,24,0,0]);x.fillStyle=INK;x.fill();
 x.save();x.beginPath();x.roundRect(X+24,Y+17,40,30,5);x.clip();x.drawImage(I[s.paese],X+24,Y+17,40,30);x.restore();tx(s.tag,X+80,Y+43,fit(s.tag,z=>`900 ${z}px A`,30,420),AM);tx(s.ora,X+w-26,Y+43,'600 28px A','#DCE3F5','right');
 let z=54,L;const F=()=>`800 ${z}px S`;while((L=wrap(s.titolo,F(),w-64)).length>2&&z>34)z-=2;for(let m=w-80;L.length==2&&m>400;m-=20){const q=wrap(s.titolo,F(),m);if(q.length>2)break;L=q}
 x.font=F();const tot=L.reduce((q,l)=>q+x.measureText(l).width,0);let pr=cl((t-.6)/(s.dur-2.2))*tot;
 L.forEach((l,i)=>{x.font=F();const lw=x.measureText(l).width,y=Y+(L.length==1?166:132)+i*64;const p=cl(pr,0,lw);pr-=p;if(p>0)rr(X+26,y-z*.84,p+12,z*1.09,8,'#FFCB6B');tx(l,X+32,y,F(),'#141B30')});
 const fo='Fonti: '+s.fonti;tx(fo,X+32,Y+268,fit(fo,z=>`600 ${z}px A`,28,w-64),'#5A627A');
 rr(X,Y+312,w,206,24,'#0B1228ea');x.strokeStyle='#ffffff1f';x.lineWidth=2;x.stroke();
 s.punti.forEach((p,i)=>{const o=eo((t-p.t)/.35),y=Y+367+i*59;x.save();x.globalAlpha=a*(.3+.7*o);x.translate(X+48,y-11);const k=1+.25*Math.sin(Math.PI*cl((t-p.t)/.4));x.scale(k,k);x.beginPath();x.arc(0,0,21,0,7);x.fillStyle=o>.05?AM:'#4b5575';x.fill();tx(i+1,0,10,'900 28px A',INK,'center');x.restore();
  x.save();x.globalAlpha=a*(.34+.66*o);let zz=34;const W2=()=>{x.font=`800 ${zz}px A`;const q=x.measureText(p.nome+': ').width;x.font=`600 ${zz}px A`;return[q,q+x.measureText(p.testo).width]};while(W2()[1]>w-116&&zz>20)zz--;tx(p.nome+':',X+84,y,`800 ${zz}px A`,'#fff');tx(p.testo,X+86+W2()[0],y,`600 ${zz}px A`,'#D5DCEE');x.restore()});
 x.restore()}
function sun(X,Y,r){x.save();x.fillStyle=AM;x.beginPath();x.arc(X,Y,r,Math.PI,0);x.fill();x.strokeStyle=AM;x.lineCap='round';x.lineWidth=r*.2;for(const a of[-2.75,-2.16,-1.57,-.98,-.39]){x.beginPath();x.moveTo(X+r*1.35*Math.cos(a),Y+r*1.35*Math.sin(a));x.lineTo(X+r*1.75*Math.cos(a),Y+r*1.75*Math.sin(a));x.stroke()}x.fillRect(X-r*1.8,Y+r*.2,r*3.6,r*.2);x.restore()}
const TIN={rosso:CO,ambra:AM,bianco:'#FFFFFF',azzurro:'#6FB7FF',verde:'#4FD08A'};
function icona(n,r,s){const q=r*1.16;x.drawImage(I['i:'+n],-q/2,-q/2,q,q);if(s){tx(s,r*.56,-r*.3,`900 ${r*.62}px A`,AM,'center')}}
function numero(e,r,c){tx(e.valore,0,r*.16,fit(e.valore,z=>`900 ${z}px A`,r*.8,r*1.65),'#fff','center');tx(e.testo,0,r*.54,fit(e.testo,z=>`800 ${z}px A`,r*.25,r*1.45),c,'center')}
function rotta(a,b,t,c){const p=ez(t/1.3);if(p<=0)return;x.save();x.beginPath();for(let i=0;i<=60;i++){const m=arcP(a,b,.2,p*i/60);i?x.lineTo(...m):x.moveTo(...m)}x.setLineDash([16,12]);x.lineWidth=6;x.strokeStyle='#060b1c88';x.stroke();x.lineWidth=5;x.strokeStyle=c;x.lineDashOffset=-t*30;x.stroke();x.restore()}
const PO={etichetta:5,nota:8,dato:7,numero:7,simbolo:6,bandiera:4,esplosione:1,onde:0,mirino:3,missili:2,aerei:2,rotta:0};
function scene(s,t){for(const e of[...s.elementi].sort((a,b)=>PO[a.tipo]-PO[b.tipo])){const u=t-e.t,q=1-ez((t-e.f)/.35);if(u<-.05||q<=0)continue;const c=TIN[e.colore],g=l=>[l.lon,l.lat];x.save();x.globalAlpha=q;
 // le funzioni base reimpostano l'opacità: l'uscita passa dal valore "a"
 const a=(d=.3)=>cl(u/d)*q,L=e.luogo||[];
 if(e.tipo=='etichetta')for(const l of L)pill(e.testo||l.nome,...g(l),a(),{side:e.lato,col:c||'#fff'});
 if(e.tipo=='esplosione')L.forEach((l,i)=>boom(...g(l),u-i*.18,e.forza||1));
 if(e.tipo=='missili'){const n=Math.max(e.quanti||3,e.a.length);for(let i=0;i<n;i++){const A=g(e.da[i%e.da.length]),B=g(e.a[i%e.a.length]),j=(i-(n-1)/2)*.7*(e.da.length>1?0:1);missile([A[0]+j,A[1]-j*.6],B,.24+.05*(i%3),u-i*.24,e.durata||1.25)}}
 if(e.tipo=='aerei'){const n=e.quanti||3;for(let i=0;i<n;i++){const A=g(e.da[i%e.da.length]),B=g(e.a[i%e.a.length]);plane(A,[B[0]+i*.6,B[1]-i*.7],.12,(u-i*.3)/(e.durata||2.8),1)}}
 if(e.tipo=='rotta')for(const A of e.da)for(const B of e.a)rotta(g(A),g(B),u,c||AM);
 if(e.tipo=='onde')for(const l of L){const[X,Y]=pj(...g(l));for(let i=0;i<4;i++){const w=(u*.7+i/4)%1;if(w>u*.7)continue;x.globalAlpha=(1-w)*q*.9;x.beginPath();x.arc(X,Y,20+230*w,0,7);x.lineWidth=6;x.strokeStyle=c||CO;x.stroke()}}
 if(e.tipo=='mirino')for(const l of L){const[X,Y]=pj(...g(l));x.strokeStyle=c||CO;x.lineWidth=6;x.translate(X,Y);const k=1.9-.6*eo(u/.3);x.scale(k,k);x.rotate(t*.4);for(let j=0;j<4;j++){x.beginPath();x.arc(0,0,62,j*Math.PI/2+.25,j*Math.PI/2+1.3);x.stroke()}x.rotate(-t*.4);x.scale(1/k,1/k);x.translate(-X,-Y)}
 if(e.tipo=='bandiera')for(const l of L){const[X,Y]=pj(...g(l));badge(X,Y,48,a(.35),'#fff',r=>{x.save();x.beginPath();x.arc(0,0,r-3,0,7);x.clip();x.drawImage(I['q:'+e.paese],-r,-r,2*r,2*r);x.restore()})}
 if(e.tipo=='simbolo'){if(L.length)for(const l of L){const[X,Y]=pj(...g(l));badge(X,Y,54,a(.35),c||CO,r=>icona(e.icona,r,e.segno))}else badge(...e.xy,98,a(.35),c||AM,r=>icona(e.icona,r,e.segno))}
 if(e.tipo=='numero')badge(...e.xy,104,a(.35),c||AM,r=>numero(e,r,c||AM));
 if(e.tipo=='dato'){const X0=e.icona?335:190;x.globalAlpha=a();rr(X0,378,960-X0,166,24,INK+'f0');if(e.icona)badge(215,461,90,a(.35),c||AM,r=>icona(e.icona,r));x.globalAlpha=a();const va=e.andamento&&e.andamento!='no',mx=va?(960-X0)*.5:960-X0-64;const f=fit(e.valore,z=>`900 ${z}px A`,va?104:92,mx);tx(e.valore,X0+32,va?497:462,f,c||AM);const wv=x.measureText(e.valore).width,tX=X0+32+wv+34,tw=928-tX;
  if(va){tx(e.testo,tX,432,fit(e.testo,z=>`800 ${z}px A`,31,tw),'#fff');const V=[0,.12,.06,.3,.24,.55,.5,.95],E=eo(u/1.3);x.lineWidth=8;x.lineJoin=x.lineCap='round';x.strokeStyle=c||AM;x.beginPath();V.forEach((y,i)=>{if(i/7<=E)x.lineTo(tX+4+i*(tw-8)/7,e.andamento=='giu'?458+y*56:516-y*56)});x.stroke()}else tx(e.testo,X0+32,518,fit(e.testo,z=>`800 ${z}px A`,34,960-X0-64),'#fff')}
 if(e.tipo=='nota')note(e.testo,a());
 x.restore()}}
let stars=[];for(let i=0;i<170;i++)stars.push([(i*7919)%1080,(i*104729)%1920,.6+(i%5)*.35,i]);
function texs(n,t,u,b){gl.activeTexture(gl.TEXTURE0+n);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform4f(U[u],...b)}
function draw(tt){T=tt;const si=D.scene.findLastIndex(q=>tt>=q.t0),s=D.scene[Math.max(0,si)],pr=D.scene[si-1],t=tt-s.t0;cam=camAt(tt);
 const k=pr?ez(t/.8):1;texs(1,ZT[pr?.id]||ZT._,'q0',pr?.box||NO);texs(2,ZT[s.id]||ZT._,'q1',s.box||NO);gl.uniform1f(U.k,k);const al=[0,0,0],ap=[0,0,0];
 for(let i=0;i<3;i++){const c=s.flags[i],p=pr?.flags[i];texs(3+i,FT[c]||ZT._,'b'+i,FB[c]||NO);texs(6+i,FT[p]||ZT._,'b'+(3+i),FB[p]||NO);if(c)al[i]=pr?.flags.includes(c)?1:k;if(p&&!s.flags.includes(p))ap[i]=1-k}
 gl.uniform3f(U.al,...al);gl.uniform3f(U.ap,...ap);gl.uniform3f(U.C,cam[0]*rad,cam[1]*rad,cam[2]);gl.uniform1f(U.cy,cam[3]);gl.drawArrays(gl.TRIANGLES,0,3);
 x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.drawImage(g,0,0);
 if(cam[2]<1000)for(const[a,b,r,i]of stars)if(Math.hypot(a-540,b-cam[3])>cam[2]*1.06){x.globalAlpha=.25+.35*Math.abs(Math.sin(tt*.8+i));x.fillStyle='#dfe8ff';x.beginPath();x.arc(a,b,r,0,7);x.fill()}x.globalAlpha=1;
 const main=!!s.tag;let G=x.createLinearGradient(0,0,0,430);G.addColorStop(0,'#050a1cf0');G.addColorStop(.65,'#050a1c99');G.addColorStop(1,'#050a1c00');x.fillStyle=G;x.fillRect(0,0,W,430);
 G=x.createLinearGradient(0,860,0,H);G.addColorStop(0,'#050a1c00');G.addColorStop(.5,main?'#050a1ca0':'#050a1c20');G.addColorStop(1,'#050a1cf0');x.fillStyle=G;x.fillRect(0,860,W,H-860);
 const N=D.nome.split(' '),n1=N[0],n2=N.slice(1).join(' ');
 if(main){scene(s,t);sun(84,166,20);tx(D.nome,136,174,'900 32px A','#fff');tx(D.data,1026,174,'600 30px A','#C9D3EC','right');captions(s,t,302);card(s,t,(t-(s.dur-.35))/.35);
 }else{const ap=s.id=='apertura',a=ap?1-ez((t-(s.dur-.5))/.5):eo((t-.3)/.8),e=ap?eo(t/.9):1;x.save();x.globalAlpha=a*e;sun(540,290-20*e,62);tx(n1,540,450,fit(n1,z=>`900 ${z}px A`,132,960),'#fff','center');tx(n2,540,568,fit(n2,z=>`900 ${z}px A`,132,960),AM,'center');
  x.fillStyle=AM;x.fillRect(540-230*e,606,460*e,7);tx(`${D.giorno} ${D.data}`,540,672,'800 44px A','#fff','center');x.restore();captions(s,t,1400)}
 const M=D.scene.filter(q=>q.tag),n=M.length,w=(CW-12*(n-1))/n;if(main){M.forEach((q,i)=>{const p=cl((tt-q.t0)/q.dur);rr(CX+i*(w+12),1448,w,8,4,'#ffffff33');if(p>0)rr(CX+i*(w+12),1448,Math.max(8,w*p),8,4,AM)});tx('Traiettorie e simboli illustrativi. Mappa: Natural Earth. Voce sintetica.',CX,1490,'600 23px A','#B8C2DA')}
 if(tt>D.tot-.6){x.globalAlpha=cl((tt-D.tot+.6)/.5);x.fillStyle='#050a1c';x.fillRect(0,0,W,H);x.globalAlpha=1}}
