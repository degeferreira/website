const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../assets/js/name-cycle.js'), 'utf8');

function setup({ reduced = false, hidden = false, present = true } = {}) {
  let now = 0;
  let id = 0;
  const tasks = new Map();
  const node = {
    children: [], dataset: { variant: 'dege' },
    get textContent() { return this.children.map(letter => letter.textContent).join(''); },
    set textContent(value) { this.children = value ? [{ textContent: value }] : []; },
    get lastElementChild() { return this.children.at(-1); },
    append(letter) {
      this.children.push(letter);
      letter.remove = () => { this.children.splice(this.children.indexOf(letter), 1); };
    }
  };
  const doc = { hidden, querySelector: () => present ? node : null,
    createElement: () => ({ textContent: '', className: '' }),
    addEventListener: (_, fn) => { doc.change = fn; } };
  const motion = { matches: reduced, addEventListener: (_, fn) => { motion.change = fn; } };
  vm.runInNewContext(source, {
    document: doc, performance: { now: () => now },
    window: { matchMedia: () => motion,
      setTimeout: (fn, delay) => { tasks.set(++id, { fn, at: now + delay }); return id; },
      clearTimeout: key => tasks.delete(key) }
  });
  function tick(ms) {
    const until = now + ms;
    while (tasks.size) {
      const [key, task] = [...tasks].sort((a, b) => a[1].at - b[1].at)[0];
      if (task.at > until) break;
      now = task.at; tasks.delete(key); task.fn();
      assert.ok(node.textContent.startsWith('D'), 'D must never disappear');
    }
    now = until;
  }
  return { node, tasks, tick,
    visible: value => { doc.hidden = !value; doc.change(); },
    reduce: value => { motion.matches = value; motion.change(); } };
}

const cycle = setup();
cycle.tick(4999); assert.equal(cycle.node.textContent, 'Degê');
cycle.tick(1); assert.equal(cycle.node.textContent, 'Deg');
cycle.tick(70); assert.equal(cycle.node.textContent, 'De');
cycle.tick(70); assert.equal(cycle.node.textContent, 'D');
assert.equal(cycle.node.dataset.variant, 'douglas');
cycle.tick(249); assert.equal(cycle.node.textContent, 'D');
cycle.tick(1); assert.equal(cycle.node.textContent, 'Do');
cycle.tick(550); assert.equal(cycle.node.textContent, 'Douglas');
cycle.tick(4999); assert.equal(cycle.node.textContent, 'Douglas');
cycle.tick(1); assert.equal(cycle.node.textContent, 'Dougla');
cycle.tick(350); assert.equal(cycle.node.textContent, 'D');
assert.equal(cycle.node.dataset.variant, 'dege');
cycle.tick(470); assert.equal(cycle.node.textContent, 'Degê');

const paused = setup();
paused.tick(2000); paused.visible(false);
assert.equal(paused.tasks.size, 0);
paused.tick(60000); assert.equal(paused.node.textContent, 'Degê');
paused.visible(true); paused.tick(2999); assert.equal(paused.node.textContent, 'Degê');
paused.tick(1); assert.equal(paused.node.textContent, 'Deg');
paused.visible(false); paused.tick(1000); paused.visible(true);
paused.tick(70); assert.equal(paused.node.textContent, 'De');
paused.reduce(true); assert.equal(paused.node.textContent, 'Degê');
assert.equal(paused.tasks.size, 0);
paused.reduce(false); paused.tick(5000); assert.equal(paused.node.textContent, 'Deg');
assert.equal(setup({ reduced: true }).tasks.size, 0);
assert.equal(setup({ hidden: true }).tasks.size, 0);
assert.equal(setup({ present: false }).tasks.size, 0);
console.log('Name cycle: timing, both directions, accents, visibility and reduced motion passed.');
