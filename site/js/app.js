/**
 * Braviestale Wiki - Client Application
 */

const API_BASE = '/api';

// Application state
let currentArticle = null;
let editorMeta = {};
let categories = [];
let allArticleIndex = [];
let editEnabled = false;
let spoilersHidden = true;

// DOM Elements
const mainContent = document.getElementById('mainContent');
const categoryList = document.getElementById('categoryList');
const mobileCategoryList = document.getElementById('mobileCategoryList');
const searchInput = document.getElementById('searchInput');
const searchResults = document.getElementById('searchResults');
const editorModal = document.getElementById('editorModal');
const articleForm = document.getElementById('articleForm');
const mobileDrawer = document.getElementById('mobileDrawer');

const DEFAULT_DESCRIPTION = 'Personajes, lugares, sistemas y canon de Braviestale, con procedencia y estados de cada dato.';
const SPOILER_MARKER_RE = /^\s*<!--\s*spoiler\s*-->\s*$/i;
const SIN_DATOS = 'Información aún no disponible';

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
  // IMG-01: si una miniatura falta o se rompe, se sustituye por el fallback.
  document.addEventListener('error', (evento) => {
    const img = evento.target;
    if (!(img instanceof HTMLImageElement) || img.dataset.fallback) return;
    img.dataset.fallback = '1';
    const padre = img.parentElement;
    if (!padre) return;
    const fallback = document.createElement('div');
    fallback.className = 'sin-ilustracion sin-ilustracion--compacta';
    fallback.setAttribute('role', 'img');
    fallback.setAttribute('aria-label', 'Sin ilustración');
    fallback.textContent = 'Sin ilustración';
    padre.replaceChild(fallback, img);
  }, true);

  spoilersHidden = localStorage.getItem('wiki-spoilers') !== 'shown';
  document.body.classList.toggle('hide-spoilers', spoilersHidden);

  // FE-05: los controles de edición solo existen si el servidor los habilitó.
  const config = await fetchJSON(`${API_BASE}/config`);
  editEnabled = Boolean(config && config.edit_enabled);

  await loadArticleIndex();
  await loadCategories();
  setupSearch();
  setupSearchShortcuts();
  setupLightbox();
  setupEditor();
  setupMobileMenu();
  setupFootnoteAnchors();
  setupNavigation();
  window.addEventListener('hashchange', handleRoute);
  window.addEventListener('popstate', handleRoute);
  handleRoute();
});

function setupSearchShortcuts() {
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      if (searchResults) searchResults.classList.add('hidden');
      closeLightbox();
      return;
    }
    if (event.key === '/' && !event.ctrlKey && !event.metaKey && !event.altKey) {
      const tag = (document.activeElement?.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea' || tag === 'select' || document.activeElement?.isContentEditable) return;
      if (searchInput) {
        event.preventDefault();
        searchInput.focus();
        searchInput.select();
      }
    }
  });
}

function closeLightbox() {
  const modal = document.getElementById('artLightbox');
  if (modal) modal.classList.add('hidden');
}

function openLightbox(src, title, subtitle = '') {
  const modal = document.getElementById('artLightbox');
  const img = document.getElementById('artLightboxImg');
  const titleEl = document.getElementById('artLightboxTitle');
  const subEl = document.getElementById('artLightboxSubtitle');
  if (!modal || !img || !src) return;
  img.src = src;
  img.alt = title || '';
  if (titleEl) titleEl.textContent = title || '';
  if (subEl) {
    subEl.textContent = subtitle || '';
    subEl.classList.toggle('hidden', !subtitle);
  }
  modal.classList.remove('hidden');
  if (window.lucide) lucide.createIcons();
}

function setupLightbox() {
  const modal = document.getElementById('artLightbox');
  const btnClose = document.getElementById('btnCloseLightbox');
  if (btnClose) btnClose.addEventListener('click', closeLightbox);
  if (modal) {
    modal.addEventListener('click', (event) => {
      if (event.target === modal) closeLightbox();
    });
  }
  mainContent.addEventListener('click', (event) => {
    const trigger = event.target.closest('[data-lightbox-src]');
    if (!trigger) return;
    openLightbox(
      trigger.getAttribute('data-lightbox-src'),
      trigger.getAttribute('data-lightbox-title') || '',
      trigger.getAttribute('data-lightbox-subtitle') || ''
    );
  });
}

// FE-02 / SEG-01: navegación con URLs reales, compatible con las antiguas rutas #/.
function wikiHref(path) {
  return '/' + String(path || '').replace(/^#\/?/, '').replace(/^\/+/, '');
}

function navigate(path, replace = false) {
  const url = wikiHref(path);
  if (replace) history.replaceState({}, '', url);
  else history.pushState({}, '', url);
  handleRoute();
}

function setupNavigation() {
  document.addEventListener('click', (event) => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const enlace = event.target.closest('a[href^="#/"]');
    if (!enlace) return;
    event.preventDefault();
    navigate(enlace.getAttribute('href'));
  });
}

function parseLocation() {
  const ruta = decodeURIComponent(location.pathname || '').replace(/^\/+/, '');
  if (ruta && !ruta.includes('.')) {
    const partes = ruta.split('/');
    return { route: partes[0] || '', param: partes[1] || '' };
  }
  const partes = (location.hash || '#/').replace(/^#\/?/, '').split('/');
  return { route: partes[0] || '', param: partes[1] || '' };
}

function setPageMeta(title, description) {
  document.title = title ? `${title} — Braviestale Wiki` : 'Braviestale Wiki — Guía del mundo y sus personajes';
  const desc = description || DEFAULT_DESCRIPTION;
  let meta = document.querySelector('meta[name="description"]');
  if (!meta) {
    meta = document.createElement('meta');
    meta.name = 'description';
    document.head.appendChild(meta);
  }
  meta.content = desc;
  ['og:title', 'og:description'].forEach(prop => {
    let tag = document.querySelector(`meta[property="${prop}"]`);
    if (!tag) {
      tag = document.createElement('meta');
      tag.setAttribute('property', prop);
      document.head.appendChild(tag);
    }
    tag.content = prop === 'og:title' ? document.title : desc;
  });
}

// MOBILE DRAWER
function setupMobileMenu() {
  const btnOpen = document.getElementById('btnMobileMenu');
  const btnClose = document.getElementById('btnCloseMobileMenu');
  const backdrop = document.getElementById('mobileDrawerBackdrop');

  const close = () => mobileDrawer && mobileDrawer.classList.add('hidden');
  const open = () => mobileDrawer && mobileDrawer.classList.remove('hidden');

  if (btnOpen) btnOpen.addEventListener('click', open);
  if (btnClose) btnClose.addEventListener('click', close);
  if (backdrop) backdrop.addEventListener('click', close);
  if (mobileCategoryList) {
    mobileCategoryList.addEventListener('click', (e) => {
      if (e.target.closest('a')) close();
    });
  }
}

// ROUTING
function handleRoute() {
  const { route, param } = parseLocation();
  window.scrollTo({ top: 0 });

  // Enlaces antiguos a la categoría dividida en «regiones» y «facciones».
  if (route === 'category' && param === 'facciones-reinos') {
    navigate('/category/regiones', true);
    return;
  }

  updateActiveNav(route, param);
  const known = allArticleIndex.find(a => a.slug === param);
  const cat = categories.find(c => c.slug === param);
  const titulos = { indice: 'Índice A–Z', biblia: 'Biblia de Braviestale' };

  if (route === 'wiki' && param) {
    setPageMeta(known ? known.title : param, known ? known.summary : DEFAULT_DESCRIPTION);
    loadArticle(param);
  } else if (route === 'category' && param) {
    setPageMeta(cat ? cat.name : param, cat ? cat.description : DEFAULT_DESCRIPTION);
    loadCategoryGrid(param);
  } else {
    setPageMeta(titulos[route] || '', DEFAULT_DESCRIPTION);
    if (route === 'indice') loadIndexPage();
    else if (route === 'biblia') loadBibliaPage();
    else loadHomePage();
  }
}

function updateActiveNav(route, param) {
  const destacadas = new Set(['guia', 'historia']);
  const activeKey = route === 'category' ? param : (route === 'indice' || route === 'biblia') ? route : '';
  document.querySelectorAll('[data-nav]').forEach(el => {
    const clave = el.dataset.nav;
    const esDestacada = destacadas.has(clave) && route === 'category';
    const isActive = activeKey && (clave === activeKey || (esDestacada && clave === param));
    el.classList.toggle('nav-link-active', Boolean(isActive));
  });
}

// API CALLS
async function fetchJSON(url) {
  try {
    const res = await fetch(url, { headers: { Accept: 'application/json' } });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('Fetch error:', err);
    return null;
  }
}

function getWriteToken() {
  let token = sessionStorage.getItem('wiki-token');
  if (!token) {
    token = (window.prompt('Token de escritura de la wiki:') || '').trim();
    if (token) sessionStorage.setItem('wiki-token', token);
  }
  return token;
}

async function apiPost(url, payload) {
  const token = getWriteToken();
  if (!token) throw new Error('Se necesita el token de escritura');
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Wiki-Token': token },
    body: JSON.stringify(payload)
  });
  return res.json();
}

// CACHE ALL ARTICLES FOR CROSS-LINKING
async function loadArticleIndex() {
  // La wiki tiene más de 400 entradas: cargarlas todas permite los enlaces
  // cruzados y el índice A–Z sin dejar fuera a los habitantes postdemo.
  allArticleIndex = await fetchJSON(`${API_BASE}/articles?limit=5000`) || [];
}

// CROSS-LINK FUNCTION (FE-01): delimitadores Unicode y control de capitalización.
const NOLINK_TITLES = new Set([
  'mira', 'dolor', 'soldado', 'viajera', 'minero', 'troll', 'nico', 'único', 'canónico'
]);

function linkifyWikiLinks(html, currentTitle) {
  if (!allArticleIndex || allArticleIndex.length === 0) return html;

  const articles = allArticleIndex
    .filter(a => a.title && !NOLINK_TITLES.has(a.title.toLowerCase()) &&
      (!currentTitle || a.title.toLowerCase() !== currentTitle.toLowerCase()))
    .sort((a, b) => b.title.length - a.title.length);
  if (articles.length === 0) return html;

  const doc = new DOMParser().parseFromString(`<body>${html}</body>`, 'text/html');
  const nameMap = new Map(articles.map(a => [a.title.toLowerCase(), a]));
  const escapedNames = articles.map(a => a.title.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  const regex = new RegExp(`(?<![\\p{L}\\p{N}_])(${escapedNames.join('|')})(?![\\p{L}\\p{N}_])`, 'giu');
  const skipTags = new Set(['a', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']);

  function walkNode(node) {
    if (node.nodeType === Node.ELEMENT_NODE) {
      if (skipTags.has(node.tagName.toLowerCase())) return;
      Array.from(node.childNodes).forEach(walkNode);
      return;
    }
    if (node.nodeType !== Node.TEXT_NODE) return;
    const text = node.textContent;
    regex.lastIndex = 0;
    if (!regex.test(text)) return;
    regex.lastIndex = 0;

    const frag = doc.createDocumentFragment();
    let lastIndex = 0;
    let match;
    while ((match = regex.exec(text)) !== null) {
      const entry = nameMap.get(match[0].toLowerCase());
      if (!entry) continue;
      // Títulos de una sola palabra exigen la capitalización exacta: evita "canónico" → Nico.
      if (!entry.title.includes(' ') && match[0] !== entry.title) continue;
      if (match.index > lastIndex) frag.appendChild(doc.createTextNode(text.slice(lastIndex, match.index)));
      const a = doc.createElement('a');
      a.href = `#/wiki/${encodeURIComponent(entry.slug)}`;
      a.className = 'wiki-link';
      a.textContent = match[0];
      frag.appendChild(a);
      lastIndex = match.index + match[0].length;
    }
    if (lastIndex < text.length) frag.appendChild(doc.createTextNode(text.slice(lastIndex)));
    node.parentNode.replaceChild(frag, node);
    regex.lastIndex = 0;
  }

  walkNode(doc.body);
  return doc.body.innerHTML;
}

// Utilidades de presentación (SEG-02 / FE-04).
function escapeHtml(texto) {
  return String(texto ?? '').replace(/[&<>"']/g, ch => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[ch]));
}

// IMG-02/IMG-04: las tarjetas usan miniaturas 256px; la ficha usa la imagen
// completa. Nunca se muestra un retrato provisional: se prefiere el fallback.
function thumbUrl(ruta) {
  if (!ruta || !String(ruta).startsWith('/assets/')) return '';
  return String(ruta).replace('/assets/', '/assets/thumbs/').replace(/\.(png|jpe?g)$/i, '.webp');
}

function fallbackImagen(titulo, compacta = false) {
  const inicial = escapeHtml((titulo || '?').trim().charAt(0).toUpperCase() || '?');
  const tamano = compacta ? 'w-9 h-9 text-base' : 'w-16 h-16 text-2xl';
  return `<div class="sin-ilustracion ${tamano}" role="img" aria-label="Sin ilustración">
    <span aria-hidden="true">${inicial}</span>
    <small>Sin ilustración</small>
  </div>`;
}

const HTML_TAGS_PERMITIDOS = [
  'p', 'a', 'code', 'pre', 'em', 'strong', 'b', 'i', 'ul', 'ol', 'li',
  'blockquote', 'h2', 'h3', 'h4', 'h5', 'table', 'thead', 'tbody', 'tr', 'th', 'td',
  'sup', 'sub', 'br', 'hr', 'div', 'span', 'img', 'figure', 'figcaption', 'details', 'summary'
];

function sanitizeRendered(html) {
  if (!html) return '';
  if (window.DOMPurify) {
    const limpio = DOMPurify.sanitize(String(html), {
      ALLOWED_TAGS: HTML_TAGS_PERMITIDOS,
      ALLOWED_ATTR: ['href', 'title', 'alt', 'src', 'width', 'height', 'loading', 'colspan', 'rowspan', 'class', 'id'],
      ALLOWED_URI_REGEXP: /^(?:https?:|mailto:|#|\/)/i,
      FORBID_TAGS: ['script', 'style', 'iframe', 'form', 'input', 'button', 'svg', 'math'],
      KEEP_CONTENT: true
    });
    const doc = new DOMParser().parseFromString(`<div>${limpio}</div>`, 'text/html');
    doc.querySelectorAll('*').forEach(el => {
      // Sin clases arbitrarias que suplanten la interfaz; ids solo de notas al pie.
      [...el.attributes].forEach(attr => {
        const n = attr.name.toLowerCase();
        if (n === 'class') {
          const safe = attr.value.split(/\s+/).filter(c => /^[a-zA-Z][\w-]{0,60}$/.test(c)).slice(0, 8);
          if (safe.length) el.setAttribute('class', safe.join(' ')); else el.removeAttribute('class');
        } else if (n === 'id' && !/^(?:fn|ref)\d+$/.test(attr.value)) {
          el.removeAttribute('id');
        }
      });
      if (el.tagName === 'IMG') {
        const src = el.getAttribute('src') || '';
        if (!src.startsWith('/assets/')) el.remove();
        else {
          el.setAttribute('loading', 'lazy');
          el.setAttribute('decoding', 'async');
        }
      }
    });
    return doc.body.innerHTML;
  }
  // Fallback sin DOMPurify: solo texto.
  return escapeHtml(String(html).replace(/<[^>]*>/g, ''));
}

function slugifyHeading(texto) {
  return String(texto || '')
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'seccion';
}

// SECTION PARSER FOR ACCORDIONS
function parseMarkdownIntoTabs(markdown, categorySlug = '') {
  const lines = markdown.split('\n');

  const introLines = [];
  const sections = [];
  let currentSection = null;
  let pastFirstHeading = false;
  let spoilerPendiente = false;

  for (const line of lines) {
    // CON-02: el spoiler se declara con <!-- spoiler -->, nunca se adivina.
    if (SPOILER_MARKER_RE.test(line)) {
      spoilerPendiente = true;
      continue;
    }
    const h2Match = line.match(/^##\s+(.+)$/);
    if (h2Match) {
      pastFirstHeading = true;
      if (currentSection) sections.push(currentSection);
      currentSection = { heading: h2Match[1].trim(), lines: [], spoiler: spoilerPendiente };
      spoilerPendiente = false;
    } else if (!pastFirstHeading) {
      introLines.push(line);
    } else if (currentSection) {
      currentSection.lines.push(line);
    }
  }
  if (currentSection) sections.push(currentSection);

  const esLore = !String(categorySlug).startsWith('personajes');
  const groupKeywords = esLore ? {
    estado: ['estado del canon', 'estado y fuentes'],
    biografia: ['historia', 'origen', 'ciclo', 'desenlace', 'contexto'],
    referencias: ['referencia', 'referencias', 'notas', 'citas'],
    detalles: ['deidad', 'dones', 'sombra', 'fases', 'regla', 'equipo', 'habilidad', 'datos'],
  } : {
    estado: ['estado del canon', 'estado y fuentes'],
    biografia: ['función', 'funcion', 'arco', 'historia', 'origen', 'rol', 'edad', 'lugar', 'trayectoria', 'pasado'],
    personalidad: ['personalidad', 'voz', 'diálogo', 'dialogo', 'subtexto', 'carácter', 'caracter', 'rasgo', 'amorosa', 'amor'],
    curiosidades: ['curiosidad', 'anécdota', 'anecdota', 'trivia'],
    referencias: ['referencia', 'referencias', 'notas', 'citas'],
    detalles: ['relaciones', 'aliados', 'enemigos', 'canon', 'regla', 'equipo', 'don', 'habilidad', 'datos'],
  };

  const tabs = { biografia: [], estado: [], personalidad: [], detalles: [], curiosidades: [], referencias: [] };

  for (const section of sections) {
    const h = section.heading.toLowerCase();
    let assigned = false;
    for (const [group, keywords] of Object.entries(groupKeywords)) {
      if (keywords.some(kw => h.includes(kw))) {
        tabs[group].push(section);
        assigned = true;
        break;
      }
    }
    if (!assigned) {
      tabs.detalles.push(section);
    }
  }

  return { introLines, tabs, sections };
}

function renderSections(sections, idsPorSeccion) {
  if (sections.length === 0) return '';
  return sections.map(sec => {
    const body = sanitizeRendered(marked.parse(sec.lines.join('\n')));
    return `<h2 id="${idsPorSeccion?.get(sec) || slugifyHeading(sec.heading)}">${escapeHtml(sec.heading)}</h2>\n${body}`;
  }).join('\n');
}

// CATEGORIES IN SIDEBAR & MOBILE DRAWER
async function loadCategories() {
  categories = await fetchJSON(`${API_BASE}/categories`) || [];
  const porSlug = slug => categories.find(c => c.slug === slug);
  const destacadasHtml = `
    <a href="#/category/guia" data-nav="guia" class="flex items-center justify-between px-3 py-2 rounded border border-transparent text-wiki-muted hover:bg-wiki-surface/70 hover:text-wiki-accentLight transition text-xs font-medium group">
      <div class="flex items-center gap-2">
        <i data-lucide="compass" class="w-3.5 h-3.5 text-wiki-accent group-hover:scale-110 transition"></i>
        <span>${escapeHtml(porSlug('guia')?.name || 'Guía')}</span>
      </div>
      <span class="bg-wiki-deep border border-wiki-border/60 px-1.5 py-0.5 rounded text-[10px] text-wiki-muted font-mono">${Number(porSlug('guia')?.article_count) || 0}</span>
    </a>
    <a href="#/category/historia" data-nav="historia" class="flex items-center justify-between px-3 py-2 rounded border border-transparent text-wiki-muted hover:bg-wiki-surface/70 hover:text-wiki-accentLight transition text-xs font-medium group">
      <div class="flex items-center gap-2">
        <i data-lucide="scroll-text" class="w-3.5 h-3.5 text-wiki-accent group-hover:scale-110 transition"></i>
        <span>${escapeHtml(porSlug('historia')?.name || 'Historia')}</span>
      </div>
      <span class="bg-wiki-deep border border-wiki-border/60 px-1.5 py-0.5 rounded text-[10px] text-wiki-muted font-mono">${Number(porSlug('historia')?.article_count) || 0}</span>
    </a>
  `;
  const navHtml = `
    <a href="#/indice" data-nav="indice" class="flex items-center justify-between px-3 py-2 rounded border border-transparent text-wiki-accent hover:bg-wiki-surface/70 hover:text-wiki-accentLight transition text-xs font-bold group">
      <div class="flex items-center gap-2">
        <i data-lucide="list" class="w-3.5 h-3.5 text-wiki-accent"></i>
        <span>Índice A–Z</span>
      </div>
      <span class="bg-wiki-deep border border-wiki-border/60 px-1.5 py-0.5 rounded text-[10px] text-wiki-muted font-mono">${allArticleIndex.length || ''}</span>
    </a>
    ${destacadasHtml}
  ` + categories.filter(cat => cat.slug !== 'guia' && cat.slug !== 'historia').map(cat => `
    <a href="#/category/${encodeURIComponent(cat.slug)}" data-nav="${escapeHtml(cat.slug)}" class="flex items-center justify-between px-3 py-2 rounded border border-transparent text-wiki-muted hover:bg-wiki-surface/70 hover:text-wiki-accentLight transition text-xs font-medium group">
      <div class="flex items-center gap-2">
        <i data-lucide="${/^[a-z0-9-]+$/.test(cat.icon || '') ? escapeHtml(cat.icon) : 'folder'}" class="w-3.5 h-3.5 text-wiki-accent group-hover:scale-110 transition"></i>
        <span>${escapeHtml(cat.name)}</span>
      </div>
      <span class="bg-wiki-deep border border-wiki-border/60 px-1.5 py-0.5 rounded text-[10px] text-wiki-muted font-mono">${Number(cat.article_count) || 0}</span>
    </a>
  `).join('');

  categoryList.innerHTML = navHtml;
  if (mobileCategoryList) mobileCategoryList.innerHTML = navHtml;

  const select = document.getElementById('formCategory');
  if (select) {
    select.innerHTML = categories.map(c =>
      `<option value="${escapeHtml(c.slug)}">${escapeHtml(c.name)}</option>`).join('');
  }
  if (window.lucide) lucide.createIcons();
}

// HOME PAGE
async function loadHomePage() {
  mainContent.innerHTML = `
    <div class="space-y-8 animate-fadeIn">
      <!-- Hero Banner -->
      <div class="relative rounded-xl overflow-hidden border border-wiki-border bg-gradient-to-br from-[#2d2318] via-wiki-card to-wiki-deep p-6 sm:p-8 shadow-2xl">
        <div class="max-w-2xl">
          <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-wiki-accent/10 border border-wiki-accent/35 text-wiki-accent text-xs font-semibold uppercase tracking-wider mb-4">
            <span class="w-2 h-2 rounded-full bg-wiki-accent animate-pulse"></span> Guía de personajes y del mundo
          </div>
          <h1 class="wiki-title text-3xl sm:text-4xl font-extrabold text-wiki-accentLight tracking-tight mb-3">
            Braviestale <span class="bg-gradient-to-r from-[#fff1d4] to-[#c49f54] bg-clip-text text-transparent">Wiki</span>
          </h1>
          <p class="text-wiki-muted text-sm sm:text-base leading-relaxed mb-6">
            Un archivo para descubrir <strong class="text-wiki-accentLight">Braviestale</strong>: quiénes son sus personajes, qué los une, qué lugares los cambian y por qué cada historia importa. Reúne <strong class="text-wiki-accent">${allArticleIndex.length || '100+'}</strong> entradas para leer el mundo como una gran saga.
          </p>
          <div class="flex flex-wrap gap-3">
            <a href="#/wiki/kael" class="px-5 py-2.5 wiki-btn-primary text-sm rounded-lg flex items-center gap-2">
              <i data-lucide="user" class="w-4 h-4"></i> Conocer a Kael
            </a>
            <a href="#/category/personajes-principales" class="px-4 py-2.5 bg-wiki-surface/80 hover:bg-wiki-surface text-wiki-accentLight font-semibold text-sm rounded-lg border border-wiki-border transition flex items-center gap-2">
              <i data-lucide="users" class="w-4 h-4 text-wiki-accent"></i> Compañeros Principales
            </a>
            <a href="#/category/regiones" class="px-4 py-2.5 bg-wiki-surface/80 hover:bg-wiki-surface text-wiki-accentLight font-semibold text-sm rounded-lg border border-wiki-border transition flex items-center gap-2">
              <i data-lucide="map" class="w-4 h-4 text-emerald-300"></i> Regiones
            </a>
            <a href="#/category/facciones" class="px-4 py-2.5 bg-wiki-surface/80 hover:bg-wiki-surface text-wiki-accentLight font-semibold text-sm rounded-lg border border-wiki-border transition flex items-center gap-2">
              <i data-lucide="shield" class="w-4 h-4 text-sky-300"></i> Facciones
            </a>
            <a href="#/category/bestiario-enemigos" class="px-4 py-2.5 bg-wiki-surface/80 hover:bg-wiki-surface text-wiki-accentLight font-semibold text-sm rounded-lg border border-wiki-border transition flex items-center gap-2">
              <i data-lucide="skull" class="w-4 h-4 text-rose-400"></i> Bestiario
            </a>
          </div>
        </div>
      </div>

      <!-- UX-04: bloques de portal, sin spoilers -->
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div class="bg-wiki-card border border-wiki-border rounded-lg p-4">
          <h2 class="wiki-title text-sm font-bold text-wiki-accent mb-2">Empieza aquí</h2>
          <div class="flex flex-col gap-1.5 text-xs text-wiki-muted">
            <a href="/wiki/kael" class="hover:text-wiki-accentLight">Kael, el protagonista</a>
            <a href="/wiki/mira" class="hover:text-wiki-accentLight">Mira y el Don del Agua</a>
            <a href="/category/regiones" class="hover:text-wiki-accentLight">Las regiones del mundo</a>
          </div>
        </div>
        <div class="bg-wiki-card border border-wiki-border rounded-lg p-4">
          <h2 class="wiki-title text-sm font-bold text-wiki-accent mb-2">Artículo aleatorio</h2>
          <p class="text-xs text-wiki-muted mb-3">Abre una entrada al azar de la enciclopedia.</p>
          <button type="button" id="btnRandomArticle" class="text-xs px-3 py-1.5 wiki-btn-primary rounded">Descubrir</button>
        </div>
        <div class="bg-wiki-card border border-wiki-border rounded-lg p-4">
          <h2 class="wiki-title text-sm font-bold text-wiki-accent mb-2">Cambios recientes</h2>
          <div id="recentChanges" class="flex flex-col gap-1 text-xs text-wiki-muted">Cargando…</div>
        </div>
      </div>

      <!-- Categories Highlights -->
      <div>
        <h2 class="wiki-title text-xl font-bold text-wiki-accentLight mb-4 flex items-center gap-2 border-b border-wiki-border pb-2">
          <i data-lucide="grid" class="w-5 h-5 text-wiki-accent"></i> Secciones de la Enciclopedia
        </h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          ${categories.map(c => `
            <a href="#/category/${encodeURIComponent(c.slug)}" class="bg-wiki-card border border-wiki-border hover:border-wiki-accent/80 p-5 rounded-xl transition shadow hover:shadow-xl group">
              <div class="flex items-center justify-between mb-3">
                <div class="w-10 h-10 rounded-lg bg-wiki-accent/10 border border-wiki-border/70 text-wiki-accent flex items-center justify-center group-hover:bg-wiki-accent group-hover:text-wiki-dark transition">
                  <i data-lucide="${/^[a-z0-9-]+$/.test(c.icon || '') ? escapeHtml(c.icon) : 'folder'}" class="w-5 h-5"></i>
                </div>
                <span class="text-xs font-mono bg-wiki-deep border border-wiki-border/70 px-2.5 py-1 rounded-full text-wiki-muted">
                  ${Number(c.article_count) || 0} entradas
                </span>
              </div>
              <h3 class="font-bold text-wiki-accentLight group-hover:text-wiki-accent text-base mb-1 transition">${escapeHtml(c.name)}</h3>
              <p class="text-xs text-wiki-muted leading-relaxed">${escapeHtml(c.description || '')}</p>
            </a>
          `).join('')}
          <a href="#/biblia" class="bg-wiki-card border border-wiki-border hover:border-wiki-accent/80 p-5 rounded-xl transition shadow hover:shadow-xl group">
            <div class="flex items-center justify-between mb-3">
              <div class="w-10 h-10 rounded-lg bg-wiki-accent/10 border border-wiki-border/70 text-wiki-accent flex items-center justify-center">
                <i data-lucide="library" class="w-5 h-5"></i>
              </div>
              <span class="text-xs font-mono bg-wiki-deep border border-wiki-border/70 px-2.5 py-1 rounded-full text-wiki-muted">Biblia</span>
            </div>
            <h3 class="font-bold text-wiki-accentLight text-base mb-1">Biblia única</h3>
            <p class="text-xs text-wiki-muted leading-relaxed">Una búsqueda con estados y procedencia sobre todo el material.</p>
          </a>
        </div>
      </div>

      <!-- Featured Party Grid -->
      <div>
        <h2 class="wiki-title text-xl font-bold text-wiki-accentLight mb-4 flex items-center gap-2 border-b border-wiki-border pb-2">
          <i data-lucide="users" class="w-5 h-5 text-wiki-accent"></i> Personajes principales
        </h2>
        <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4" id="homePartyCards">
          <!-- Loaded dynamically -->
        </div>
      </div>
    </div>
  `;

  if (window.lucide) lucide.createIcons();

  const randomBtn = document.getElementById('btnRandomArticle');
  if (randomBtn) {
    randomBtn.setAttribute('aria-label', 'Abrir un artículo aleatorio');
    randomBtn.addEventListener('click', () => {
      if (!allArticleIndex.length) return;
      const elegido = allArticleIndex[Math.floor(Math.random() * allArticleIndex.length)];
      navigate(`/wiki/${encodeURIComponent(elegido.slug)}`);
    });
  }
  const recent = document.getElementById('recentChanges');
  if (recent) {
    const recientes = [...allArticleIndex].filter(a => a.updated_at).sort((a, b) =>
      String(b.updated_at).localeCompare(String(a.updated_at))).slice(0, 4);
    recent.innerHTML = recientes.length
      ? recientes.map(a => `<a href="#/wiki/${encodeURIComponent(a.slug)}" class="hover:text-wiki-accentLight truncate">${escapeHtml(a.title)}</a>`).join('')
      : '<span>Sin cambios registrados.</span>';
  }

  const partyArticles = await fetchJSON(`${API_BASE}/articles?category=personajes-principales&limit=8`);
  const cardsContainer = document.getElementById('homePartyCards');
  if (partyArticles && cardsContainer) {
    // UX-04: el protagonista primero, el resto por orden alfabético.
    partyArticles.sort((a, b) => (a.slug === 'kael' ? -1 : b.slug === 'kael' ? 1 : (a.title || '').localeCompare(b.title || '')));
    cardsContainer.innerHTML = partyArticles.map(a => `
      <a href="#/wiki/${encodeURIComponent(a.slug)}" class="bg-wiki-card border border-wiki-border rounded-xl overflow-hidden hover:border-wiki-accent transition shadow group flex flex-col">
        <div class="h-48 bg-gradient-to-b from-[#2c241b] to-wiki-deep flex items-center justify-center overflow-hidden p-2 relative">
          ${thumbUrl(a.image_path) ? `
            <img src="${escapeHtml(thumbUrl(a.image_path))}" alt="${escapeHtml(a.title)}" loading="lazy" decoding="async" class="max-h-full object-contain group-hover:scale-105 transition duration-300">
          ` : fallbackImagen(a.title)}
          <div class="absolute bottom-1.5 right-2 text-xs bg-wiki-deep/90 px-2 py-0.5 rounded text-wiki-accent font-semibold border border-wiki-border/80 max-w-[90%] truncate">
            ${escapeHtml(a.subtitle || 'Compañero')}
          </div>
        </div>
        <div class="p-3 border-t border-wiki-border/70 flex-1 flex flex-col justify-between">
          <div class="font-bold text-sm text-wiki-accentLight group-hover:text-wiki-accent transition">${escapeHtml(a.title)}</div>
          <div class="text-xs text-wiki-muted line-clamp-2 mt-1 leading-relaxed">${escapeHtml(a.summary || '')}</div>
        </div>
      </a>
    `).join('');
  }
}

// CATEGORY GRID VIEW
async function loadCategoryGrid(catSlug) {
  mainContent.innerHTML = `
    <div class="py-12 flex justify-center text-wiki-muted space-x-2">
      <i data-lucide="loader-2" class="w-5 h-5 animate-spin text-wiki-accent"></i>
      <span>Cargando categoría...</span>
    </div>
  `;
  if (window.lucide) lucide.createIcons();

  const articles = await fetchJSON(`${API_BASE}/articles?category=${catSlug}&limit=1000`);
  const cat = categories.find(c => c.slug === catSlug) || { name: catSlug, description: '' };

  if (!articles || articles.length === 0) {
    mainContent.innerHTML = `
      <div class="text-center py-16 bg-wiki-card border border-wiki-border rounded-xl p-8">
        <i data-lucide="folder-open" class="w-12 h-12 text-wiki-muted mx-auto mb-3"></i>
        <h2 class="wiki-title text-lg font-bold text-wiki-accentLight mb-1">Sin entradas en esta categoría</h2>
        <p class="text-xs text-wiki-muted mb-4">No hay artículos registrados en ${escapeHtml(cat.name)}.</p>
        ${editEnabled ? `<button type="button" data-new-article="${escapeHtml(catSlug)}" class="px-4 py-2 wiki-btn-primary rounded text-xs">Crear Primera Entrada</button>` : ''}
      </div>
    `;
    if (window.lucide) lucide.createIcons();
    return;
  }

  const availableLetters = new Set(
    articles.map(a => (a.title || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').charAt(0).toUpperCase())
  );

  mainContent.innerHTML = `
    <div class="space-y-6 animate-fadeIn">
      <!-- Breadcrumb -->
      <nav class="flex items-center gap-2 text-xs text-wiki-muted">
        <a href="#/" class="hover:text-wiki-accent transition">Inicio</a>
        <i data-lucide="chevron-right" class="w-3.5 h-3.5"></i>
        <span class="text-wiki-accent font-semibold">${escapeHtml(cat.name)}</span>
      </nav>

      <div class="flex items-center justify-between border-b border-wiki-border pb-4 flex-wrap gap-3">
        <div class="min-w-0">
          <h1 class="wiki-title text-2xl sm:text-3xl font-extrabold text-wiki-accentLight">${escapeHtml(cat.name)}</h1>
          <p class="text-xs sm:text-sm text-wiki-muted mt-1">${escapeHtml(cat.description || `${articles.length} artículos disponibles`)}</p>
        </div>
        <div class="flex items-center gap-3">
          <span class="text-xs text-wiki-muted bg-wiki-deep border border-wiki-border/80 px-3 py-1 rounded-full font-mono">
            ${articles.length} entradas
          </span>
          ${editEnabled ? `<button type="button" data-new-article="${escapeHtml(catSlug)}" class="wiki-btn-primary text-xs px-3.5 py-1.5 rounded flex items-center gap-1.5" aria-label="Añadir entrada">
            <i data-lucide="plus" class="w-3.5 h-3.5"></i> Añadir
          </button>` : ''}
        </div>
      </div>

      <!-- Filtros de la categoría: letra inicial y etiqueta -->
      <div class="bg-wiki-card/80 border border-wiki-border rounded-lg p-3 space-y-2.5">
        <div class="flex flex-wrap items-center gap-1" id="letterFilters">
          <span class="text-[11px] font-bold uppercase tracking-wider text-wiki-muted mr-1">Inicial:</span>
          <button data-letter="TODAS" class="cat-letter active px-2 py-0.5 rounded text-[11px] bg-wiki-accent text-wiki-dark font-bold">Todas</button>
          ${'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').map(L => {
            const has = availableLetters.has(L);
            return `<button data-letter="${L}" ${has ? '' : 'disabled'} class="cat-letter px-2 py-0.5 rounded text-[11px] ${has ? 'bg-wiki-deep border border-wiki-border/60 text-wiki-accentLight hover:bg-wiki-accent hover:text-wiki-dark transition' : 'bg-wiki-deep/40 text-wiki-muted/35 cursor-not-allowed'}">${L}</button>`;
          }).join('')}
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <label for="tagFilter" class="text-[11px] font-bold uppercase tracking-wider text-wiki-muted">Etiqueta:</label>
          <select id="tagFilter" aria-label="Filtrar por etiqueta" class="bg-wiki-deep border border-wiki-border rounded px-2 py-1 text-xs text-wiki-accentLight focus:outline-none focus:border-wiki-accent">
            <option value="">Todas</option>
            ${[...new Set(articles.flatMap(a => (a.tags || '').split(',').map(t => t.trim()).filter(Boolean)))].sort().map(t => `
              <option value="${escapeHtml(t)}">${escapeHtml(t)}</option>
            `).join('')}
          </select>
          ${catSlug === 'bestiario-enemigos' ? `
            <select id="elementFilter" aria-label="Filtrar por elemento" class="bg-wiki-deep border border-wiki-border rounded px-2 py-1 text-xs text-wiki-accentLight">
              <option value="">Elemento</option>
              ${[...new Set(articles.map(a => articleAttr(a, /elemento/i)).filter(Boolean))].sort().map(v => `<option value="${escapeHtml(v)}">${escapeHtml(v)}</option>`).join('')}
            </select>
            <select id="zoneFilter" aria-label="Filtrar por zona" class="bg-wiki-deep border border-wiki-border rounded px-2 py-1 text-xs text-wiki-accentLight">
              <option value="">Zona</option>
              ${[...new Set(articles.map(a => articleAttr(a, /zona/i)).filter(Boolean))].sort().map(v => `<option value="${escapeHtml(v)}">${escapeHtml(v)}</option>`).join('')}
            </select>
          ` : ''}
          <select id="sortFilter" aria-label="Ordenar entradas" class="bg-wiki-deep border border-wiki-border rounded px-2 py-1 text-xs text-wiki-accentLight">
            <option value="title">Orden: nombre</option>
            <option value="level">Orden: nivel</option>
            <option value="updated">Orden: cambios recientes</option>
          </select>
          <span id="filterCount" class="text-[11px] text-wiki-muted font-mono ml-auto">${articles.length} entradas</span>
        </div>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 min-w-0" id="categoryCards">
        ${articles.map(a => {
          const nivel = articleAttr(a, /nivel/i);
          const elemento = articleAttr(a, /elemento/i);
          const zona = articleAttr(a, /zona/i);
          return `
          <a href="#/wiki/${encodeURIComponent(a.slug)}" data-title="${escapeHtml((a.title || '').toLowerCase())}" data-tags="${escapeHtml(a.tags || '')}" data-zone="${escapeHtml(zona)}" data-element="${escapeHtml(elemento)}" data-level="${escapeHtml(nivel)}" data-updated="${escapeHtml(a.updated_at || '')}" class="cat-card bg-wiki-card border border-wiki-border hover:border-wiki-accent/90 rounded-xl overflow-hidden transition shadow hover:shadow-lg group flex flex-col min-w-0">
            <div class="h-44 bg-gradient-to-b from-[#2c241b] to-wiki-deep flex items-center justify-center p-2 relative overflow-hidden">
              ${thumbUrl(a.image_path) ? `
                <img src="${escapeHtml(thumbUrl(a.image_path))}" alt="${escapeHtml(a.title)}" loading="lazy" decoding="async" class="max-h-full object-contain group-hover:scale-105 transition duration-300">
              ` : fallbackImagen(a.title)}
              ${a.subtitle ? `
                <span class="absolute bottom-1.5 right-2 text-xs bg-wiki-deep/90 border border-wiki-border/70 px-2 py-0.5 rounded text-wiki-accent font-medium max-w-[90%] truncate">
                  ${escapeHtml(a.subtitle)}
                </span>
              ` : ''}
            </div>
            <div class="p-3 border-t border-wiki-border/70 flex-1 flex flex-col justify-between min-w-0">
              <div class="min-w-0">
                <h3 class="font-bold text-sm text-wiki-accentLight group-hover:text-wiki-accent transition break-words">${escapeHtml(a.title)}</h3>
                <p class="text-xs text-wiki-muted line-clamp-2 mt-1 leading-relaxed break-words">${escapeHtml(a.summary || '')}</p>
                <div class="flex flex-wrap gap-1 mt-2">
                  ${nivel ? `<span class="text-xs px-1.5 py-0.5 rounded bg-wiki-deep border border-wiki-border/70">Nivel ${escapeHtml(nivel)}</span>` : ''}
                  ${elemento ? `<span class="text-xs px-1.5 py-0.5 rounded bg-wiki-deep border border-wiki-border/70">${escapeHtml(elemento)}</span>` : ''}
                  ${zona ? `<span class="text-xs px-1.5 py-0.5 rounded bg-wiki-deep border border-wiki-border/70">${escapeHtml(zona)}</span>` : ''}
                </div>
              </div>
              <div class="mt-3 pt-2 border-t border-wiki-border/40 flex items-center justify-between text-xs text-wiki-muted min-w-0">
                <span class="truncate pr-2">${escapeHtml(cat.name)}</span>
                <span class="text-wiki-accent group-hover:translate-x-1 transition flex items-center flex-shrink-0">Ver ficha →</span>
              </div>
            </div>
          </a>`;
        }).join('')}
      </div>
      <div class="flex justify-center pt-2" id="categoryMore"></div>
    </div>
  `;

  if (window.lucide) lucide.createIcons();
  setupCategoryFilters(articles.length);
}

// Utilidad: lee un atributo del infobox por etiqueta (para filtros estructurados).
function articleAttr(article, labelRegex) {
  try {
    const info = typeof article.infobox_json === 'string' ? JSON.parse(article.infobox_json) : article.infobox_json;
    const attr = (info?.attributes || []).find(p => labelRegex.test(p.label || ''));
    return attr ? String(attr.value || '') : '';
  } catch (_) {
    return '';
  }
}

// UX-03: paginación incremental (24 tarjetas) y filtros combinables.
function setupCategoryFilters(total) {
  const cards = [...document.querySelectorAll('#categoryCards .cat-card')];
  const count = document.getElementById('filterCount');
  const tagSelect = document.getElementById('tagFilter');
  const elementSelect = document.getElementById('elementFilter');
  const zoneSelect = document.getElementById('zoneFilter');
  const sortSelect = document.getElementById('sortFilter');
  const more = document.getElementById('categoryMore');
  const buttons = [...document.querySelectorAll('.cat-letter:not([disabled])')];
  const grid = document.getElementById('categoryCards');
  let letra = 'TODAS';
  let limite = 24;

  function filtered() {
    const tag = tagSelect ? tagSelect.value : '';
    const elemento = elementSelect ? elementSelect.value : '';
    const zona = zoneSelect ? zoneSelect.value : '';
    return cards.filter(card => {
      const titulo = card.dataset.title || '';
      const tags = (card.dataset.tags || '').split(',').map(t => t.trim());
      const okLetra = letra === 'TODAS' || titulo.normalize('NFD').replace(/[\u0300-\u036f]/g, '').charAt(0).toUpperCase() === letra;
      return okLetra && (!tag || tags.includes(tag)) && (!elemento || card.dataset.element === elemento) && (!zona || card.dataset.zone === zona);
    }).sort((a, b) => {
      const criterio = sortSelect ? sortSelect.value : 'title';
      if (criterio === 'level') return (parseInt(b.dataset.level, 10) || 0) - (parseInt(a.dataset.level, 10) || 0);
      if (criterio === 'updated') return String(b.dataset.updated).localeCompare(String(a.dataset.updated));
      return String(a.dataset.title).localeCompare(String(b.dataset.title), 'es');
    });
  }

  function aplicar() {
    const visibles = filtered();
    cards.forEach(card => card.classList.add('hidden'));
    visibles.slice(0, limite).forEach(card => card.classList.remove('hidden'));
    if (count) count.textContent = `${visibles.length} de ${total} entradas`;
    if (more) {
      more.innerHTML = visibles.length > limite
        ? `<button type="button" class="px-4 py-2 bg-wiki-surface border border-wiki-border rounded text-wiki-accentLight text-xs">Mostrar más (${visibles.length - limite} restantes)</button>`
        : '';
      const btn = more.querySelector('button');
      if (btn) btn.addEventListener('click', () => { limite += 24; aplicar(); });
    }
    if (grid) grid.style.display = visibles.length ? '' : 'none';
  }

  buttons.forEach(btn => btn.addEventListener('click', () => {
    buttons.forEach(b => {
      b.classList.remove('active', 'bg-wiki-accent', 'text-wiki-dark', 'font-bold');
      b.classList.add('bg-wiki-deep', 'border', 'border-wiki-border/60', 'text-wiki-accentLight');
    });
    btn.classList.add('active', 'bg-wiki-accent', 'text-wiki-dark', 'font-bold');
    btn.classList.remove('bg-wiki-deep', 'border', 'border-wiki-border/60', 'text-wiki-accentLight');
    letra = btn.dataset.letter;
    limite = 24;
    aplicar();
  }));
  [tagSelect, elementSelect, zoneSelect, sortSelect].forEach(sel => {
    if (sel) sel.addEventListener('change', () => { limite = 24; aplicar(); });
  });
  aplicar();
}

// ÍNDICE A–Z DE TODA LA WIKI
async function loadIndexPage() {
  mainContent.innerHTML = `
    <div class="py-12 flex justify-center text-wiki-muted space-x-2">
      <i data-lucide="loader-2" class="w-5 h-5 animate-spin text-wiki-accent"></i>
      <span>Construyendo índice...</span>
    </div>`;
  if (window.lucide) lucide.createIcons();

  const ordenados = [...allArticleIndex].sort((a, b) =>
    (a.title || '').localeCompare(b.title || '', 'es', { sensitivity: 'base' }));
  const grupos = {};
  ordenados.forEach(a => {
    const inicial = (a.title || '?').normalize('NFD').replace(/[\u0300-\u036f]/g, '').charAt(0).toUpperCase();
    const letra = /[A-Z]/.test(inicial) ? inicial : '#';
    (grupos[letra] = grupos[letra] || []).push(a);
  });

  mainContent.innerHTML = `
    <div class="space-y-6 animate-fadeIn">
      <nav class="flex items-center gap-2 text-xs text-wiki-muted">
        <a href="#/" class="hover:text-wiki-accent transition">Inicio</a>
        <i data-lucide="chevron-right" class="w-3.5 h-3.5"></i>
        <span class="text-wiki-accent font-semibold">Índice A–Z</span>
      </nav>
      <div class="border-b border-wiki-border pb-4">
        <h1 class="wiki-title text-2xl sm:text-3xl font-extrabold text-wiki-accentLight">Índice A–Z</h1>
        <p class="text-xs sm:text-sm text-wiki-muted mt-1">${ordenados.length} entradas de la enciclopedia, ordenadas por nombre.</p>
      </div>
      <div class="flex flex-wrap gap-1.5">
        ${Object.keys(grupos).sort().map(L => `
          <button type="button" data-jump-letra="${L}" class="px-2.5 py-0.5 rounded bg-wiki-card border border-wiki-border/70 hover:bg-wiki-accent hover:text-wiki-dark text-xs font-bold text-wiki-accent transition" aria-label="Ir a la letra ${L}">${L}</button>
        `).join('')}
      </div>
      ${Object.keys(grupos).sort().map(L => `
        <section id="letra-${L}" class="scroll-mt-24">
          <h2 class="wiki-title text-lg font-bold text-wiki-accent border-b border-wiki-border pb-1 mb-2">${L}</h2>
          <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-x-4 gap-y-1">
            ${grupos[L].map(a => `
              <a href="#/wiki/${encodeURIComponent(a.slug)}" class="text-xs text-wiki-muted hover:text-wiki-accentLight truncate py-0.5 transition" title="${escapeHtml(a.title)}">
                ${escapeHtml(a.title)}
              </a>
            `).join('')}
          </div>
        </section>
      `).join('')}
    </div>`;
  mainContent.querySelectorAll('[data-jump-letra]').forEach(btn => {
    btn.addEventListener('click', () => {
      const destino = document.getElementById(`letra-${btn.dataset.jumpLetra}`);
      if (destino) destino.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });
  if (window.lucide) lucide.createIcons();
}

// LISTA CONTEXTUAL: hasta cinco personajes con ficha mencionados en el texto.
// Solo entidades de personaje principal/secundario; las que no tienen artículo no aparecen.
function renderRelevantLinks(article) {
  const box = document.getElementById('relevantBox');
  const list = document.getElementById('relevantList');
  if (!box || !list) return;

  const mencionados = [];
  if (article && article.content_markdown) {
    // Las notas y las URLs no cuentan como menciones del cuerpo.
    const texto = article.content_markdown
      .replace(/<p id="fn[^"]*">[\s\S]*?<\/p>/g, ' ')
      .replace(/https?:\/\/\S+/g, ' ');
    for (const a of allArticleIndex || []) {
      if (!a.slug || !a.title || a.slug === article.slug) continue;
      if (a.category_slug !== 'personajes-principales' && a.category_slug !== 'personajes-secundarios') continue;
      const nombre = a.title.trim();
      const escaped = nombre.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      const coincidencias = texto.match(new RegExp(`\\b${escaped}\\b`, 'g'));
      if (coincidencias && coincidencias.length) {
        mencionados.push({
          slug: a.slug,
          title: nombre,
          rol: (a.subtitle || '').split(/[·;]/)[0].trim(),
          n: coincidencias.length
        });
      }
    }
  }
  mencionados.sort((a, b) => b.n - a.n || a.title.localeCompare(b.title));
  const elegidos = mencionados.slice(0, 5);

  if (!elegidos.length) {
    box.classList.add('hidden');
    list.innerHTML = '';
    return;
  }
  box.classList.remove('hidden');
  list.innerHTML = elegidos.map(p => `
    <a href="#/wiki/${encodeURIComponent(p.slug)}" class="block p-2 rounded bg-wiki-deep/80 hover:bg-wiki-surface/70 border border-wiki-border/60 hover:border-wiki-accent/60 transition group">
      <span class="font-bold text-wiki-accentLight group-hover:text-wiki-accent">${escapeHtml(p.title)}</span>
      <span class="block text-xs text-wiki-muted truncate">${escapeHtml(p.rol || 'Personaje')}</span>
    </a>
  `).join('');
}

// Índice, números de nota y volver: abren su acordeón sin cambiar la ruta SPA.
function setupFootnoteAnchors() {
  mainContent.addEventListener('click', (event) => {
    const enlace = event.target.closest('a[href^="#fn"], a[href^="#ref"], a[href^="#acordeon-"], a[href^="#sec-"]');
    if (!enlace) return;
    const id = enlace.getAttribute('href').slice(1);
    const destino = document.getElementById(id);
    if (!destino) return;
    event.preventDefault();
    const acordeon = destino.tagName === 'DETAILS' ? destino : destino.closest('details.wiki-accordion');
    if (acordeon && !acordeon.open) acordeon.open = true;
    destino.scrollIntoView({ behavior: 'smooth', block: 'center' });
    document.querySelectorAll('.wiki-footnote-target').forEach(el => el.classList.remove('wiki-footnote-target'));
    if (id.startsWith('fn') || id.startsWith('ref')) destino.classList.add('wiki-footnote-target');
  });
}

// ARTICLE VIEW
async function loadArticle(slug) {
  mainContent.innerHTML = `
    <div class="py-12 flex justify-center text-wiki-muted space-x-2">
      <i data-lucide="loader-2" class="w-5 h-5 animate-spin text-wiki-accent"></i>
      <span>Cargando artículo...</span>
    </div>
  `;
  if (window.lucide) lucide.createIcons();

  const article = await fetchJSON(`${API_BASE}/articles/${encodeURIComponent(slug)}`);
  if (!article) {
    mainContent.innerHTML = `
      <div class="text-center py-16 bg-wiki-card border border-wiki-border rounded-xl p-8">
        <i data-lucide="alert-triangle" class="w-12 h-12 text-wiki-accent mx-auto mb-3"></i>
        <h2 class="wiki-title text-lg font-bold text-wiki-accentLight mb-1">Artículo no encontrado</h2>
        <p class="text-xs text-wiki-muted mb-4">No se encontró ninguna entrada para «${escapeHtml(slug)}».</p>
        ${editEnabled ? `<button type="button" data-new-article="${escapeHtml(slug)}" class="px-4 py-2 wiki-btn-primary rounded text-xs">Crear este Artículo</button>` : ''}
      </div>
    `;
    renderRelevantLinks(null);
    if (window.lucide) lucide.createIcons();
    return;
  }

  currentArticle = article;
  setPageMeta(article.title, article.summary || DEFAULT_DESCRIPTION);
  renderRelevantLinks(article);

  const { introLines, sections } = parseMarkdownIntoTabs(article.content_markdown, article.category_slug);
  const introHtml = linkifyWikiLinks(sanitizeRendered(marked.parse(introLines.join('\n'))), article.title);

  // Ids estables por cabecera; el TOC apunta a la sección exacta.
  const idsPorSeccion = new Map();
  const usados = new Set();
  for (const sec of sections) {
    const base = `sec-${slugifyHeading(sec.heading)}`;
    let id = base;
    let n = 2;
    while (usados.has(id)) id = `${base}-${n++}`;
    usados.add(id);
    idsPorSeccion.set(sec, id);
  }

  const htmlSeccion = sec => linkifyWikiLinks(
    `<h2 id="${escapeHtml(idsPorSeccion.get(sec))}">${escapeHtml(sec.heading)}</h2>\n` +
    sanitizeRendered(marked.parse(sec.lines.join('\n'))), article.title);

  // CON-02 / UX-02: secciones normales con H2; solo los spoilers van plegados.
  const seccionesNormales = [];
  const seccionesSpoiler = [];
  for (const sec of sections) {
    const cuerpo = htmlSeccion(sec);
    if (sec.spoiler) seccionesSpoiler.push({ sec, cuerpo });
    else seccionesNormales.push(cuerpo);
  }

  const tocHtml = sections.length ? `
    <nav class="wiki-toc mb-6 p-4 rounded border border-wiki-border bg-wiki-card/60 max-w-full" aria-label="Índice de esta ficha">
      <p class="text-xs font-bold uppercase tracking-wider text-wiki-muted mb-2">Índice de esta ficha</p>
      <div class="flex flex-wrap gap-x-4 gap-y-1">
        ${sections.map(sec => `<a href="#${escapeHtml(idsPorSeccion.get(sec))}" class="text-xs text-wiki-accent hover:text-wiki-accentLight hover:underline">${sec.spoiler ? '<span class="text-wiki-muted" title="Contenido declarado como spoiler">[spoiler] </span>' : ''}${escapeHtml(sec.heading)}</a>`).join('')}
      </div>
    </nav>
  ` : '';

  const spoilerHtml = seccionesSpoiler.length ? `
    <details class="wiki-accordion wiki-spoiler" ${spoilersHidden ? '' : 'open'}>
      <summary><i data-lucide="eye-off" class="w-4 h-4 text-wiki-accent"></i><span>Contenido con spoilers</span><i data-lucide="chevron-down" class="wiki-accordion-chevron w-4 h-4"></i></summary>
      <div class="wiki-accordion-body wiki-prose leading-relaxed">${seccionesSpoiler.map(s => s.cuerpo).join('\n')}</div>
    </details>
  ` : '';

  // La ficha se renderiza desde el perfil canónico de la base, no desde
  // etiquetas sueltas del Markdown. El infobox crudo queda como respaldo.
  const perfil = article.character_profile;
  const info = article.infobox || {};
  const color = /^#[0-9a-fA-F]{3,8}$/.test(info.color || '') ? info.color : '#d8c39a';
  const img = (info.image || article.image_path || '').startsWith('/assets/') ? info.image || article.image_path : '';
  let filas = '';
  const gruposRegistro = [];

  if (perfil && Array.isArray(perfil.groups)) {
    // CON-01: los campos de `registro` son técnicos; se pliegan al final,
    // no se repiten en el infobox ni en un segundo acordeón.
    const gruposVisibles = perfil.groups.filter(grupo => {
      if (grupo.key === 'registro') {
        gruposRegistro.push(grupo);
        return false;
      }
      return true;
    });
    filas = gruposVisibles.map(grupo => `
      <section class="fandom-infobox-group" data-group="${escapeHtml(grupo.key)}">
        <h3 class="fandom-infobox-group-title">${escapeHtml(grupo.label)}</h3>
        ${(grupo.fields || []).map(campo => {
          const texto = escapeHtml(campo.value || SIN_DATOS);
          const valor = campo.spoiler ? `<span class="spoiler-content">${texto}</span>` : texto;
          const clase = campo.missing ? ' fandom-infobox-value--missing' : '';
          const swatch = campo.key === 'dialog_color' && /^#[0-9a-fA-F]{3,8}$/.test(campo.value || '')
            ? `<span class="fandom-infobox-swatch" style="background:${escapeHtml(campo.value)}"></span>` : '';
          return `<div class="fandom-infobox-row" data-field="${escapeHtml(campo.key)}"><div class="fandom-infobox-label">${escapeHtml(campo.label)}</div><div class="fandom-infobox-value${clase}">${swatch}${valor}</div></div>`;
        }).join('')}
      </section>`).join('');
  } else if (article.infobox) {
    filas = (info.attributes || [])
      .filter(attr => attr && typeof attr.label === 'string' && typeof attr.value === 'string')
      .map(attr => `<div class="fandom-infobox-row"><div class="fandom-infobox-label">${escapeHtml(attr.label)}</div><div class="fandom-infobox-value">${escapeHtml(attr.value)}</div></div>`)
      .join('');
  }

  const infoboxHtml = filas ? `
    <aside class="fandom-infobox w-full lg:w-80" style="--infobox-accent: ${color}" aria-label="Ficha de ${escapeHtml(article.title)}">
      ${img ? `<div class="fandom-infobox-image"><img src="${escapeHtml(img)}" alt="${escapeHtml(article.title)}" loading="lazy" decoding="async"></div>` : ''}
      <div class="fandom-infobox-data">${filas}</div>
    </aside>
  ` : '';

  // CON-01: estado y procedencia como metadatos, fuera del texto de lectura.
  const estado = String(article.status || 'documentado').toUpperCase();
  const sources = (() => { try { return JSON.parse(article.sources || '[]'); } catch (_) { return []; } })();
  const filasRegistro = gruposRegistro.map(grupo => `
    <section class="fandom-infobox-group" data-group="${escapeHtml(grupo.key)}">
      <h4 class="fandom-infobox-group-title">${escapeHtml(grupo.label)}</h4>
      ${(grupo.fields || []).map(campo => `<div class="fandom-infobox-row" data-field="${escapeHtml(campo.key)}"><div class="fandom-infobox-label">${escapeHtml(campo.label)}</div><div class="fandom-infobox-value">${escapeHtml(campo.value || SIN_DATOS)}</div></div>`).join('')}
    </section>`).join('');
  const procedenciaHtml = (sources.length || article.internal_id || filasRegistro) ? `
    <details class="wiki-accordion wiki-technical-details">
      <summary><i data-lucide="file-text" class="w-4 h-4 text-wiki-accent"></i><span>Procedencia y datos técnicos</span><i data-lucide="chevron-down" class="wiki-accordion-chevron w-4 h-4"></i></summary>
      <div class="wiki-accordion-body text-xs text-wiki-muted break-words">
        ${article.internal_id ? `<p>Identificador interno: <code>${escapeHtml(article.internal_id)}</code></p>` : ''}
        ${sources.length ? `<ul class="list-disc pl-5 space-y-1">${sources.map(s => `<li>${escapeHtml(s)}</li>`).join('')}</ul>` : ''}
        ${filasRegistro}
      </div>
    </details>` : '';

  const backlinks = article.backlinks || [];
  const backlinksHtml = backlinks.length ? `
    <details class="wiki-accordion">
      <summary><i data-lucide="link-2" class="w-4 h-4 text-wiki-accent"></i><span>Qué enlaza aquí (${backlinks.length})</span><i data-lucide="chevron-down" class="wiki-accordion-chevron w-4 h-4"></i></summary>
      <div class="wiki-accordion-body flex flex-wrap gap-2">${backlinks.map(slug =>
        `<a href="#/wiki/${encodeURIComponent(slug)}" class="text-xs text-wiki-accent hover:underline">${escapeHtml(allArticleIndex.find(a => a.slug === slug)?.title || slug)}</a>`).join('')}</div>
    </details>` : '';

  const spoilerBtns = seccionesSpoiler.length || /class="spoiler-content"/.test(infoboxHtml);
  // La API expone `category_slug`; `category` se admite para datos ya normalizados.
  const esHistoria = article.category_slug === 'historia' || article.category === 'historia';
  const bannerHistoria = esHistoria ? `
    <aside class="wiki-spoiler-banner" role="note" aria-label="Aviso de spoilers de la historia">
      <i data-lucide="alert-triangle" class="w-5 h-5 flex-shrink-0" aria-hidden="true"></i>
      <div class="min-w-0">
        <p class="font-bold text-wiki-accentLight">Aviso de spoilers: esta ficha narra la historia completa.</p>
        <p class="text-xs text-wiki-muted">Incluye el desenlace y la suerte de los personajes. Si aún no has jugado, vuelve cuando la hayas terminado o abre la <a href="#/wiki/guia-indice" class="text-wiki-accent hover:underline">guía sin spoilers</a>.</p>
      </div>
    </aside>` : '';
  const etiquetas = (article.tags || '').split(',').map(t => t.trim()).filter(Boolean);

  mainContent.innerHTML = `
    <article class="space-y-6 animate-fadeIn">
      <div class="flex items-center justify-between flex-wrap gap-2 text-xs text-wiki-muted border-b border-wiki-border pb-3">
        <nav class="flex items-center gap-2 flex-wrap min-w-0" aria-label="Ruta de navegación">
          <a href="#/" class="hover:text-wiki-accent transition">Inicio</a>
          <i data-lucide="chevron-right" class="w-3.5 h-3.5"></i>
          <a href="#/category/${encodeURIComponent(article.category_slug)}" class="hover:text-wiki-accent transition">${escapeHtml(article.category_name || article.category_slug)}</a>
          <i data-lucide="chevron-right" class="w-3.5 h-3.5"></i>
          <span class="text-wiki-accent font-semibold truncate">${escapeHtml(article.title)}</span>
        </nav>
        <div class="flex items-center gap-2 flex-wrap">
          <span class="text-[11px] px-2 py-0.5 rounded border border-wiki-border bg-wiki-deep text-wiki-accent" title="Estado del registro">${escapeHtml(estado)}</span>
          ${spoilerBtns ? `<button type="button" id="btnSpoilers" class="px-3 py-1 bg-wiki-surface hover:bg-wiki-border/60 text-wiki-accentLight border border-wiki-border rounded text-xs">${spoilersHidden ? 'Mostrar spoilers' : 'Ocultar spoilers'}</button>` : ''}
          ${editEnabled ? `<button type="button" data-edit-current class="px-3 py-1 bg-wiki-surface hover:bg-wiki-border/60 text-wiki-accentLight border border-wiki-border rounded flex items-center gap-1 transition"><i data-lucide="edit-2" class="w-3 h-3"></i> Editar</button>` : ''}
        </div>
      </div>

      <header class="min-w-0">
        <h1 class="wiki-title text-3xl sm:text-4xl font-extrabold text-wiki-accentLight break-words">${escapeHtml(article.title)}</h1>
        ${article.subtitle ? `<p class="text-base text-wiki-accent font-medium mt-1 break-words">${escapeHtml(article.subtitle)}</p>` : ''}
      </header>

      ${bannerHistoria}

      <div class="article-layout">
        ${infoboxHtml}
        <div class="article-main min-w-0">
          <div class="wiki-prose article-intro leading-relaxed mb-6 break-words">${introHtml}</div>
          ${tocHtml}
          <div class="wiki-prose leading-relaxed break-words">${seccionesNormales.join('\n')}</div>
          ${spoilerHtml}
          ${backlinksHtml}
          ${procedenciaHtml}
        </div>
      </div>

      <footer class="border-t border-wiki-border pt-4 mt-8 flex flex-wrap items-center justify-between gap-3 text-xs text-wiki-muted">
        <div class="flex items-center gap-2 flex-wrap min-w-0">
          <span class="font-bold uppercase tracking-wider">Etiquetas:</span>
          ${etiquetas.length ? etiquetas.map(tag => `<span class="px-2 py-0.5 rounded bg-wiki-card text-wiki-accentLight border border-wiki-border/70">${escapeHtml(tag)}</span>`).join('') : '<span>Ninguna</span>'}
        </div>
      </footer>
    </article>
  `;

  const btnSpoilers = document.getElementById('btnSpoilers');
  if (btnSpoilers) {
    btnSpoilers.addEventListener('click', () => {
      spoilersHidden = !spoilersHidden;
      localStorage.setItem('wiki-spoilers', spoilersHidden ? 'hidden' : 'shown');
      document.body.classList.toggle('hide-spoilers', spoilersHidden);
      document.querySelectorAll('details.wiki-spoiler').forEach(d => { d.open = !spoilersHidden; });
      btnSpoilers.textContent = spoilersHidden ? 'Mostrar spoilers' : 'Ocultar spoilers';
    });
  }
  if (window.lucide) lucide.createIcons();
}

// BIBLIA ÚNICA — consulta única sobre artículos, lore, código, narrativa y registros de agente.
async function loadBibliaPage() {
  mainContent.innerHTML = `
    <section class="space-y-5">
      <header class="border-b border-wiki-border/70 pb-4">
        <h1 class="wiki-title text-2xl font-bold text-wiki-accent flex items-center gap-2">
          <i data-lucide="library" class="w-6 h-6"></i> Biblia de Braviestale
        </h1>
        <p class="text-sm text-wiki-muted mt-2">
          Una sola búsqueda sobre la wiki, el lore canónico, el código del juego, los archivos verificados
          y los registros de los agentes. Cada resultado conserva su estado y su procedencia; los datos
          privados ya fueron redactados.
        </p>
      </header>
      <div class="grid grid-cols-1 md:grid-cols-[1fr_auto] gap-3">
        <div class="relative">
          <i data-lucide="search" class="w-4 h-4 text-wiki-muted absolute left-3 top-3 pointer-events-none"></i>
          <input id="bibliaInput" type="search" autocomplete="off"
            placeholder="Buscar deidades, personajes, flags, decisiones…"
            class="w-full bg-wiki-deep text-sm text-wiki-accentLight pl-9 pr-3 py-2.5 rounded border border-wiki-border focus:outline-none focus:border-wiki-accent">
        </div>
        <select id="bibliaStatus" class="bg-wiki-deep text-sm text-wiki-accentLight px-3 py-2.5 rounded border border-wiki-border focus:outline-none focus:border-wiki-accent">
          <option value="">Todos los estados</option>
          <option value="CONFIRMADO">CONFIRMADO</option>
          <option value="DOCUMENTADO">DOCUMENTADO</option>
          <option value="HISTÓRICO">HISTÓRICO</option>
          <option value="PROPUESTA">PROPUESTA</option>
          <option value="PENDIENTE">PENDIENTE</option>
          <option value="NO CANON">NO CANON</option>
        </select>
      </div>
      <div id="bibliaStats" class="text-xs text-wiki-muted"></div>
      <div id="bibliaResults" class="space-y-2"></div>
      <div id="bibliaDetail" class="hidden bg-wiki-card border border-wiki-border rounded-lg p-5"></div>
    </section>`;
  if (window.lucide) lucide.createIcons();

  const input = document.getElementById('bibliaInput');
  const statusSel = document.getElementById('bibliaStatus');
  const results = document.getElementById('bibliaResults');
  const detail = document.getElementById('bibliaDetail');
  const statsBox = document.getElementById('bibliaStats');
  let timer;

  const stats = await fetchJSON(`${API_BASE}/biblia/stats`);
  if (stats) {
    const states = (stats.by_status || []).map(s => `${s.status}: ${s.n}`).join(' · ');
    statsBox.textContent = `${stats.items} registros · ${stats.sources} fuentes · ${states}`;
  }

  const badgeColors = {
    'CONFIRMADO': 'bg-emerald-500/20 text-emerald-200 border-emerald-500/40',
    'DOCUMENTADO': 'bg-sky-500/20 text-sky-200 border-sky-500/40',
    'HISTÓRICO': 'bg-amber-500/20 text-amber-200 border-amber-500/40',
    'PROPUESTA': 'bg-violet-500/20 text-violet-200 border-violet-500/40',
    'PENDIENTE': 'bg-rose-500/20 text-rose-200 border-rose-500/40',
    'NO CANON': 'bg-wiki-surface text-wiki-muted border-wiki-border'
  };

  async function runSearch() {
    const q = input.value.trim();
    if (!q) {
      results.innerHTML = `<div class="text-sm text-wiki-muted">Escribe un término para consultar la biblia.</div>`;
      return;
    }
    const status = statusSel.value ? `&status=${encodeURIComponent(statusSel.value)}` : '';
    const rows = await fetchJSON(`${API_BASE}/biblia/search?q=${encodeURIComponent(q)}&limit=20${status}`) || [];
    if (!rows.length) {
      results.innerHTML = `<div class="text-sm text-wiki-muted">Sin resultados para «${escapeHtml(q)}».</div>`;
      return;
    }
    results.innerHTML = rows.map(r => `
      <button data-item-id="${r.id}" class="w-full text-left bg-wiki-card hover:bg-wiki-surface border border-wiki-border rounded-lg p-3 transition">
        <div class="flex items-start justify-between gap-3">
          <span class="font-semibold text-sm text-wiki-accentLight">${escapeHtml(r.title)}</span>
          <span class="text-[10px] uppercase px-2 py-0.5 rounded border flex-shrink-0 ${badgeColors[r.status] || badgeColors['DOCUMENTADO']}">${escapeHtml(r.status)}</span>
        </div>
        <div class="text-[11px] text-wiki-muted mt-1">${escapeHtml(r.authority)} · ${escapeHtml(r.source_uri)} · ${escapeHtml(r.kind)}</div>
        <div class="text-xs text-wiki-text/80 mt-2 line-clamp-2">${escapeHtml(r.snippet)}</div>
      </button>`).join('');
  }

  input.addEventListener('input', () => {
    clearTimeout(timer);
    timer = setTimeout(runSearch, 250);
  });
  statusSel.addEventListener('change', runSearch);
  results.addEventListener('click', async (e) => {
    const btn = e.target.closest('[data-item-id]');
    if (!btn) return;
    const item = await fetchJSON(`${API_BASE}/biblia/item?id=${btn.dataset.itemId}`);
    if (!item) return;
    detail.classList.remove('hidden');
    detail.innerHTML = `
      <div class="flex items-start justify-between gap-3">
        <h2 class="wiki-title text-lg font-bold text-wiki-accent">${escapeHtml(item.title)}</h2>
        <button id="bibliaCloseDetail" class="text-wiki-muted hover:text-wiki-accentLight" aria-label="Cerrar">✕</button>
      </div>
      <div class="text-[11px] text-wiki-muted mt-1">
        ${escapeHtml(item.status)} · ${escapeHtml(item.kind)} · ${escapeHtml(item.authority)}
      </div>
      <div class="text-[11px] text-wiki-muted mt-1">Fuentes: ${item.sources.map(escapeHtml).join(' · ')}</div>
      <pre class="mt-4 whitespace-pre-wrap break-words font-mono text-xs text-wiki-text/90 max-h-96 overflow-y-auto">${escapeHtml(item.content)}</pre>`;
    detail.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    document.getElementById('bibliaCloseDetail').addEventListener('click', () => detail.classList.add('hidden'));
  });

  await runSearch();
}

// SEARCH SETUP
function setupSearch() {
  let debounceTimer;

  searchInput.addEventListener('input', (e) => {
    clearTimeout(debounceTimer);
    const query = e.target.value.trim();
    if (!query) {
      searchResults.classList.add('hidden');
      return;
    }
    debounceTimer = setTimeout(async () => {
      const results = await fetchJSON(`${API_BASE}/search?q=${encodeURIComponent(query)}`);
      renderSearchResults(results);
    }, 200);
  });

  document.addEventListener('click', (e) => {
    if (!searchInput.contains(e.target) && !searchResults.contains(e.target)) {
      searchResults.classList.add('hidden');
    }
  });

  searchInput.addEventListener('focus', () => {
    if (searchInput.value.trim() && searchResults.children.length > 0) {
      searchResults.classList.remove('hidden');
    }
  });
}

function renderSearchResults(results) {
  if (!results || results.length === 0) {
    searchResults.innerHTML = `<div class="p-4 text-xs text-wiki-muted text-center">No se encontraron resultados</div>`;
    searchResults.classList.remove('hidden');
    return;
  }

  searchResults.innerHTML = results.map(r => `
    <a href="#/wiki/${encodeURIComponent(r.slug)}" class="flex items-center gap-3 p-3 hover:bg-wiki-surface/70 border-b border-wiki-border/50 transition group">
      ${thumbUrl(r.image_path) ? `
        <img src="${escapeHtml(thumbUrl(r.image_path))}" alt="${escapeHtml(r.title)}" loading="lazy" decoding="async" class="w-9 h-9 object-contain rounded bg-wiki-deep p-1 flex-shrink-0">
      ` : fallbackImagen(r.title, true)}
      <div class="min-w-0 flex-1">
        <div class="font-bold text-sm text-wiki-accentLight group-hover:text-wiki-accent transition truncate">${escapeHtml(r.title)}</div>
        <div class="text-[11px] text-wiki-muted truncate">${escapeHtml(r.subtitle || r.snippet || '')}</div>
      </div>
      <span class="text-[10px] bg-wiki-deep border border-wiki-border/60 text-wiki-muted px-2 py-0.5 rounded uppercase flex-shrink-0">${escapeHtml((r.category_slug || '').replace(/-/g, ' '))}</span>
    </a>
  `).join('');

  searchResults.classList.remove('hidden');

  searchResults.querySelectorAll('a').forEach(a => {
    a.addEventListener('click', () => searchResults.classList.add('hidden'));
  });
}

// EDITOR SETUP (FE-05 / SEG-01)
function setupEditor() {
  const btnNew = document.getElementById('btnNewArticle');
  if (btnNew) {
    if (editEnabled) btnNew.addEventListener('click', () => openEditor());
    else btnNew.remove();
  }
  document.getElementById('btnCloseEditor').addEventListener('click', closeEditor);
  document.getElementById('btnCancelEditor').addEventListener('click', closeEditor);

  // Los botones generados por las plantomas usan data-* en vez de onclick.
  document.addEventListener('click', (event) => {
    const nuevo = event.target.closest('[data-new-article]');
    if (nuevo && editEnabled) {
      openEditor(null, 'personajes-principales', nuevo.dataset.newArticle);
      return;
    }
    const editar = event.target.closest('[data-edit-current]');
    if (editar && editEnabled) editCurrentArticle();
  });

  articleForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const slug = document.getElementById('formSlug').value || slugify(document.getElementById('formTitle').value);
    const payload = {
      slug,
      title: document.getElementById('formTitle').value,
      subtitle: document.getElementById('formSubtitle').value,
      category_slug: document.getElementById('formCategory').value,
      summary: document.getElementById('formSummary').value,
      content_markdown: document.getElementById('formContent').value,
      image_path: document.getElementById('formImage').value || null,
      tags: (currentArticle && currentArticle.slug === slug && currentArticle.tags)
        ? currentArticle.tags
        : `${document.getElementById('formCategory').value},${slug}`,
      status: editorMeta.status || 'PROPUESTA',
      sources: editorMeta.sources || [],
      internal_id: editorMeta.internal_id || null,
      review_note: editorMeta.review_note || null,
      infobox: editorMeta.infobox || null
    };

    try {
      const data = await apiPost(`${API_BASE}/articles`, payload);
      if (data.success) {
        closeEditor();
        await loadArticleIndex();
        await loadCategories();
        navigate(`/wiki/${payload.slug}`);
      } else {
        alert(`Error al guardar: ${data.error || 'desconocido'}`);
      }
    } catch (err) {
      alert(`Error de red: ${err.message}`);
    }
  });
}

function openEditor(slug = null, defaultCat = 'personajes-principales', nuevoSlug = null) {
  editorMeta = {};
  document.getElementById('editorTitle').textContent = slug ? 'Editar Artículo' : 'Nueva Entrada de la Wiki';
  document.getElementById('formSlug').value = slug || nuevoSlug || '';
  document.getElementById('formTitle').value = '';
  document.getElementById('formSubtitle').value = '';
  document.getElementById('formCategory').value = defaultCat;
  document.getElementById('formSummary').value = '';
  document.getElementById('formImage').value = '';
  document.getElementById('formContent').value = '# Nuevo Artículo\n\n## Descripción\n\n## Historia\n';
  editorModal.classList.remove('hidden');
  if (window.lucide) lucide.createIcons();
}

function editCurrentArticle() {
  if (!currentArticle) return;
  let sources = [];
  try {
    sources = typeof currentArticle.sources === 'string'
      ? JSON.parse(currentArticle.sources || '[]') : (currentArticle.sources || []);
  } catch (_) { sources = []; }
  editorMeta = {
    status: currentArticle.status || 'DOCUMENTADO',
    sources,
    internal_id: currentArticle.internal_id || null,
    review_note: currentArticle.review_note || null,
    infobox: currentArticle.infobox || null
  };
  document.getElementById('editorTitle').textContent = `Editar: ${currentArticle.title}`;
  document.getElementById('formSlug').value = currentArticle.slug;
  document.getElementById('formTitle').value = currentArticle.title;
  document.getElementById('formSubtitle').value = currentArticle.subtitle || '';
  document.getElementById('formCategory').value = currentArticle.category_slug;
  document.getElementById('formSummary').value = currentArticle.summary || '';
  document.getElementById('formImage').value = currentArticle.image_path || '';
  document.getElementById('formContent').value = currentArticle.content_markdown;
  editorModal.classList.remove('hidden');
  if (window.lucide) lucide.createIcons();
}

function closeEditor() {
  editorModal.classList.add('hidden');
}

function slugify(text) {
  return String(text)
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/(^-|-$)+/g, '');
}
