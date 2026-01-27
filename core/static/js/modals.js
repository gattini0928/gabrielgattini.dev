document.addEventListener("DOMContentLoaded", function() {
    const menubar = document.getElementById("menu-bar");
    const themes = document.getElementById("menu-theme");
    const navbarMobile = document.getElementById("navbar-mobile");
    
    const commentIcons = document.querySelectorAll("#comment-icon-mobile, #comment-icon-desktop");
    const bugIcons = document.querySelectorAll("#bug-icon-mobile, #bug-icon-desktop");
    const bellIcons = document.querySelectorAll("#bell-icon-mobile, #bell-icon-desktop");
    const removeIcons = document.querySelectorAll(".btn-remove");
    
    const notificationModals = document.querySelectorAll("#patch-notes-mobile, #patch-notes-desktop");
    const commentForms = document.querySelectorAll("#container-comment-mobile, #container-comment-desktop");
    const bugReportForms = document.querySelectorAll("#container-bug-report-mobile, #container-bug-report-desktop");
    const removeFeedbackForm = document.querySelectorAll(".container-remove-feedback");
    const removeCommentForm = document.querySelectorAll(".container-remove-comment");
    
    const cancelBtns = document.querySelectorAll(".cancel-button-wrapper, .cancel-btn");
    const closeNotificationBtns = document.querySelectorAll(".patch-notes-btn");
    const confirmBtns = document.querySelectorAll(".remove-btn");

    function closeAllModals() {
        notificationModals.forEach(modal => modal.style.display = "none");
        commentForms.forEach(form => form.style.display = "none");
        bugReportForms.forEach(form => form.style.display = "none");
        removeFeedbackForm.forEach(form => form.style.display = "none");
        removeCommentForm.forEach(form => form.style.display = "none");
    }

    function closeNavbarMobile() {
        if (navbarMobile && navbarMobile.style.display === "flex") {
            navbarMobile.style.display = "none";
        }
    }

    function toggleDisplay(elements) {
        elements.forEach(element => {
            if (!element) return;
            const currentDisplay = element.style.display || window.getComputedStyle(element).display;
            element.style.display = currentDisplay === "none" ? "flex" : "none";
        });
    }

    if (navbarMobile) navbarMobile.style.display = "none";
    if (themes) themes.addEventListener('click', () => { closeAllModals(); closeNavbarMobile(); });

    commentIcons.forEach(icon => {
        icon.addEventListener('click', (e) => {
            e.preventDefault();
            closeNavbarMobile();
            closeAllModals();
            toggleDisplay(commentForms);
        });
        icon.style.cursor = "pointer";
    });

    bugIcons.forEach(icon => {
        icon.addEventListener('click', (e) => {
            e.preventDefault();
            closeNavbarMobile();
            closeAllModals();
            toggleDisplay(bugReportForms);
        });
        icon.style.cursor = "pointer";
    });

    bellIcons.forEach(icon => {
        icon.addEventListener('click', (e) => {
            e.preventDefault();
            closeNavbarMobile();
            closeAllModals();
            toggleDisplay(notificationModals);
        });
        icon.style.cursor = "pointer";
    });

    removeIcons.forEach(icon => {
        icon.addEventListener("click", (e) => {
            e.preventDefault();
            closeAllModals();
            const feedback = icon.closest(".feedback");
            const comment = icon.closest(".comment");
            const modalFeedback = feedback?.querySelector(".container-remove-feedback");
            const modalComment = comment?.querySelector(".container-remove-comment");
            const modal = modalFeedback ?? modalComment
            if(modal) {modal.style.display = 'flex';}
        });
    });

    cancelBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            closeNavbarMobile();
            closeAllModals();
        });
    });

    confirmBtns.forEach(btn => {
        btn.addEventListener("click", (e) => {
            e.preventDefault();
            const form = btn.closest(".remove-content-form");
            if (form) form.submit();
        });
    });

    closeNotificationBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            closeAllModals();
        });
    });
});