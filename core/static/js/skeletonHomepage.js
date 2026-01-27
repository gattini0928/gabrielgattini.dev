document.addEventListener('DOMContentLoaded', () => {
  // Ajustes:
  const SHOW_SKELETON_DELAY = 500;   // só mostra skeleton se demorar > 500ms
  const FALLBACK_TIMEOUT = 10000;    // garante remoção do skeleton se load não disparar

  const container = document.getElementById('video-skeleton'); // seu id
  if (!container) return;

  const iframe = container.querySelector('iframe.aboutme-video');
  const skeleton = container.querySelector('.video-skeleton');
  if (!iframe) return;

  let loaded = false;
  let showTimer = null;
  let fallbackTimer = null;

  function showSkeleton() {
    if (!skeleton) return;
    skeleton.style.display = 'flex';
    container.setAttribute('aria-busy', 'true');
  }

  function hideSkeleton() {
    if (!skeleton) return;
    container.classList.add('loaded');
    container.setAttribute('aria-busy', 'false');
    setTimeout(() => { skeleton.style.display = 'none'; }, 400);
  }

  function onLoaded() {
    if (loaded) return;
    loaded = true;
    clearTimeout(showTimer);
    clearTimeout(fallbackTimer);
    hideSkeleton();
    console.log('[video] loaded');
  }

  function onError() {
    console.warn('[video] load error');
    onLoaded(); // esconde skeleton mesmo em erro
    container.classList.add('video-error');
  }

  // registra listeners antes de setar src
  iframe.addEventListener('load', onLoaded);
  iframe.addEventListener('error', onError);

  // Carrega imediatamente (já que só tem 1 vídeo)
  const dataSrc = iframe.dataset.src || iframe.getAttribute('data-src');
  if (dataSrc) {
    iframe.src = dataSrc;
  }

  // mostra skeleton só se demorar
  showTimer = setTimeout(() => {
    if (!loaded) showSkeleton();
  }, SHOW_SKELETON_DELAY);

  // fallback pra garantir que o skeleton suma
  fallbackTimer = setTimeout(() => {
    if (!loaded) onLoaded();
  }, FALLBACK_TIMEOUT);

  // === IMAGENS ===
  (function initLazyImages() {
    const imgs = document.querySelectorAll('img.lazy-img');
    const loadImage = (img) => {
      const wrapper = img.closest('.card-img') || img.parentElement;
      if (!img.dataset.src) return;
      img.addEventListener('load', () => {
        wrapper && wrapper.classList.add('loaded');
        img.removeAttribute('data-src');
      });
      img.addEventListener('error', () => {
        wrapper && wrapper.classList.add('loaded');
        img.alt = img.alt || '{% trans "Imagem indisponível" %}';
      });
      img.src = img.dataset.src;
    };

    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver((entries, obs) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            loadImage(entry.target);
            obs.unobserve(entry.target);
          }
        });
      }, { rootMargin: '200px' });

      imgs.forEach(img => io.observe(img));
    } else {
      imgs.forEach(loadImage);
    }
  })();
});


