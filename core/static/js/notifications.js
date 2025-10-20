// document.getElementById('bell-icon').addEventListener('click', () => {
//     const csrftoken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');

//     fetch('/notifications/mark_seen/', {
//         method: 'POST',
//         headers: {
//             'X-CSRFToken': csrftoken,
//             'Content-Type': 'application/json',
//         }
//     })
//     .then(response => response.json())
//     .then(data => {
//         if (data.success) {
//             const counter = document.querySelector('.notification-count');
//             if (counter) {
//                 counter.style.display = "none";
//             }
//         }
//     });
// });

// pega csrftoken do <meta> ou do cookie como fallback
function getCSRFToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    if (meta) return meta.getAttribute('content');

    // fallback: cookies (Django padrão)
    function getCookie(name) {
        const value = `; ${document.cookie}`;
        const parts = value.split(`; ${name}=`);
        if (parts.length === 2) return parts.pop().split(';').shift();
    }
    return getCookie('csrftoken');
}

const csrftoken = getCSRFToken();

// seleciona todos os ícones de sino por id(s) ou classe
const bellElements = [
    document.getElementById('bell-icon'),
    document.getElementById('bell-icon-desktop'),].filter(Boolean);

bellElements.forEach(el => {
    el.addEventListener('click', () => {
        fetch('/notifications/mark_seen/', {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({}) // vazio ok
        })
        .then(response => {
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return response.json();
        })
        .then(data => {
            if (data.success) {
                const counter = document.querySelector('.notification-count');
                if (counter) counter.style.display = "none";
            }
        })
        .catch(err => {
            console.error('Erro ao marcar notificações como vistas:', err);
        });
    });
});


