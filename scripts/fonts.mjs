// Copies the Plus Jakarta Sans font into www/fonts so the app looks the same offline.
import { mkdirSync, copyFileSync, writeFileSync } from 'node:fs';

const src = 'node_modules/@fontsource/plus-jakarta-sans/files';
const out = 'www/fonts';
mkdirSync(out, { recursive: true });

let css = '';
for (const w of [500, 600, 700, 800]) {
  const f = `plus-jakarta-sans-latin-${w}-normal.woff2`;
  copyFileSync(`${src}/${f}`, `${out}/${f}`);
  css += `@font-face{font-family:'Plus Jakarta Sans';font-style:normal;font-weight:${w};font-display:swap;src:url(${f}) format('woff2')}\n`;
}
writeFileSync(`${out}/fonts.css`, css);
console.log('fonts ready');
