// Render TeX to HTML with the KaTeX copy in vendor/katex. No network and no npm install.
// Usage: node render_math.js <in.json> <out.json>
// in:  list of {tex, linked, display}. "linked" is the same formula with \htmlData wrappers around known symbols.
// out: list of {html, linked}. The linked form is used only when its layout is the same as the plain layout
//      (same sequence of boxes, classes and inline styles). If not, the plain form is used and reported.
const fs = require('fs');
const path = require('path');
const katex = require(path.join(__dirname, '..', 'vendor', 'katex', 'katex.min.js'));
const items = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));

function render(tex, display) {
  return katex.renderToString(tex, { displayMode: display, throwOnError: true, strict: false, trust: true, output: 'htmlAndMathml' });
}
function layout(html) {
  const part = html.slice(html.indexOf('class="katex-html"'));
  return (part.match(/<(?:span|svg|path|img)[^>]*>/g) || []).filter(t => !t.includes('data-sym')).join('');
}

let rejected = 0, failed = 0;
const out = items.map((it, i) => {
  let plain;
  try {
    plain = render(it.tex, it.display);
  } catch (e) {
    failed++;
    console.error('FORMULA ERROR ' + i + ': ' + it.tex + '\n  ' + e.message);
    return { html: '<span class="math-error">' + it.tex.replace(/</g, '&lt;') + '</span>', linked: false, error: true };
  }
  if (!it.linked) return { html: plain, linked: false };
  try {
    const linked = render(it.linked, it.display);
    if (layout(linked) === layout(plain)) return { html: linked, linked: true };
    rejected++;
    console.error('links dropped (layout differs): ' + it.tex);
  } catch (e) {
    rejected++;
    console.error('links dropped (' + e.message + '): ' + it.tex);
  }
  return { html: plain, linked: false };
});
fs.writeFileSync(process.argv[3], JSON.stringify(out));
console.error(JSON.stringify({ formulas: items.length, failed, links_dropped: rejected }));
if (failed) process.exitCode = 1;
