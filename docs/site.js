// Match native grouped disclosures in browsers without details[name] support.
const features = document.querySelectorAll('.selector details');
for (const item of features) {
  item.addEventListener('toggle', () => {
    if (!item.open) return;
    for (const other of features) {
      if (item !== other) other.open = false;
    }
  });
  const title = item.querySelector('summary');
  title.addEventListener('click', () => {
    // When the previous screenshot collapses, keep the chosen heading visible.
    if (!item.open && matchMedia('(max-width: 700px)').matches) {
      requestAnimationFrame(() => {
        if (title.getBoundingClientRect().top < 0) title.scrollIntoView({block: 'start'});
      });
    }
  });
}

// Copy the commands with a tap.
if (navigator.clipboard && window.isSecureContext) {
  for (const box of document.querySelectorAll('pre')) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = 'Copy';
    button.setAttribute('aria-live', 'polite');
    button.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(box.querySelector('code').textContent);
        button.textContent = 'Copied';
      } catch {
        button.textContent = 'Select and copy the text above';
      }
      setTimeout(() => { button.textContent = 'Copy' }, 2500);
    });
    box.append(button);
  }
}

// A link into a closed answer opens it.
function reveal() {
  const answer = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
  if (answer && answer.tagName === 'DETAILS') {
    answer.open = true;
    answer.scrollIntoView({block: 'center'});
  }
}
addEventListener('hashchange', reveal);
reveal();
