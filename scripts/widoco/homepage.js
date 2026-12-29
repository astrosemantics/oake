(() => {
  const locales = JSON.parse(document.getElementById('home-locales').textContent);
  const select = document.getElementById('home-language');
  function apply(lang) {
    if (!Object.hasOwn(locales, lang)) lang = 'en';
    select.value = lang;
    document.documentElement.lang = lang === 'zh' ? 'zh-Hans' : lang;
    document.documentElement.dir = lang === 'ar' ? 'rtl' : 'ltr';
    document.querySelectorAll('[data-i18n]').forEach(el => { el.textContent = locales[lang][el.dataset.i18n]; });
    document.querySelectorAll('[data-doc]').forEach(el => { el.hidden = el.dataset.doc !== lang; });
    document.title = locales[lang].title + " (OAKE)";
  }
  let lang = 'en';
  try { lang = localStorage.getItem('oake-home-language') || 'en'; } catch (_) {}
  apply(lang);
  select.addEventListener('change', () => {
    apply(select.value);
    try { localStorage.setItem('oake-home-language', select.value); } catch (_) {}
  });
})();
