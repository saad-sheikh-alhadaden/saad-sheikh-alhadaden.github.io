const byId=id=>document.getElementById(id);
const sheet=byId('sheet'), book=byId('book'), sound=byId('sound');
const reader=byId('reader');
const javaLinks=[...links, []];
const editions={
 java:{name:'جافا ميكس',folder:'pages',pages:javaLinks},
 shower:{name:'الشاورات الذكية',folder:'smart-shower',pages:Array.from({length:14},()=>[])}
};
let edition=editions.java, current=0, ctx, busy=false, touch, trigger;
if(reader){
 for(const link of document.querySelectorAll('[data-edition]')){
  link.addEventListener('click',event=>{
   event.preventDefault();
   if(busy)return;
   trigger=link;
   edition=editions[link.dataset.edition];
   current=0;
   byId('contents').hidden=edition!==editions.java;
   render();
   reader.showModal();
  });
 }
 byId('close').onclick=()=>reader.close();
 reader.addEventListener('close',()=>trigger?.focus());
 reader.addEventListener('click',event=>{if(event.target===reader)reader.close()});
}
const src=i=>edition.folder+'/'+(i+1)+'.webp';
function paper(){
 if(sound.getAttribute('aria-pressed')!=='true'||!ctx)return;
 const length=Math.floor(ctx.sampleRate*.18), buffer=ctx.createBuffer(1,length,ctx.sampleRate), data=buffer.getChannelData(0);
 for(let i=0;i<length;i++)data[i]=(Math.random()*2-1)*Math.sin(Math.PI*i/length)**2;
 const node=ctx.createBufferSource(), filter=ctx.createBiquadFilter(), gain=ctx.createGain();
 node.buffer=buffer;filter.type='bandpass';filter.frequency.value=1450;gain.gain.value=.16;
 node.connect(filter).connect(gain).connect(ctx.destination);node.start();
}
function render(){
 const img=new Image();img.src=src(current);img.alt='صفحة '+(current+1)+' من كتالوج '+edition.name;sheet.replaceChildren(img);
 for(const item of edition.pages[current]){
  const a=document.createElement('a'),[x,y,r,b]=item.box;
  a.className='hit';Object.assign(a.style,{left:x+'%',top:y+'%',width:r-x+'%',height:b-y+'%'});a.href=item.url||('#'+(item.page+1));
  a.setAttribute('aria-label',item.url?(item.url.includes('wa.me')?'اطلب عبر واتساب':'افتح الموقع'):'انتقل إلى صفحة '+(item.page+1));
  if(!item.url)a.onclick=e=>{e.preventDefault();go(item.page)};sheet.append(a);
 }
 byId('count').textContent=(current+1)+' / '+edition.pages.length;byId('prev').disabled=!current;byId('next').disabled=current===edition.pages.length-1;
 for(const i of [current-1,current+1])if(i>=0&&i<edition.pages.length){const preload=new Image();preload.src=src(i)}
}
async function go(i){
 if(busy||i<0||i>=edition.pages.length||i===current)return;busy=true;
 const forward=i>current;
 const incoming=new Image();incoming.src=src(i);
 try {await incoming.decode()} catch {busy=false;return}
 paper();
 if(matchMedia('(prefers-reduced-motion: reduce)').matches){current=i;render();busy=false;return}
 const outgoing=sheet.querySelector('img');
 const rect=book.getBoundingClientRect(), scale=Math.min(devicePixelRatio,2);
 const canvas=document.createElement('canvas');
 canvas.width=rect.width*scale;canvas.height=rect.height*scale;
 Object.assign(canvas.style,{position:'absolute',inset:'0',width:'100%',height:'100%',zIndex:5,pointerEvents:'none'});
 book.append(canvas);
 const g=canvas.getContext('2d'), w=canvas.width,h=canvas.height;
 const start=performance.now(), duration=510;
 function frame(now){
  const t=Math.min(1,(now-start)/duration), progress=(1-Math.cos(t*Math.PI))/2;
  g.setTransform(1,0,0,1,0,0);
  g.drawImage(incoming,0,0,w,h);
  if(!forward){g.translate(w,0);g.scale(-1,1)}
  const edge=w*(1-progress), curl=Math.min(w*.17,edge,w-edge);
  g.save();g.beginPath();g.rect(0,0,edge,h);g.clip();
  if(!forward){g.translate(w,0);g.scale(-1,1)}
  g.drawImage(outgoing,0,0,w,h);g.restore();
  if(curl>0){
   const shadow=g.createLinearGradient(edge,0,edge+curl,0);shadow.addColorStop(0,'rgba(24,16,10,.34)');shadow.addColorStop(1,'rgba(24,16,10,0)');
   g.fillStyle=shadow;g.fillRect(edge,0,curl,h);
   const paperShade=g.createLinearGradient(edge-curl,0,edge+curl*.22,0);
   paperShade.addColorStop(0,'rgba(255,251,242,0)');paperShade.addColorStop(.4,'#e1d8cc');paperShade.addColorStop(.75,'#fffaf1');paperShade.addColorStop(1,'#afa399');
   g.beginPath();g.moveTo(edge-curl,0);g.quadraticCurveTo(edge+curl*.12,h*.03,edge+curl*.22,h*.09);
   g.lineTo(edge,h*.94);g.quadraticCurveTo(edge-curl*.2,h*.98,edge-curl,h);g.closePath();g.fillStyle=paperShade;g.fill();
  }
  if(t<1){requestAnimationFrame(frame);return}
  current=i;render();canvas.remove();busy=false;
 }
 requestAnimationFrame(frame);
}
sound.onclick=async()=>{const on=sound.getAttribute('aria-pressed')!=='true';if(on){ctx??=new AudioContext();await ctx.resume()}sound.setAttribute('aria-pressed',String(on));if(reader)sound.setAttribute('aria-label',on?'إيقاف صوت التقليب':'تشغيل صوت التقليب');else sound.textContent=on?'الصوت شغّال':'الصوت متوقف'};
byId('next').onclick=()=>go(current+1);byId('prev').onclick=()=>go(current-1);byId('contents').onclick=()=>go(1);
document.addEventListener('keydown',e=>{if(reader&&!reader.open)return;if(e.key==='ArrowLeft')go(current+1);if(e.key==='ArrowRight')go(current-1)});
book.addEventListener('touchstart',e=>touch=e.changedTouches[0].clientX,{passive:true});book.addEventListener('touchend',e=>{const d=e.changedTouches[0].clientX-touch;if(Math.abs(d)>45)go(current+(d<0?1:-1))},{passive:true});
if(!reader)render();
