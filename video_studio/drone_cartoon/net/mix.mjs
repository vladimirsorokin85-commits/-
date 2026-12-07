import { STORM_RIDERS, buildMaster as mix } from '../mix.mjs';
import { CHAPTERS, DURATION, PACKSHOT, SHOTS, SLUG } from './story.mjs';

const chapterStarts = new Set(CHAPTERS.map(({ start }) => start));
const cues = SHOTS.slice(1).map(({ start, kind }) => kind === 'packshot'
  ? [start, 'text_reveal_soft', .26]
  : chapterStarts.has(start) ? [start, 'swipe_paper', .25] : [start, 'cut_tick', .16]);
const rise = (PACKSHOT.start - .08).toFixed(3);
const music = { ...STORM_RIDERS, bedFilter: `${STORM_RIDERS.bedFilter},` +
  `volume='if(isnan(t),1,1+1.6*clip((t-${rise})/.42,0,1))':eval=frame` };

export function buildMaster(ffmpeg, outputDir) {
  return mix(ffmpeg, outputDir, { chapters: CHAPTERS, duration: DURATION, cues, slug: SLUG,
    music, signalAt: null, peakTarget: -3.55 });
}
