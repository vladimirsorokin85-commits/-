import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, statSync } from 'node:fs';
import test from 'node:test';
import { createFilm } from '../net/film.mjs';
import { CHAPTERS, CONTACTS, DURATION, FPS, FRAME_COUNT, PACKSHOT, PHOTOS, SHOTS, TITLE, WIPE, chapterAt } from '../net/story.mjs';
import { STORM_RIDERS } from '../mix.mjs';

const hash = data => createHash('sha256').update(data).digest('hex');

test('Mesh review distinguishes visible material from seller claims and unverified tests', () => {
  assert.deepEqual(PHOTOS, ['weave', 'overhead', 'edge', 'leaflet']);
  assert.deepEqual(CONTACTS, []);
  for (const name of PHOTOS) assert.ok(statSync(new URL(`../net/assets/${name}.jpg`, import.meta.url)).size > 0);
  assert.match(CHAPTERS[0].narration, /физическую преграду, а не подавлять радиосигнал/);
  assert.match(CHAPTERS[1].narration, /По описанию, полотно сделано из полимерного композита/);
  assert.match(CHAPTERS[2].narration, /по таким снимкам не определить/);
  assert.match(CHAPTERS[3].narration, /заявлены негорючесть .* Протоколы и числовые результаты не приложены/);
  const copy = readFileSync(new URL('../net/publish.txt', import.meta.url), 'utf8');
  assert.ok(copy.startsWith(`Заголовок\n${TITLE}\n\nОписание\n`));
  assert.match(copy, /протоколы и числовые результаты не приложены/);
  assert.doesNotMatch(copy, /https?:|в наличии|купить|гарантирован|подтвердил[аи]? устойчивость/iu);
});

test('Mesh review fits all four takes and holds the exact packshot wording under the original track', () => {
  assert.equal(FPS, 30);
  assert.equal(DURATION, 50);
  assert.equal(FRAME_COUNT, 1500);
  assert.equal(hash(readFileSync(STORM_RIDERS.file)), '85e506fcd419bc253b65ec0665946aab791d4e0f24e63e923bba694e273d196b');
  const measured = [10.61, 11.50, 10.94, 11.33];
  for (const [i, { start, voice }] of CHAPTERS.entries()) {
    assert.equal(chapterAt(start), i);
    assert.ok(SHOTS.some(s => s.start === start));
    assert.ok(voice.offset > WIPE);
    const next = CHAPTERS[i + 1]?.start ?? PACKSHOT.start;
    assert.ok(next - start - voice.offset - measured[i] / voice.tempo > .4);
    assert.ok(statSync(new URL(`../vo/${voice.file}`, import.meta.url)).size > 0);
  }
  assert.equal(CHAPTERS.length, measured.length);
  assert.equal(PACKSHOT.lines.join(' '), 'Не будь мишенью. Будь «В окопе»');
  assert.deepEqual(SHOTS.at(-1), { start: PACKSHOT.start, kind: 'packshot' });
  assert.ok(DURATION - PACKSHOT.start - WIPE > 4.8);
  for (const [i, { start }] of SHOTS.entries()) {
    assert.ok(Math.abs(start * FPS - Math.round(start * FPS)) < 1e-8);
    assert.ok(Math.abs(start - Math.round(start * STORM_RIDERS.bpm / 60) * 60 / STORM_RIDERS.bpm) <= .5 / FPS);
    if (i) assert.ok(start - SHOTS[i - 1].start > 2.5);
  }
});

test('Mesh cards, cell wipe, packshot and cover render as distinct full-bleed portraits', () => {
  const film = createFilm(.5), size = [film.canvas.width, film.canvas.height];
  assert.deepEqual(size, [270, 480]);
  const imageHash = frame => {
    const rgba = frame.data();
    assert.equal(rgba[3], 255);
    assert.equal(rgba.at(-1), 255);
    return hash(rgba);
  };
  const cuts = SHOTS.map(({ start }) => imageHash(film.draw(start + 1)));
  assert.equal(new Set(cuts).size, SHOTS.length);
  const at = CHAPTERS[1].start, wipe = imageHash(film.draw(at + WIPE * .5));
  assert.notEqual(wipe, imageHash(film.draw(at)));
  assert.notEqual(wipe, imageHash(film.draw(at + WIPE + .01)));
  const cover = imageHash(film.drawCover());
  assert.ok(!cuts.includes(cover));
  assert.equal(imageHash(film.draw(DURATION)), imageHash(film.draw(DURATION + 1)));
  assert.equal(imageHash(film.drawCover()), cover);
});
