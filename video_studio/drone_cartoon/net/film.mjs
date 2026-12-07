import { createCanvas, GlobalFonts, loadImage } from '@napi-rs/canvas';
import { fileURLToPath } from 'node:url';
import { DURATION, PACKSHOT, PHOTOS, SHOTS, WIPE } from './story.mjs';

export const WIDTH = 540;
export const HEIGHT = 960;
const W = WIDTH, H = HEIGHT;
const PAPER = '#eeeee4', INK = '#192427', SHALE = '#28363c';
const LIME = '#dce78a', OLIVE = '#414d29', SKY = '#c9d4d8', WHITE = '#f7f7ed';
const photos = Object.fromEntries(await Promise.all(PHOTOS.map(async name => [
  name, await loadImage(fileURLToPath(new URL(`./assets/${name}.jpg`, import.meta.url))),
])));
for (const weight of ['Black', 'Medium']) {
  const font = fileURLToPath(new URL(`../../fonts/Roboto-${weight}.woff`, import.meta.url));
  if (!GlobalFonts.registerFromPath(font, `Net${weight}`)) throw new Error(`Не загружен шрифт ${weight}`);
}
const clamp = (x, min = 0, max = 1) => Math.min(max, Math.max(min, x));
const move = x => { const u = clamp(x); return u * u * (3 - 2 * u); };
function fill(c, color, x = 0, y = 0, w = W, h = H) {
  c.fillStyle = color; c.fillRect(x, y, w, h);
}
function box(c, color, x, y, w, h, width = 1) {
  c.strokeStyle = color; c.lineWidth = width; c.strokeRect(x, y, w, h);
}
function line(c, points, color, width = 1) {
  c.beginPath();
  for (const [i, [x, y]] of points.entries()) i ? c.lineTo(x, y) : c.moveTo(x, y);
  c.strokeStyle = color; c.lineWidth = width; c.stroke();
}
function text(c, value, x, y, px, color = INK, { max = 454, weight = 'Black' } = {}) {
  c.save(); c.translate(x, y); c.font = `${px}px Net${weight}`; c.textBaseline = 'alphabetic';
  c.scale(Math.min(1, max / c.measureText(value).width), 1); c.fillStyle = color;
  c.fillText(value, 0, 0); c.restore();
}
function label(c, value, x = 44, y = 121, color = OLIVE) {
  c.font = '16px NetMedium'; c.textBaseline = 'alphabetic'; c.fillStyle = color;
  for (const ch of value) { c.fillText(ch, x, y); x += c.measureText(ch).width + 1.68; }
}
function note(c, value, x, y, px = 31, color = INK, max = 452) {
  text(c, value, x, y, px, color, { max, weight: 'Medium' });
}
function grid(c, x, y, cols, rows, size, color, width = 1.1) {
  // Decorative open cells, not to scale and not a construction drawing.
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    box(c, color, x + i * size, y + j * size, size - 4, size - 4, width);
  }
}
function photo(c, name, [x, y, w, h], { zoom = 1, fx = .5, fy = .5 } = {}) {
  const im = photos[name], s = Math.max(w / im.width, h / im.height) * zoom;
  const sw = w / s, sh = h / s;
  c.drawImage(im, (im.width - sw) * fx, (im.height - sh) * fy, sw, sh, x, y, w, h);
}
function frame(c, name, dims, { edge = INK, offset = LIME, ...opts } = {}) {
  const [x, y, w, h] = dims;
  fill(c, offset, x + 7, y + 7, w, h);
  photo(c, name, dims, opts);
  box(c, edge, x, y, w, h, 1.4);
}
function sheet(c, color, ink, marker, title) {
  fill(c, color);
  grid(c, 44, 106, 2, 2, 9, ink);
  label(c, title, 74, 121, ink);
  label(c, marker, 469, 121, ink);
  line(c, [[44, 143], [495, 143]], ink, .85);
}
function texture() {
  const tile = createCanvas(127, 149), c = tile.getContext('2d'), p = c.createImageData(127, 149);
  let seed = 93189;
  for (let i = 0; i < p.data.length; i += 4) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const k = seed >>> 24, dark = k < 121;
    p.data[i] = dark ? 21 : 247; p.data[i + 1] = dark ? 28 : 249;
    p.data[i + 2] = dark ? 18 : 239; p.data[i + 3] = (k % 12) + (k < 12 ? 8 : 0);
  }
  c.putImageData(p, 0, 0); return tile;
}
const grain = texture();

function hero(c, t, cover = false) {
  const a = cover ? .7 : move(t / 3.1);
  sheet(c, INK, LIME, '01', 'В ОКОПЕ  /  ФОТООБЗОР');
  text(c, 'Противодронная', 41, 224, 68, WHITE);
  text(c, 'сетка', 39, 331, 134, LIME);
  note(c, 'Полотно крупным планом', 45, 382, 30, WHITE);
  fill(c, SHALE, 0, 472, W, 341);
  grid(c, 44, 711, 8, 4, 27, '#dce78a65');
  frame(c, 'overhead', [44, 429 - 6 * a, 447, 270], { zoom: 1 + .035 * a, fy: .58, edge: WHITE });
  frame(c, 'weave', [337 - 5 * a, 656 - 7 * a, 153, 179], { zoom: 1 + .05 * a, fy: .34, edge: WHITE });
  label(c, 'МАТЕРИАЛ И НАЗНАЧЕНИЕ', 45, 855, LIME);
}
function barrier(c, t) {
  const a = move(t / 4.1);
  sheet(c, PAPER, OLIVE, '01', 'НАЗНАЧЕНИЕ');
  text(c, 'Физическая', 41, 235, 85);
  text(c, 'преграда', 40, 330, 107, OLIVE);
  grid(c, 3, 431, 15, 8, 37, '#414d2938');
  frame(c, 'overhead', [35 + 8 * a, 392 + 5 * a, 461 - 8 * a, 355],
    { zoom: 1 + .035 * a, fx: .61, fy: .57, offset: OLIVE });
  note(c, 'Не подавляет радиосигнал', 44, 825, 32);
}
function passive(c, t) {
  const a = move(t / 3.5);
  sheet(c, SHALE, LIME, '01', 'ПАССИВНОЕ ПОЛОТНО');
  text(c, 'Без питания', 40, 255, 93, WHITE);
  note(c, 'Самому полотну не нужно', 44, 323, 33, WHITE);
  note(c, 'электричество', 44, 366, 33, LIME);
  fill(c, '#394642', 44, 443, 449, 350);
  grid(c, 67, 480 + 8 * a, 4, 5, 48, '#dce78a96', 2);
  frame(c, 'weave', [273 - 7 * a, 445 - a * 6, 220, 348 + a * 6],
    { zoom: 1.03 + .045 * a, fy: .36, edge: LIME });
  label(c, 'ФРАГМЕНТ ПОЛОТНА', 44, 846, LIME);
}
function weave(c, t) {
  const a = move(t / 4.3);
  sheet(c, PAPER, OLIVE, '02', 'ПОЛОТНО');
  text(c, 'Переплетение', 40, 231, 83);
  note(c, 'Полосы образуют ячейки', 44, 289, 32);
  frame(c, 'weave', [44, 329 - a * 5, 445, 487 + a * 5],
    { zoom: 1 + .065 * a, fx: .41, fy: .22, offset: OLIVE });
  label(c, 'ФАКТУРА НА ФОТОГРАФИИ', 44, 865);
}
function cells(c, t) {
  const a = move(t / 3.05);
  sheet(c, INK, LIME, '02', 'ЧТО ВИДНО НА ФОТО');
  text(c, 'Открытые', 42, 236, 93, WHITE);
  text(c, 'ячейки', 40, 333, 117, LIME);
  frame(c, 'weave', [43, 400, 312, 360], { zoom: 1.07 + .049 * a, fx: .07, fy: .4, edge: WHITE });
  grid(c, 385, 429 + 10 * a, 3, 6, 38, '#dce78abb', 2);
  note(c, 'Сквозь них проходят свет и воздух', 43, 832, 29, WHITE);
}
function material(c, t) {
  const a = move(t / 3.8);
  sheet(c, SKY, INK, '02', 'МАТЕРИАЛ  /  ПО ОПИСАНИЮ');
  text(c, 'Полимерный', 42, 235, 86);
  text(c, 'композит', 40, 332, 111, OLIVE);
  frame(c, 'weave', [45 + 8 * a, 390 - 6 * a, 444 - 8 * a, 354],
    { zoom: 1.29 + .061 * a, fx: .91, fy: .76, offset: OLIVE });
  note(c, 'Фото показывает переплетение,', 44, 806, 29);
  note(c, 'а состав указан в описании', 44, 844, 29);
}
function overhead(c, t) {
  const a = move(t / 4);
  sheet(c, INK, LIME, '03', 'НА ОБЩЕМ ПЛАНЕ');
  text(c, 'Полотно', 40, 235, 104, WHITE);
  text(c, 'на каркасе', 40, 328, 90, LIME);
  fill(c, SHALE, 0, 446, W, 354);
  grid(c, 32, 578, 14, 6, 36, '#dce78a3c');
  frame(c, 'overhead', [44 - 4 * a, 389 - 5 * a, 447 + 4 * a, 366],
    { zoom: 1 + .043 * a, fx: .52 + .14 * a, fy: .54, edge: WHITE });
  label(c, 'ВИД СНИЗУ  /  ФОТО', 44, 839, LIME);
}
function outline(c, t) {
  const a = move(t / 3.1);
  sheet(c, PAPER, OLIVE, '03', 'ПОЛОТНО НА ДРУГИХ КАДРАХ');
  text(c, 'Общий вид', 42, 236, 92);
  frame(c, 'edge', [44, 293 + 5 * a, 447, 231], { zoom: 1 + .025 * a, fx: .35, offset: OLIVE });
  label(c, 'ФРАГМЕНТ ФОТО', 44, 566);
  frame(c, 'leaflet', [44, 596 - 5 * a, 447, 207], { zoom: 1 + .033 * a, fx: .61, offset: OLIVE });
  label(c, 'ФРАГМЕНТ ИЛЛЮСТРАЦИИ', 44, 853);
}
function evidence(c, t) {
  const a = move(t / 3.8);
  sheet(c, SKY, INK, '03', 'ЧТО НЕЛЬЗЯ ПРОВЕРИТЬ ПО ФОТО');
  text(c, 'Фото ≠', 40, 248, 125);
  text(c, 'испытание', 39, 343, 103, OLIVE);
  frame(c, 'edge', [43, 400 - 5 * a, 448, 245], { zoom: 1.05 + .06 * a, fx: .42, offset: OLIVE });
  note(c, 'Какую нагрузку выдержит сетка,', 44, 738, 29);
  note(c, 'по снимку не определить', 44, 779, 29);
}
function row(c, y, headline, detail) {
  fill(c, WHITE, 44, y, 449, 132);
  box(c, OLIVE, 44, y, 449, 132);
  grid(c, 64, y + 27, 2, 2, 14, OLIVE, 1.1);
  text(c, headline, 109, y + 58, 40, INK, { max: 354 });
  note(c, detail, 109, y + 98, 23, OLIVE, 350);
}
function claims(c, t) {
  const a = move(t / 4.05);
  sheet(c, PAPER, OLIVE, '04', 'ЗАЯВЛЕНО В ОПИСАНИИ');
  text(c, 'Свойства', 42, 244, 103);
  text(c, 'материала', 40, 338, 99, OLIVE);
  grid(c, 44, 399, 12, 10, 38, '#414d2925');
  row(c, 407 - 4 * a, 'Негорючесть', 'без указанного класса');
  row(c, 572 + 4 * a, 'Стойкость к погоде', 'осадки и перепады температур');
  note(c, 'Это заявления из описания,', 44, 785, 29);
  note(c, 'не результаты наших замеров', 44, 825, 29);
}
function trials(c, t) {
  const a = move(t / 3.4);
  sheet(c, INK, LIME, '04', 'УПОМЯНУТО В ОПИСАНИИ');
  text(c, 'Испытания', 41, 243, 95, WHITE);
  text(c, 'с макетами', 40, 332, 89, LIME);
  fill(c, SHALE, 43, 406, 451, 327);
  grid(c, 68, 434, 10, 7, 40, '#dce78a55');
  fill(c, INK, 76 + 5 * a, 500 - 5 * a, 381, 144);
  label(c, 'ИЗ ИСХОДНОГО ОПИСАНИЯ', 102, 540 - 5 * a, LIME);
  text(c, 'Утяжелённые', 102, 586 - 5 * a, 37, WHITE, { max: 320 });
  text(c, 'макеты', 102, 625 - 5 * a, 37, WHITE, { max: 320 });
  note(c, 'Съёмки испытаний нет', 44, 820, 32, WHITE);
}
function missing(c, t) {
  const a = move(t / 4);
  sheet(c, SHALE, LIME, '04', 'В ПРИСЛАННЫХ МАТЕРИАЛАХ');
  text(c, 'Протоколы', 40, 247, 99, WHITE);
  text(c, 'не приложены', 40, 339, 81, LIME);
  fill(c, INK, 43, 427, 451, 302);
  grid(c, 67, 454 + 8 * a, 2, 2, 17, LIME, 1.8);
  note(c, 'Нет числовых', 68, 565, 44, WHITE);
  note(c, 'результатов', 68, 619, 44, WHITE);
  line(c, [[68, 669], [467, 669]], LIME, 1.1);
  note(c, 'По фото эффективность не оценить', 44, 826, 28, WHITE);
}
function packshot(c, t) {
  const a = move(t / 4.8);
  sheet(c, PAPER, OLIVE, ' ', PACKSHOT.title.toUpperCase());
  text(c, PACKSHOT.lines[0], 40, 226, 62);
  text(c, PACKSHOT.lines[1], 39, 312, 80, OLIVE);
  fill(c, SKY, 0, 453, W, 397);
  grid(c, 245, 405, 8, 11, 37, '#414d2942');
  frame(c, 'weave', [45 - 3 * a, 390 - 5 * a, 236 + 8 * a, 438],
    { zoom: 1 + .026 * a, fx: .45, fy: .32, offset: OLIVE });
  frame(c, 'overhead', [262 + 3 * a, 537 - 7 * a, 230, 208],
    { zoom: 1 + .045 * a, fx: .57, fy: .71, offset: OLIVE });
  label(c, 'ЯЧЕИСТОЕ ПОЛОТНО', 305, 799);
}

const scenes = { hero, barrier, passive, weave, cells, material, overhead, outline, evidence, claims, trials, missing, packshot };
const paint = (c, { kind, start }, time) => scenes[kind](c, Math.max(0, time - start));
function wipe(c, seconds, next) {
  if (seconds <= 0) return;
  const p = seconds / WIPE, step = 77, edges = [];
  c.save(); c.beginPath();
  for (let row = 0; row < 13; row++) for (let col = 0; col < 8; col++) {
    const x = col * step, y = row * step, w = move((p - col * .072 - (row % 3) * .037) / .36) * step;
    if (!w) continue;
    c.rect(x, y, w + .25, step + .25);
    if (w < step - .4 && x + w < W) edges.push([x + w, y]);
  }
  c.clip(); next(); c.restore();
  for (const [x, y] of edges) line(c, [[x, y], [x, y + step]], LIME, 2.5);
}
export function createFilm(scale = 1) {
  const canvas = createCanvas(Math.round(W * scale), Math.round(H * scale));
  const c = canvas.getContext('2d');
  c.scale(canvas.width / W, canvas.height / H); c.imageSmoothingQuality = 'high';
  const pattern = c.createPattern(grain, 'repeat');
  const finish = () => { fill(c, pattern); return canvas; };
  function draw(seconds) {
    const time = clamp(seconds, 0, DURATION);
    const i = SHOTS.findLastIndex(({ start }) => time >= start), shot = SHOTS[i], local = time - shot.start;
    if (i && local < WIPE) {
      paint(c, SHOTS[i - 1], shot.start);
      wipe(c, local, () => paint(c, shot, time));
    } else paint(c, shot, time);
    return finish();
  }
  function drawCover() { hero(c, 2, true); return finish(); }
  return { canvas, draw, drawCover };
}
