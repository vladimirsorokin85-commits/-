import { BPM } from '../story.mjs';
export { BPM };

export const MODEL = 'Holosun DRS-TH';
export const TITLE = `${MODEL}: тепловизор, экран и питание`;
export const SLUG = 'holosun-drs-th';
export const FILE = 'v_okope_holosun_drs_th.mp4';
export const DURATION = 56;
export const FPS = 30;
export const FRAME_COUNT = FPS * DURATION;
export const WIPE = 8 / FPS;
export const CONTACTS = [];
export const PHOTOS = ['mark', 'side', 'open', 'closed'];
// Model specifications as listed by Holosun, not measurements of the photographed unit.
export const SPECS = Object.freeze({
  sensor: '256 × 192', display: '1024 × 768', thermalFps: 50, cells: '2 × 18350',
  observationHours: 10, fullFunctionHours: 8, alloy: '7075-T6', ingress: 'IP67',
});
const beat = n => Math.round(n * 60 / BPM * FPS) / FPS;
const voice = (name, tempo, offset) => ({ file: `drs-spec-${name}.mp3`, tempo, offset });
export const CHAPTERS = [
  { start: 0, label: 'Коллиматор и тепловизор', heading: ['Два модуля в одном корпусе'],
    narration: 'Это Holosun DRS-TH. В одном корпусе — коллиматор и тепловизионный модуль. Модуль регистрирует тепловое излучение, а не усиливает слабый свет.',
    voice: voice('01-intro', 1.12, .51) },
  { start: beat(37), label: 'Матрица и OLED-экран', heading: ['Разрешения и частота обновления'],
    narration: `У тепловой матрицы и экрана разные разрешения. Матрица — ${SPECS.sensor}. OLED-экран — ${SPECS.display}. Тепловая картинка обновляется до ${SPECS.thermalFps} раз в секунду.`,
    voice: voice('02-image', 1.115, .33) },
  { start: beat(84), label: 'Запись и автономность', heading: ['Два аккумулятора, два времени работы'],
    narration: `Есть встроенная видеозапись. Питается прибор от двух аккумуляторов. Holosun указывает до ${SPECS.observationHours} часов в режиме наблюдения и до ${SPECS.fullFunctionHours} — при полном наборе функций.`,
    voice: voice('03-power', 1.125, .32) },
  { start: beat(115), label: 'Корпус и защита IP67', heading: ['Сплав, покрытие и защита от пыли и воды'],
    narration: `Теперь корпус. Это анодированный алюминиевый сплав, на фото хорошо видна его матовая поверхность. Заявленная защита от пыли и воды — ${SPECS.ingress}.`,
    voice: voice('04-shell', 1.115, .32) },
];
export const PACKSHOT = Object.freeze({
  start: beat(149),
  title: MODEL,
  lines: Object.freeze(['Не будь мишенью.', 'Будь «В окопе»']),
});
export const SHOTS = [
  { start: 0, kind: 'hero' },
  { start: beat(11), kind: 'modules' },
  { start: beat(23), kind: 'infrared' },
  { start: CHAPTERS[1].start, kind: 'pixels' },
  { start: beat(48), kind: 'sensor' },
  { start: beat(59), kind: 'display' },
  { start: beat(71), kind: 'refresh' },
  { start: CHAPTERS[2].start, kind: 'record' },
  { start: beat(91), kind: 'cells' },
  { start: beat(98), kind: 'runtime' },
  { start: CHAPTERS[3].start, kind: 'shell' },
  { start: beat(126), kind: 'finish' },
  { start: beat(135), kind: 'seal' },
  { start: PACKSHOT.start, kind: 'packshot' },
];
export function chapterAt(time) { return CHAPTERS.findLastIndex(({ start }) => time >= start); }
