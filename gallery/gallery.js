'use strict';
const filter = document.getElementById('filter');
filter.addEventListener('change', () => {
  let count = 0;
  for (const card of document.querySelectorAll('article[data-tags]')) {
    card.hidden = Boolean(filter.value) && !card.dataset.tags.split(' ').includes(filter.value);
    if (!card.hidden) count += 1;
  }
  document.getElementById('count').textContent = `${count} ${count === 1 ? 'sample' : 'samples'}`;
});
