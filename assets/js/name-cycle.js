(() => {
  const name = document.querySelector('[data-name-cycle]');
  if (!name) return;
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const names = ['Degê', 'Douglas'];
  let target = 1;
  let phase = 'erase';
  let timer = null;
  let deadline = 0;
  let remaining = 5000;

  // Retain existing letters so only the newly typed character animates.
  function render(text, entering = false) {
    const letters = [...text];
    while (name.children.length > letters.length) name.lastElementChild.remove();
    for (let i = name.children.length; i < letters.length; i++) {
      const letter = document.createElement('span');
      letter.className = 'name-cycle__letter' + (entering ? ' name-cycle__letter--enter' : '');
      letter.textContent = letters[i];
      name.append(letter);
    }
  }

  // The server-rendered text remains the fallback if JavaScript is unavailable.
  name.textContent = '';
  render(names[0]);

  function schedule(delay) {
    remaining = delay;
    if (document.hidden || motion.matches) return;
    deadline = performance.now() + delay;
    timer = window.setTimeout(advance, delay);
  }

  function advance() {
    timer = null;
    if (phase === 'erase') {
      render(name.textContent.slice(0, -1));
      if (name.textContent.length === 1) {
        name.dataset.variant = target === 0 ? 'dege' : 'douglas';
        phase = 'type';
        schedule(250);
      } else {
        schedule(70);
      }
    } else {
      render(names[target].slice(0, name.textContent.length + 1), true);
      if (name.textContent === names[target]) {
        target = 1 - target;
        phase = 'erase';
        schedule(5000);
      } else {
        schedule(110);
      }
    }
  }

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      if (timer !== null) {
        remaining = Math.max(0, deadline - performance.now());
        window.clearTimeout(timer);
        timer = null;
      }
    } else if (!motion.matches && timer === null) {
      schedule(remaining);
    }
  });

  motion.addEventListener('change', () => {
    window.clearTimeout(timer);
    timer = null;
    name.textContent = '';
    name.dataset.variant = 'dege';
    render(names[0]);
    target = 1;
    phase = 'erase';
    schedule(5000);
  });
  schedule(5000);
})();
