document.getElementById('bell-icon').addEventListener('click', () => {
    const csrftoken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');

    fetch('/notifications/mark_seen/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrftoken,
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const counter = document.querySelector('.notification-count');
            if (counter) {
                counter.style.display = "none";
            }
        }
    });
});


