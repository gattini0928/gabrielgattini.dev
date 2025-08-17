document.addEventListener("DOMContentLoaded", function () {
    const removeIcons = document.querySelectorAll(".btn-remove");
    const removeForms = document.querySelectorAll(".container-remove-feedback");
    const cancelBtns = document.querySelectorAll(".cancel-btn");
    const confirmBtns = document.querySelectorAll(".remove-btn");

    function closeAllModals() {
        removeForms.forEach(form => {
            form.style.display = "none";
        });
    }

    removeIcons.forEach((removeIcon) => {
        removeIcon.addEventListener("click", (event) => {
            event.preventDefault();
            closeAllModals()
            const feedback = removeIcon.closest(".feedback");
            const modal = feedback.querySelector(".container-remove-feedback");
            if (modal) {
                modal.style.display = "flex";
            }
        });
    });

    cancelBtns.forEach((btn) => {
        btn.addEventListener("click", (event) => {
            event.preventDefault();
            const modal = btn.closest(".container-remove-feedback");
            if (modal) {
                modal.style.display = "none";
            }
        });
    });

    confirmBtns.forEach((btn) => {
        btn.addEventListener("click", (event) => {
            event.preventDefault();
            const modalForm = btn.closest(".remove-content-form");
            if (modalForm) {
                modalForm.submit();
            }
        });
    });
});


