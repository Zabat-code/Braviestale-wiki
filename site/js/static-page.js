/* Exportador estático: respeta ?lang y fija el idioma de /en/. */
(function () {
  function start() {
    if (!window.WIKI_I18N || !window.WIKI_I18N.setPageLanguage) return;
    if (new URLSearchParams(location.search).get('lang')) return;
    if (document.documentElement.lang === 'en') window.WIKI_I18N.setPageLanguage('en');
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();
