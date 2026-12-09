document.addEventListener('DOMContentLoaded', () => {
    const select = document.querySelector('select[name="subject"]');
    const boxes = document.querySelectorAll('[data-history-subject]');
    if (!select || !boxes.length) return;
    const update = () => boxes.forEach((box) => { box.hidden = box.dataset.historySubject !== select.value; });
    select.addEventListener('change', update);
    update();
});
