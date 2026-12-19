/* Exact catalog lookups for the embedded storefront assistant. */
const resolveSaadCatalogModel = (question, index, extractFinish, normalizeFinish) => {
  const clean = value => String(value || '').normalize('NFKC').toLowerCase()
    .replace(/[\u064b-\u065f\u0670ـ]/g,'').replace(/[أإآ]/g,'ا')
    .replace(/[٠-٩]/g,x=>String(x.charCodeAt(0)-0x660))
    .replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  const raw=String(question||'').trim();
  const q=clean(raw);
  if (!q || /(?:فرق بين|قارن|كفال|ضمان|تصليح|صيان|كيف ركب|كيف بركب|توافق|متوافق|compatible|warranty|repair|compare)/u.test(q)) return null;
  const contains = key => (' '+q+' ').includes(' '+key+' ');
  const arContext = /خلاط|حنفي|مغسل|موديل|سعر|صور|ورجيني|عندك/u.test(q);
  const hits = [];
  for (const product of index) for (const key of product.keys) {
    if (!contains(key)) continue;
    if (key.length<=2 && /^[a-z]+$/.test(key) && !arContext
      && !new RegExp('(?:^|[^A-Za-z0-9])'+key.toUpperCase()+'(?:$|[^A-Za-z0-9])').test(raw)) continue;
    const weight = key.length + (/\d/u.test(key) ? 18 : 0);
    hits.push({product,weight});
  }
  const exactGro=contains('gro')&&/(?:كيوب|cube)/u.test(q);
  const exactJava=/(?:جافا|java)/u.test(q)&&/(?:كيوب|cube)/u.test(q)&&/(?:مجلى|شك|kitchen)/u.test(q);
  const overlap=/(?:^| )(?:كيوب شك|شك كيوب)(?: |$)/u.test(q)&&!exactGro&&!exactJava&&!contains('grohe');
  const bySlug = slug=>index.find(p=>p.sku===slug);
  const lookup = (...slugs) => slugs.map(bySlug).filter(Boolean);
  const local = q.replace(/ة/g,'ه').replace(/ى/g,'ي').replace(/ؤ/g,'و');
  const mention = re => re.test(local);
  // Match purpose and mounting separately. “فلتر الحنفية” and “مصفاية
  // البالوعة” are different products, not aliases for the new listings.
  const sr = contains('sr') || mention(/(?:^| )(?:اس ار|س ار|سنيور)(?: |$)/u);
  const faucet = mention(/حنفي[هة]|حنفيات|صنبور|بزبوز|بزباز|سكر|faucet|tap/u);
  const drink = mention(/فلتر|ترشيح|مي(?:ه)?(?: ال)?شرب|مياه(?: ال)?شرب|ماء(?: ال)?شرب|(?:ال)?مي(?:ه)? (?:ال)?حلوه|(?:^| )شرب(?: |$)|خط (?:واحد|1)|drinking water/u);
  const attachment = mention(/فوه[هة]|مهوي|را[سص] الحنفي|علراس|عالراس|راس الخلاط|فلتر بيركب عالحنفي|^فلتر حنفي[هة](?: |$)|فلتر الحنفي[هة]/u);
  const purifier = mention(/فلاتر|شمع[هة]|خرطوش[هة]|جهاز (?:ال)?فلتر|فلتر \d مراحل|فلاتر مياه|منقي (?:ال)?مياه/u);
  const hotCold = mention(/(?:سخن|ساخن|حامي|حار) (?:و ?)?(?:بارد|ساقع)|hot and cold/u)
    && !mention(/(?:مو|مش|بلا|بدون|ما بدي|ما بدنا) (?:خلاط )?(?:سخن|ساخن|حامي|حار)/u);
  const wall = mention(/جداري|حائطي|(?:عال|بال|من ال|علي ال|ع ال)(?:حيط|حايط|حائط|جدار)|wall mount|sr wall/u)
    && !mention(/(?:مو|مش|بلا|بدون) (?:ال)?(?:جداري|حائطي|عالحيط|عالحايط|عالحائط)/u);
  const deck = mention(/(?:^| )(?:ال)?شك(?: |$)|بتنش?ك|تنشك|(?:ع|علي |ب|بحف[هة] |بحاف[هة] )(?:ال)?رخام|(?:ع|علي )سطح|عالمجلي|بحف[هة] المجلي|ثقب(?:لا|له)? (?:بال|بالستانلس|في ال)|deck mount|sr deck/u)
    && !mention(/(?:مو|مش|بلا|بدون) (?:ال)?(?:شك|عالرخام|عالمجلي|علي سطح)/u);
  const tables = [
    ['pot-filler', /بوت فيلر|حنفي[هة] (?:فوق )?(?:ال)?(?:غاز|طنجره|طناجر|قدور)|(?:صنبور|حنفي[هة]) تعبئ[هة] (?:ال)?(?:طناجر|قدور)|تعب(?:ي|يه) (?:ال)?(?:طنجره|طناجر|قدور) فوق الغاز/u],
    ['deck-mount-soap-dispenser', /(?:موزع|ديسبنسر|دسبنسر) (?:الصابون|صابون)(?: |$)|(?:طلمب[هة]|طرمب[هة]|مضخ[هة]) (?:ال)?صابون|موزع (?:ال)?سائل (?:المخفي|مخفي)|صابونه (?:مخفيه|للمجلي)|صبان[هة] (?:مخفي[هة]|مدفون[هة]|للمجلي)|علب[هة] (?:صابون|سائل) (?:الجلي )?(?:ال)?(?:مخفي[هة]|مدفون[هة])/u],
    ['foldable-sink-drying-rack', /(?:رف|شبك|شبكه|رول|حصيره) (?:ل)?(?:تنشيف|تجفيف|تصفي[هة])|(?:صفاي[هة]|مصفاي[هة]|مصفا[هة]|منشر) (?:لل)?(?:ال)?(?:صحون|جلي|اطباق)|رف (?:ال)?(?:جلي|صحون|اطباق).{0,30}(?:طي|يلف|بينلف|رول)|رول الصحون/u],
    ['sink-fruit-vegetable-basket', /(?:سل[هة]|جاط|سله|صفاي[هة]|مصفاي[هة]|مصفا[هة]|سل[هة] مصفا[هة]) (?:لل)?(?:غسل |غسيل |تصفي[هة] )?(?:ال)?(?:خضار|خضر[هة]|خضراوات|خضروات|فواك[هة])|سل[هة] مخرم[هة] (?:للمجلي|فوق المجلي)/u],
    ['cup-washer', /(?:غسال[هة]|غاسل[هة]?|شطاف|رشاش|شاطف|شطف) (?:لل)?(?:ال)?(?:اكواب|كووس|كاسات|كاس[هة]?|فناجين)|(?:cup|glass) (?:washer|rinser)/u],
    ['kitchen-cutting-board', /(?:لوح|لوحه|تخت[هة]|طبل[يه]ه|بورد) (?:ل)?(?:ال)?تقطيع|(?:لوح|تخت[هة]) (?:الخضار|الخضر[هة])|cutting board/u],
  ];
  // Negating "sensor" describes the manual dispenser, not the sink around it.
  const soapIntent=tables.find(([slug])=>slug==='deck-mount-soap-dispenser')[1].test(local);
  const soapWithoutNegatedSensor=local.replace(/(?:^| )(?:مو|مش|ماني بدي|ما بدي|بدون|بلا) (?:ال)?(?:بحساس|حساس|اتوماتيك|اوتوماتيك)(?: (?:او |و ?)?(?:حساس|اتوماتيك|اوتوماتيك))?(?= |$)/gu,' ');
  const soapSensor=soapIntent&&/(?:حساس|(?:ا|او)توماتيك|بدون لمس|بلا لمس|touchless|sensor)/iu.test(soapWithoutNegatedSensor);
  if(soapSensor) return {
    answer:'ما عندي بالكتالوج موزّع صابون حسّاس للرخام أقدر أكد لك توفّره أو لونه. الموزّع الموجود بالكتالوج يدوي بالضغط، مو أوتوماتيك.',
    ...(bySlug('deck-mount-soap-dispenser')?{links:[{name:'صفحة الموزّع اليدوي للمقارنة',url:'https://saad1910.com'+bySlug('deck-mount-soap-dispenser').url}]}:{})
  };
  let picked, kitchenFamily = false;
  const localMatches = tables.filter(([slug,re])=>bySlug(slug)&&re.test(local)
    && !(slug==='foldable-sink-drying-rack' && mention(/غسال[هة] صحون|جلاي[هة]|تنشيف ملابس|منشر غسيل/u))
    && !(slug==='sink-fruit-vegetable-basket' && mention(/سل[هة] تقديم|سل[هة] للطاول[هة]/u))
    )
    .map(([slug])=>slug);
  if (exactGro) picked=[bySlug('gro-cube-kitchen-faucet')].filter(Boolean);
  else if (exactJava) picked=[bySlug('java-mix-cube-kitchen-mixer')].filter(Boolean);
  else if (overlap) picked=['gro-cube-kitchen-faucet','java-mix-cube-kitchen-mixer'].map(bySlug).filter(Boolean);
  else if ((sr || faucet && drink) && !attachment && !purifier && !hotCold) {
    kitchenFamily = true;
    picked = wall && !deck ? lookup('sr-wall-kitchen-faucet') :
      deck && !wall ? lookup('sr-deck-kitchen-faucet') :
      lookup('sr-deck-kitchen-faucet','sr-wall-kitchen-faucet');
  }
  else if (localMatches.length) picked=lookup(...localMatches);
  else {
    if (!hits.length) return null;
    const best=Math.max(...hits.map(x=>x.weight));
    picked=[...new Set(hits.filter(x=>x.weight===best).map(x=>x.product))];
  }
  if (!picked.length) return null;
  const wanted=extractFinish(raw);
  if (picked.length>1) return {
    answer:overlap?'في قطعتين باسم كيوب شك. قصدك حنفية GRO ولا خلاط مجلى JAVA MIX؟':
      kitchenFamily?'بدك حنفية الشرب شك على سطح المجلى، ولا جدارية عالحيط؟':
      'لقيت أكتر من قطعة بتنطبق على طلبك. أي واحدة بدك شوف أول؟',
    choices:picked.slice(0,6).map(p=>kitchenFamily?p.name.split(' · ')[0]+(wanted?' '+wanted:''):p.name),
  };
  const p=picked[0];
  const equivalent = x => normalizeFinish(x)||clean(x);
  const soap=p.sku==='deck-mount-soap-dispenser';
  const reservoir = soap && mention(/(?:عبو[هة]|قنين[هة]|علب[هة]).{0,16}(?:معدن|معدني[هة])|معدني[هة]/u) ? 'metal' :
    soap && mention(/بلاستيك/u) ? 'plastic' : '';
  const variants = soap ? p.finishes.filter(([finish])=>reservoir ?
    finish.endsWith('|'+reservoir) : !finish.includes('|')) : p.finishes;
  const rows=wanted?variants.filter(([finish])=>equivalent(finish.split('|')[0])===wanted ||
    equivalent(finish)==='matt black'&&wanted==='Black'):variants;
  const title=p.name.split(' · ')[0];
  const cards=rows.slice(0,6).map(([v,cents,img])=>({
    sku:p.sku,name:p.name,variant:v==='STANDARD'?'كما في الصورة':v,catalogVariant:v,cents,
    image:'https://saad1910.com'+img,
    url:'https://saad1910.com'+p.url+(p.sku.startsWith('sr-')?'?color='+encodeURIComponent(v):''),
  }));
  const choices=(rows.length>1 || !rows.length)?variants.slice(0,6).map(([v])=>title+' '+v.split('|')[0]).filter(s=>s.length<=100):[];
  return {answer:cards.length?'هاي '+title+(wanted?' باللون اللي طلبته':' من كتالوج سعد')+
    (soap && !reservoir?'، والسعر المعروض مع العبوة البلاستيك.':'.'):
    'لقيت '+title+'، بس اللون المطلوب مو ظاهر ضمن خياراته بالكتالوج. فيك تختار لون من الموجود.',
    cards,choices,links:[{name:'صفحة المنتج',url:'https://saad1910.com'+p.url}]};
};
