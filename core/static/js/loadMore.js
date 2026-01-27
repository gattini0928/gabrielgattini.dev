document.addEventListener('DOMContentLoaded', function () {
  const btnMores = document.querySelectorAll('.show-more');
  const btnLesses = document.querySelectorAll('.show-less');

  if (!btnMores.length && !btnLesses.length) return;

  // Marca inicialmente os wrappers extra e adiciona 'collapsed' no pai
  document.querySelectorAll('.feedback-item.extra, textarea.feedback-item.extra').forEach(el => {
    const wrapper = el.closest('.form-feedback');
    if (wrapper) wrapper.classList.add('feedback-collapsed');
    const parent = el.closest('.feedback');
    if (parent) parent.classList.add('collapsed');
  });

  document.querySelectorAll('.comment-item.extra, textarea.comment-item.extra').forEach(el => {
    const wrapper = el.closest('.form-comment');
    if (wrapper) wrapper.classList.add('comment-collapsed');
    const parent = el.closest('.comment');
    if (parent) parent.classList.add('collapsed');
  });

  function collapseChildrenIn(container) {
    // adiciona collapsed aos filhos que tiverem .*-item.extra
    container.querySelectorAll('.feedback').forEach(f => {
      if (f.querySelector('.feedback-item.extra')) f.classList.add('collapsed');
      else f.classList.remove('collapsed');
    });
    container.querySelectorAll('.comment').forEach(c => {
      if (c.querySelector('.comment-item.extra')) c.classList.add('collapsed');
      else c.classList.remove('collapsed');
    });
  }

  function toggleButtonsForContainer(container, expanded) {
    if (!container) return;
    container.classList.toggle('expanded', expanded);

    // mostra/esconde botões Ver mais / Ver menos
    container.querySelectorAll('.show-more').forEach(b => b.style.display = expanded ? 'none' : 'inline-block');
    container.querySelectorAll('.show-less').forEach(b => b.style.display = expanded ? 'inline-block' : 'none');

    if (expanded) {
      // quando expandir, remove 'collapsed' de todos os filhos para mostrar tudo
      container.querySelectorAll('.feedback, .comment').forEach(el => el.classList.remove('collapsed'));
    } else {
      // quando recolher, re-aplica 'collapsed' apenas àqueles que têm .*-item.extra
      collapseChildrenIn(container);
    }
  }

  btnMores.forEach(btn => {
    btn.addEventListener('click', () => {
      const feedbackContainer = btn.closest('.container-feedbacks');
      const commentContainer = btn.closest('.container-comments');
      const container = feedbackContainer || commentContainer;
      toggleButtonsForContainer(container, true);
    });
  });

  btnLesses.forEach(btn => {
    btn.addEventListener('click', () => {
      const feedbackContainer = btn.closest('.container-feedbacks');
      const commentContainer = btn.closest('.container-comments');
      const container = feedbackContainer || commentContainer;
      toggleButtonsForContainer(container, false);
      if (container) container.scrollIntoView({ behavior: 'smooth' });
    });
  });

  // Se algum container já estava sem expanded por padrão, certifique-se que collapsed está aplicado
  document.querySelectorAll('.container-feedbacks, .container-comments').forEach(container => {
    if (!container.classList.contains('expanded')) collapseChildrenIn(container);
  });
});