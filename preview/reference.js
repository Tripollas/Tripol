'use strict';

const language = document.querySelector('#development-language');
const input = document.querySelector('#development-search');
const labels = [...document.querySelectorAll('[data-es]')].map(node => ({
  node, english: node.innerHTML, spanish: escapeText(node.dataset.es),
}));
let lang = new URL(location.href).searchParams.get('lang') === 'es' ? 'es' : 'en';

function escapeText(value) {
  const element = document.createElement('span');
  element.textContent = value;
  return element.innerHTML;
}

function applyLanguage() {
  document.documentElement.lang = lang;
  language.textContent = lang === 'es' ? 'EN' : 'ES';
  input.placeholder = lang === 'es' ? 'Filtrar funciones o métodos' : 'Filter functions or methods';
  input.setAttribute('aria-label', input.placeholder);
  for (const item of labels) item.node.innerHTML = lang === 'es' ? item.spanish : item.english;
}
language.addEventListener('click', () => {
  lang = lang === 'es' ? 'en' : 'es';
  applyLanguage();
});
input.addEventListener('input', () => {
  const needle = input.value.trim().toLowerCase();
  for (const group of document.querySelectorAll('.development-group')) {
    let visible = false;
    for (const card of group.querySelectorAll('.development-card')) {
      card.hidden = !card.dataset.name.includes(needle);
      visible ||= !card.hidden;
    }
    group.hidden = !visible;
    if (needle && visible) group.open = true;
  }
});
for (const button of document.querySelectorAll('[data-copy]')) {
  button.addEventListener('click', async () => {
    if (!navigator.clipboard) return;
    try {
      await navigator.clipboard.writeText(button.dataset.copy);
      button.querySelector('span').textContent = lang === 'es' ? 'Copiado' : 'Copied';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(button.parentElement.querySelector('code'));
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
    }
  });
}
applyLanguage();
