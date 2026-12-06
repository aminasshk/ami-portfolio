const switcher = document.querySelector('.languages');
const header = document.querySelector('.site-header');
const sections = [...document.querySelectorAll('main section[id], footer[id]')];

function visibleSection() {
  const boundary = header.getBoundingClientRect().bottom + 48;
  return sections.findLast((section) => section.getBoundingClientRect().top <= boundary);
}

switcher.addEventListener('click', (event) => {
  const link = event.target.closest('a');

  if (!link) return;

  const destination = new URL(link.href);
  destination.hash = visibleSection()?.id ?? '';
  link.href = destination.href;
});
