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
    if (!item.open && matchMedia('(max-width: 760px)').matches) {
      requestAnimationFrame(() => {
        if (title.getBoundingClientRect().top < 0) title.scrollIntoView({block: 'start'});
      });
    }
  });
}

// Reuse the feature descriptions and screenshots in the full-size tour.
const gallery = document.querySelector('#gallery');
if (gallery.showModal) {
  const link = document.querySelector('.tour-link');
  const screens = [...document.querySelectorAll('.tour figure')];
  const image = gallery.querySelector('img');
  const zoom = gallery.querySelector('.zoom');
  const caption = gallery.querySelector('figcaption');
  const count = gallery.querySelector('.controls span');
  let index;

  function show(n) {
    index = (n + screens.length) % screens.length;
    const screen = screens[index];
    const source = screen.querySelector('img');
    const feature = screen.closest('details');
    const heading = document.createElement('h2');
    const description = feature ? feature.querySelector('p').cloneNode(true) : document.createElement('p');
    heading.textContent = feature ? feature.querySelector('summary').textContent : 'Read a chapter';
    if (!feature) {
      description.textContent = 'Press Ctrl + R in the terminal to open your document in the browser. Equations and figures appear alongside the text, just as they do in the PDF.';
    }
    image.src = source.src;
    image.alt = source.alt;
    image.width = source.getAttribute('width');
    image.height = source.getAttribute('height');
    count.textContent = (index + 1) + ' / ' + screens.length;
    caption.replaceChildren(heading, description);
    gallery.scrollTop = 0;
  }

  function setZoom(active) {
    zoom.setAttribute('aria-pressed', active);
    gallery.classList.toggle('enlarged', active);
    gallery.scrollTop = 0;
  }

  function openTour(n, enlarged = false) {
    setZoom(enlarged);
    show(n);
    gallery.showModal();
  }

  zoom.addEventListener('click', () => setZoom(!gallery.classList.contains('enlarged')));
  link.setAttribute('aria-haspopup', 'dialog');
  link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    openTour(0);
  });
  screens.forEach((screen, n) => {
    const source = screen.querySelector('img');
    const button = document.createElement('button');
    button.type = 'button';
    button.setAttribute('aria-haspopup', 'dialog');
    button.setAttribute('aria-label', 'Enlarge screenshot. ' + source.alt);
    button.addEventListener('click', () => openTour(n, true));
    screen.append(button);
    button.append(source);
  });

  gallery.querySelector('.previous').addEventListener('click', () => show(index - 1));
  gallery.querySelector('.next').addEventListener('click', () => show(index + 1));
  gallery.querySelector('.close').addEventListener('click', () => gallery.close());
  gallery.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') show(index - 1);
    if (event.key === 'ArrowRight') show(index + 1);
  });
  gallery.addEventListener('click', event => {
    if (event.target.closest('a')) gallery.close();
    if (event.target !== gallery) return;
    const rect = gallery.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) gallery.close();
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
        const range = document.createRange();
        range.selectNodeContents(box.querySelector('code'));
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        button.textContent = 'Copy manually';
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
// A second visit, including from the screenshot tour, has no hashchange.
document.addEventListener('click', event => {
  if (event.defaultPrevented || event.button || event.ctrlKey || event.metaKey ||
      event.shiftKey || event.altKey) return;
  const link = event.target.closest('a[href^="#"]');
  if (link && link.hash === location.hash) reveal();
});
reveal();
