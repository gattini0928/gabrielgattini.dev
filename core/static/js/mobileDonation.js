function copyToClipboard(text) {
  // ✅ Tenta clipboard API primeiro
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(() => {
      showCopyMessage();
    }).catch(() => {
      // ✅ Se falhar, usa método antigo
      fallbackCopy(text);
    });
  } else {
    // ✅ Método antigo para mobile
    fallbackCopy(text);
  }
}

function fallbackCopy(text) {
  const textArea = document.createElement('textarea');
  textArea.value = text;
  textArea.style.position = 'fixed';
  textArea.style.opacity = '0';
  document.body.appendChild(textArea);
  textArea.focus();
  textArea.select();
  
  try {
    document.execCommand('copy');
    showCopyMessage();
  } catch (err) {
    console.error('Erro ao copiar:', err);
  }
  
  document.body.removeChild(textArea);
}

function showCopyMessage() {
  const copyMessage = document.querySelectorAll('.copy-msg-container');
  copyMessage.forEach(msg => {
    msg.style.display = 'flex';
    msg.classList.remove('fadeOut');
    setTimeout(() => msg.classList.add('fadeIn'), 100);
    
    setTimeout(() => {
      msg.classList.remove('fadeIn');
      msg.classList.add('fadeOut');
      setTimeout(() => {
        msg.style.display = 'none';
        msg.classList.remove('fadeOut');
      }, 300);
    }, 2000);
  });
}