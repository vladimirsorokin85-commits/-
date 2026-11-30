import { createCanvas, GlobalFonts, loadImage } from '@napi-rs/canvas';
import { fileURLToPath } from 'node:url';
import { DURATION, PACKSHOT, PHOTOS, SHOTS, WIPE } from './story.mjs';

export const WIDTH = 540;
export const HEIGHT = 960;
const W=WIDTH, H=HEIGHT;
const PAPER='#e6ebeb', INK='#1f2d3b', NIGHT='#223348', STEEL='#c1d1d4';
const GREEN='#315d56', MINT='#a9cdbd', FOG='#c9c8cc';
const photos=Object.fromEntries(await Promise.all(PHOTOS.map(async key=>[
  key,await loadImage(fileURLToPath(new URL(`./assets/${key}.jpg`,import.meta.url))),
])));
for(const weight of ['Black','Medium']){
  const path=fileURLToPath(new URL(`../../fonts/Roboto-${weight}.woff`,import.meta.url));
  if(!GlobalFonts.registerFromPath(path,`Drs${weight}`))throw new Error(`Не загружен шрифт ${weight}`);
}
const clamp=(n,min,max)=>Math.min(Math.max(n,min),max);
const ease=x=>{const u=clamp(x,0,1);return u*u*(3-2*u);};
function fill(c,color,x=0,y=0,w=W,h=H){c.fillStyle=color;c.fillRect(x,y,w,h);}
function text(c,value,x,y,px,color=INK,{max=455,face='Black'}={}){
  c.save();c.translate(x,y);c.font=`${px}px Drs${face}`;c.textBaseline='alphabetic';
  c.scale(Math.min(1,max/c.measureText(value).width),1);
  c.fillStyle=color;c.fillText(value,0,0);c.restore();
}
function label(c,str,x=45,y=137,color=GREEN){
  c.font='17px DrsMedium';c.textBaseline='alphabetic';c.fillStyle=color;
  for(const ch of str){c.fillText(ch,x,y);x+=c.measureText(ch).width+1.63;}
}
function note(c,value,y,px=34,color=INK){text(c,value,45,y,px,color,{face:'Medium'});}
function trace(c,points,color,width=2){
  c.beginPath();points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));
  c.strokeStyle=color;c.lineWidth=width;c.stroke();
}
function bevel(c,x,y,w,h,k){
  c.beginPath();c.moveTo(x+k,y);c.lineTo(x+w,y);c.lineTo(x+w,y+h-k);
  c.lineTo(x+w-k,y+h);c.lineTo(x,y+h);c.lineTo(x,y+k);c.closePath();
}
function plate(c,x,y,w,h,k,color){bevel(c,x,y,w,h,k);c.fillStyle=color;c.fill();}
function lines(c,y,color,phase=0){
  for(let i=0;i<4;i++)trace(c,[[0,y+i*18+phase],[132,y+i*18+phase],
    [269,y-137+i*18+phase],[540,y-137+i*18+phase]],color,1.5);
}
function photo(c,name,[x,y,w,h],[u,v,a,b]=[0,0,1,1],zoom=1){
  const im=photos[name];let sx=u*im.width,sy=v*im.height,sw=a*im.width,sh=b*im.height;
  const cropW=sw/zoom,cropH=sh/zoom;
  sx+=(sw-cropW)/2;sy+=(sh-cropH)/2;sw=cropW;sh=cropH;
  const s=Math.min(w/sw,h/sh);
  c.drawImage(im,sx,sy,sw,sh,x+(w-sw*s)/2,y+(h-sh*s)/2,sw*s,sh*s);
}
function panel(c,name,[x,y,w,h],{crop,zoom=1,tone=STEEL,mat=FOG,corner=24}={}){
  plate(c,x+7,y+8,w,h,corner,tone);
  c.save();bevel(c,x,y,w,h,corner);c.clip();fill(c,mat,x,y,w,h);photo(c,name,[x,y,w,h],crop,zoom);c.restore();
  bevel(c,x,y,w,h,corner);c.strokeStyle=INK;c.lineWidth=1.5;c.stroke();
}
function texture(){
  const tile=createCanvas(169,181),g=tile.getContext('2d'),b=g.createImageData(tile.width,tile.height);
  let seed=1829;
  for(let i=0;i<b.data.length;i+=4){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;const n=seed>>>24,lit=n>119;
    b.data[i]=lit?245:19;b.data[i+1]=lit?251:34;b.data[i+2]=lit?246:46;b.data[i+3]=n%11+(n<10?10:0);
  }
  g.putImageData(b,0,0);return tile;
}
const grain=texture();

function hero(c,t,cover=false){
  const a=cover ? .66 : ease(t/4.0);
  fill(c,PAPER);plate(c,-60,365,655,491,96,STEEL);lines(c,663,'#66848260',25-20*a);
  label(c,'HOLOSUN  /  ФОТООБЗОР');
  text(c,'DRS-TH',39,278,148,INK);
  note(c,'Внешний вид',341,39,GREEN);
  panel(c,'open',[29,397-7*a,483,429],{zoom:1+.024*a,tone:MINT});
}
function body(c,t){
  const a=ease(t/5.7);
  fill(c,NIGHT);lines(c,819,'#abcabd47',-29*a);
  label(c,'БОКОВОЙ РАКУРС',45,137,MINT);
  text(c,'Корпус',39,253,121,PAPER);
  note(c,'Матовая поверхность',314,34,PAPER);
  panel(c,'side',[28+6*a,372-7*a,470,413],{zoom:1+.056*a,tone:'#58847e'});
  label(c,'ВЫРАЖЕННЫЕ ГРАНИ',45,838,MINT);
}
function logo(c,t){
  const a=ease(t/1.6);
  fill(c,PAPER);label(c,'ДЕТАЛЬ КОРПУСА');
  text(c,'Логотип',39,251,112,INK);
  note(c,'Рельефная надпись',316,36,GREEN);
  plate(c,-61,424,643,360,86,MINT);
  panel(c,'side',[31,463-6*a,474,257],{crop:[.235,.417,.533,.301],zoom:1+.036*a,tone:GREEN,mat:'#34363b'});
}
function mark(c,t){
  const a=ease(t/1.9);
  fill(c,INK);label(c,'НАЗВАНИЕ МОДЕЛИ',45,137,MINT);
  text(c,'Маркировка',39,245,92,PAPER);
  lines(c,766,'#abcabd57',-12*a);
  panel(c,'mark',[41,377-7*a,451,360],{zoom:1+.027*a,tone:'#69978a',mat:'#434348'});
}
function closed(c,t){
  const a=ease(t/4.2);
  fill(c,STEEL);label(c,'ПЕРЕДНИЙ РАКУРС  /  01');
  text(c,'Крышки',39,226,116);text(c,'закрыты',40,321,108,GREEN);
  plate(c,-74,392,673,467,106,PAPER);
  panel(c,'closed',[62-4*a,363-7*a,420,464],{zoom:1+.029*a,tone:GREEN});
}
function open(c,t){
  const a=ease(t/4.35);
  fill(c,PAPER);label(c,'ПЕРЕДНИЙ РАКУРС  /  02');
  text(c,'Крышки',39,226,116);text(c,'открыты',40,321,108,GREEN);
  plate(c,-55,406,649,439,97,MINT);
  panel(c,'open',[22+5*a,379-8*a,486,443],{zoom:1+.026*a,tone:GREEN});
}
function glass(c,t){
  const a=ease(t/3.55);
  fill(c,NIGHT);label(c,'КРУПНЫЙ ПЛАН',45,137,MINT);
  text(c,'Стекло',39,251,128,PAPER);
  note(c,'Цветные блики',314,40,MINT);
  plate(c,-50,384,666,456,96,'#496962');
  panel(c,'open',[33,399-9*a,471,411],{crop:[.213,.337,.355,.363],zoom:1+.049*a,tone:MINT,mat:'#262c2e'});
}
function reflections(c,t){
  const a=ease(t/3.52);
  fill(c,PAPER);label(c,'КРУПНЫЙ ПЛАН');
  text(c,'Отражения',39,246,101);
  note(c,'На поверхности стекла',313,36,GREEN);
  lines(c,772,'#6f978d85',-17*a);
  panel(c,'open',[48,390-7*a,444,413],{crop:[.321,.081,.252,.271],zoom:1+.052*a,tone:STEEL,mat:'#383d40'});
}
function overview(c,t){
  const a=ease(t/2.48);
  fill(c,STEEL);label(c,'ФОТОГРАФИИ ПРИБОРА');
  text(c,'Два ракурса',39,246,82);
  panel(c,'closed',[32,349-6*a,226,279],{tone:GREEN,corner:16});
  panel(c,'open',[239,478-9*a,263,260],{tone:GREEN,corner:16});
  note(c,'Кейс на фото не показан',833,31);
}
function packshot(c,t){
  const a=ease(t/4.0);
  fill(c,INK);plate(c,-65,393,667,455,103,'#37534f');lines(c,758,'#9dc0b480',8-11*a);
  label(c,PACKSHOT.title.split(' ')[0].toUpperCase(),45,137,MINT);
  text(c,'DRS-TH',38,274,149,PAPER);
  label(c,PACKSHOT.caption,46,337,MINT);
  panel(c,'closed',[66-5*a,377-6*a,408+7*a,449],{zoom:1+.027*a,tone:MINT});
}
const scenes={hero,body,logo,mark,closed,open,glass,reflections,overview,packshot};
const paint=(c,{kind,start},time)=>scenes[kind](c,Math.max(0,time-start));
function transition(c,t,draw){
  if(t<=0)return;
  // Step the edge like the photographed bevel, without animating any mechanical part.
  const x=-220+(W+455)*ease(t/WIPE);
  const edge=[[x-112,0],[x-25,195],[x-25,308],[x+43,456],[x+43,690],[x+133,H]];
  c.save();c.beginPath();c.moveTo(-55,0);edge.forEach(pt=>c.lineTo(...pt));c.lineTo(-55,H);c.closePath();
  c.clip();draw();c.restore();trace(c,edge,MINT,5);
}
export function createFilm(scale=1){
  const canvas=createCanvas(Math.round(W*scale),Math.round(H*scale)),ctx=canvas.getContext('2d');
  ctx.scale(canvas.width/W,canvas.height/H);ctx.imageSmoothingQuality='high';
  const pattern=ctx.createPattern(grain,'repeat');const finish=()=>{fill(ctx,pattern);return canvas;};
  function draw(seconds){
    const time=clamp(seconds,0,DURATION),index=SHOTS.findLastIndex(({start})=>time>=start);
    const shot=SHOTS[index],local=time-shot.start;
    if(index&&local<WIPE){paint(ctx,SHOTS[index-1],shot.start);transition(ctx,local,()=>paint(ctx,shot,time));}
    else paint(ctx,shot,time);
    return finish();
  }
  function drawCover(){hero(ctx,2.0,true);return finish();}
  return {canvas,draw,drawCover};
}
