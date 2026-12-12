/* Only the embedded storefront conversation. Never changes the Worker, quote or basket. */
const installSaadShowerPhotos = (frame, photos, stylesheet) => {
  const d=frame.contentDocument, w=frame.contentWindow, thread=d?.querySelector('#chat #thread');
  if (!thread || thread.hasAttribute('data-saad-photos-ready')) return;
  thread.setAttribute('data-saad-photos-ready','');
  if (stylesheet) {
    const link=d.createElement('link');
    link.rel='stylesheet'; link.href=stylesheet; d.head.append(link);
  }
  const normalized=s=>String(s||'').replace(/[\u064B-\u065F\u0670ـ]/g,'').replace(/[أإآ]/g,'ا')
    .replace(/[؟?!.،:()]+/g,' ').replace(/\s+/g,' ').trim();
  const names='حمام|شاور|شور|دش|دوش|بانيو';
  const phrase=new RegExp('(^|\\s)(?:ال)?خلاط (?:ال)?('+names+')(?=$|\\s)','u');
  const short=new RegExp('^(?:لل|ال)?('+names+')$','u');
  const mode=s=>/(?:^|\s)(?:ال)?(?:دفن|مخفي|مخبية)(?:$|\s)/u.test(s) ? 'دفن'
    : /(?:^|\s)(?:ال)?(?:ظاهر|طاهر|خارجي)(?:$|\s)/u.test(s) ? 'ظاهر' : '';
  const already=/تاسيس جديد|جديد من الصفر|لسا ما ركبنا|السواد مركب|القلب مركب|بد[كي] وجه|بد[كي] بياض/u;
  const constraints=/\d|(?:^|\s)(?:مخرجين|مخرج|مخارج|خطين|كروم|ذهبي|اسود|ابيض|ميزانية|سعر)(?:$|\s)/u;
  const prompt1='فهمت عليك، خلاط دوش أو بانيو. بدك ياه دفن (مخفي) ولا ظاهر؟';
  const prompt2='تمام، خلاط دوش دفن. السواد (قلب الدفن) مركّب بالحيط، ولا التأسيس جديد؟';
  const prompt3='تمام، خلاط دوش ظاهر. بدّك إياه للدوش بس، ولا مع مصب لتعبئة البانيو؟';
  function route(body) {
    const q=normalized(body.question);
    const turns=String(body.context||'').split('\n').map(normalized);
    const users=turns.filter(l=>l.startsWith('الزبون ')).map(l=>l.slice(7));
    const last=users.at(-1)||'';
    const lastBot=turns.filter(l=>l.startsWith('المساعد ')).at(-1)||'';
    const milano = /\bmilano\b|(?:^|\s)(?:ال|ل|لل|ب|بـ|بال|و|وال|ـ)?ميلانو(?=$|\s)/iu.test(q);
    const brandName = '(?:(?:(?:شركة|علامة|ماركة|براند|البراند) )?(?:(?:ال)?ميلانو(?: (?:ايطالي[اةه]?|italy))?|milano(?: italy)?))';
    const brandIntro = '(?:(?:و?مين|من|شو|ما)(?: (?:هي|هو|هني|هنن|بتكون|بيكون|يعني|معناها|قصة))?|عرفني على|عرفونا على|احكيلي عن|احكي لي عن|خبرني عن|who is|what is|tell me about)';
    const brandIdentity = new RegExp('^(?:' + brandIntro + ' ' + brandName + '|' + brandName + ' (?:مين|شو (?:هي|يعني)))$', 'iu');
    const agency = /وكال[هة]|وكيل|موزع|حصري|exclusive|distribut(?:or|ion)|agent/iu.test(q);
    const why = /(?:^|\s)(?:و?ليش|لماذا|ليه|شو سبب|ما سبب|why)(?=$|\s)/iu.test(q);
    const choice = /اخت(?:رت|رنا|يار)|اعتمد|اخدت|تعامل|cho(?:ose|se)|select/iu.test(q);
    const afterAgency = /الوكيل والموزع الحصري المعتمد.*milano italy/iu.test(lastBot);
    const related = /الوكال[هة]|اختيارها|اختارتها|اختروها|اختياركم|اخترتوها|اخترتوهن|اخترتو|اخترتا/iu.test(q);
    const shortWhy = /^(?:ليش(?: هي| هيك)?|وليش|ليه|لماذا|why)$/iu.test(q);
    const commercial = /سعر|اسعار|تكلف|كلف[هة]|كفال|ضمان|warranty|price|تركيب|مخرج|مخارج|موديل|خلاط|كاتالوج|كتالوج|catalog|صور[هة]|وثيق[هة]|شهاد[هة]|certificate/iu.test(q);
    if (milano && brandIdentity.test(q)) {
      return {answer:'Milano Italy علامة إيطالية للأدوات الصحية، اخترناها لتصاميمها العصرية وأناقة تفاصيلها. وشركة سعد شيخ الحدادين هي وكيلها وموزّعها الحصري المعتمد بسوريا.'};
    }
    if (!commercial) {
      const agencyReply = 'شركة سعد شيخ الحدادين هي الوكيل والموزّع الحصري المعتمد لـ Milano Italy للأدوات الصحية في سوريا.';
      const storyReply = 'اخترنا Milano Italy لتصاميمها العصرية، وجرأة خطوطها، وأناقة تفاصيلها.';
      if (why && (milano || afterAgency && (related || shortWhy)) &&
        (choice || agency || related || shortWhy || /^(?:ليش|لماذا|ليه|why)\s+(?:ال)?(?:ميلانو|milano)(?:\s+(?:ايطاليا|italy))?$/iu.test(q))) {
        return {answer:milano && agency ? agencyReply + ' ' + storyReply : storyReply};
      }
      if (milano && agency) return {answer:agencyReply};
    }
    const recent=users.slice(-3).join(' ');
    const isBath=users.slice(-3).some(l=>l.match(phrase)?.[2]==='بانيو');
    const entryMode=mode(q), previousMode=mode(recent);
    const explicit=q.match(phrase), bare=q.match(short);
    const showerTopic=phrase.test(last)||short.test(last)||lastBot.includes('تمام خلاط دوش')||
      lastBot.includes('خلاط دفن للدوش')||lastBot.includes('فهمت عليك خلاط دوش');
    const exactMode=/^(?:(?:ال)?(?:دفن|مخفي|ظاهر|طاهر|خارجي))$/u.test(q);
    const hadClarifier=lastBot.includes('خلاط دوش او بانيو')||lastBot.includes('خلاط دوش دفن')||lastBot.includes('خلاط دوش ظاهر');
    if (exactMode&&hadClarifier&&entryMode==='دفن') return {answer:prompt2,choices:['السواد مركّب','التأسيس جديد']};
    if (exactMode&&hadClarifier&&entryMode==='ظاهر') return {answer:prompt3,choices:['للدوش بس','مع مصب بانيو']};
    if (explicit||bare&&(showerTopic||previousMode==='دفن')) {
      const mount=entryMode||previousMode;
      if (!mount&&!constraints.test(q)) return {answer:prompt1,choices:['دفن','ظاهر']};
      if (mount==='دفن'&&!already.test(q)&&!already.test(recent)&&!constraints.test(q)) return {answer:prompt2,choices:['السواد مركّب','التأسيس جديد']};
      if (mount==='ظاهر'&&bare&&!constraints.test(q)) return {answer:prompt3,choices:['للدوش بس','مع مصب بانيو']};
      const finalName=explicit?.[2]==='بانيو'||bare?.[1]==='بانيو'?'خلاط بانيو بمصب':'خلاط دوش';
      const text=explicit?q.replace(phrase, (_,gap)=>gap+finalName):finalName;
      return {question:text+(entryMode||!mount?'':' '+mount)};
    }
    if (hadClarifier&&already.test(q)&&q.length<70) return {question:(isBath?'خلاط بانيو بمصب دفن. ':'خلاط دوش دفن. ')+q};
    if (hadClarifier&&/^(?:للدوش بس|مع مصب بانيو)$/u.test(q)) return {question:'خلاط دوش ظاهر '+q};
    return null;
  }

  const owned=(value,type)=>{
    if (typeof value!=='string'||!value.trim()) return null;
    try{
      const u=new URL(value,w.location.href);
      if (u.origin!==w.location.origin||u.username||u.password) return null;
      if (type==='image'&&!/^\/assets\/[a-z\d][a-z\d._-]*\.(?:webp|avif|png|jpe?g)$/i.test(u.pathname)) return null;
      if (type==='product'&&(!/^\/(?:[a-z\d-]+\/)+$/i.test(u.pathname)||u.pathname.startsWith('/assistant/'))) return null;
      return u.href;
    } catch { return null; }
  };
  const finishAliases={
    'ذهبي':'GOLD','دهبي':'GOLD','براش جولد':'BRUSHED GOLD','ذهبي مفرش':'BRUSHED GOLD',
    'روز غولد':'ROSE GOLD','روز جولد':'ROSE GOLD','كروم':'CHROME','رمادي':'GRAY','اسود':'BLACK'
  };
  function photoFor(card) {
    if (!card||typeof card.sku!=='string') return null;
    const product=Object.hasOwn(photos,card.sku)?photos[card.sku]:null;
    const finish=[card.catalogVariant,card.variant].map(normalized).map(x=>finishAliases[x]||x.toUpperCase().replace(/[-_]/g,' '))
      .find(x=>product&&Object.hasOwn(product,x));
    const catalog=finish?product[finish]:null;
    const image=owned(card.image||'', 'image')||owned(catalog||'', 'image');
    const page=owned(card.url||'', 'product')||(product?owned('/'+card.sku+'/', 'product'):null);
    if (!image&&!page) return null;
    return {image,page,label:String(card.name||'').slice(0,200)};
  }
  const photoByMessage=new WeakMap();
  const open=(href,label,className)=>{
    const a=d.createElement('a');a.textContent=label;a.href=href;a.target='_blank';a.rel='noopener noreferrer';a.className=className;
    return a;
  };
  function addPhoto(button,photo) {
    if (button.parentElement?.classList.contains('saad-mini-product')) return;
    const card=d.createElement('div');card.className=photo.image?'saad-mini-product':'saad-mini-product saad-mini-no-photo';
    const wrap=d.createElement('div');wrap.className='saad-mini-copy';
    button.before(card);wrap.append(button);
    if(photo.image){
      const large=open(photo.image,'','saad-mini-photo');
      large.setAttribute('aria-label','كبّر صورة '+photo.label);
      const img=d.createElement('img');img.src=photo.image;img.alt=photo.label;img.loading='lazy';img.decoding='async';
      img.addEventListener('error',()=>{large.remove();card.classList.add('saad-mini-no-photo');},{once:true});
      large.append(img);card.append(large);
    }
    if(photo.page)wrap.append(open(photo.page,'صفحة القطعة','saad-mini-details'));
    card.append(wrap);
  }
  function decorate() {
    for(const s of thread.querySelectorAll('.saad-pack [data-role="accessory"]')){
      const bySku=photoByMessage.get(s.closest('.msg.bot'));
      if (!bySku) continue;
      for(const b of s.querySelectorAll('button[data-control]')){
        if (b.parentElement?.classList.contains('saad-mini-copy')) continue;
        const photo=bySku.get(b.dataset.control);
        if(photo)addPhoto(b,photo);
      }
    }
  }
  const observe=new w.MutationObserver(decorate);
  observe.observe(thread,{childList:true,subtree:true});

  // Keep the worker's own rendered conversation, choices, prices, and cart.
  // Normalise only the public conversation request; decorate only its accessory response.
  const native=w.fetch.bind(w);
  w.fetch=async (input,init)=>{
    let url;
    try{url=new URL(typeof input==='string'?input:input.url,w.location.href);}catch{return native(input,init);}
    if(url.origin!==w.location.origin||url.pathname!=='/assistant/api/answer'||init?.method!=='POST'||typeof init.body!=='string')return native(input,init);
    let data, cue;
    try{data=JSON.parse(init.body);cue=route(data);}catch{return native(input,init);}
    if (cue?.answer && !init.signal?.aborted) {
      return new w.Response(JSON.stringify(cue),{headers:{'Content-Type':'application/json'}});
    }
    const waiting=[...thread.querySelectorAll('.msg.bot')].at(-1);
    const response=await native(input,cue?.question?{...init,body:JSON.stringify({...data,question:cue.question})}:init);
    if (waiting&&response.ok) {
      response.clone().json().then(result=>{
        const pieces=result?.bundle?.accessories?.luxury;
        if(!Array.isArray(pieces))return;
        const found=new Map(pieces.slice(0,30).map(c=>[c?.sku,photoFor(c)]).filter(([,p])=>p));
        if(found.size){photoByMessage.set(waiting,found);decorate();}
      }).catch(()=>{});
    }
    return response;
  };
};
