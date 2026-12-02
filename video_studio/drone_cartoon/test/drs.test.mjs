import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, statSync } from 'node:fs';
import test from 'node:test';
import { createFilm } from '../drs/film.mjs';
import { BPM, CHAPTERS, CONTACTS, DURATION, FPS, FRAME_COUNT, MODEL, PACKSHOT, PHOTOS, SHOTS, SPECS,
  TITLE, WIPE, chapterAt } from '../drs/story.mjs';
import { STORM_RIDERS } from '../mix.mjs';

const hash=data=>createHash('sha256').update(data).digest('hex');

test('DRS explains sourced specifications with four standalone photo crops',()=>{
  assert.deepEqual(PHOTOS,['mark','side','open','closed']);
  assert.deepEqual(CONTACTS,[]);
  assert.deepEqual(SHOTS.map(shot=>shot.kind),['hero','modules','infrared','pixels','sensor','display','refresh',
    'record','cells','runtime','shell','finish','seal','packshot']);
  for(const photo of PHOTOS)assert.ok(statSync(new URL(`../drs/assets/${photo}.jpg`,import.meta.url)).size>0);
  const copy=readFileSync(new URL('../drs/publish.txt',import.meta.url),'utf8');
  assert.ok(copy.startsWith(`Заголовок\n${TITLE}\n\nОписание\n`));
  assert.match(copy,/без испытаний/);
  assert.match(copy,/Кейс и комплект поставки на снимках не показаны/);
  assert.doesNotMatch(copy,/https?:|в наличии|купить|максимальн/iu);
  assert.match(CHAPTERS[0].narration,/регистрирует тепловое излучение, а не усиливает слабый свет/);
  assert.doesNotMatch(copy,/50\s*000|6000/);
});

test('DRS separates sensor and display resolution, refresh rate and the two runtime estimates',()=>{
  assert.deepEqual(SPECS,{
    sensor:'256 × 192', display:'1024 × 768', thermalFps:50, cells:'2 × 18350',
    observationHours:10, fullFunctionHours:8, alloy:'7075-T6', ingress:'IP67',
  });
  assert.match(CHAPTERS[1].narration,/Матрица — 256 × 192\. OLED-экран — 1024 × 768/);
  assert.match(CHAPTERS[2].narration,/до 10 часов в режиме наблюдения и до 8 — при полном наборе функций/);
  assert.match(CHAPTERS[3].narration,/Заявленная защита от пыли и воды — IP67/);
  const copy=readFileSync(new URL('../drs/publish.txt',import.meta.url),'utf8');
  for(const value of [SPECS.sensor,SPECS.display,SPECS.thermalFps,SPECS.alloy,SPECS.ingress,'18350']){
    assert.ok(copy.includes(String(value)));
  }
});

test('DRS preserves the owner recording and leaves time to read the slogan on the packshot',()=>{
  assert.equal(FPS,30);
  assert.equal(DURATION,56);
  assert.equal(DURATION*FPS,FRAME_COUNT);
  assert.equal(BPM,STORM_RIDERS.bpm);
  assert.equal(hash(readFileSync(STORM_RIDERS.file)),'85e506fcd419bc253b65ec0665946aab791d4e0f24e63e923bba694e273d196b');
  const measured=[13.22,16.94,11.02,11.78];
  assert.equal(CHAPTERS.length,measured.length);
  for(const [i,{start,voice}] of CHAPTERS.entries()){
    const next=CHAPTERS[i+1]?.start??PACKSHOT.start;
    assert.equal(chapterAt(start),i);
    assert.ok(SHOTS.some(shot=>shot.start===start));
    assert.ok(voice.offset>WIPE);
    assert.ok(next-start-voice.offset-measured[i]/voice.tempo>.3);
    assert.ok(statSync(new URL(`../vo/${voice.file}`,import.meta.url)).size>0);
  }
  assert.equal(SHOTS[0].start,0);
  for(const [i,{start}] of SHOTS.entries()){
    assert.ok(Math.abs(start-Math.round(start*BPM/60)*60/BPM)<=.5/FPS);
    if(i)assert.ok(start-SHOTS[i-1].start>1.3+WIPE);
  }
  assert.deepEqual(SHOTS.at(-1),{ start:PACKSHOT.start,kind:'packshot' });
  assert.equal(PACKSHOT.title,MODEL);
  assert.equal(PACKSHOT.lines.join(' '),'Не будь мишенью. Будь «В окопе»');
  assert.ok(DURATION-PACKSHOT.start-WIPE>4.2);
});

test('DRS compositing has distinct portrait shots, a bevel wipe and a repeatable cover',()=>{
  const {canvas,draw,drawCover}=createFilm(.5);
  assert.deepEqual([canvas.width,canvas.height],[270,480]);
  const render=frame=>{
    const pixels=frame.data();
    assert.equal(pixels[3],255);
    assert.equal(pixels.at(-1),255);
    return hash(pixels);
  };
  const shots=SHOTS.map(({start})=>render(draw(start+1)));
  assert.equal(new Set(shots).size,SHOTS.length);
  const at=CHAPTERS[1].start, middle=render(draw(at+WIPE*.52));
  assert.notEqual(middle,render(draw(at)));
  assert.notEqual(middle,render(draw(at+WIPE)));
  const cover=render(drawCover());
  assert.ok(!shots.includes(cover));
  assert.equal(render(draw(DURATION)),render(draw(DURATION+3)));
  assert.equal(render(drawCover()),cover);
});
