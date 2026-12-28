// Render only the plain lock overlays. The icon-free bases belong to export_sticker_hud.cjs.
const fs = require('node:fs');
const path = require('node:path');
const sharp = require(require.resolve('sharp', {paths: [__dirname,
  'C:/Users/19512/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules']}));
const root = path.resolve(__dirname, '..');
const art = path.join(root, 'art_exports/hud_locks_20261124');
const out = path.join(root, 'game/gui/hud_sticker');
const lock = fs.readFileSync(path.join(art, 'source/lock.svg'), 'utf8')
  .replace(/^<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '');

// Match the flat ink and muted paper of the locked flags. The approved MingCute
// lock remains the only symbol. The prior CC0 chain overlay is intentionally
// retired so locked UI reads as one compact lock at a glance.
const ink = '#242421';
function assembly(width, cy, size) {
  const cx = width / 2;
  const glyph = (s, color) => `<svg x="${-s/2}" y="${-s/2}" width="${s}" height="${s}" viewBox="0 0 24 24" color="${color}">${lock}</svg>`;
  return `<g transform="translate(${cx} ${cy})">
    <rect x="${-size*.14}" y="${-size*.04}" width="${size*.28}" height="${size*.34}" fill="${ink}"/>
    ${glyph(size+8, ink)}${glyph(size, '#c5c3b8')}
  </g>`;
}

async function main() {
  for (const [name, w, h, cy, size] of [
    // MingCute path plus its outline yields 62 px / 52 px of visible lock.
    ['lock-flag', 177, 110, 55, 66.5],
    ['lock-magic', 104, 104, 52, 53.5]
  ]) {
    const content = assembly(w, cy, size);
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${content}</svg>`;
    fs.writeFileSync(path.join(art,name+'.svg'), svg);
    await sharp(Buffer.from(svg), {density:288}).resize(w*2,h*2).png().toFile(path.join(out,name+'.png'));
  }
  fs.copyFileSync(path.join(art,'SOURCES.md'),path.join(out,'SOURCES-locks.md'));
}
main().catch(error=>{console.error(error);process.exitCode=1;});
