'use strict';

document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('[data-lesson-form]');
    if (form) {
        if (typeof syncStudentRules === 'function') syncStudentRules(form);

        form.addEventListener('submit', () => {
            const button = form.querySelector('[data-submit]');
            button.disabled = true;
            button.textContent = 'Subiendo la clase…';
        });
    }

    document.querySelectorAll('[data-copy]').forEach((button) => {
        button.addEventListener('click', async () => {
            const text = document.getElementById(button.dataset.copy).textContent.trim();
            try {
                await navigator.clipboard.writeText(text);
                button.lastChild.textContent = 'Copiado';
            } catch (error) {
                window.getSelection().selectAllChildren(document.getElementById(button.dataset.copy));
            }
        });
    });
});
