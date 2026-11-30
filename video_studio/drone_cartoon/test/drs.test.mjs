import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, statSync } from 'node:fs';
import test from 'node:test';
import { createFilm } from '../drs/film.mjs';
import { BPM, CHAPTERS, CONTACTS, DURATION, FPS, FRAME_COUNT, MODEL, PACKSHOT, PHOTOS, SHOTS,
  TITLE, WIPE, chapterAt } from '../drs/story.mjs';
import { STORM_RIDERS } from '../mix.mjs';

const hash=data=>createHash('sha256').update(data).digest('hex');

test('DRS uses four standalone photo crops and describes the exterior without stock or kit claims',()=>{
  assert.deepEqual(PHOTOS,['mark','side','open','closed']);
  assert.deepEqual(CONTACTS,[]);
  assert.deepEqual(SHOTS.map(shot=>shot.kind),['hero','body','logo','mark','closed','open','glass','reflections','overview','packshot']);
  for(const photo of PHOTOS)assert.ok(statSync(new URL(`../drs/assets/${photo}.jpg`,import.meta.url)).size>0);
  const copy=readFileSync(new URL('../drs/publish.txt',import.meta.url),'utf8');
  assert.ok(copy.startsWith(`Заголовок\n${TITLE}\n\nОписание\n`));
  assert.match(copy,/без демонстрации работы/);
  assert.match(copy,/Кейс и комплект поставки на снимках не показаны/);
  assert.doesNotMatch(copy,/https?:|в наличии|купить|максимальн/iu);
  assert.match(CHAPTERS.at(-1).narration,/Кейс на фото не показан/);
});

test('DRS preserves the owner recording, fits all three takes and holds a separate end frame',()=>{
  assert.equal(FPS,30);
  assert.equal(DURATION,38);
  assert.equal(DURATION*FPS,FRAME_COUNT);
  assert.equal(BPM,STORM_RIDERS.bpm);
  assert.equal(hash(readFileSync(STORM_RIDERS.file)),'85e506fcd419bc253b65ec0665946aab791d4e0f24e63e923bba694e273d196b');
  const measured=[14.81,9.74,10.94];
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
