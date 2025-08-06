document.addEventListener('DOMContentLoaded', () => {
    const forms = {
        'bug-form': document.getElementById('bug-form'),
        'form-feedback': document.getElementById('form-feedback'),
        'form-feedback-project': document.getElementById('form-feedback-update'),
        'remove-content-form': document.getElementById('remove-content-form'),
        'profile-form': document.getElementById('form-profile'),
        'photo-form': document.getElementById('form-profile-photo'),
        'language_form': document.getElementById('language-form'),
        // "project-feedback-form": document.getElementById("project-feedback-form"),
    }
    for (const form of Object.values(forms)) {
        if (form) {
            form.addEventListener('submit', (event) => {
                event.preventDefault();
            });
        }
    }
})
