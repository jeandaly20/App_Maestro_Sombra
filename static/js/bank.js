'use strict';

document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-autosubmit]').forEach((select) => {
        select.addEventListener('change', () => select.form.requestSubmit());
    });

    document.querySelectorAll('form[data-busy]').forEach((form) => {
        form.addEventListener('submit', (event) => {
            const submitter = event.submitter;
            if (submitter && submitter.value === 'draft') {
                return;
            }
            form.querySelectorAll('button[type="submit"]').forEach((button) => {
                button.disabled = true;
            });
            const note = document.createElement('p');
            note.className = 'busy-note';
            note.setAttribute('role', 'status');
            note.innerHTML = '<span class="spinner" aria-hidden="true"></span>';
            note.append(form.dataset.busy);
            (submitter ? submitter.parentElement : form).append(note);
            if (submitter && submitter.name) {
                const hidden = document.createElement('input');
                hidden.type = 'hidden';
                hidden.name = submitter.name;
                hidden.value = submitter.value;
                form.append(hidden);
            }
        });
    });
});
