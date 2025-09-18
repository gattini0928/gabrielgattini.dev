window.onload = function() {
    // Elementos da navbar
    const menubar = document.getElementById("menu-bar");
    const themes = document.getElementById("menu-theme");
    const navbarMobile = document.getElementById("navbar-mobile");
    
    // Botões de ação
    const cancelBtns = document.querySelectorAll(".cancel-button-wrapper");
    const closeNotificationBtns = document.querySelectorAll(".patch-notes-btn");
    
    // Ícones (mobile + desktop)
    const commentIcons = document.querySelectorAll("[id*='comment-icon']");
    const bugIcons = document.querySelectorAll("[id*='bug-icon']");
    const bellIcons = document.querySelectorAll("[id*='bell-icon']");
    
    // Modais (todos - mobile + desktop)
    const notificationModals = document.querySelectorAll("[id*='patch-notes']");
    const commentForms = document.querySelectorAll("[id*='container-comment']");
    const bugReportForms = document.querySelectorAll("[id*='container-bug-report']");

    // Inicializa navbar mobile como oculta
    if (navbarMobile) {
        navbarMobile.style.display = "none";
    }

    if (menubar) {
        menubar.addEventListener('click', () => {
            closeAllModals();
        });
    }

    if (themes) {
        themes.addEventListener('click', () => {
            closeAllModals();
            closeNavbarMobile();
        });
    }

    // Função para fechar navbar mobile
    function closeNavbarMobile() {
        if (navbarMobile && navbarMobile.style.display === "flex") {
            navbarMobile.style.display = "none";
        }
    }

    // Função para fechar menu hamburger
    function closeMenubar() {
        if (menubar && menubar.style.display === "flex") {
            menubar.click(); // Simula click para fechar
        }
    }

    // Função para fechar todos os modais
    function closeAllModals() {
        notificationModals.forEach(modal => modal.style.display = "none");
        commentForms.forEach(form => form.style.display = "none");
        bugReportForms.forEach(form => form.style.display = "none");
    }

    // Função toggle display
    function toggleDisplay(elements) {
        elements.forEach(element => {
            let currentDisplay = element.style.display || window.getComputedStyle(element).display;
            element.style.display = (currentDisplay === "none" || !currentDisplay) ? "flex" : "none";
        });
    }

    // Event listeners para comentários
    commentIcons.forEach(icon => {
        icon.addEventListener('click', () => {
            closeNavbarMobile();
            closeMenubar();
            closeAllModals();
            toggleDisplay(commentForms);
        });
    });

    // Event listeners para bugs
    bugIcons.forEach(icon => {
        icon.addEventListener('click', () => {
            closeNavbarMobile();
            closeMenubar();
            closeAllModals();
            toggleDisplay(bugReportForms);
        });
    });

    // Event listeners para notificações
    bellIcons.forEach(icon => {
        icon.addEventListener('click', () => {
            closeNavbarMobile();
            closeMenubar();
            closeAllModals();
            toggleDisplay(notificationModals);
            // Scroll para o topo de todos os modais de notificação
            notificationModals.forEach(modal => {
                if (modal.style.display === "flex") {
                    modal.scrollTop = 0;
                }
            });
        });
    });

    // Event listeners para fechar notificações
    closeNotificationBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            notificationModals.forEach(modal => modal.style.display = "none");
        });
    });

    // Event listeners para botões de cancelar
    cancelBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            closeNavbarMobile();
            closeAllModals();
        });
    });

    // Debug logs
    console.log('Ícones encontrados:', {
        comment: commentIcons.length,
        bug: bugIcons.length,
        bell: bellIcons.length
    });
    
    console.log('Modais encontrados:', {
        notifications: notificationModals.length,
        comments: commentForms.length,
        bugs: bugReportForms.length
    });
};

