function normalizeContentForCount(s) {
  if (!s) return "";
  return s.replace(/\r\n/g, '\n').replace(/\r/g, '\n');
}
function getLogicalLength(s) {
  return Array.from(s).length;
}
function updateCounter(textarea) {
  const max = parseInt(textarea.dataset.max, 10) || 2000;
  const raw = textarea.value || "";
  const normalized = normalizeContentForCount(raw);
  const len = getLogicalLength(normalized);
  const counter = textarea.closest('form')?.querySelector('.js-char-count') || textarea.parentElement.querySelector('.js-char-count') || document.querySelector('.js-char-count');
  if (counter) {
    counter.textContent = `${len} / ${max}`;
    if (len > max) counter.classList.add('over');
    else counter.classList.remove('over');
  }
  if (len > max) textarea.classList.add('over-limit');
  else textarea.classList.remove('over-limit');
}
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.js-textarea').forEach(function (ta) {
    updateCounter(ta); // inicializa com valor atual do campo
    ta.addEventListener('input', function () { updateCounter(ta); });
  });
});