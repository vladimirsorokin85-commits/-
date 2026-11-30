import { STORM_RIDERS, buildMaster as mix } from '../mix.mjs';
import { CHAPTERS, DURATION, PACKSHOT, SHOTS, SLUG } from './story.mjs';

const isChapter = new Set(CHAPTERS.map(({start})=>start));
const cues = SHOTS.slice(1).map(({start,kind})=>kind==='packshot'
  ? [start,'text_reveal_soft',.23]
  : isChapter.has(start) ? [start,'swipe_paper',.25] : [start,'cut_tick',.16]);
const riseAt = (PACKSHOT.start-.08).toFixed(3);
const music = { ...STORM_RIDERS, bedFilter: `${STORM_RIDERS.bedFilter},` +
  `volume='if(isnan(t),1,1+.32*clip((t-${riseAt})/.38,0,1))':eval=frame` };

export function buildMaster(ffmpeg, outputDir) {
  return mix(ffmpeg, outputDir, { chapters: CHAPTERS, duration: DURATION, cues, slug: SLUG,
    music, signalAt: null, peakTarget: -3.05 });
}
