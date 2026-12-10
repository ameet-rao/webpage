// In-page autoplayer for headless checks: drives the human side(s) with synthetic key presses.
(function () {
  const key = (code, up) => dispatchEvent(new KeyboardEvent(up ? 'keyup' : 'keydown', { code }));
  const tap = code => { key(code); setTimeout(() => key(code, true), 30); };
  window.__bot = setInterval(() => {
    const l = MLB.live; if (!l || l.paused) return;
    const g = l.g, two = MLB.Input.twoP;
    const actOf = side => (two && l.ctrl[side] === 1) ? 'Enter' : 'Space';
    if (l.ph === 'intro' || l.ph === 'between') return;
    if (l.ph === 'pre' && l.pitHuman && l.pt > 0.3) { l.aim.x = (Math.random() - 0.5) * 16; tap(actOf(g.fieldSide())); }
    if (l.ph === 'meter') {
      const m = l.meter;
      if (m.stage === 1 && m.v > 0.7 && !m._a) { m._a = 1; tap(actOf(g.fieldSide())); }
      if (m.stage === 2 && Math.abs(m.v - m.line) < 0.03 && !m._b) { m._b = 1; tap(actOf(g.fieldSide())); }
    }
    const drill = l.mode !== 'game';
    if ((l.ph === 'flight' && l.batHuman) || l.ph === 'dflight') {
      const p = l.pitch, zn = g.zone();
      if (!l._aimed || l._aimed !== p) { l._aimed = p; l._go = p.edge > -2 || Math.random() < 0.2; l.cursor.x = p.x + (Math.random() - 0.5) * 4; l.cursor.z = p.z + (Math.random() - 0.5) * 4; }
      if (l._go && !l.swing && l.pt >= p.flight - 0.03) tap(actOf(g.batSide()));
    }
    if (l.ph === 'play' && l.play && l.play.awaitUser && !l.thr) tap(two && l.ctrl[g.fieldSide()] === 1 ? 'KeyL' : 'Digit1');
  }, 8);
})();
