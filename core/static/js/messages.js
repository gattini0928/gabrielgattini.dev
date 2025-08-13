document.addEventListener('DOMContentLoaded', () => {
    const messages = document.querySelectorAll('.message');

    messages.forEach((msg) => {
        setTimeout(() => {
            msg.classList.add('fade-out');
            setTimeout(() => {
                msg.style.display = 'none';
            }, 500);
        }, 3000);
    });

    if (sessionStorage.getItem('formSubmitted')) {
        const scrollPos = sessionStorage.getItem('scrollPosition');
        if (scrollPos) {
            setTimeout(() => {
                window.scrollTo({
                    top: parseInt(scrollPos),
                    behavior: 'smooth'
                });
            }, 100);
        }
        sessionStorage.removeItem('formSubmitted');
        sessionStorage.removeItem('scrollPosition');
    }

    const closeBtns = document.querySelectorAll('.close-btn');
    closeBtns.forEach((btn) => {
        btn.addEventListener('click', (event) => {
            event.preventDefault();
            const msg = event.target.closest('.message');
            if (msg) {
                msg.classList.add('fade-out');
                setTimeout(() => msg.style.display = 'none', 500);
            }
        });
    });
});
