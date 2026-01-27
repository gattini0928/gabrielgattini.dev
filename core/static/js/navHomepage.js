document.addEventListener("DOMContentLoaded", () => {
  const themeBtn = document.getElementById("menu-theme");
  const themePanel = document.getElementById("theme-panel");
  const menuBtn = document.getElementById("menu-burguer");
  const navPanel = document.getElementById("nav-panel");

  const wrapperTheme = document.querySelector(".theme-toggle");
  const wrapperNav = document.querySelector(".nav-toggle");

  const notificationModals = document.querySelectorAll("#patch-notes-mobile, #patch-notes-desktop");
  const commentForms = document.querySelectorAll("#container-comment-mobile, #container-comment-desktop");
  const bugReportForms = document.querySelectorAll("#container-bug-report-mobile, #container-bug-report-desktop");
  const removeFeedbackForm = document.querySelectorAll(".container-remove-feedback");

  // Se algum elemento essencial não existir, avisamos e seguimos apenas com o que existe
  if (!themeBtn || !themePanel) {
    console.warn("Theme toggle: elementos de tema não encontrados (menu-theme / theme-panel)");
  }
  if (!menuBtn || !navPanel) {
    console.warn("Nav toggle: elementos de nav não encontrados (menu-burguer / nav-panel)");
  }

  function closeAllModals() {
    notificationModals.forEach(modal => modal.style.display = "none");
    commentForms.forEach(form => form.style.display = "none");
    bugReportForms.forEach(form => form.style.display = "none");
    removeFeedbackForm.forEach(form => form.style.display = "none");
  }
  // Função para fechar painel de tema
  function closeTheme() {
    if (themePanel) themePanel.classList.remove("open");
    if (themeBtn) themeBtn.setAttribute("aria-expanded", "false");
    if (themePanel) themePanel.setAttribute("aria-hidden", "true");
  }

  // Função para fechar painel de navegação
  function closeNav() {
    if (navPanel) navPanel.classList.remove("open");
    if (menuBtn) menuBtn.setAttribute("aria-expanded", "false");
    if (navPanel) navPanel.setAttribute("aria-hidden", "true");
  }

  // Toggle tema: abre/fecha e garante que o outro painel esteja fechado
  function toggleTheme(e) {
    e.stopPropagation();
    if (!themePanel) return;
    const opened = themePanel.classList.toggle("open");
    themeBtn.setAttribute("aria-expanded", opened ? "true" : "false");
    themePanel.setAttribute("aria-hidden", opened ? "false" : "true");
    // Fecha nav se estiver aberto
    closeNav();
  }

  // Toggle nav: abre/fecha e garante que o outro painel esteja fechado
  function toggleNav(e) {
    e.stopPropagation();
    if (!navPanel) return;
    const opened = navPanel.classList.toggle("open");
    menuBtn.setAttribute("aria-expanded", opened ? "true" : "false");
    navPanel.setAttribute("aria-hidden", opened ? "false" : "true");
    // Fecha tema se estiver aberto
    closeTheme();
    closeAllModals();
  }

  if (themeBtn) themeBtn.addEventListener("click", toggleTheme);
  if (menuBtn) menuBtn.addEventListener("click", toggleNav);

  // Clique fora: fecha apenas o painel correspondente
  document.addEventListener("click", (ev) => {
    if (wrapperTheme && !wrapperTheme.contains(ev.target)) {
      closeTheme();
    }
    if (wrapperNav && !wrapperNav.contains(ev.target)) {
      closeNav();
    }
  });

  // Esc fecha tudo
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      closeTheme();
      closeNav();
    }
  });
});






