const API = '/api';

// Small helper: create an element with properties and children.
// Uses textContent everywhere, so user-submitted text can never inject HTML.
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  Object.assign(node, props);
  for (const child of children) {
    node.append(child instanceof Node ? child : document.createTextNode(child));
  }
  return node;
}

async function fetchJSON(path, options) {
  const res = await fetch(API + path, options);
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (typeof body.detail === 'string') detail = body.detail;
      else if (Array.isArray(body.detail)) detail = body.detail.map(d => `${d.loc.at(-1)}: ${d.msg}`).join('; ');
    } catch { /* ignore non-JSON error bodies */ }
    throw new Error(detail);
  }
  return res.json();
}

function showError(container, message) {
  container.replaceChildren(el('p', { className: 'muted' }, message));
}

/* ---------- Gallery + lightbox ---------- */
const lightbox = document.getElementById('lightbox');
const lightboxImg = lightbox.querySelector('img');
const lightboxCaption = lightbox.querySelector('p');

function openLightbox(img) {
  lightboxImg.src = img.url;
  lightboxImg.alt = img.alt;
  lightboxCaption.textContent = `${img.title} — photo by ${img.author} (${img.license})`;
  lightbox.classList.add('open');
}
const closeLightbox = () => lightbox.classList.remove('open');
lightbox.addEventListener('click', closeLightbox);
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeLightbox(); });

function renderGrid(grid, images) {
  if (images.length === 0) {
    showError(grid, 'No photos yet.');
    return;
  }
  grid.replaceChildren(...images.map(img => {
    const node = el('img', { src: img.url, alt: img.alt, loading: 'lazy', title: img.title });
    node.addEventListener('click', () => openLightbox(img));
    return node;
  }));
}

async function loadGallery() {
  const grids = {
    aadiyogi: document.getElementById('gallery-grid'),
    mahashivratri: document.getElementById('shivratri-grid'),
  };
  const credits = document.getElementById('credits');
  try {
    // One request for all photos, then split them by category
    const images = await fetchJSON('/gallery');
    for (const [category, grid] of Object.entries(grids)) {
      renderGrid(grid, images.filter(img => img.category === category));
    }

    credits.replaceChildren('Photos via Wikimedia Commons: ');
    images.forEach((img, i) => {
      credits.append(el('a', { href: img.source_url, target: '_blank', rel: 'noopener' }, img.author));
      credits.append(` (${img.license})${i < images.length - 1 ? ', ' : '.'}`);
    });
  } catch (err) {
    for (const grid of Object.values(grids)) showError(grid, `Could not load gallery: ${err.message}`);
  }
}

/* ---------- Teachings ---------- */
async function loadTeachings() {
  const list = document.getElementById('teachings-list');
  try {
    const teachings = await fetchJSON('/teachings');
    list.replaceChildren(...teachings.map(t =>
      el('div', { className: 'card' }, el('h3', {}, t.title), el('p', {}, t.description))
    ));
  } catch (err) {
    showError(list, `Could not load teachings: ${err.message}`);
  }
}

/* ---------- Wisdom ---------- */
const wisdomText = document.getElementById('wisdom-text');
const wisdomBtn = document.getElementById('wisdom-btn');
let currentWisdomId = null;

async function loadWisdom() {
  wisdomBtn.disabled = true;
  wisdomText.style.opacity = 0.3;
  try {
    // Try a few times to avoid showing the same line twice in a row
    let item;
    for (let i = 0; i < 3; i++) {
      item = await fetchJSON('/wisdom/random');
      if (item.id !== currentWisdomId) break;
    }
    currentWisdomId = item.id;
    wisdomText.textContent = `“${item.text}”`;
  } catch (err) {
    wisdomText.textContent = `Could not load wisdom: ${err.message}`;
  } finally {
    wisdomText.style.opacity = 1;
    wisdomBtn.disabled = false;
  }
}
wisdomBtn.addEventListener('click', loadWisdom);

/* ---------- Reflections ---------- */
const reflectionList = document.getElementById('reflection-list');
const form = document.getElementById('reflection-form');
const statusEl = document.getElementById('form-status');
const submitBtn = document.getElementById('reflection-submit');

const dateFmt = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' });

function renderReflection(r) {
  return el('li', {},
    el('div', { className: 'meta' }, r.name,
      el('time', { dateTime: r.created_at }, dateFmt.format(new Date(r.created_at)))),
    el('div', { className: 'msg' }, r.message),
  );
}

async function loadReflections() {
  try {
    const items = await fetchJSON('/reflections?limit=20');
    if (items.length === 0) {
      reflectionList.replaceChildren(el('li', { className: 'muted' }, 'No reflections yet — be the first to share.'));
    } else {
      reflectionList.replaceChildren(...items.map(renderReflection));
    }
  } catch (err) {
    reflectionList.replaceChildren(el('li', { className: 'muted' }, `Could not load reflections: ${err.message}`));
  }
}

function setStatus(message, type = '') {
  statusEl.textContent = message;
  statusEl.className = `form-status ${type}`;
}

form.addEventListener('submit', async e => {
  e.preventDefault();
  const name = form.name.value.trim();
  const message = form.message.value.trim();
  if (!name || !message) {
    setStatus('Please enter both your name and a reflection.', 'error');
    return;
  }

  submitBtn.disabled = true;
  setStatus('Sharing…');
  try {
    await fetchJSON('/reflections', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, message }),
    });
    form.reset();
    setStatus('Thank you for sharing. 🙏', 'success');
    await loadReflections();
  } catch (err) {
    setStatus(`Could not share: ${err.message}`, 'error');
  } finally {
    submitBtn.disabled = false;
  }
});

/* ---------- Start ---------- */
loadGallery();
loadTeachings();
loadWisdom();
loadReflections();
