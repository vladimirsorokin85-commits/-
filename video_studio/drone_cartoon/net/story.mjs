import { BPM } from '../story.mjs';

export const SLUG = 'anti-drone-net';
export const FILE = 'v_okope_protivodronnaya_setka.mp4';
export const NAME = 'Противодронная сетка';
export const TITLE = `${NAME}: полотно, материал и назначение`;
export const DURATION = 50;
export const FPS = 30;
export const FRAME_COUNT = DURATION * FPS;
export const WIPE = 8 / FPS;
export const CONTACTS = [];
export const PHOTOS = ['weave', 'overhead', 'edge', 'leaflet'];

const beat = n => Math.round(n * 60 / BPM * FPS) / FPS;
const take = (name, offset = .34, tempo = 1.10) => ({ file: `net-${name}.mp3`, offset, tempo });
export const CHAPTERS = [
  { start: 0, label: 'Физическая преграда', heading: ['Зачем нужно полотно'],
    narration: 'Перед нами противодронная сетка. Её задача — создать физическую преграду, а не подавлять радиосигнал. Самому полотну питание не нужно.',
    voice: take('01-purpose', .49) },
  { start: beat(31), label: 'Ячейки и материал', heading: ['Переплетение крупным планом'],
    narration: 'На крупном плане видны переплетённые полосы и открытые ячейки. Сквозь них проходят свет и воздух. По описанию, полотно сделано из полимерного композита.',
    voice: take('02-weave') },
  { start: beat(64), label: 'Полотно на каркасе', heading: ['Что видно на снимках'],
    narration: 'На общих планах видно, как выглядит полотно на каркасе. Это фотографии, а не съёмка испытаний. Какую нагрузку выдержит сетка, по таким снимкам не определить.',
    voice: take('03-views') },
  { start: beat(96), label: 'Заявления и испытания', heading: ['Что сказано в описании'],
    narration: 'В описании заявлены негорючесть и стойкость к погоде. Там же упомянуты испытания с утяжелёнными макетами. Протоколы и числовые результаты не приложены.',
    voice: take('04-evidence', .34, 1.085) },
];
export const PACKSHOT = Object.freeze({
  start: beat(130),
  title: NAME,
  lines: Object.freeze(['Не будь мишенью.', 'Будь «В окопе»']),
});
export const SHOTS = [
  { start: 0, kind: 'hero' },
  { start: beat(9), kind: 'barrier' },
  { start: beat(21), kind: 'passive' },
  { start: CHAPTERS[1].start, kind: 'weave' },
  { start: beat(44), kind: 'cells' },
  { start: beat(53), kind: 'material' },
  { start: CHAPTERS[2].start, kind: 'overhead' },
  { start: beat(76), kind: 'outline' },
  { start: beat(85), kind: 'evidence' },
  { start: CHAPTERS[3].start, kind: 'claims' },
  { start: beat(108), kind: 'trials' },
  { start: beat(118), kind: 'missing' },
  { start: PACKSHOT.start, kind: 'packshot' },
];
export function chapterAt(time) { return CHAPTERS.findLastIndex(({ start }) => time >= start); }
