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
  let picked;
  if (exactGro) picked=[bySlug('gro-cube-kitchen-faucet')].filter(Boolean);
  else if (exactJava) picked=[bySlug('java-mix-cube-kitchen-mixer')].filter(Boolean);
  else if (overlap) picked=['gro-cube-kitchen-faucet','java-mix-cube-kitchen-mixer'].map(bySlug).filter(Boolean);
  else {
    if (!hits.length) return null;
    const best=Math.max(...hits.map(x=>x.weight));
    picked=[...new Set(hits.filter(x=>x.weight===best).map(x=>x.product))];
  }
  if (!picked.length) return null;
  if (picked.length>1) return {
    answer:overlap?'في قطعتين باسم كيوب شك. قصدك حنفية GRO ولا خلاط مجلى JAVA MIX؟':'الاسم بيطابق أكتر من قطعة. أي موديل تقصد؟',
    choices:picked.slice(0,6).map(p=>p.name),
  };
  const p=picked[0], wanted=extractFinish(raw);
  const equivalent = x => normalizeFinish(x)||clean(x);
  const rows=wanted?p.finishes.filter(([finish])=>equivalent(finish)===wanted || equivalent(finish)==='matt black'&&wanted==='Black'):p.finishes;
  const title=p.name.split(' · ')[0];
  const cards=rows.slice(0,6).map(([v,cents,img])=>({
    sku:p.sku,name:p.name,variant:v,catalogVariant:v,cents,
    image:'https://saad1910.com'+img,url:'https://saad1910.com'+p.url,
  }));
  const choices=(rows.length>1 || !rows.length)?p.finishes.slice(0,6).map(([v])=>title+' '+v).filter(s=>s.length<=100):[];
  return {answer:cards.length?'هاي '+title+(wanted?' باللون اللي طلبته':' من كتالوج سعد')+'.':
    'لقيت '+title+'، بس اللون المطلوب مو ظاهر ضمن خياراته بالكتالوج. فيك تختار لون من الموجود.',
    cards,choices,links:[{name:'صفحة المنتج',url:'https://saad1910.com'+p.url}]};
};
