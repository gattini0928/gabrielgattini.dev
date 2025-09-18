document.addEventListener('DOMContentLoaded', () => {
  const password = document.getElementById('create-account-password');
  const confirmPassword = document.getElementById('create-account-confirm-password');
  const pwdHelp = document.getElementById('pwd-help');
  if (!password || !confirmPassword || !pwdHelp) {
    console.warn('Elementos de senha não encontrados:', !!password, !!confirmPassword, !!pwdHelp);
    return;
  }

  const ruleEls = pwdHelp.querySelectorAll('.rule');
  const pwdMatchEl = document.querySelector('[data-rule="password-match"]');

  const rules = {
    length: val => val.length >= 8,
    upper:  val => /[A-Z]/.test(val),
    lower:  val => /[a-z]/.test(val),
    digit:  val => /[0-9]/.test(val),
    special: val => /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?`~]/.test(val),
    'password-match': (val, confirmVal) => val.length > 0 && val === confirmVal
  };

  // guarda o texto original (sem prefixo ✓/❌) para i18n seguro
  ruleEls.forEach(el => el.dataset.orig = el.textContent.replace(/^[✓❌\s]*/, '').trim());
  if (pwdMatchEl) pwdMatchEl.dataset.orig = pwdMatchEl.textContent.replace(/^[✓❌\s]*/, '').trim();

  function updateElem(el, ok) {
    if (!el) return;
    if (ok) {
      el.classList.add('ok');
      el.textContent = '✓ ' + el.dataset.orig;
    } else {
      el.classList.remove('ok');
      el.textContent = '❌ ' + el.dataset.orig;
    }
  }

  function updateAll() {
    const v = password.value;
    const cv = confirmPassword.value;

    ruleEls.forEach(el => {
      const key = el.dataset.rule;
      if (!key) return;
      const ok = !!rules[key] && rules[key](v, cv);
      updateElem(el, ok);
    });

    if (pwdMatchEl) {
      const ok = rules['password-match'](v, cv);
      updateElem(pwdMatchEl, ok);
    }
  }

  password.addEventListener('input', updateAll);
  confirmPassword.addEventListener('input', updateAll);

  // roda uma vez caso haja valor preenchido (ex.: prefill)
  updateAll();
});