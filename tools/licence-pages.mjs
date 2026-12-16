import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

function escape(text) {
  return text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
}

// Only the local links, headings and bullet lists used in the credits file.
function credits(text) {
  const linked = escape(text).replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, label, path) => {
    if (path === 'LICENSE') path = 'application-licence.html';
    else if (!/^(?:licenses\/(?:esp32-sdk\/)?|\.\.\/vendor\/)[\w.-]+$/.test(path)) {
      throw Error('Unexpected credit link: ' + path);
    }
    return `<a href="${path}">${label}</a>`;
  });
  return linked.trim().split(/\n\n+/).map(block => {
    if (block.startsWith('# ')) return `<p class="edition">${block.slice(2)}</p>`;
    if (block.startsWith('## ')) return `<h2>${block.slice(3)}</h2>`;
    if (block.startsWith('- ')) {
      const items = block.slice(2).split('\n- ').map(item => `<li>${item}</li>`);
      return `<ul>${items.join('\n')}</ul>`;
    }
    return `<p>${block}</p>`;
  }).join('\n');
}

function page(title, body) {
  return `<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${title} | EV Revival Local</title>
  <link rel="stylesheet" href="../../style.css">
  <style>
    main.container { max-width: 44rem; padding-block: 1.5rem 3rem; overflow-wrap: anywhere; }
    main a { color: var(--primary-dark); text-decoration: underline; text-underline-offset: .18em; }
    h1 { font-size: clamp(1.65rem, 5vw, 2.2rem); line-height: 1.2; margin-block: 1rem; }
    h2 { font-size: 1.3rem; margin-top: 1.6rem; }
    article { line-height: 1.7; }
    article ul { padding-left: 1.25rem; }
    article li { margin-block: .8rem; }
    .edition { color: var(--text-muted); }
    .back { display: inline-block; padding-block: .65rem; }
  </style>
</head>
<body>
  <header class="site-header"><div class="container nav">
    <a class="brand" href="../../ev-revival-local.html"><span class="brand-mark" aria-hidden="true">EV</span> EV Revival Local</a>
  </div></header>
  <main class="container">
    <a class="back" href="../../ev-revival-local.html#software-licences">← Software licences &amp; downloads</a>
    <h1>${title}</h1>
    <article>${body}</article>
  </main>
</body>
</html>
`;
}

export function licencePages(directory) {
  const read = name => readFileSync(join(directory, name), 'utf8').replaceAll('\r\n', '\n').trim();
  const licence = escape(read('LICENSE')).split(/\n\n+/).map((p, i) =>
    `<p>${i === 0 ? p.replaceAll('\n', '<br>') : p}</p>`).join('\n');
  return new Map([
    ['application-licence.html', page('Application licence', licence)],
    ['third-party-credits.html', page('Third-party licences and credits', credits(read('THIRD-PARTY-NOTICES.md')))]
  ]);
}

export function buildLicencePages(directory) {
  for (const [name, html] of licencePages(directory)) writeFileSync(join(directory, name), html);
}
