/* معرض صور زياد — منطق الصفحة (تصنيفات + بحث + lightbox + عربي/إنجليزي) */
(() => {
  'use strict';

  const STR = {
    ar: {
      siteTitle: 'Gallery',
      tagline: 'معرض صور',
      search: 'ابحث بالاسم أو التصنيف…',
      searchLabel: 'بحث',
      all: 'الكل',
      footer: 'صور تجريبية مولّدة بأشكال بسيطة، مفيش أي صورة من الإنترنت.',
      empty: 'مفيش صور مطابقة للبحث.',
      loading: 'بيحمّل الصور…',
      error: 'مش قادر يقرا index.json. شغّل python3 build.py وبعدين افتح الصفحة من سيرفر محلي.',
      count: (n, total) => (n === total ? `${n} صورة` : `${n} من ${total} صورة`),
      prev: 'السابق', next: 'التالي', close: 'إغلاق',
    },
    en: {
      siteTitle: 'Gallery',
      tagline: 'Photo gallery',
      search: 'Search by name or category…',
      searchLabel: 'Search',
      all: 'All',
      footer: 'Sample images generated from simple shapes, none taken from the internet.',
      empty: 'No matching photos.',
      loading: 'Loading photos…',
      error: 'Could not read index.json. Run python3 build.py, then open the page from a local server.',
      count: (n, total) => (n === total ? `${n} photo${n === 1 ? '' : 's'}` : `${n} of ${total} photos`),
      prev: 'Previous', next: 'Next', close: 'Close',
    }
  };

  const LANG_KEY = 'gallery_lang';

  const state = {
    lang: localStorage.getItem(LANG_KEY) === 'en' ? 'en' : 'ar',
    data: null,
    category: 'all',
    query: '',
    visible: [],
    lbIndex: -1
  };

  const el = {};
  ['siteTitle','search','searchLabel','categories','status','grid','empty','langToggle',
   'footerText','tagline','lightbox','lbImage','lbCaption','lbPrev','lbNext','lbClose',
   'lbWatermark']
    .forEach(id => { el[id] = document.getElementById(id); });

  const t = key => STR[state.lang][key];
  const isRTL = () => state.lang === 'ar';

  function normalize(s) {
    return String(s || '').toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640\u200f\u200e]/g, '')
      .replace(/[أإآ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه')
      .trim();
  }

  function catOf(id) {
    return (state.data && state.data.categories || []).find(c => c.id === id) || { id, ar: id, en: id };
  }
  const catLabel = id => { const c = catOf(id); return isRTL() ? c.ar : c.en; };
  const imgName = img => (isRTL() ? img.name_ar : img.name_en) || img.file;

  // نص العلامة المائية اللي بتظهر على كل صورة (اسم الموقع + ©)
  const watermarkText = () => `${(window.SITE && window.SITE.name) || 'Gallery'} ©`;

  /* ---------------- language ---------------- */
  function applyLang() {
    const ar = isRTL();
    document.documentElement.lang = ar ? 'ar' : 'en';
    document.documentElement.dir = ar ? 'rtl' : 'ltr';
    const site = window.SITE || {};
    const siteName = site.name || t('siteTitle');
    const tagline = (site.tagline && site.tagline[state.lang]) || t('tagline');
    document.title = `${siteName} — ${tagline}`;
    el.siteTitle.textContent = siteName;
    el.tagline.textContent = tagline;
    const descMeta = document.querySelector('meta[name="description"]');
    if (descMeta && site.description) descMeta.setAttribute('content', site.description[state.lang] || site.description.ar || '');
    el.langToggle.textContent = ar ? 'English' : 'العربية';
    el.langToggle.setAttribute('aria-label', ar ? 'Switch to English' : 'التبديل إلى العربية');
    el.search.placeholder = t('search');
    el.searchLabel.textContent = t('searchLabel');
    el.search.setAttribute('aria-label', t('searchLabel'));
    el.categories.setAttribute('aria-label', ar ? 'التصنيفات' : 'Categories');
    el.footerText.textContent = t('footer');
    el.empty.textContent = t('empty');
    el.lbClose.setAttribute('aria-label', t('close'));
    el.lbWatermark.textContent = watermarkText();
    el.lbPrev.setAttribute('aria-label', t('prev'));
    el.lbNext.setAttribute('aria-label', t('next'));
    // أسهم اتجاهية: في RTL "التالي" على الشمال
    el.lbPrev.textContent = ar ? '›' : '‹';
    el.lbNext.textContent = ar ? '‹' : '›';
    localStorage.setItem(LANG_KEY, state.lang);
    renderChips();
    render();
    if (state.lbIndex >= 0) showSlide(state.lbIndex, false);
  }

  /* ---------------- filtering ---------------- */
  function matches(img) {
    if (state.category !== 'all' && img.category !== state.category) return false;
    const q = normalize(state.query);
    if (!q) return true;
    return [img.name_ar, img.name_en, img.file, img.category, catLabel(img.category)]
      .some(v => normalize(v).includes(q));
  }

  /* ---------------- chips ---------------- */
  function renderChips() {
    const cats = (state.data && state.data.categories) || [];
    const all = state.data ? state.data.images.length : 0;
    el.categories.innerHTML = '';
    const items = [{ id: 'all', label: t('all'), count: all }]
      .concat(cats.map(c => ({ id: c.id, label: isRTL() ? c.ar : c.en, count: c.count })));
    items.forEach(item => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'chip';
      b.setAttribute('aria-pressed', String(state.category === item.id));
      b.dataset.cat = item.id;
      b.appendChild(document.createTextNode(item.label));
      const n = document.createElement('span');
      n.className = 'n';
      n.textContent = item.count;
      b.appendChild(n);
      el.categories.appendChild(b);
    });
  }

  /* ---------------- grid ---------------- */
  function render() {
    if (!state.data) return;
    state.visible = state.data.images.filter(matches);
    el.grid.innerHTML = '';
    const frag = document.createDocumentFragment();

    state.visible.forEach((img, i) => {
      const card = document.createElement('figure');
      card.className = 'card';

      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'thumb';
      btn.dataset.idx = String(i);
      btn.setAttribute('aria-label', imgName(img));

      const image = document.createElement('img');
      image.src = img.thumb;
      image.alt = imgName(img);
      image.loading = 'lazy';
      image.decoding = 'async';
      image.width = img.w;
      image.height = img.h;
      image.draggable = false;
      image.addEventListener('load', () => image.classList.add('loaded'), { once: true });
      btn.appendChild(image);

      const shield = document.createElement('span');
      shield.className = 'img-shield';
      shield.setAttribute('aria-hidden', 'true');
      btn.appendChild(shield);

      const mark = document.createElement('span');
      mark.className = 'watermark';
      mark.setAttribute('aria-hidden', 'true');
      mark.textContent = watermarkText();
      btn.appendChild(mark);

      const cap = document.createElement('figcaption');
      const name = document.createElement('span');
      name.className = 'name';
      name.textContent = imgName(img);
      const cat = document.createElement('span');
      cat.className = 'cat';
      cat.textContent = catLabel(img.category);
      cap.append(name, cat);

      card.append(btn, cap);
      frag.appendChild(card);
    });

    el.grid.appendChild(frag);
    el.status.textContent = t('count')(state.visible.length, state.data.images.length);
    el.empty.hidden = state.visible.length > 0;
  }

  /* ---------------- lightbox ---------------- */
  function openLightbox(i) {
    if (!state.visible.length) return;
    state.lbIndex = i;
    el.lightbox.hidden = false;
    document.body.classList.add('locked');
    showSlide(i, true);
    el.lbClose.focus({ preventScroll: true });
  }

  function closeLightbox() {
    state.lbIndex = -1;
    el.lightbox.hidden = true;
    document.body.classList.remove('locked');
  }

  function showSlide(i, animate) {
    const img = state.visible[i];
    if (!img) return;
    state.lbIndex = i;
    el.lbImage.src = img.src || img.file;
    el.lbImage.alt = imgName(img);
    el.lbCaption.textContent = `${imgName(img)} · ${catLabel(img.category)} · ${i + 1}/${state.visible.length}`;
    if (animate) {
      el.lbImage.animate([{ opacity: .35 }, { opacity: 1 }], { duration: 180, easing: 'ease-out' });
    }
  }

  const step = dir => {
    if (state.lbIndex < 0) return;
    const n = state.visible.length;
    showSlide((state.lbIndex + dir + n) % n, true);
  };
  // في RTL: السهم الشمال = التالي، واليمين = السابق
  const next = () => step(isRTL() ? 1 : 1);
  const prev = () => step(-1);

  /* ---------------- events ---------------- */
  el.langToggle.addEventListener('click', () => {
    state.lang = state.lang === 'ar' ? 'en' : 'ar';
    applyLang();
  });

  let searchTimer = null;
  el.search.addEventListener('input', e => {
    const v = e.target.value;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => { state.query = v; render(); }, 120);
  });

  el.categories.addEventListener('click', e => {
    const chip = e.target.closest('.chip');
    if (!chip) return;
    state.category = chip.dataset.cat;
    renderChips();
    render();
  });

  el.grid.addEventListener('click', e => {
    const btn = e.target.closest('.thumb');
    if (btn) openLightbox(Number(btn.dataset.idx));
  });

  el.lbClose.addEventListener('click', closeLightbox);
  el.lbNext.addEventListener('click', next);
  el.lbPrev.addEventListener('click', prev);
  el.lightbox.addEventListener('click', e => { if (e.target === el.lightbox) closeLightbox(); });

  document.addEventListener('keydown', e => {
    if (el.lightbox.hidden) return;
    const fwd = isRTL() ? 'ArrowLeft' : 'ArrowRight';
    const back = isRTL() ? 'ArrowRight' : 'ArrowLeft';
    if (e.key === 'Escape') closeLightbox();
    else if (e.key === fwd) next();
    else if (e.key === back) prev();
  });

  // سحب بالإصبع للموبايل
  let touchX = null;
  el.lightbox.addEventListener('touchstart', e => { touchX = e.touches[0].clientX; }, { passive: true });
  el.lightbox.addEventListener('touchend', e => {
    if (touchX === null) return;
    const dx = e.changedTouches[0].clientX - touchX;
    touchX = null;
    if (Math.abs(dx) < 50) return;
    dx < 0 ? next() : prev();
  }, { passive: true });

  /* ---------------- حماية الصور (أفضل جهد ممكن في المتصفح) ---------------- */
  function installImageGuards() {
    // كليك يمين على أي صورة أو جوه المعرض/التكبير
    document.addEventListener('contextmenu', e => {
      if (e.target.closest('.card') || e.target.closest('#lightbox') || e.target.tagName === 'IMG') {
        e.preventDefault();
      }
    }, { capture: true });

    // سحب الصورة (drag & drop)
    document.addEventListener('dragstart', e => {
      if (e.target.tagName === 'IMG' || e.target.closest('.card') || e.target.closest('#lightbox')) {
        e.preventDefault();
      }
    }, { capture: true });

    // تحديد النص على الصور
    document.addEventListener('selectstart', e => {
      if (e.target.tagName === 'IMG') e.preventDefault();
    });

    // اختصارات الحفظ/السورس/الطباعة/أدوات المطوّر
    document.addEventListener('keydown', e => {
      const key = (e.key || '').toLowerCase();
      const mod = e.ctrlKey || e.metaKey;
      if (e.key === 'F12') { e.preventDefault(); return; }
      if (mod && !e.altKey && (key === 's' || key === 'u' || key === 'p')) {
        // مش بنلمس أي زرار كتابة: الحروف العادية والمسافة والـBackspace مش متأثرة
        e.preventDefault();
      }
    }, { capture: true });
  }

  /* ---------------- boot ---------------- */
  // البحث جاهز على طول: فوكس تلقائي على الكمبيوتر بس
  // (على الموبايل بنسيبها ظاهرة من غير فوكس عشان الكيبورد ميفتحش لوحده)
  function focusSearchIfDesktop() {
    const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
    const wideEnough = window.matchMedia('(min-width: 820px)').matches;
    if (!finePointer || !wideEnough) return;
    if (document.activeElement === el.search) return;
    try { el.search.focus({ preventScroll: true }); } catch (e) { el.search.focus(); }
  }

  function boot() {
    installImageGuards();
    applyLang();
    focusSearchIfDesktop();
    el.status.textContent = t('loading');
    fetch('index.json', { cache: 'no-cache' })
      .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(data => {
        state.data = data;
        if (!data.images.some(i => i.category === state.category)) state.category = 'all';
        renderChips();
        render();
      })
      .catch(err => {
        console.error(err);
        el.status.textContent = t('error');
        el.grid.innerHTML = '';
      });

    window.addEventListener('load', focusSearchIfDesktop, { once: true });
  }

  boot();
})();
