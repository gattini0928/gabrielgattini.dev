document.addEventListener('DOMContentLoaded', () => {
    const forms = {
        'bug-form': document.getElementById('bug-form'),
        'form-feedback': document.getElementById('form-feedback'),
        'remove-content-form': document.getElementById('remove-content-form'),
        'profile-form': document.getElementById('form-profile'),
        'photo-form': document.getElementById('form-profile-photo'),
    }
    for (const form of Object.values(forms)) {
        if (form) {
            form.addEventListener('submit', (event) => {
                event.preventDefault();
            });
        }
    }
})
