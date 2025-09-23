document.addEventListener('DOMContentLoaded', () => {
    const messages = document.querySelectorAll('.container-messages');

    messages.forEach((msg) => {
        setTimeout(() => {
            msg.classList.add('fade-out');
            setTimeout(() => {
                msg.style.display = 'none';
            }, 500);
        }, 3000);
    });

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
