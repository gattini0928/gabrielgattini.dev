document.addEventListener("DOMContentLoaded", function () {
    const passwordInputs = document.querySelectorAll(".password");

    passwordInputs.forEach((input) => {
        const field = input.closest(".password-and-eye");
        const eyeOpen = field.querySelector(".fa-eye");
        const eyeClosed = field.querySelector(".fa-eye-slash");

        eyeClosed.style.display = "none";

        eyeOpen.addEventListener("click", function () {
            input.type = "text";
            eyeOpen.style.display = "none";
            eyeClosed.style.display = "inline";
        });

        eyeClosed.addEventListener("click", function () {
            input.type = "password";
            eyeOpen.style.display = "inline";
            eyeClosed.style.display = "none";
        });
    });
});

