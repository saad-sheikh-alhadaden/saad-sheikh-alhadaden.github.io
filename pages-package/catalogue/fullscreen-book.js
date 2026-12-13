const byId=id=>document.getElementById(id);
const sheet=byId('sheet'), book=byId('book');
const reader=byId('reader');
const javaLinks=links;
const editions={
 java:{name:'جافا ميكس',folder:'pages',pdf:'SAAD-JAVA-MIX.pdf',pages:javaLinks},
 kitchen:{name:'تشكيلة المطبخ',folder:'kitchen-collection',pdf:'SAAD-Kitchen-Collection.pdf',pages:kitchenLinks},
 shower:{name:'الشاورات الذكية',folder:'smart-shower-collection',pdf:'SAAD-Smart-Shower-Collection.pdf',pages:showerLinks},
 toilet:{name:'التواليتات',folder:'toilet-collection',pdf:'SAAD-Toilet-Collection.pdf',pages:toiletLinks},
 encastre:{name:'مجموعة الدفن ENCASTRÉ',folder:'encastre-collection',pdf:'SAAD-Encastre-Collection.pdf',pages:encastreLinks},
 jacuzzi:{name:'الجاكوزي وأحواض الاستحمام',folder:'jacuzzi-collection',pdf:'SAAD-Jacuzzi-Collection.pdf',pages:jacuzziLinks},
 basin:{name:'المغاسل والكبائن',folder:'basin-collection',pdf:'SAAD-Basin-Collection.pdf',pages:basinLinks},
 jewels:{name:'مجوهرات SAAD',folder:'jewels-collection',pdf:'SAAD-Jewels-Collection.pdf',pages:jewelsLinks},
 accessories:{name:'إكسسوارات الحمّام',folder:'accessories-collection',pdf:'SAAD-Bathroom-Accessories.pdf',pages:accessoriesLinks}
};
const paper=new Audio('paper-turn.mp3');
paper.preload='auto';
const pagesPerGroup=9;
const previousPages=byId('previous-pages'), nextPages=byId('next-pages');
const numberButtons=Array.from({length:pagesPerGroup},()=>{
 const button=document.createElement('button');
 button.type='button';
 byId('page-numbers').append(button);
 button.onclick=()=>go(Number(button.dataset.page),true,true);
 return button;
});
let edition=editions.java, current=-1, groupStart=0, activeTurn, touch, origin;

function showPageGroup(start){
 groupStart=start;
 const total=edition.pages.length;
 for(const [offset,button] of numberButtons.entries()){
  const page=start+offset;
  button.hidden=page>=total;
  if(button.hidden)continue;
  button.dataset.page=page;
  button.textContent=String(page+1);
  button.setAttribute('aria-label','صفحة '+String(page+1));
  if(page===current)button.setAttribute('aria-current','page');
  else button.removeAttribute('aria-current');
 }
 previousPages.disabled=start===0;
 nextPages.disabled=start+pagesPerGroup>=total;
}
previousPages.onclick=()=>showPageGroup(groupStart-pagesPerGroup);
nextPages.onclick=()=>showPageGroup(groupStart+pagesPerGroup);

function loadReaderPage(index, signal){
 return new Promise((resolve,reject)=>{
  const img=new Image();
  const loading=showCatalogueLoading(book,'جارٍ تحميل صفحة الكتالوج');
  function finish(){
   signal.removeEventListener('abort',cancel);
   img.onload=img.onerror=null;
   loading.remove();
  }
  function cancel(){
   finish();
   img.removeAttribute('src');
   reject(new DOMException('Aborted','AbortError'));
  }
  img.onload=()=>{finish();resolve(img)};
  img.onerror=()=>{finish();reject(new Error('Page image unavailable'))};
  signal.addEventListener('abort',cancel,{once:true});
  img.src=src(index);
 });
}
function openBook(key,opener){
 edition=editions[key];
 origin={opener,x:window.scrollX,y:window.scrollY};
 const download=byId('reader-download');
 download.href='downloads/'+edition.pdf+(key==='java'?'?v=5':key==='kitchen'?'?v=finishes':key==='accessories'?'?v=combined':'');
 download.download=edition.pdf;
 current=-1;
 sheet.replaceChildren();
 byId('count').textContent='';
 showPageGroup(0);
 byId('prev').disabled=true;
 byId('next').disabled=true;
 reader.showModal();
 go(0,true);
}
if(reader){
 for(const link of document.querySelectorAll('[data-edition]')){
  link.addEventListener('click',event=>{
   event.preventDefault();
   if(reader.open)return;
   openBook(link.dataset.edition,link);
  });
 }
 byId('close').onclick=()=>reader.close();
 reader.addEventListener('close',()=>{
  if(reader.open)return;
  activeTurn?.abort();
  activeTurn=null;
  touch=null;
  book.querySelectorAll('.catalogue-loading, canvas').forEach(element=>element.remove());
  if(!origin)return;
  const {opener,x,y}=origin;
  origin=null;
  if(opener){
   opener.focus({preventScroll:true});
   window.scrollTo(x,y);
  } else if(document.referrer && history.length>1 && new URL(document.referrer).origin===location.origin){
   history.back();
  } else {
   history.replaceState(history.state,'','/catalogue/');
  }
 });
 reader.addEventListener('click',event=>{if(event.target===reader)reader.close()});
}
const redesignedPages=new Set([21,22]);
const src=i=>{
 const page=i+1;
 if(edition===editions.accessories&&(page===2||page>=21))return edition.folder+'/'+page+'-combined.webp';
 if(edition===editions.java&&page===27)return edition.folder+'/27-material-warranty-bronze.webp';
 const suffix=edition!==editions.java?'':page===28?'-closing-charcoal':redesignedPages.has(page)?'-edition':'';
 return edition.folder+'/'+page+suffix+'.webp';
};
function selectPageGroup(index,advance){
 const start=Math.floor(index/pagesPerGroup)*pagesPerGroup;
 showPageGroup(advance&&(index+1)%pagesPerGroup===0&&index+1<edition.pages.length?index+1:start);
}
function render(img,advanceGroup=false){
 selectPageGroup(current,advanceGroup);
 img.alt='صفحة '+(current+1)+' من كتالوج '+edition.name;sheet.replaceChildren(img);
 for(const item of edition.pages[current]){
  const a=document.createElement('a'),[x,y,r,b]=item.box;
  a.className='hit';Object.assign(a.style,{left:x+'%',top:y+'%',width:r-x+'%',height:b-y+'%'});a.href=item.url||('#'+(item.page+1));
  a.setAttribute('aria-label',item.url?(item.url.startsWith('tel:')?'اتصال مباشر':item.url.includes('wa.me')?'تواصل عبر واتساب':'افتح الموقع'):'انتقل إلى صفحة '+(item.page+1));
  if(!item.url)a.onclick=e=>{e.preventDefault();go(item.page,true)};sheet.append(a);
 }
 byId('count').textContent=(current+1)+' / '+edition.pages.length;
 byId('prev').disabled=!current;byId('next').disabled=current===edition.pages.length-1;
 for(const i of [current-1,current+1])if(i>=0&&i<edition.pages.length){const preload=new Image();preload.src=src(i)}
}
async function go(index,jump=false,advanceGroup=false){
 if(!reader.open||!Number.isInteger(index)||index<0||index>=edition.pages.length)return;
 if(activeTurn&&!jump)return;
 activeTurn?.abort();
 if(index===current){
  activeTurn=null;
  selectPageGroup(index,advanceGroup);
  return;
 }
 const turn=new AbortController();
 activeTurn=turn;
 const outgoing=sheet.querySelector('img');
 try {
  const incoming=await loadReaderPage(index,turn.signal);
  if(turn.signal.aborted)return;
  if(!jump&&outgoing&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
   try {
    paper.currentTime=0;
    paper.play().catch(()=>{});
   } catch { /* Audio availability is independent of page navigation. */ }
   await turnPage(outgoing,incoming,index<current,turn.signal);
  }
  if(turn.signal.aborted)return;
  current=index;
  render(incoming,advanceGroup);
 } catch {
  if(!turn.signal.aborted)showCatalogueError(reader,'تعذّر تحميل الصفحة. اضغط على رقمها للمحاولة مجدداً.');
 } finally {
  if(activeTurn===turn)activeTurn=null;
 }
}
function turnPage(outgoing,incoming,mirror,signal){
 const rect=book.getBoundingClientRect(), scale=Math.min(devicePixelRatio,2);
 const canvas=document.createElement('canvas');
 canvas.width=rect.width*scale;canvas.height=rect.height*scale;
 Object.assign(canvas.style,{position:'absolute',inset:'0',width:'100%',height:'100%',zIndex:5,pointerEvents:'none'});
 book.append(canvas);
 const g=canvas.getContext('2d'), w=canvas.width,h=canvas.height;
 if(!g||!w||!h){canvas.remove();return}
 const start=performance.now(), duration=510;
 function draw(now){
  const t=Math.min(1,(now-start)/duration), progress=(1-Math.cos(t*Math.PI))/2;
  g.setTransform(1,0,0,1,0,0);
  g.drawImage(incoming,0,0,w,h);
  if(mirror){g.translate(w,0);g.scale(-1,1)}
  const edge=w*(1-progress), curl=Math.min(w*.17,edge,w-edge);
  g.save();g.beginPath();g.rect(0,0,edge,h);g.clip();
  if(mirror){g.translate(w,0);g.scale(-1,1)}
  g.drawImage(outgoing,0,0,w,h);g.restore();
  if(curl>0){
   const shadow=g.createLinearGradient(edge,0,edge+curl,0);shadow.addColorStop(0,'rgba(24,16,10,.34)');shadow.addColorStop(1,'rgba(24,16,10,0)');
   g.fillStyle=shadow;g.fillRect(edge,0,curl,h);
   const paperShade=g.createLinearGradient(edge-curl,0,edge+curl*.22,0);
   paperShade.addColorStop(0,'rgba(255,251,242,0)');paperShade.addColorStop(.4,'#e1d8cc');paperShade.addColorStop(.75,'#fffaf1');paperShade.addColorStop(1,'#afa399');
   g.beginPath();g.moveTo(edge-curl,0);g.quadraticCurveTo(edge+curl*.12,h*.03,edge+curl*.22,h*.09);
   g.lineTo(edge,h*.94);g.quadraticCurveTo(edge-curl*.2,h*.98,edge-curl,h);g.closePath();g.fillStyle=paperShade;g.fill();
  }
  return t<1;
 }
 return new Promise(resolve=>{
  let frame;
  function finish(){
   cancelAnimationFrame(frame);
   signal.removeEventListener('abort',finish);
   canvas.remove();
   canvas.width=canvas.height=0;
   resolve();
  }
  function tick(now){
   try {
    if(draw(now)){frame=requestAnimationFrame(tick);return}
   } catch { /* The loaded page can still be displayed if drawing fails. */ }
   finish();
  }
  signal.addEventListener('abort',finish,{once:true});
  frame=requestAnimationFrame(tick);
 });
}
byId('next').onclick=()=>go(current+1);byId('prev').onclick=()=>go(current-1);
document.addEventListener('keydown',e=>{if(reader&&!reader.open)return;if(e.key==='ArrowRight')go(current+1);if(e.key==='ArrowLeft')go(current-1)});
book.addEventListener('touchstart',event=>{
 touch=event.touches.length===1?event.changedTouches[0]:null;
},{passive:true});
book.addEventListener('touchcancel',()=>{touch=null},{passive:true});
book.addEventListener('touchend',event=>{
 if(!touch)return;
 const end=Array.from(event.changedTouches).find(point=>point.identifier===touch.identifier);
 const start=touch;
 touch=null;
 if(!end)return;
 const dx=end.clientX-start.clientX, dy=end.clientY-start.clientY;
 if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.2)go(current+(dx<0?1:-1));
},{passive:true});
if(document.body.dataset.openBook){
 const requested=new URLSearchParams(location.search).get('edition');
 openBook(Object.hasOwn(editions,requested)?requested:document.body.dataset.openBook);
}

document.querySelector('.back').addEventListener('click',event=>{
 const from=document.referrer;
 if(!from||history.length<2)return;
 const page=new URL(from);
 if(page.origin===location.origin&&page.pathname==='/'){
  event.preventDefault();
  history.back();
 }
});
