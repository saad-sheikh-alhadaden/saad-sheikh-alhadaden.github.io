/* Approved customer FAQ answers. Product selection remains with the catalog. */
const findSaadKnowledge = (() => {
  const clean = input => String(input || '').toLocaleLowerCase('ar')
    .replace(/[\u064b-\u065f\u0670ـ]/g, '').replace(/[أإآٱ]/g, 'ا')
    .replace(/ى/g, 'ي').replace(/[؟?!.،,:;؛()«»]/g,' ')
    .replace(/\s+/g,' ').trim();
  const exact = new Map(), rules = [];
  for (const item of SAAD_APPROVED_KNOWLEDGE) {
    for (const alias of [item.question, ...(item.aliases || [])]) {
      const key = clean(alias);
      if (exact.has(key) && exact.get(key) !== item) exact.set(key, null);
      else exact.set(key, item);
    }
    for (const pattern of item.patterns || []) {
      try { rules.push([new RegExp('^(?:'+pattern+')$', 'iu'), item]); } catch { /* Reject malformed aliases. */ }
    }
  }
  return (input, exactOnly = false) => {
    const key = clean(input);
    if (!key || key.length > 220) return null;
    if (exact.has(key)) return exact.get(key);
    if (exactOnly) return null;
    const matches = new Set(rules.filter(([regex])=>regex.test(key)).map(([,item])=>item));
    return matches.size === 1 ? matches.values().next().value : null;
  };
})();
