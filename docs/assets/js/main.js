/* Хачапури Цицила — интерактив одностраничника. Без зависимостей. */
(function () {
  'use strict';

  var reduceMotion = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  /* ---------- year ---------- */
  $$('[data-year]').forEach(function (el) { el.textContent = String(new Date().getFullYear()); });

  /* ---------- header state ---------- */
  var header = $('#site-header');
  if (header) {
    var headerTick = false;
    var onHeaderScroll = function () {
      if (headerTick) return;
      headerTick = true;
      window.requestAnimationFrame(function () {
        header.classList.toggle('is-scrolled', window.scrollY > 10);
        headerTick = false;
      });
    };
    window.addEventListener('scroll', onHeaderScroll, { passive: true });
    onHeaderScroll();
  }

  /* ---------- reveal on scroll (progressive enhancement) ---------- */
  var reveals = $$('.reveal');
  if (reveals.length && 'IntersectionObserver' in window && !reduceMotion) {
    reveals.forEach(function (el) { el.classList.add('will-reveal'); });
    var revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-in');
          revealObserver.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 });
    reveals.forEach(function (el) { revealObserver.observe(el); });
  }

  /* ---------- mobile sticky download CTA ---------- */
  var mobileCta = $('#mobile-cta');
  var hero = $('.hero');
  if (mobileCta && hero && 'IntersectionObserver' in window) {
    var heroObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        mobileCta.classList.toggle('is-visible', !entry.isIntersecting);
      });
    }, { threshold: 0.08 });
    heroObserver.observe(hero);
  }

  /* ---------- toast ---------- */
  var toast = $('#toast');
  var toastTimer = null;
  function showToast(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add('is-visible');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () { toast.classList.remove('is-visible'); }, 2800);
  }

  /* ---------- lightbox ---------- */
  var lightbox = $('#lightbox');
  var lightboxImg = $('#lightbox-img');
  var lightboxCaption = $('#lightbox-caption');
  var shotButtons = $$('.shot-media');
  if (lightbox && lightboxImg && lightboxCaption && shotButtons.length) {
    var lightboxItems = shotButtons.map(function (btn) {
      var img = $('img', btn);
      return {
        src: btn.getAttribute('data-full') || (img ? img.getAttribute('src') : ''),
        caption: btn.getAttribute('data-caption') || '',
        alt: img ? (img.getAttribute('alt') || '') : ''
      };
    });
    var lbIndex = 0;
    var renderLightbox = function () {
      var item = lightboxItems[lbIndex];
      lightboxImg.src = item.src;
      lightboxImg.alt = item.alt || item.caption;
      lightboxCaption.textContent = item.caption;
    };
    var openLightbox = function (index) {
      lbIndex = index;
      if (typeof lightbox.showModal === 'function') {
        renderLightbox();
        if (!lightbox.open) lightbox.showModal();
        document.body.classList.add('lightbox-open');
      } else {
        window.open(lightboxItems[index].src, '_blank', 'noopener');
      }
    };
    var stepLightbox = function (dir) {
      lbIndex = (lbIndex + dir + lightboxItems.length) % lightboxItems.length;
      renderLightbox();
    };
    shotButtons.forEach(function (btn, index) {
      btn.addEventListener('click', function () { openLightbox(index); });
    });
    var closeBtn = $('[data-lightbox-close]', lightbox);
    var prevBtn = $('[data-lightbox-prev]', lightbox);
    var nextBtn = $('[data-lightbox-next]', lightbox);
    if (closeBtn) closeBtn.addEventListener('click', function () { lightbox.close(); });
    if (prevBtn) prevBtn.addEventListener('click', function () { stepLightbox(-1); });
    if (nextBtn) nextBtn.addEventListener('click', function () { stepLightbox(1); });
    lightbox.addEventListener('close', function () { document.body.classList.remove('lightbox-open'); });
    lightbox.addEventListener('click', function (event) { if (event.target === lightbox) lightbox.close(); });
    lightbox.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowLeft') { event.preventDefault(); stepLightbox(-1); }
      if (event.key === 'ArrowRight') { event.preventDefault(); stepLightbox(1); }
    });
  }

  /* ---------- screenshot carousel ---------- */
  var track = $('#gallery-track');
  var dotsWrap = $('#gallery-dots');
  if (track) {
    var shots = $$('.shot', track);
    var dots = [];
    var activeShot = 0;
    var nearestShotIndex = function () {
      var trackRect = track.getBoundingClientRect();
      var viewportCenter = trackRect.left + trackRect.width / 2;
      var bestIndex = 0;
      var bestDistance = Infinity;
      shots.forEach(function (shot, index) {
        var rect = shot.getBoundingClientRect();
        var distance = Math.abs(rect.left + rect.width / 2 - viewportCenter);
        if (distance < bestDistance) { bestDistance = distance; bestIndex = index; }
      });
      return bestIndex;
    };
    var setActiveShot = function (index) {
      activeShot = index;
      dots.forEach(function (dot, dotIndex) {
        if (dotIndex === index) dot.setAttribute('aria-current', 'true');
        else dot.removeAttribute('aria-current');
      });
    };
    var scrollToShot = function (index) {
      var clamped = Math.max(0, Math.min(shots.length - 1, index));
      var shot = shots[clamped];
      if (!shot) return;
      var trackRect = track.getBoundingClientRect();
      var rect = shot.getBoundingClientRect();
      var target = track.scrollLeft + (rect.left - trackRect.left) - (track.clientWidth - rect.width) / 2;
      var max = track.scrollWidth - track.clientWidth;
      target = Math.max(0, Math.min(max, target));
      track.scrollTo({ left: target, behavior: reduceMotion ? 'auto' : 'smooth' });
      setActiveShot(clamped);
    };
    if (dotsWrap) {
      shots.forEach(function (shot, index) {
        var btn = shot.querySelector('.shot-media');
        var caption = btn ? btn.getAttribute('data-caption') : '';
        var dot = document.createElement('button');
        dot.type = 'button';
        dot.setAttribute('aria-label', 'Скриншот ' + (index + 1) + (caption ? ': ' + caption : ''));
        dot.setAttribute('aria-controls', 'gallery-track');
        dot.addEventListener('click', function () { scrollToShot(index); });
        dotsWrap.appendChild(dot);
        dots.push(dot);
      });
    }
    $$('[data-gallery]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var dir = btn.getAttribute('data-gallery') === 'prev' ? -1 : 1;
        var current = nearestShotIndex();
        scrollToShot(current + dir);
      });
    });
    track.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowRight') { event.preventDefault(); scrollToShot(nearestShotIndex() + 1); }
      if (event.key === 'ArrowLeft') { event.preventDefault(); scrollToShot(nearestShotIndex() - 1); }
    });
    var carouselTick = false;
    track.addEventListener('scroll', function () {
      if (carouselTick) return;
      carouselTick = true;
      window.requestAnimationFrame(function () {
        setActiveShot(nearestShotIndex());
        carouselTick = false;
      });
    }, { passive: true });
    window.addEventListener('resize', function () { setActiveShot(nearestShotIndex()); });
    setActiveShot(nearestShotIndex());
  }

  /* ---------- share ---------- */
  var copyText = function (text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return false; });
    }
    return new Promise(function (resolve) {
      var area = document.createElement('textarea');
      area.value = text;
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.focus();
      area.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
      document.body.removeChild(area);
      resolve(ok);
    });
  };
  $$('[data-share]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var url = window.location.href.split('#')[0];
      var data = {
        title: 'Хачапури Цицила',
        text: 'Уютный симулятор грузинского ресторана для Android',
        url: url
      };
      if (navigator.share) {
        navigator.share(data).catch(function (err) {
          if (err && err.name === 'AbortError') return;
          copyText(url).then(function (ok) { showToast(ok ? 'Ссылка скопирована' : 'Скопируйте ссылку из адресной строки'); });
        });
      } else {
        copyText(url).then(function (ok) { showToast(ok ? 'Ссылка скопирована' : 'Скопируйте ссылку из адресной строки'); });
      }
    });
  });
})();
