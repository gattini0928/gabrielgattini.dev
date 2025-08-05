document.getElementById('bell-icon').addEventListener('click', () => {
    fetch('/notifications/mark_seen/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': '{{ csrf_token }}'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            document.querySelector('.notification_count').style.display = "none";
        }
    });
});

