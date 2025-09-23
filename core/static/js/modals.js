// // window.onload = function() {
//     // Elementos da navbar
//     const menubar = document.getElementById("menu-bar");
//     const themes = document.getElementById("menu-theme");
//     const navbarMobile = document.getElementById("navbar-mobile");
    
//     // Botões de ação
//     const cancelBtns = document.querySelectorAll(".cancel-button-wrapper");
//     const closeNotificationBtns = document.querySelectorAll(".patch-notes-btn");
    
//     // Ícones (mobile + desktop)
//     // const commentIcons = document.querySelectorAll("[id*='comment-icon']");
//     // const bugIcons = document.querySelectorAll("[id*='bug-icon']");
//     // const bellIcons = document.querySelectorAll("[id*='bell-icon']");

//     const commentIcons = document.querySelectorAll("#comment-icon-mobile, #comment-icon-desktop");
//     const bugIcons = document.querySelectorAll("#bug-icon-mobile, #bug-icon-desktop");
//     const bellIcons = document.querySelectorAll("#bell-icon-mobile, #bell-icon-desktop");
    
//     // Modais (todos - mobile + desktop)
//     // const notificationModals = document.querySelectorAll("[id*='patch-notes']");
//     // const commentForms = document.querySelectorAll("[id*='container-comment']");
//     // const bugReportForms = document.querySelectorAll("[id*='container-bug-report']");

//     const notificationModals = document.querySelectorAll("#patch-notes-mobile, #patch-notes-desktop");
//     const commentForms = document.querySelectorAll("#container-comment-mobile, #container-comment-desktop");
//     const bugReportForms = document.querySelectorAll("#container-bug-report-mobile, #container-bug-report-desktop");

//     // Inicializa navbar mobile como oculta
//     if (navbarMobile) {
//         navbarMobile.style.display = "none";
//     }

//     if (menubar) {
//         menubar.addEventListener('click', () => {
//             closeAllModals();
//         });
//     }

//     if (themes) {
//         themes.addEventListener('click', () => {
//             closeAllModals();
//             closeNavbarMobile();
//         });
//     }

//     // Função para fechar navbar mobile
//     function closeNavbarMobile() {
//         if (navbarMobile && navbarMobile.style.display === "flex") {
//             navbarMobile.style.display = "none";
//         }
//     }

//     // Função para fechar menu hamburger
//     function closeMenubar() {
//         if (menubar && menubar.style.display === "flex") {
//             menubar.click(); // Simula click para fechar
//         }
//     }

//     // Função para fechar todos os modais
//     function closeAllModals() {
//         notificationModals.forEach(modal => modal.style.display = "none");
//         commentForms.forEach(form => form.style.display = "none");
//         bugReportForms.forEach(form => form.style.display = "none");
//     }

//     // Função toggle display
//     function toggleDisplay(elements) {
//         elements.forEach(element => {
//             let currentDisplay = element.style.display || window.getComputedStyle(element).display;
//             element.style.display = (currentDisplay === "none" || !currentDisplay) ? "flex" : "none";
//         });
//     }

//     // Event listeners para comentários
//     commentIcons.forEach(icon => {
//         icon.addEventListener('click', () => {
//             console.log("Comment icon clicked");
//             closeNavbarMobile();
//             closeMenubar();
//             closeAllModals();
//             toggleDisplay(commentForms);
//         });
//     });

//     // Event listeners para bugs
//     bugIcons.forEach(icon => {
//         icon.addEventListener('click', () => {
//             console.log("Bug icon clicked");
//             closeNavbarMobile();
//             closeMenubar();
//             closeAllModals();
//             toggleDisplay(bugReportForms);
//         });
//     });

//     // Event listeners para notificações
//     bellIcons.forEach(icon => {
//         console.log("Bell icon clicked");
//         icon.addEventListener('click', () => {
//             closeNavbarMobile();
//             closeMenubar();
//             closeAllModals();
//             toggleDisplay(notificationModals);
//             // Scroll para o topo de todos os modais de notificação
//             notificationModals.forEach(modal => {
//                 if (modal.style.display === "flex") {
//                     modal.scrollTop = 0;
//                 }
//             });
//         });
//     });

//     // Event listeners para fechar notificações
//     closeNotificationBtns.forEach(btn => {
//         btn.addEventListener('click', () => {
//             notificationModals.forEach(modal => modal.style.display = "none");
//         });
//     });

//     // Event listeners para botões de cancelar
//     cancelBtns.forEach(btn => {
//         btn.addEventListener('click', () => {
//             closeNavbarMobile();
//             closeAllModals();
//         });
//     });

//     // Debug logs
//     console.log('Ícones encontrados:', {
//         comment: commentIcons.length,
//         bug: bugIcons.length,
//         bell: bellIcons.length
//     });
    
//     console.log('Modais encontrados:', {
//         notifications: notificationModals.length,
//         comments: commentForms.length,
//         bugs: bugReportForms.length
//     });
// };

window.onload = function() {
    // Elementos da navbar
    const menubar = document.getElementById("menu-bar");
    const themes = document.getElementById("menu-theme");
    const navbarMobile = document.getElementById("navbar-mobile");
    
    // Botões de ação
    const cancelBtns = document.querySelectorAll(".cancel-button-wrapper");
    const closeNotificationBtns = document.querySelectorAll(".patch-notes-btn");
    
    // Ícones - SEMPRE pegar todos, independente de autenticação
    const commentIcons = document.querySelectorAll("#comment-icon-mobile, #comment-icon-desktop");
    const bugIcons = document.querySelectorAll("#bug-icon-mobile, #bug-icon-desktop");
    const bellIcons = document.querySelectorAll("#bell-icon-mobile, #bell-icon-desktop");
    
    // Modais - SEMPRE pegar todos
    const notificationModals = document.querySelectorAll("#patch-notes-mobile, #patch-notes-desktop");
    const commentForms = document.querySelectorAll("#container-comment-mobile, #container-comment-desktop");
    const bugReportForms = document.querySelectorAll("#container-bug-report-mobile, #container-bug-report-desktop");

    // Debug - vamos ver o que está sendo encontrado
    console.log("Comment icons found:", commentIcons.length);
    console.log("Bug icons found:", bugIcons.length);
    console.log("Bell icons found:", bellIcons.length);
    console.log("Comment forms found:", commentForms.length);
    console.log("Bug forms found:", bugReportForms.length);
    console.log("Notification modals found:", notificationModals.length);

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
            menubar.click();
        }
    }

    // Função para fechar todos os modais
    function closeAllModals() {
        notificationModals.forEach(modal => modal.style.display = "none");
        commentForms.forEach(form => form.style.display = "none");
        bugReportForms.forEach(form => form.style.display = "none");
    }

    // Função toggle display MELHORADA
function toggleDisplay(elements) {
    elements.forEach(element => {
        if (!element) return; // Proteção contra elementos null
        
        const computedStyle = window.getComputedStyle(element);
        const currentDisplay = element.style.display || computedStyle.display;
        
        console.log("Element:", element.id, "Current display:", currentDisplay);
        
        if (currentDisplay === "none") {
            element.style.display = "flex";
            element.style.visibility = "visible";
            
            // DEBUG - vamos ver o que acontece depois
            setTimeout(() => {
                const newDisplay = window.getComputedStyle(element).display;
                const newVisibility = window.getComputedStyle(element).visibility;
                console.log(`After setting flex - Element: ${element.id}, Display: ${newDisplay}, Visibility: ${newVisibility}`);
            }, 100);
        } else {
            element.style.display = "none";
        }
    });
}


    // Event listeners para comentários
    commentIcons.forEach((icon, index) => {
        console.log(`Adding comment listener to icon ${index}:`, icon);
        icon.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            console.log("Comment icon clicked:", icon.id);
            closeNavbarMobile();
            closeMenubar();
            closeAllModals();
            toggleDisplay(commentForms);
        });
        
        // Adiciona cursor pointer para indicar que é clicável
        icon.style.cursor = "pointer";
    });

    // Event listeners para bugs
    bugIcons.forEach((icon, index) => {
        console.log(`Adding bug listener to icon ${index}:`, icon);
        icon.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            console.log("Bug icon clicked:", icon.id);
            closeNavbarMobile();
            closeMenubar();
            closeAllModals();
            toggleDisplay(bugReportForms);
        });
        
        icon.style.cursor = "pointer";
    });

    // Event listeners para notificações - CORRIGIDO
    bellIcons.forEach((icon, index) => {
        console.log(`Adding bell listener to icon ${index}:`, icon);
        icon.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            console.log("Bell icon clicked:", icon.id);
            closeNavbarMobile();
            closeMenubar();
            closeAllModals();
            toggleDisplay(notificationModals);
            
            // Scroll para o topo
            notificationModals.forEach(modal => {
                if (modal.style.display === "flex") {
                    modal.scrollTop = 0;
                }
            });
        });
        
        icon.style.cursor = "pointer";
    });

    // Event listeners para fechar notificações
    closeNotificationBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            notificationModals.forEach(modal => modal.style.display = "none");
        });
    });

    // Event listeners para botões de cancelar
    cancelBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            closeNavbarMobile();
            closeAllModals();
        });
    });
};
