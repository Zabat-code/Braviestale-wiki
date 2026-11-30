/* Prueba de comportamiento del cliente i18n sin frameworks ni red.
 * Ejecutar: node tests/node_i18n_test.js
 * Also está enlazada desde tests/test_i18n.py para el runner de unittest.
 */
'use strict';
const assert = require('node:assert/strict');
const path = require('node:path');

const I18N_PATH = path.join(__dirname, '..', 'public', 'js', 'i18n.js');

function makeElement(tag, attrs = {}) {
  return {
    tagName: String(tag).toUpperCase(),
    attrs: { ...attrs },
    children: [],
    parentNode: null,
    dataset: {},
    className: '',
    id: attrs.id || '',
    textContent: attrs.textContent || '',
    innerHTML: '',
    getAttribute(name) {
      return Object.prototype.hasOwnProperty.call(this.attrs, name) ? this.attrs[name] : null;
    },
    setAttribute(name, value) {
      this.attrs[name] = String(value);
      if (name === 'id') this.id = String(value);
    },
    hasAttribute(name) {
      return Object.prototype.hasOwnProperty.call(this.attrs, name);
    },
    closest() { return null; },
    addEventListener() {},
    appendChild(node) {
      node.parentNode = this;
      this.children.push(node);
      return node;
    },
    insertBefore(node, ref) {
      node.parentNode = this;
      const idx = ref ? this.children.indexOf(ref) : -1;
      if (idx < 0) this.children.push(node);
      else this.children.splice(idx, 0, node);
      return node;
    },
    removeChild(node) {
      const idx = this.children.indexOf(node);
      if (idx >= 0) this.children.splice(idx, 1);
      node.parentNode = null;
      return node;
    },
  };
}

function findById(node, id) {
  if (!node) return null;
  if (node.id === id) return node;
  for (const hijo of node.children || []) {
    const encontrado = findById(hijo, id);
    if (encontrado) return encontrado;
  }
  return null;
}

function loadI18N(opciones = {}) {
  const search = opciones.search || '';
  const pathname = opciones.pathname || '/wiki';
  const toggle = makeElement('button', { id: 'language-toggle' });
  const documentElement = makeElement('html');
  const body = makeElement('body');
  const destino = makeElement('div', { 'data-i18n-article': 'body' });
  const padre = makeElement('div');
  padre.appendChild(destino);
  body.appendChild(padre);
  const links = (opciones.links || []).map(([hreflang]) =>
    makeElement('link', { rel: 'alternate', hreflang }));
  const eventos = [];
  const guardados = [];
  const observadores = [];
  const title = makeElement('title');
  let textoTitle = 'Braviestale Wiki';
  let escriturasTitle = 0;
  // El <title> real enlaza document.title con textContent; aquí contamos las
  // escrituras para detectar el bucle del observer aunque el texto no cambie.
  Object.defineProperty(title, 'textContent', {
    configurable: true,
    get() { return textoTitle; },
    set(valor) { textoTitle = String(valor); escriturasTitle += 1; },
  });

  const queryAll = (selector) => {
    if (opciones.destino && /data-i18n-article="body"|data-article-body/.test(selector)) {
      return [destino];
    }
    if (selector.includes('link[rel="alternate"]')) return links;
    return [];
  };

  delete require.cache[require.resolve(I18N_PATH)];
  global.window = { WIKI_EN_UI: opciones.ui || {} };
  global.location = {
    search,
    href: `https://example.test${pathname}${search}`,
    pathname,
  };
  global.localStorage = {
    getItem(clave) {
      const almacen = opciones.storage || {};
      return Object.prototype.hasOwnProperty.call(almacen, clave) ? almacen[clave] : null;
    },
    setItem(clave, valor) { guardados.push([clave, valor]); },
  };
  global.document = {
    readyState: 'complete',
    title: 'Braviestale Wiki',
    documentElement,
    body,
    getElementById(id) { return id === 'language-toggle' ? toggle : null; },
    querySelector(selector) {
      if (selector === 'title') return title;
      if (opciones.destino && selector.includes('data-i18n-article="body"')) return destino;
      return null;
    },
    querySelectorAll: queryAll,
    createElement(tag) { return makeElement(tag); },
    createTreeWalker() { return { nextNode() { return null; } }; },
    addEventListener() {},
    dispatchEvent(evento) { eventos.push(evento.type); },
  };
  global.NodeFilter = { SHOW_TEXT: 4, FILTER_ACCEPT: 1, FILTER_REJECT: 2 };
  global.MutationObserver = class {
    constructor(callback) { this.callback = callback; }
    observe(target, opciones) {
      observadores.push({ target, callback: this.callback, opciones });
    }
    disconnect() {}
    takeRecords() { return []; }
  };
  require(I18N_PATH);
  return {
    toggle, eventos, guardados, links, body, title, observadores,
    escriturasTitle: () => escriturasTitle,
  };
}

// 1. ?lang=en gana sobre un localStorage que pedía español; diccionario inyectado.
let ctx = loadI18N({
  search: '?lang=en',
  storage: { 'braviestale-language': 'es' },
  ui: { 'Saludo de prueba': 'Test greeting' },
});
assert.equal(global.document.documentElement.lang, 'en');
assert.equal(global.window.tr('Guía'), 'Guide');
assert.equal(global.window.tr('PENDIENTE'), 'PENDING');
assert.equal(global.window.tr('Saludo de prueba'), 'Test greeting');
assert.equal(global.window.tr('  Guía  '), 'Guide');
assert.equal(ctx.guardados[0][1], 'en');

// Registro dinámico de claves y Event de cambio de idioma.
global.window.WIKI_I18N.registerUI({ 'Dinámico': 'Dynamic' });
global.window.setPageLanguage('es');
assert.equal(global.document.documentElement.lang, 'es');
assert.equal(global.window.tr('Dinámico'), 'Dinámico');
global.window.setPageLanguage('en');
assert.equal(global.window.tr('Dinámico'), 'Dynamic');
assert.ok(ctx.eventos.includes('languagechange'));

// 2. Sin querystring, localStorage decide; con ?lang=es, la query gana.
ctx = loadI18N({ storage: { 'braviestale-language': 'en' } });
assert.equal(global.document.documentElement.lang, 'en');
assert.equal(global.window.tr('Historia'), 'History');
ctx = loadI18N({ search: '?lang=es', storage: { 'braviestale-language': 'en' } });
assert.equal(global.document.documentElement.lang, 'es');
assert.equal(global.window.tr('Guía'), 'Guía');

// 2b. La ruta /en/ del export fija inglés aunque localStorage pida español.
ctx = loadI18N({
  pathname: '/Braviestale-wiki/en/wiki/mira/',
  storage: { 'braviestale-language': 'es' },
});
assert.equal(global.document.documentElement.lang, 'en');

// 2c. Un ?lang=es explícito gana sobre la ruta /en/.
ctx = loadI18N({
  pathname: '/Braviestale-wiki/en/wiki/mira/',
  search: '?lang=es',
  storage: { 'braviestale-language': 'es' },
});
assert.equal(global.document.documentElement.lang, 'es');

// 2d. Sin segmento /en/, la ruta no cambia lo que pide localStorage.
ctx = loadI18N({
  pathname: '/Braviestale-wiki/wiki/mira/',
  storage: { 'braviestale-language': 'es' },
});
assert.equal(global.document.documentElement.lang, 'es');

// 2e. El observer del <title> no reasigna un texto ya traducido (bucle infinito).
ctx = loadI18N();
ctx.title.textContent = 'Braviestale Wiki — Guide to the world and its characters';
const escriturasAntes = ctx.escriturasTitle();
global.window.setPageLanguage('en');
const observerTitle = ctx.observadores.find(entry => entry.target === ctx.title);
assert.ok(observerTitle, 'debe observarse el <title>');
assert.equal(ctx.title.textContent,
  'Braviestale Wiki — Guide to the world and its characters');
// Los callbacks se entregan en un microtask, con titleUpdating ya a false.
observerTitle.callback();
observerTitle.callback();
observerTitle.callback();
assert.equal(ctx.escriturasTitle(), escriturasAntes,
  'el observer no debe escribir en <title> si la traducción es idéntica');

// 3. Sin window.WIKI_EN_ARTICLE: applyArticleTranslations es un no-op seguro.
ctx = loadI18N();
assert.equal(global.window.WIKI_EN_ARTICLE, undefined);
assert.equal(global.window.applyArticleTranslations('mira'), false);
assert.equal(findById(ctx.body, 'i18n-pending-notice'), null);

// 4. Con andamio pending: aviso visible en inglés; con reviewed: se retira.
ctx = loadI18N({
  search: '?lang=en',
  destino: true,
  links: [['en'], ['es'], ['x-default']],
});
global.window.WIKI_EN_ARTICLE = {
  slug: 'mira', title: 'Mira', body: 'Cuerpo ES', translation_status: 'pending',
};
assert.equal(global.window.applyArticleTranslations('mira'), true);
assert.equal(findById(ctx.body, 'i18n-pending-notice').textContent, 'Translation pending');
assert.equal(ctx.links[0].href, '/wiki?lang=en');
assert.equal(ctx.links[1].href, '/wiki?lang=es');
assert.equal(ctx.links[2].href, undefined, 'x-default no debe llevar lang=x-default');

global.window.WIKI_EN_ARTICLE = {
  slug: 'mira', title: 'Mira (EN)', body: 'English body', translation_status: 'reviewed',
};
assert.equal(global.window.applyArticleTranslations('mira'), true);
assert.equal(findById(ctx.body, 'i18n-pending-notice'), null);

console.log('node_i18n_test.js: OK');
