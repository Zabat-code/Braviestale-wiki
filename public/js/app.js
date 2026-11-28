/**
 * Braviestale Wiki - Client Application
 */

const API_BASE = '/api';

// Application state
let currentArticle = null;
let categories = [];
let allArticleIndex = [];

// DOM Elements
const mainContent = document.getElementById('mainContent');
const categoryList = document.getElementById('categoryList');
const mobileCategoryList = document.getElementById('mobileCategoryList');
const searchInput = document.getElementById('searchInput');
const searchResults = document.getElementById('searchResults');
const editorModal = document.getElementById('editorModal');
const articleForm = document.getElementById('articleForm');
const mobileDrawer = document.getElementById('mobileDrawer');

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
  await loadArticleIndex();
  await loadCategories();
  setupSearch();
  setupEditor();
  setupMobileMenu();
  setupFootnoteAnchors();
  window.addEventListener('hashchange', handleRoute);
  handleRoute();
});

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
  const hash = window.location.hash || '#/';
  const parts = hash.replace(/^#\/?/, '').split('/');
  const route = parts[0] || '';
  const param = parts[1] || '';

  window.scrollTo({ top: 0, behavior: 'smooth' });

  // Enlaces antiguos a la categoría dividida en «regiones» y «facciones».
  if (route === 'category' && param === 'facciones-reinos') {
    window.location.replace('#/category/regiones');
    return;
  }

  updateActiveNav(route, param);

  if (route === 'wiki' && param) {
    loadArticle(param);
  } else if (route === 'category' && param) {
    loadCategoryGrid(param);
  } else if (route === 'indice') {
    loadIndexPage();
  } else if (route === 'biblia') {
    loadBibliaPage();
  } else {
    loadHomePage();
  }
}

function updateActiveNav(route, param) {
  const activeKey = route === 'category' ? param : (route === 'indice' || route === 'biblia') ? route : '';
  document.querySelectorAll('[data-nav]').forEach(el => {
    const isActive = activeKey && el.dataset.nav === activeKey;
    el.classList.toggle('nav-link-active', Boolean(isActive));
  });
}

// API CALLS
async function fetchJSON(url) {
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('Fetch error:', err);
    return null;
  }
}

// CACHE ALL ARTICLES FOR CROSS-LINKING
async function loadArticleIndex() {
  // La wiki tiene más de 400 entradas: cargarlas todas permite los enlaces
  // cruzados y el índice A–Z sin dejar fuera a los habitantes postdemo.
  allArticleIndex = await fetchJSON(`${API_BASE}/articles?limit=5000`) || [];
}

// CROSS-LINK FUNCTION
// Linkifies character/article names in HTML text nodes only (not inside <a>, <code>, or headings).
function linkifyWikiLinks(html, currentTitle) {
  if (!allArticleIndex || allArticleIndex.length === 0) return html;

  const articles = allArticleIndex
    .filter(a => a.title && (!currentTitle || a.title.toLowerCase() !== currentTitle.toLowerCase()))
    .sort((a, b) => b.title.length - a.title.length);

  if (articles.length === 0) return html;

  const parser = new DOMParser();
  const doc = parser.parseFromString(`<body>${html}</body>`, 'text/html');

  const nameMap = {};
  for (const a of articles) {
    nameMap[a.title.toLowerCase()] = { title: a.title, slug: a.slug };
  }

  const escapedNames = articles.map(a =>
    a.title.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  );
  if (escapedNames.length === 0) return html;
  const regex = new RegExp(`\\b(${escapedNames.join('|')})\\b`, 'gi');

  const skipTags = new Set(['a', 'code', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']);

  function walkNode(node) {
    if (node.nodeType === Node.ELEMENT_NODE) {
      if (skipTags.has(node.tagName.toLowerCase())) return;
      for (const child of Array.from(node.childNodes)) {
        walkNode(child);
      }
    } else if (node.nodeType === Node.TEXT_NODE) {
      const text = node.textContent;
      if (!regex.test(text)) {
        regex.lastIndex = 0;
        return;
      }
      regex.lastIndex = 0;

      const frag = doc.createDocumentFragment();
      let lastIndex = 0;
      let match;
      regex.lastIndex = 0;
      while ((match = regex.exec(text)) !== null) {
        const matchedText = match[0];
        const lowerMatch = matchedText.toLowerCase();
        const entry = nameMap[lowerMatch];
        if (!entry) continue;

        if (match.index > lastIndex) {
          frag.appendChild(doc.createTextNode(text.slice(lastIndex, match.index)));
        }
        const a = doc.createElement('a');
        a.href = `#/wiki/${entry.slug}`;
        a.className = 'wiki-link';
        a.textContent = matchedText;
        frag.appendChild(a);
        lastIndex = match.index + matchedText.length;
      }
      if (lastIndex < text.length) {
        frag.appendChild(doc.createTextNode(text.slice(lastIndex)));
      }

      node.parentNode.replaceChild(frag, node);
      regex.lastIndex = 0;
    }
  }

  walkNode(doc.body);
  return doc.body.innerHTML;
}

// Utilidades de presentación: escapar texto, sanear HTML generado y dar ids a cabeceras.
function escapeHtml(texto) {
  return String(texto ?? '').replace(/[&<>"']/g, ch => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[ch]));
}

const HTML_TAG_PERMITIDO = new Set([
  'P', 'A', 'CODE', 'PRE', 'EM', 'STRONG', 'B', 'I', 'UL', 'OL', 'LI',
  'BLOCKQUOTE', 'H3', 'H4', 'TABLE', 'THEAD', 'TBODY', 'TR', 'TH', 'TD',
  'SUP', 'SUB', 'BR', 'HR', 'DIV', 'SPAN'
]);
const HTML_ATTR_PERMITIDO = new Set(['id', 'href', 'class', 'title', 'colspan', 'rowspan']);

function sanitizeRendered(html) {
  const doc = new DOMParser().parseFromString(`<div id="wiki-sanitize-root">${html}</div>`, 'text/html');
  const root = doc.getElementById('wiki-sanitize-root');
  if (!root) return '';
  root.querySelectorAll('*').forEach(el => {
    if (!HTML_TAG_PERMITIDO.has(el.tagName)) {
      el.replaceWith(...el.childNodes);
      return;
    }
    [...el.attributes].forEach(attr => {
      const nombre = attr.name.toLowerCase();
      if (!HTML_ATTR_PERMITIDO.has(nombre) || (nombre === 'href' && /^\s*javascript:/i.test(attr.value))) {
        el.removeAttribute(attr.name);
      }
    });
  });
  return root.innerHTML;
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

  for (const line of lines) {
    const h2Match = line.match(/^##\s+(.+)$/);
    if (h2Match) {
      pastFirstHeading = true;
      if (currentSection) sections.push(currentSection);
      currentSection = { heading: h2Match[1].trim(), lines: [] };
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
  const navHtml = `
    <a href="#/indice" data-nav="indice" class="flex items-center justify-between px-3 py-2 rounded border border-transparent text-wiki-accent hover:bg-wiki-surface/70 hover:text-wiki-accentLight transition text-xs font-bold group">
      <div class="flex items-center gap-2">
        <i data-lucide="list" class="w-3.5 h-3.5 text-wiki-accent"></i>
        <span>Índice A–Z</span>
      </div>
      <span class="bg-wiki-deep border border-wiki-border/60 px-1.5 py-0.5 rounded text-[10px] text-wiki-muted font-mono">${allArticleIndex.length || ''}</span>
    </a>
  ` + categories.map(cat => `
    <a href="#/category/${cat.slug}" data-nav="${cat.slug}" class="flex items-center justify-between px-3 py-2 rounded border border-transparent text-wiki-muted hover:bg-wiki-surface/70 hover:text-wiki-accentLight transition text-xs font-medium group">
      <div class="flex items-center gap-2">
        <i data-lucide="${cat.icon || 'folder'}" class="w-3.5 h-3.5 text-wiki-accent group-hover:scale-110 transition"></i>
        <span>${cat.name}</span>
      </div>
      <span class="bg-wiki-deep border border-wiki-border/60 px-1.5 py-0.5 rounded text-[10px] text-wiki-muted font-mono">${cat.article_count}</span>
    </a>
  `).join('');

  categoryList.innerHTML = navHtml;
  if (mobileCategoryList) mobileCategoryList.innerHTML = navHtml;

  const select = document.getElementById('formCategory');
  if (select) {
    select.innerHTML = categories.map(c =>
      `<option value="${c.slug}">${c.name}</option>`).join('');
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

      <!-- Categories Highlights -->
      <div>
        <h2 class="wiki-title text-xl font-bold text-wiki-accentLight mb-4 flex items-center gap-2 border-b border-wiki-border pb-2">
          <i data-lucide="grid" class="w-5 h-5 text-wiki-accent"></i> Secciones de la Enciclopedia
        </h2>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          ${categories.map(c => `
            <a href="#/category/${c.slug}" class="bg-wiki-card border border-wiki-border hover:border-wiki-accent/80 p-5 rounded-xl transition shadow hover:shadow-xl group">
              <div class="flex items-center justify-between mb-3">
                <div class="w-10 h-10 rounded-lg bg-wiki-accent/10 border border-wiki-border/70 text-wiki-accent flex items-center justify-center group-hover:bg-wiki-accent group-hover:text-wiki-dark transition">
                  <i data-lucide="${c.icon || 'folder'}" class="w-5 h-5"></i>
                </div>
                <span class="text-xs font-mono bg-wiki-deep border border-wiki-border/70 px-2.5 py-1 rounded-full text-wiki-muted">
                  ${c.article_count} entradas
                </span>
              </div>
              <h3 class="font-bold text-wiki-accentLight group-hover:text-wiki-accent text-base mb-1 transition">${c.name}</h3>
              <p class="text-xs text-wiki-muted leading-relaxed">${c.description || ''}</p>
            </a>
          `).join('')}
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

  // Load party cards
  const partyArticles = await fetchJSON(`${API_BASE}/articles?category=personajes-principales&limit=8`);
  const cardsContainer = document.getElementById('homePartyCards');
  if (partyArticles && cardsContainer) {
    cardsContainer.innerHTML = partyArticles.map(a => `
      <a href="#/wiki/${a.slug}" class="bg-wiki-card border border-wiki-border rounded-xl overflow-hidden hover:border-wiki-accent transition shadow group flex flex-col">
        <div class="h-48 bg-gradient-to-b from-[#2c241b] to-wiki-deep flex items-center justify-center overflow-hidden p-2 relative">
          ${a.image_path ? `
            <img src="${a.image_path}" alt="${a.title}" class="max-h-full object-contain group-hover:scale-105 transition duration-300">
          ` : `
            <div class="w-16 h-16 rounded-full bg-wiki-surface border border-wiki-border flex items-center justify-center text-wiki-muted font-bold text-2xl">
              ${a.title[0]}
            </div>
          `}
          <div class="absolute bottom-1.5 right-2 text-[10px] bg-wiki-deep/90 px-2 py-0.5 rounded text-wiki-accent font-semibold border border-wiki-border/80">
            ${a.subtitle || 'Compañero'}
          </div>
        </div>
        <div class="p-3 border-t border-wiki-border/70 flex-1 flex flex-col justify-between">
          <div class="font-bold text-sm text-wiki-accentLight group-hover:text-wiki-accent transition">${a.title}</div>
          <div class="text-[11px] text-wiki-muted line-clamp-2 mt-1 leading-relaxed">${a.summary || ''}</div>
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
        <p class="text-xs text-wiki-muted mb-4">No hay artículos registrados en ${cat.name}.</p>
        <button onclick="openEditor(null, '${catSlug}')" class="px-4 py-2 wiki-btn-primary rounded text-xs">
          Crear Primera Entrada
        </button>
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
        <span class="text-wiki-accent font-semibold">${cat.name}</span>
      </nav>

      <div class="flex items-center justify-between border-b border-wiki-border pb-4 flex-wrap gap-3">
        <div>
          <h1 class="wiki-title text-2xl sm:text-3xl font-extrabold text-wiki-accentLight">${cat.name}</h1>
          <p class="text-xs sm:text-sm text-wiki-muted mt-1">${cat.description || `${articles.length} artículos disponibles`}</p>
        </div>
        <div class="flex items-center gap-3">
          <span class="text-xs text-wiki-muted bg-wiki-deep border border-wiki-border/80 px-3 py-1 rounded-full font-mono">
            ${articles.length} entradas
          </span>
          <button onclick="openEditor(null, '${catSlug}')" class="wiki-btn-primary text-xs px-3.5 py-1.5 rounded flex items-center gap-1.5">
            <i data-lucide="plus" class="w-3.5 h-3.5"></i> Añadir
          </button>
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
        <div class="flex items-center gap-2">
          <label for="tagFilter" class="text-[11px] font-bold uppercase tracking-wider text-wiki-muted">Etiqueta:</label>
          <select id="tagFilter" class="bg-wiki-deep border border-wiki-border rounded px-2 py-1 text-xs text-wiki-accentLight focus:outline-none focus:border-wiki-accent">
            <option value="">Todas las etiquetas</option>
            ${[...new Set(articles.flatMap(a => (a.tags || '').split(',').map(t => t.trim()).filter(Boolean)))].sort().map(t => `
              <option value="${t}">${t}</option>
            `).join('')}
          </select>
          <span id="filterCount" class="text-[11px] text-wiki-muted font-mono ml-auto">${articles.length} entradas</span>
        </div>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4" id="categoryCards">
        ${articles.map(a => `
          <a href="#/wiki/${a.slug}" data-title="${(a.title || '').toLowerCase()}" data-tags="${a.tags || ''}" class="cat-card bg-wiki-card border border-wiki-border hover:border-wiki-accent/90 rounded-xl overflow-hidden transition shadow hover:shadow-lg group flex flex-col">
            <div class="h-44 bg-gradient-to-b from-[#2c241b] to-wiki-deep flex items-center justify-center p-2 relative">
              ${a.image_path ? `
                <img src="${a.image_path}" alt="${a.title}" class="max-h-full object-contain group-hover:scale-105 transition duration-300">
              ` : `
                <div class="w-14 h-14 rounded-full bg-wiki-surface border border-wiki-border flex items-center justify-center text-wiki-muted font-bold text-xl">
                  ${a.title[0]}
                </div>
              `}
              ${a.subtitle ? `
                <span class="absolute bottom-1.5 right-2 text-[10px] bg-wiki-deep/90 border border-wiki-border/70 px-2 py-0.5 rounded text-wiki-accent font-medium max-w-[90%] truncate">
                  ${a.subtitle}
                </span>
              ` : ''}
            </div>
            <div class="p-3 border-t border-wiki-border/70 flex-1 flex flex-col justify-between">
              <div>
                <h3 class="font-bold text-sm text-wiki-accentLight group-hover:text-wiki-accent transition">${a.title}</h3>
                <p class="text-xs text-wiki-muted line-clamp-2 mt-1 leading-relaxed">${a.summary || ''}</p>
              </div>
              <div class="mt-3 pt-2 border-t border-wiki-border/40 flex items-center justify-between text-[11px] text-wiki-muted">
                <span class="truncate pr-2">${cat.name}</span>
                <span class="text-wiki-accent group-hover:translate-x-1 transition flex items-center flex-shrink-0">
                  Ver ficha →
                </span>
              </div>
            </div>
          </a>
        `).join('')}
      </div>
    </div>
  `;

  if (window.lucide) lucide.createIcons();
  setupCategoryFilters();
}

// Filtros internos de una categoría (letra + etiqueta), sin recargar la página.
function setupCategoryFilters() {
  const cards = document.querySelectorAll('#categoryCards .cat-card');
  const count = document.getElementById('filterCount');
  const tagSelect = document.getElementById('tagFilter');
  const buttons = document.querySelectorAll('.cat-letter:not([disabled])');
  let letra = 'TODAS';

  function aplicar() {
    const tag = tagSelect ? tagSelect.value : '';
    let visibles = 0;
    cards.forEach(card => {
      const titulo = card.dataset.title || '';
      const tags = (card.dataset.tags || '').split(',').map(t => t.trim());
      const okLetra = letra === 'TODAS' || (titulo.normalize('NFD').replace(/[\u0300-\u036f]/g, '').charAt(0).toUpperCase() === letra);
      const okTag = !tag || tags.includes(tag);
      const mostrar = okLetra && okTag;
      card.classList.toggle('hidden', !mostrar);
      if (mostrar) visibles++;
    });
    if (count) count.textContent = `${visibles} de ${cards.length} entradas`;
  }

  buttons.forEach(btn => btn.addEventListener('click', () => {
    buttons.forEach(b => {
      b.classList.remove('active', 'bg-wiki-accent', 'text-wiki-dark', 'font-bold');
      b.classList.add('bg-wiki-deep', 'border', 'border-wiki-border/60', 'text-wiki-accentLight');
    });
    btn.classList.add('active', 'bg-wiki-accent', 'text-wiki-dark', 'font-bold');
    btn.classList.remove('bg-wiki-deep', 'border', 'border-wiki-border/60', 'text-wiki-accentLight');
    letra = btn.dataset.letter;
    aplicar();
  }));
  if (tagSelect) tagSelect.addEventListener('change', aplicar);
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
          <button onclick="document.getElementById('letra-${L}').scrollIntoView({behavior:'smooth'})" class="px-2.5 py-0.5 rounded bg-wiki-card border border-wiki-border/70 hover:bg-wiki-accent hover:text-wiki-dark text-xs font-bold text-wiki-accent transition">${L}</button>
        `).join('')}
      </div>
      ${Object.keys(grupos).sort().map(L => `
        <section id="letra-${L}" class="scroll-mt-24">
          <h2 class="wiki-title text-lg font-bold text-wiki-accent border-b border-wiki-border pb-1 mb-2">${L}</h2>
          <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-x-4 gap-y-1">
            ${grupos[L].map(a => `
              <a href="#/wiki/${a.slug}" class="text-xs text-wiki-muted hover:text-wiki-accentLight truncate py-0.5 transition" title="${a.title}">
                ${a.title}
              </a>
            `).join('')}
          </div>
        </section>
      `).join('')}
    </div>`;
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
    <a href="#/wiki/${p.slug}" class="block p-2 rounded bg-wiki-deep/80 hover:bg-wiki-surface/70 border border-wiki-border/60 hover:border-wiki-accent/60 transition group">
      <span class="font-bold text-wiki-accentLight group-hover:text-wiki-accent">${p.title}</span>
      <span class="block text-[10px] text-wiki-muted truncate">${p.rol || 'Personaje'}</span>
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

  const article = await fetchJSON(`${API_BASE}/articles/${slug}`);
  if (!article) {
    mainContent.innerHTML = `
      <div class="text-center py-16 bg-wiki-card border border-wiki-border rounded-xl p-8">
        <i data-lucide="alert-triangle" class="w-12 h-12 text-wiki-accent mx-auto mb-3"></i>
        <h2 class="wiki-title text-lg font-bold text-wiki-accentLight mb-1">Artículo no encontrado</h2>
        <p class="text-xs text-wiki-muted mb-4">No se encontró ninguna entrada para "<strong>${slug}</strong>".</p>
        <button onclick="openEditor('${slug}')" class="px-4 py-2 wiki-btn-primary rounded text-xs">
          Crear este Artículo
        </button>
      </div>
    `;
    renderRelevantLinks(null);
    if (window.lucide) lucide.createIcons();
    return;
  }

  currentArticle = article;
  renderRelevantLinks(article);

  const { introLines, tabs, sections } = parseMarkdownIntoTabs(article.content_markdown, article.category_slug);
  const introHtml = linkifyWikiLinks(sanitizeRendered(marked.parse(introLines.join('\n'))), article.title);

  // Ids estables por cabecera: el índice baja a la sección exacta, no al acordeón.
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

  const render = lista => linkifyWikiLinks(renderSections(lista, idsPorSeccion), article.title);
  const tabHtmls = {
    biografia: render(tabs.biografia),
    estado: render(tabs.estado),
    personalidad: render(tabs.personalidad),
    detalles: render(tabs.detalles),
    curiosidades: render(tabs.curiosidades),
    referencias: render(tabs.referencias),
  };

  const tocHtml = sections.length ? `
    <nav class="wiki-toc mb-6 p-4 rounded border border-wiki-border bg-wiki-card/60" aria-label="Índice de esta ficha">
      <p class="text-[11px] font-bold uppercase tracking-wider text-wiki-muted mb-2">Índice de esta ficha</p>
      <div class="flex flex-wrap gap-x-4 gap-y-1">
        ${sections.map(sec => `<a href="#${idsPorSeccion.get(sec)}" class="text-xs text-wiki-accent hover:text-wiki-accentLight hover:underline">${escapeHtml(sec.heading)}</a>`).join('')}
      </div>
    </nav>
  ` : '';

  let infoboxHtml = '';
  if (article.infobox) {
    const info = article.infobox;
    const accentStyle = `style="--infobox-accent: ${info.color || '#d8c39a'}"`;

    infoboxHtml = `
      <aside class="fandom-infobox w-full lg:w-80 lg:float-right lg:ml-6 mb-6" ${accentStyle} aria-label="Ficha de ${article.title}">
        ${info.image || article.image_path ? `
          <div class="fandom-infobox-image">
            <img src="${info.image || article.image_path}" alt="${article.title}">
          </div>
        ` : ''}
        <div class="fandom-infobox-data">
          ${(info.attributes || []).map(attr => `
            <div class="fandom-infobox-row">
              <div class="fandom-infobox-label">${escapeHtml(attr.label)}</div>
              <div class="fandom-infobox-value">${escapeHtml(attr.value)}</div>
            </div>
          `).join('')}
        </div>
      </aside>
    `;
  }

  const esLore = !String(article.category_slug).startsWith('personajes');
  const accordionDefs = [
    {
      id: 'biografia',
      label: esLore ? 'Historia y contexto' : 'Biografía e historia',
      icon: 'book-open',
      open: esLore, // En lore el contenido principal no debe empezar oculto.
      html: tabHtmls.biografia,
    },
  ];
  if (tabs.estado.length) {
    accordionDefs.push({ id: 'estado', label: 'Estado del canon', icon: 'shield', open: true, html: tabHtmls.estado });
  }
  if (tabs.personalidad.length) {
    accordionDefs.push({ id: 'personalidad', label: 'Personalidad', icon: 'smile', open: true, html: tabHtmls.personalidad });
  }
  if (tabs.detalles.length) {
    accordionDefs.push({ id: 'detalles', label: 'Detalles relevantes', icon: 'list', open: true, html: tabHtmls.detalles });
  }
  if (tabs.curiosidades.length) {
    accordionDefs.push({ id: 'curiosidades', label: 'Curiosidades', icon: 'sparkles', open: false, html: tabHtmls.curiosidades });
  }
  if (tabs.referencias.length) {
    accordionDefs.push({ id: 'referencias', label: 'Referencias y decisiones', icon: 'library', open: false, html: tabHtmls.referencias });
  }

  const accordionHtml = accordionDefs.filter(def => def.html && def.html.trim()).map(def => `
    <details class="wiki-accordion" id="acordeon-${def.id}" ${def.open ? 'open' : ''}>
      <summary>
        <i data-lucide="${def.icon}" class="w-4 h-4 text-wiki-accent"></i>
        <span>${def.label}</span>
        ${def.note ? `<span class="wiki-accordion-note">${def.note}</span>` : ''}
        <i data-lucide="chevron-down" class="wiki-accordion-chevron w-4 h-4"></i>
      </summary>
      <div class="wiki-accordion-body wiki-prose leading-relaxed">${def.html}</div>
    </details>
  `).join('');

  mainContent.innerHTML = `
    <article class="space-y-6 animate-fadeIn">
      <!-- Breadcrumbs & Actions -->
      <div class="flex items-center justify-between flex-wrap gap-2 text-xs text-wiki-muted border-b border-wiki-border pb-3">
        <nav class="flex items-center gap-2 flex-wrap">
          <a href="#/" class="hover:text-wiki-accent transition">Inicio</a>
          <i data-lucide="chevron-right" class="w-3.5 h-3.5"></i>
          <a href="#/category/${article.category_slug}" class="hover:text-wiki-accent transition">${article.category_name}</a>
          <i data-lucide="chevron-right" class="w-3.5 h-3.5"></i>
          <span class="text-wiki-accent font-semibold">${article.title}</span>
        </nav>
        <div class="flex items-center gap-2">
          <button onclick="editCurrentArticle()" class="px-3 py-1 bg-wiki-surface hover:bg-wiki-border/60 text-wiki-accentLight border border-wiki-border rounded flex items-center gap-1 transition">
            <i data-lucide="edit-2" class="w-3 h-3"></i> Editar
          </button>
        </div>
      </div>

      <!-- Header -->
      <div>
        <h1 class="wiki-title text-3xl sm:text-4xl font-extrabold text-wiki-accentLight">${article.title}</h1>
        ${article.subtitle ? `<p class="text-base text-wiki-accent font-medium mt-1">${article.subtitle}</p>` : ''}
      </div>

      <!-- Body Container with Infobox -->
      <div class="clearfix">
        ${infoboxHtml}
        <!-- Intro (always visible above the accordions) -->
        <div class="wiki-prose article-intro leading-relaxed mb-6">
          ${introHtml}
        </div>
        ${tocHtml}
        <!-- Accordions -->
        ${accordionHtml}
      </div>

      <!-- Tags & Meta Footer -->
      <div class="border-t border-wiki-border pt-4 mt-8 flex flex-wrap items-center justify-between gap-3 text-xs text-wiki-muted">
        <div class="flex items-center gap-2 flex-wrap">
          <span class="font-bold uppercase tracking-wider">Etiquetas:</span>
          ${(article.tags || '').split(',').filter(Boolean).map(tag => `
            <span class="px-2 py-0.5 rounded bg-wiki-card text-wiki-accentLight border border-wiki-border/70">${tag.trim()}</span>
          `).join('')}
        </div>
        <div>
          Vistas: <span class="text-wiki-accent font-mono">${article.views || 1}</span>
        </div>
      </div>
    </article>
  `;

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
    <a href="#/wiki/${r.slug}" class="flex items-center gap-3 p-3 hover:bg-wiki-surface/70 border-b border-wiki-border/50 transition group">
      ${r.image_path ? `
        <img src="${r.image_path}" alt="${r.title}" class="w-9 h-9 object-contain rounded bg-wiki-deep p-1 flex-shrink-0">
      ` : `
        <div class="w-9 h-9 rounded bg-wiki-surface text-wiki-muted font-bold flex items-center justify-center flex-shrink-0 text-sm">
          ${r.title[0]}
        </div>
      `}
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

// EDITOR SETUP
function setupEditor() {
  document.getElementById('btnNewArticle').addEventListener('click', () => openEditor());
  document.getElementById('btnCloseEditor').addEventListener('click', closeEditor);
  document.getElementById('btnCancelEditor').addEventListener('click', closeEditor);

  articleForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const slug = document.getElementById('formSlug').value || slugify(document.getElementById('formTitle').value);
    const title = document.getElementById('formTitle').value;
    const subtitle = document.getElementById('formSubtitle').value;
    const category_slug = document.getElementById('formCategory').value;
    const summary = document.getElementById('formSummary').value;
    const content_markdown = document.getElementById('formContent').value;
    const image_path = document.getElementById('formImage').value || null;

    const existingTags = (currentArticle && currentArticle.slug === slug && currentArticle.tags)
      ? currentArticle.tags
      : `${category_slug},${slug}`;

    const payload = {
      slug,
      title,
      subtitle,
      category_slug,
      summary,
      content_markdown,
      image_path,
      tags: existingTags
    };

    try {
      const res = await fetch(`${API_BASE}/articles`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (data.success) {
        closeEditor();
        await loadArticleIndex();
        await loadCategories();
        window.location.hash = `#/wiki/${slug}`;
      } else {
        alert('Error al guardar el artículo');
      }
    } catch (err) {
      alert(`Error de red: ${err.message}`);
    }
  });
}

function openEditor(slug = null, defaultCat = 'personajes-principales') {
  document.getElementById('editorTitle').textContent = slug ? 'Editar Artículo' : 'Nueva Entrada de la Wiki';
  document.getElementById('formSlug').value = slug || '';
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
  return text
    .toString()
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/(^-|-$)+/g, '');
}
