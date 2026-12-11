/* i18n de la wiki: patrón de la demo (?lang=en + localStorage + tr() +
 * setPageLanguage()). Sin peticiones de red: la CSP pública tiene
 * connect-src 'none'. Las traducciones de artículos se entregan incrustadas
 * en la página por el exportador estático window.WIKI_EN_ARTICLE.
 */
'use strict';
(function () {
  const english = Object.create(null);
  Object.assign(english, {
    // Navegación y cabecera
    'Saltar al contenido principal': 'Skip to main content',
    'Ir al contenido': 'Skip to content',
    'Explorar Braviestale': 'Explore Braviestale',
    'Explorar Wiki': 'Explore wiki',
    'Guía': 'Guide',
    'Historia': 'History',
    'Índice': 'Index',
    'Biblia': 'Bible',
    'Buscar en la Biblia': 'Search the Bible',
    'Personajes mencionados': 'Mentioned characters',
    'Nueva Entrada': 'New entry',
    'Buscar personajes, enemigos, lore...': 'Search characters, enemies, lore...',
    'Cargando contenido de Braviestale...': 'Loading Braviestale content...',
    'Cancelar': 'Cancel',
    'Guardar en SQLite': 'Save to SQLite',

    // Donación y avisos
    'Donar': 'Donate',
    'Donación': 'Donation',
    'Donar ↗': 'Donate ↗',
    'Apoya el proyecto': 'Support the project',
    'Apoyar el proyecto': 'Support the project',
    'Traducción pendiente': 'Translation pending',
    'traducción pendiente': 'translation pending',
    'Traducción revisada': 'Translation reviewed',

    // Banner fijo de Historia y controles de spoilers
    'Aviso de spoilers de la historia': 'Story spoiler notice',
    'Aviso de spoilers: esta ficha narra la historia completa.':
      'Spoiler warning: this entry tells the whole story.',
    'Incluye el desenlace y la suerte de los personajes. Si aún no has jugado, vuelve cuando la hayas terminado o abre la guía sin spoilers.':
      'It includes the ending and the fate of the characters. If you have not played yet, come back after finishing or open the spoiler-free guide.',
    'guía sin spoilers': 'spoiler-free guide',
    'Contenido con spoilers': 'Spoiler content',
    'Contenido declarado como spoiler': 'Content declared as a spoiler',
    'Mostrar spoilers': 'Show spoilers',
    'Ocultar spoilers': 'Hide spoilers',

    // Etiquetas de canon: equivalencias fijas, nunca inventadas
    'CONFIRMADO': 'CONFIRMED',
    'DOCUMENTADO': 'DOCUMENTED',
    'HISTÓRICO': 'HISTORICAL',
    'PROPUESTA': 'PROPOSED',
    'PENDIENTE': 'PENDING',
    'NO CANON': 'NON-CANON',

    // Pie y títulos
    'Braviestale Wiki — Guía del mundo y sus personajes':
      'Braviestale Wiki — Guide to the world and its characters',
    'Braviestale Wiki · archivo de personajes, lugares e historias':
      'Braviestale Wiki · archive of characters, places and stories',
    'Una guía hecha para explorar y desarrollar el mundo de Braviestale':
      'A guide made to explore and develop the world of Braviestale',
  });

  /* Inyección opcional de claves (window.WIKI_EN_UI o registerUI) para pruebas
   * y para el exportador estático; nunca sustituye el diccionario base. */
  function registerUI(diccionario) {
    if (diccionario && typeof diccionario === 'object') Object.assign(english, diccionario);
  }
  registerUI(window.WIKI_EN_UI);

  let pageLanguage = 'es';
  const queryLang = new URLSearchParams(location.search).get('lang');
  if (queryLang === 'en' || queryLang === 'es') {
    pageLanguage = queryLang;
  } else if (/(^|\/)en(\/|$)/.test(location.pathname)) {
    // El export sirve /en/...: la ruta manda sobre un localStorage en español.
    // La SPA usa rutas hash, así que su pathname no contiene este segmento.
    pageLanguage = 'en';
  } else {
    try {
      if (localStorage.getItem('braviestale-language') === 'en') pageLanguage = 'en';
    } catch (_) { /* almacenamiento bloqueado: se respeta ?lang */ }
  }

  const textNodes = [];
  const attrNodes = [];
  const originalText = new WeakMap();
  const originalAttr = new WeakMap();
  const originalHtml = new WeakMap();
  let embeddedArticle = null;
  let pendingNotice = null;
  let applying = false;
  let originalTitle = document.title;
  let titleUpdating = false;

  function tr(text) {
    if (typeof text !== 'string') return text;
    const clave = text.trim();
    return pageLanguage === 'en' && clave && english[clave] ? english[clave] : text;
  }

  function translateText(node) {
    if (!originalText.has(node)) originalText.set(node, node.textContent);
    const texto = originalText.get(node);
    if (pageLanguage !== 'en') {
      if (node.textContent !== texto) node.textContent = texto;
      return;
    }
    const clave = texto.trim();
    const destino = clave && english[clave] ? texto.replace(clave, english[clave]) : texto;
    if (node.textContent !== destino) node.textContent = destino;
  }

  function translateAttrs() {
    for (const { node, attr } of attrNodes) {
      let valores = originalAttr.get(node);
      if (!valores) {
        valores = Object.create(null);
        originalAttr.set(node, valores);
      }
      if (!(attr in valores)) valores[attr] = node.getAttribute(attr);
      const original = valores[attr];
      const destino = pageLanguage === 'en' ? tr(original) : original;
      if (node.getAttribute(attr) !== destino) node.setAttribute(attr, destino);
    }
  }

  function collect() {
    textNodes.length = 0;
    attrNodes.length = 0;
    if (!document.body) return;
    const excluidos = 'script,style,#language-toggle,[data-i18n-article],' +
      'input,textarea,select,[contenteditable="true"]';
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        const padre = node.parentElement;
        if (!padre || padre.closest(excluidos)) return NodeFilter.FILTER_REJECT;
        return node.textContent.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      },
    });
    while (walker.nextNode()) textNodes.push(walker.currentNode);
    document.querySelectorAll('[alt],[aria-label],[title],[placeholder],meta[content]').forEach(node => {
      if (node.closest && node.closest('[data-i18n-article]')) return;
      for (const attr of ['alt', 'aria-label', 'title', 'placeholder', 'content']) {
        if (node.hasAttribute(attr)) attrNodes.push({ node, attr });
      }
    });
  }

  function pendingTranslation() {
    return !!embeddedArticle && embeddedArticle.translation_status === 'pending';
  }

  function ensurePendingNotice() {
    const mensaje = tr('Traducción pendiente');
    if (pendingNotice) {
      if (pendingNotice.textContent !== mensaje) pendingNotice.textContent = mensaje;
      return;
    }
    const destinos = document.querySelectorAll(
      '[data-i18n-article="body"],[data-article-body],main h1.wiki-title');
    const destino = destinos[0] || document.querySelector(
      '[data-i18n-article="body"],[data-article-body],main h1.wiki-title');
    if (!destino || !destino.parentNode) return;
    const aviso = document.createElement('p');
    aviso.id = 'i18n-pending-notice';
    aviso.className = 'text-xs text-wiki-muted';
    aviso.textContent = mensaje;
    destino.parentNode.insertBefore(aviso, destino);
    pendingNotice = aviso;
  }

  function removePendingNotice() {
    if (!pendingNotice) return;
    if (pendingNotice.parentNode) pendingNotice.parentNode.removeChild(pendingNotice);
    pendingNotice = null;
  }

  function applyArticle() {
    if (!embeddedArticle) return;
    if (pendingTranslation()) {
      ensurePendingNotice();
      // El andamio sigue en español: no lo presentamos como si ya estuviera traducido.
      if (pageLanguage === 'en') return;
    } else {
      removePendingNotice();
    }
    const campos = {
      title: embeddedArticle.title,
      summary: embeddedArticle.summary,
      body: embeddedArticle.body,
    };
    const selectores = {
      title: '[data-i18n-article="title"],[data-article-title],main h1.wiki-title',
      summary: '[data-i18n-article="summary"],[data-article-summary]',
      body: '[data-i18n-article="body"],[data-article-body]',
    };
    Object.keys(campos).forEach(campo => {
      const valor = campos[campo];
      if (typeof valor !== 'string') return;
      document.querySelectorAll(selectores[campo]).forEach(node => {
        if (campo === 'body') {
          if (!originalHtml.has(node)) originalHtml.set(node, node.innerHTML);
          if (pageLanguage !== 'en') {
            if (node.innerHTML !== originalHtml.get(node)) node.innerHTML = originalHtml.get(node);
            return;
          }
          let html = valor;
          if (typeof embeddedArticle.body_html === 'string') {
            html = embeddedArticle.body_html;
          } else if (window.marked && typeof window.marked.parse === 'function') {
            html = window.marked.parse(valor);
          }
          if (window.DOMPurify) html = window.DOMPurify.sanitize(html);
          if (node.innerHTML !== html) node.innerHTML = html;
          return;
        }
        if (!originalText.has(node)) originalText.set(node, node.textContent);
        const destino = pageLanguage === 'en' ? valor : originalText.get(node);
        if (node.textContent !== destino) node.textContent = destino;
      });
    });
  }

  function syncAlternateLinks() {
    document.querySelectorAll('link[rel="alternate"][hreflang]').forEach(link => {
      const lang = link.getAttribute('hreflang');
      if (!lang || lang === 'x-default') return;
      const url = new URL(location.href);
      url.searchParams.set('lang', lang);
      link.href = url.pathname + url.search + url.hash;
    });
  }

  function setPageLanguage(lang) {
    pageLanguage = lang === 'en' ? 'en' : 'es';
    document.documentElement.lang = pageLanguage;
    applying = true;
    collect();
    textNodes.forEach(translateText);
    translateAttrs();
    applyArticle();
    applying = false;
    const tituloDestino = pageLanguage === 'en' ? tr(originalTitle) : originalTitle;
    if (document.title !== tituloDestino) {
      titleUpdating = true;
      document.title = tituloDestino;
      titleUpdating = false;
    }
    if (pendingNotice) {
      const avisoDestino = tr('Traducción pendiente');
      if (pendingNotice.textContent !== avisoDestino) pendingNotice.textContent = avisoDestino;
    }
    const toggle = document.getElementById('language-toggle');
    if (toggle) {
      toggle.dataset.language = pageLanguage;
      toggle.setAttribute('aria-label', pageLanguage === 'es'
        ? 'Cambiar idioma a inglés' : 'Switch language to Spanish');
    }
    syncAlternateLinks();
    try { localStorage.setItem('braviestale-language', pageLanguage); } catch (_) { /* opcional */ }
    document.dispatchEvent(new Event('languagechange'));
  }

  /* El exportador incrusta window.WIKI_EN_ARTICLE; sin él no hay red ni efecto. */
  function applyArticleTranslations(slug) {
    const datos = window.WIKI_EN_ARTICLE;
    if (!datos || typeof datos !== 'object') return false;
    if (slug && datos.slug && datos.slug !== slug) return false;
    embeddedArticle = datos;
    applying = true;
    applyArticle();
    applying = false;
    return true;
  }

  window.tr = tr;
  window.setPageLanguage = setPageLanguage;
  window.applyArticleTranslations = applyArticleTranslations;
  window.WIKI_I18N = {
    tr: tr,
    setPageLanguage: setPageLanguage,
    applyArticleTranslations: applyArticleTranslations,
    registerUI: registerUI,
  };

  function init() {
    const toggle = document.getElementById('language-toggle');
    if (toggle) {
      toggle.addEventListener('click', () => {
        setPageLanguage(pageLanguage === 'es' ? 'en' : 'es');
      });
    }
    const title = document.querySelector('title');
    if (title) {
      new MutationObserver(() => {
        if (titleUpdating) return;
        if (pageLanguage === 'es') originalTitle = title.textContent;
        else {
          // textContent siempre sustituye los hijos: aunque el texto sea el
          // mismo genera un mutation y el callback se reencolaría sin fin.
          const destino = tr(title.textContent);
          if (destino !== title.textContent) {
            titleUpdating = true;
            title.textContent = destino;
            titleUpdating = false;
          }
        }
      }).observe(title, { childList: true, characterData: true, subtree: true });
    }
    if (document.body) {
      new MutationObserver(() => {
        if (applying) return;
        applying = true;
        collect();
        textNodes.forEach(translateText);
        translateAttrs();
        applyArticle();
        applying = false;
      }).observe(document.body, { childList: true, subtree: true });
    }
    if (window.WIKI_EN_ARTICLE) applyArticleTranslations(window.WIKI_EN_ARTICLE.slug);
    setPageLanguage(pageLanguage);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
