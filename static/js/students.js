'use strict';

document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-notes-toggle]').forEach((button) => {
        const notes = document.getElementById(button.getAttribute('aria-controls'));
        if (!notes) return;
        const check = () => {
            if (button.getAttribute('aria-expanded') === 'true') return;
            button.hidden = notes.scrollHeight <= notes.clientHeight + 1;
        };
        button.addEventListener('click', () => {
            const open = button.getAttribute('aria-expanded') !== 'true';
            notes.classList.toggle('student-card__notes--clamped', !open);
            button.setAttribute('aria-expanded', String(open));
            button.textContent = open ? 'Ver menos' : 'Ver más';
        });
        check();
        window.addEventListener('resize', check);
    });

    document.querySelectorAll('[data-age-for]').forEach((hint) => {
        const input = document.getElementById(hint.dataset.ageFor);
        if (!input) return;
        const update = () => {
            if (!input.value) {
                hint.textContent = '';
                return;
            }
            const born = new Date(`${input.value}T00:00:00`);
            const today = new Date();
            let age = today.getFullYear() - born.getFullYear();
            const birthdayPassed = today.getMonth() > born.getMonth()
                || (today.getMonth() === born.getMonth() && today.getDate() >= born.getDate());
            if (!birthdayPassed) age -= 1;
            const minAge = Number(input.dataset.minAge), maxAge = Number(input.dataset.maxAge);
            const outside = age < minAge || age > maxAge;
            hint.classList.toggle('age-hint--invalid', outside);
            hint.textContent = outside
                ? `Edad: ${age} años · fuera del rango permitido (${minAge} a ${maxAge} años)`
                : `Edad: ${age} años (calculada automáticamente)`;
        };
        input.addEventListener('input', update);
        update();
    });

    const source = document.getElementById('id_diagnosis_source');
    const details = document.querySelectorAll('[data-diagnosis-details]');
    if (source && details.length) {
        const toggleDetails = () => {
            const inEvaluation = source.value === 'IN_EVALUATION';
            details.forEach((block) => {
                block.hidden = inEvaluation;
                if (inEvaluation) {
                    block.querySelectorAll('input[type="date"], input[type="file"]').forEach((field) => { field.value = ''; });
                }
            });
        };
        source.addEventListener('change', toggleDetails);
        toggleDetails();
    }

    const learningDisorders = ['DYSLEXIA', 'DYSCALCULIA'];
    const intellectual = ['ID_MILD', 'ID_MODERATE'];
    const conditionBoxes = [...document.querySelectorAll('input[name="conditions"]')];
    const conflictNote = document.querySelector('[data-condition-conflict]');
    if (conditionBoxes.length) {
        const blockConflicts = () => {
            const chosen = conditionBoxes.filter((box) => box.checked).map((box) => box.value);
            const hasLearning = chosen.some((value) => learningDisorders.includes(value));
            const chosenLevel = chosen.find((value) => intellectual.includes(value));
            conditionBoxes.forEach((box) => {
                const blocked = !box.checked && (
                    (learningDisorders.includes(box.value) && chosenLevel)
                    || (intellectual.includes(box.value) && (hasLearning || chosenLevel)));
                box.disabled = Boolean(blocked);
            });
            let note = '';
            if (hasLearning) note = 'Esta versión aún no contempla combinar dislexia o discalculia con discapacidad intelectual.';
            else if (chosenLevel) note = 'Esta versión aún no contempla combinar discapacidad intelectual con dislexia o discalculia. La discapacidad intelectual se registra con un solo nivel.';
            conflictNote.textContent = note;
            conflictNote.hidden = !note;
        };
        conditionBoxes.forEach((box) => box.addEventListener('change', blockConflicts));
        blockConflicts();
    }

    const consentForm = document.querySelector('[data-consent-form]');
    const consentMissing = document.querySelector('[data-consent-missing]');
    if (consentForm) {
        consentForm.addEventListener('submit', (event) => {
            const name = document.getElementById('id_name').value.trim();
            const grade = document.getElementById('id_grade').value;
            consentForm.elements.name.value = name;
            consentForm.elements.grade.value = grade;
            const missing = name.length < 3 || !grade;
            consentMissing.hidden = !missing;
            if (missing) {
                event.preventDefault();
                document.getElementById(name.length < 3 ? 'id_name' : 'id_grade').focus();
            }
        });
    }

    const cards = [...document.querySelectorAll('[data-student]')];
    const search = document.querySelector('[data-directory-search]');
    const chips = [...document.querySelectorAll('[data-filter]')];
    const noResults = document.querySelector('[data-no-results]');
    if (!cards.length) return;

    let group = 'all';
    const apply = () => {
        const text = (search ? search.value : '').trim().toLowerCase();
        let visible = 0;
        cards.forEach((card) => {
            const inGroup = group === 'all' || card.dataset.groups.split(' ').includes(group);
            const matches = !text || card.dataset.search.includes(text);
            card.hidden = !(inGroup && matches);
            if (!card.hidden) visible += 1;
        });
        if (noResults) noResults.hidden = visible > 0;
    };

    chips.forEach((chip) => {
        chip.addEventListener('click', () => {
            group = chip.dataset.filter;
            chips.forEach((other) => other.setAttribute('aria-pressed', String(other === chip)));
            apply();
        });
    });
    if (search) search.addEventListener('input', apply);
});
