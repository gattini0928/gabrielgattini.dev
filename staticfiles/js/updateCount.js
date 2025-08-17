function updateCount() {
    const textarea = document.getElementById('content');
    const counter = document.getElementById('char_count');
    const maxLength = parseInt(textarea.getAttribute('maxlength'));
    const currentLength = textarea.value.length;

    counter.innerText = `${textarea.value.length} / ${maxLength}`;

    if(currentLength >= maxLength) {
        counter.style.color = "#ff4c31ff"
    }
    else {
        counter.style.color = "#666"
    }
  }
  updateCount();