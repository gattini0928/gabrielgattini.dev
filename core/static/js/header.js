// roda após DOM carregado
document.addEventListener('DOMContentLoaded', () => {
  const header = document.getElementById('header-top');
  if (!header) return;

  // cria um sentinel e insere ANTES do header
  const sentinel = document.createElement('div');
  sentinel.style.position = 'absolute';
  sentinel.style.top = '0';
  sentinel.style.left = '0';
  sentinel.style.width = '1px';
  sentinel.style.height = '1px';
  sentinel.style.pointerEvents = 'none';
  header.parentNode.insertBefore(sentinel, header);

  // IntersectionObserver: quando o sentinel sai da viewport -> header colou no topo
  const io = new IntersectionObserver((entries) => {
    const entry = entries[0];
    if (!entry.isIntersecting) header.classList.add('is-stuck');
    else header.classList.remove('is-stuck');
  }, { root: null, threshold: 0 });

  io.observe(sentinel);

  // fallback simples se IntersectionObserver não existir
  if (!('IntersectionObserver' in window)) {
    const check = () => {
      if (header.getBoundingClientRect().top <= 0) header.classList.add('is-stuck');
      else header.classList.remove('is-stuck');
    };
    check();
    window.addEventListener('scroll', check, { passive: true });
    window.addEventListener('resize', check);
  }

  const userManager = document.getElementById('user-manager');
  if (!userManager) return;

  // cria um sentinel e insere ANTES do header
  const sentinel2 = document.createElement('div');
  sentinel2.style.position = 'absolute';
  sentinel2.style.top = '0';
  sentinel2.style.left = '0';
  sentinel2.style.width = '1px';
  sentinel2.style.height = '1px';
  sentinel2.style.pointerEvents = 'none';
  userManager.parentNode.insertBefore(sentinel2, userManager);

  // IntersectionObserver: quando o sentinel sai da viewport -> header colou no topo
  const io2 = new IntersectionObserver((entries) => {
    const entry = entries[0];
    if (!entry.isIntersecting) userManager.classList.add('is-stuck');
    else userManager.classList.remove('is-stuck');
  }, { root: null, threshold: 0 });

  io2.observe(sentinel2);

  // fallback simples se IntersectionObserver não existir
  if (!('IntersectionObserver' in window)) {
    const check = () => {
      if (userManager.getBoundingClientRect().top <= 0) userManager.classList.add('is-stuck');
      else userManager.classList.remove('is-stuck');
    };
    check();
    window.addEventListener('scroll', check, { passive: true });
    window.addEventListener('resize', check);
  }

  const navbarProfile = document.getElementById("navbar");
    if (!navbarProfile) return;

  // cria um sentinel e insere ANTES do header
  const sentinel3 = document.createElement('div');
  sentinel3.style.position = 'absolute';
  sentinel3.style.top = '0';
  sentinel3.style.left = '0';
  sentinel3.style.width = '1px';
  sentinel3.style.height = '1px';
  sentinel3.style.pointerEvents = 'none';
  navbarProfile.parentNode.insertBefore(sentinel3, navbarProfile);

  // IntersectionObserver: quando o sentinel sai da viewport -> header colou no topo
  const io3 = new IntersectionObserver((entries) => {
    const entry = entries[0];
    if (!entry.isIntersecting) navbarProfile.classList.add('is-stuck');
    else navbarProfile.classList.remove('is-stuck');
  }, { root: null, threshold: 0 });

  io3.observe(sentinel3);

  // fallback simples se IntersectionObserver não existir
  if (!('IntersectionObserver' in window)) {
    const check = () => {
      if (navbarProfile.getBoundingClientRect().top <= 0) navbarProfile.classList.add('is-stuck');
      else navbarProfile.classList.remove('is-stuck');
    };
    check();
    window.addEventListener('scroll', check, { passive: true });
    window.addEventListener('resize', check);
  }
});
