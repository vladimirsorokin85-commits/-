import { createCanvas, GlobalFonts, loadImage } from '@napi-rs/canvas';
import { fileURLToPath } from 'node:url';
import { DURATION, MODEL, PACKSHOT, PHOTOS, SHOTS, SPECS, WIPE } from './story.mjs';

export const WIDTH = 540;
export const HEIGHT = 960;
const W=WIDTH, H=HEIGHT;
const PAPER='#e6ebeb', INK='#1f2d3b', NIGHT='#223348', STEEL='#c1d1d4';
const GREEN='#315d56', MINT='#a9cdbd', FOG='#c9c8cc';
const AMBER='#edc29b', COPPER='#985235';
const [brand, modelCode] = MODEL.split(' ');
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
  label(c,`${brand.toUpperCase()}  /  ТЕХНИЧЕСКИЙ ОБЗОР`);
  text(c,modelCode,39,278,148,INK);
  note(c,'Тепловизор, экран и питание',338,32,GREEN);
  panel(c,'open',[29,397-7*a,483,429],{zoom:1+.024*a,tone:MINT});
}
function modules(c,t){
  const a=ease(t/4);
  fill(c,STEEL);label(c,'В ОДНОМ КОРПУСЕ');
  text(c,'Коллиматор',39,235,92);
  text(c,'и тепловизор',39,322,90,GREEN);
  plate(c,-65,401,653,438,95,PAPER);
  panel(c,'open',[41+5*a,380-8*a,456,436],{zoom:1+.031*a,tone:GREEN});
}
function infrared(c,t){
  const a=ease(t/4.7);
  fill(c,NIGHT);label(c,'ТЕПЛОВИЗИОННЫЙ МОДУЛЬ',45,137,MINT);
  text(c,'Тепловое',39,225,105,PAPER);text(c,'излучение',39,321,94,AMBER);
  plate(c,-61,408,661,400,92,'#684e44');lines(c,781,'#edc29b5c',12-18*a);
  panel(c,'open',[43,387-5*a,455,363],{crop:[.312,.078,.280,.279],zoom:1+.056*a,tone:AMBER,mat:'#2c3033'});
  note(c,'Не усиление слабого света',829,32,PAPER);
}
function grid(c,x,y,w,h,columns,rows,tones,phase=0){
  const unitX=w/columns,unitY=h/rows;
  const gutter=Math.min(unitX,unitY)*.19;
  for(let j=0;j<rows;j++)for(let i=0;i<columns;i++){
    // Abstract pixel tiles, deliberately not a sample from the device.
    const sample=Math.sin((i+.51)*.65+(j+.8)*.84+phase);
    const tone=tones[sample>.37?2:sample>-.59?1:0];
    fill(c,tone,x+i*unitX,y+j*unitY,unitX-gutter,unitY-gutter);
  }
}
function specCard(c,y,heading,value,bg,ink,tones,columns,rows,phase){
  plate(c,33,y,474,195,25,bg);
  label(c,heading,55,y+43,ink);
  text(c,value,51,y+136,85,ink,{max:324});
  grid(c,390,y+79,83,62,columns,rows,tones,phase);
}
function pixels(c,t){
  const a=ease(t/3.56);
  fill(c,PAPER);label(c,'МАТРИЦА И ЭКРАН  /  ДАННЫЕ HOLOSUN');
  text(c,'Два разрешения',39,240,78);
  specCard(c,322-7*a,'ТЕПЛОВАЯ МАТРИЦА',SPECS.sensor,NIGHT,PAPER,['#625854','#ab6e50',AMBER],6,5,a*.45);
  specCard(c,554+6*a,'OLED-ЭКРАН',SPECS.display,GREEN,PAPER,['#234840','#66948a',MINT],12,9,.7+a*.45);
  note(c,'Матрица снимает, экран показывает',833,29);
}
function sensor(c,t){
  const a=ease(t/3.6);
  fill(c,PAPER);label(c,'01  /  ТЕПЛОВАЯ МАТРИЦА');
  text(c,SPECS.sensor,39,268,120,COPPER);
  note(c,'Пиксели исходного изображения',335,33);
  plate(c,-60,405,655,406,94,'#e1c5b0');lines(c,764,'#a47a6155',a*-14);
  panel(c,'open',[43,393-8*a,453,378],{crop:[.315,.095,.251,.250],zoom:1+.045*a,tone:COPPER,mat:'#30363a'});
  label(c,'НА ФОТО — ОБЪЕКТИВ',45,834,INK);
}
function display(c,t){
  const a=ease(t/3.9);
  fill(c,NIGHT);label(c,'02  /  OLED-ЭКРАН',45,137,MINT);
  text(c,SPECS.display,39,266,113,PAPER);
  note(c,'Пиксели дисплея',336,38,MINT);
  plate(c,31,400,478,338,40,'#435f65');
  plate(c,43,412,454,314,31,'#171f2e');
  grid(c,70,434,407,274,19,13,['#324955','#648e83','#bad2c2'],a*.69);
  label(c,'УСЛОВНАЯ СХЕМА ПИКСЕЛЕЙ',45,829,MINT);
}
function refresh(c,t){
  const a=ease(t/4.32);
  fill(c,MINT); label(c,'ТЕПЛОВОЕ ИЗОБРАЖЕНИЕ');
  text(c,`до ${SPECS.thermalFps}`,39,293,160,INK);
  note(c,'Кадров в секунду',360,42,GREEN);
  const colors=['#638b82','#527a73','#3b615b','#24394a'];
  for(let i=0;i<4;i++){
    const x=40+i*(55+5*a),y=466+i*(34-2*a);
    plate(c,x,y,272,174,29,colors[i]);
    if(i===3)grid(c,x+31,y+32,209,113,13,7,['#334c58','#63837d','#a6cdb6'],a*.81);
  }
  label(c,'ЧАСТОТА ОБНОВЛЕНИЯ  /  ДАННЫЕ HOLOSUN',45,838,INK);
}
function record(c,t){
  const a=ease(t/2.18);
  fill(c,INK);label(c,'ВСТРОЕННАЯ ФУНКЦИЯ',45,138,MINT);
  text(c,'Видеозапись',38,246,106,PAPER);
  note(c,'Сохранение видео в приборе',325,34,PAPER);
  lines(c,769,'#9abbad70',-18*a);
  panel(c,'open',[35,388-8*a,469,404],{zoom:1+.028*a,tone:MINT,corner:27});
}
function cells(c,t){
  const a=ease(t/2.14);
  fill(c,PAPER);label(c,'ПИТАНИЕ');
  text(c,SPECS.cells,37,279,129,GREEN);
  plate(c,-50,399,653,447,92,STEEL);
  for(const [i,x] of [94,286].entries()){
    const y=466+8*(i?1-a:a);
    plate(c,x+8,y+10,143,267,25,'#92a6a2');
    plate(c,x+40,y-17,63,55,9,INK);
    plate(c,x,y,143,267,25,i?GREEN:INK);
    fill(c,i?'#a9cdbd':'#819e9a',x+25,y+61,93,7);
    fill(c,i?'#a9cdbd':'#819e9a',x+25,y+78,93,7);
  }
  note(c,'Два аккумулятора',827,35);
}
function runtimeRow(c,y,heading,hours,colors,reveal){
  const [bg,ink,track,bar]=colors;
  plate(c,34,y,472,198,26,bg);
  label(c,heading,54,y+44,ink);
  text(c,`до ${hours} ч`,51,y+136,95,ink);
  fill(c,track,54,y+163,424,6);
  fill(c,bar,54,y+163,424*hours/SPECS.observationHours*reveal,6);
}
function runtime(c,t){
  const a=ease((t+.35)/.92);
  fill(c,PAPER);label(c,'ПО ДАННЫМ HOLOSUN');
  text(c,'Автономность',37,244,99,INK);
  runtimeRow(c,319,'РЕЖИМ НАБЛЮДЕНИЯ',SPECS.observationHours,[NIGHT,PAPER,'#49636e',MINT],a);
  runtimeRow(c,550,'ПОЛНЫЙ НАБОР ФУНКЦИЙ',SPECS.fullFunctionHours,[STEEL,GREEN,'#a0bab8',GREEN],a);
  note(c,'Время зависит от режима работы',829,30);
}
function shell(c,t){
  const a=ease(t/3.64);
  fill(c,NIGHT);label(c,'МАТЕРИАЛ КОРПУСА',45,137,MINT);
  text(c,SPECS.alloy,39,268,129,PAPER);
  note(c,'Анодированный алюминий',335,34,MINT);
  panel(c,'side',[33,393-8*a,476,397],{crop:[.014,.004,.972,.707],zoom:1+.043*a,tone:'#58847e'});
}
function finishView(c,t){
  const a=ease(t/3.0);
  fill(c,STEEL);label(c,'ДЕТАЛЬ КОРПУСА');
  text(c,'Матовая',39,224,111);text(c,'поверхность',40,320,87,GREEN);
  plate(c,-61,426,648,377,96,PAPER);
  panel(c,'side',[35,435-7*a,469,252],{crop:[.235,.417,.533,.288],zoom:1+.031*a,tone:GREEN,mat:'#34363b'});
  panel(c,'mark',[335,640-4*a,156,124],{tone:GREEN,mat:'#434348',corner:13});
}
function seal(c,t){
  const a=ease(t/4.61);
  fill(c,PAPER);label(c,'ЗАЯВЛЕННЫЙ КЛАСС ЗАЩИТЫ');
  text(c,SPECS.ingress,39,286,159,GREEN);
  note(c,'От пыли и воды',358,42);
  plate(c,-69,439,659,412,96,STEEL);
  panel(c,'closed',[62-5*a,414-8*a,424,411],{zoom:1+.032*a,tone:GREEN});
}
function packshot(c,t){
  const a=ease(t/4.2);
  fill(c,INK);plate(c,-65,409,667,445,103,'#37534f');lines(c,768,'#9dc0b480',8-11*a);
  label(c,PACKSHOT.title.toUpperCase(),45,137,MINT);
  text(c,PACKSHOT.lines[0],42,226,61,PAPER);
  text(c,PACKSHOT.lines[1],40,313,78,MINT);
  panel(c,'open',[38-3*a,392-8*a,464+6*a,432+12*a],{zoom:1+.016*a,tone:MINT});
}
const scenes={hero,modules,infrared,pixels,sensor,display,refresh,record,cells,runtime,shell,finish:finishView,seal,packshot};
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
