document.addEventListener('DOMContentLoaded', function () {
  const btnMores = document.querySelectorAll('.show-more');
  const btnLesses = document.querySelectorAll('.show-less');

  if (!btnMores.length && !btnLesses.length) return;
  
  function toggleButtonsForContainer(container, expanded) {
    if (!container) return;
    container.classList.toggle('expanded', expanded);
    container.querySelectorAll('.show-more').forEach(b => b.style.display = expanded ? 'none' : 'inline-block');
    container.querySelectorAll('.show-less').forEach(b => b.style.display = expanded ? 'inline-block' : 'none');
  }

  btnMores.forEach(btn => {
    btn.addEventListener('click', () => {
      const feedbackContainer = btn.closest('.container-feedbacks');
      const commentContainer = btn.closest('.container-comments');
      const container = feedbackContainer || commentContainer;
      toggleButtonsForContainer(container, true);
    });
  });

  // adicionar listener para cada "Ver menos"
  btnLesses.forEach(btn => {
    btn.addEventListener('click', () => {
      const feedbackContainer = btn.closest('.container-feedbacks');
      const commentContainer = btn.closest('.container-comments');
      const container = feedbackContainer || commentContainer;
      toggleButtonsForContainer(container, false);
      if (container) container.scrollIntoView({ behavior: 'smooth' });
    });
  });
});