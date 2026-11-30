import { BPM } from '../story.mjs';
export { BPM };

export const MODEL = 'Holosun DRS-TH';
export const TITLE = `${MODEL} — внешний фотообзор`;
export const SLUG = 'holosun-drs-th';
export const FILE = 'v_okope_holosun_drs_th.mp4';
export const DURATION = 38;
export const FPS = 30;
export const FRAME_COUNT = FPS * DURATION;
export const WIPE = 8 / FPS;
export const CONTACTS = [];
export const PHOTOS = ['mark', 'side', 'open', 'closed'];
const beat = n => Math.round(n * 60 / BPM * FPS) / FPS;
const voice = (name, tempo, offset) => ({ file: `drs-${name}.mp3`, tempo, offset });
export const CHAPTERS = [
  { start: 0, label: 'Корпус и маркировка', heading: ['Общий вид, грани корпуса и надпись'],
    narration: 'Это Holosun DRS-TH. Начнём с общего вида. Тёмный угловатый корпус, сверху круглая часть, ниже прямоугольная. Сбоку — тиснёный логотип и маркировка модели.',
    voice: voice('01-body', 1.15, .51) },
  { start: beat(40), label: 'Два ракурса спереди', heading: ['Открытые и закрытые крышки'],
    narration: 'Теперь передняя сторона. На одном фото обе крышки закрыты. На другом видны круглое стекло сверху и прямоугольное окно ниже.',
    voice: voice('02-covers', 1.14, .32) },
  { start: beat(67), label: 'Стекло крупным планом', heading: ['Блики на стекле и общий вид'],
    narration: 'Приблизим стекло: зелёные и красные блики — это отражения света. В этом обзоре только внешний вид прибора. Кейс на фото не показан.',
    voice: voice('03-glass', 1.14, .34) },
];
export const PACKSHOT = Object.freeze({ start: beat(97), title: MODEL, caption: 'ВНЕШНИЙ ФОТООБЗОР' });
export const SHOTS = [
  { start: 0, kind: 'hero' },
  { start: beat(12), kind: 'body' },
  { start: beat(29), kind: 'logo' },
  { start: beat(34), kind: 'mark' },
  { start: CHAPTERS[1].start, kind: 'closed' },
  { start: beat(53), kind: 'open' },
  { start: CHAPTERS[2].start, kind: 'glass' },
  { start: beat(78), kind: 'reflections' },
  { start: beat(89), kind: 'overview' },
  { start: PACKSHOT.start, kind: 'packshot' },
];
export function chapterAt(time) { return CHAPTERS.findLastIndex(({ start }) => time >= start); }
