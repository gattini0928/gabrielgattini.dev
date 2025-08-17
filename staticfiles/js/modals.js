window.onload = function() {
    const cancelBtns = document.querySelectorAll(".cancel-button-wrapper");
    const commentIcon = document.getElementById("feedback-icon");
    const bugIcon = document.getElementById("bug-icon");
    const bellIcon = document.getElementById("bell-icon");
    const closeNotificationBtn = document.querySelector(".patch-notes-btn");
    const menubar = document.getElementById("menu-bar");
    const navbarMobile = document.getElementById("navbar-mobile");

    const notificationModal = document.getElementById("patch-notes");
    const feedbackForm = document.getElementById("container-feedback");
    const bugReportForm = document.getElementById("container-bug-report");

    if (!commentIcon) console.warn("Elemento 'feedback-icon' não encontrado!");
    if (!bugIcon) console.warn("Elemento 'bug-icon' não encontrado!");
    if (!bellIcon) console.warn("Elemento 'bell-icon' não encontrado!");

    if (navbarMobile) {
        navbarMobile.style.display = "none";
      }

    function closeNavbarMobile() {
        if (navbarMobile && navbarMobile.style.display === "flex") {
            navbarMobile.style.display = "none";
        }
    }
    
    function toggleDisplay(element) {
        let currentDisplay = element.style.display || window.getComputedStyle(element).display;
        element.style.display = (currentDisplay === "none" || !currentDisplay) ? "flex" : "none";
    }

    if (commentIcon) {
    commentIcon.addEventListener('click', () => {
        closeNavbarMobile();
        toggleDisplay(feedbackForm);
        notificationModal.style.display = "none";
        bugReportForm.style.display = "none";

    });
}

if (bugIcon) {
    bugIcon.addEventListener('click', () => {
        closeNavbarMobile();
        if (menubar && menubar.style.display === "flex") {
            menubar.click(); 
        }
        toggleDisplay(bugReportForm);
        notificationModal.style.display = "none";
        feedbackForm.style.display = "none";

    });
}
    if (bellIcon) {
    bellIcon.addEventListener('click', () => {
        closeNavbarMobile();
        if (menubar && menubar.style.display === "flex") {
            menubar.click();
        }
        toggleDisplay(notificationModal);
        feedbackForm.style.display = "none";
        bugReportForm.style.display = "none";
        notificationModal.scrollTop = 0;
    })
    }

    if (closeNotificationBtn) {
    closeNotificationBtn.addEventListener('click', () => {
        notificationModal.style.display = "none";
    })
    }

    if (cancelBtns) {
    cancelBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            closeNavbarMobile();
            feedbackForm.style.display = "none";
            bugReportForm.style.display = "none";
        });
    });
    }
};


