// size: 2000x1050
// out: images/stage4/full_or_incremental/01_two_trucks.png
// Reader gets: on day 2 a full load carries 540 rows, an incremental load only 68.
const truck=(x,y,load)=>{rect(x,y,480,230);rect(x+480,y+80,170,150);rect(x+515,y+100,100,60,{strokeWidth:2.4});
  [x+100,x+380,x+565].forEach(w=>ell(w,y+260,75,75,{fill:'#fff',fillStyle:'solid'}));
  text(load,x+240,y+135,80);};
highlight(955,615,370,120);
text('full load',90,120,60,'start');text('take every booking again',90,185,40,'start',GREY);
truck(700,100,'540 rows');
text('incremental load',90,560,60,'start');text('new or changed since last time',90,625,40,'start',GREY);
truck(900,560,'68 rows');
text('replaces the table',1650,200,44);
text('adds to the',1760,645,44);text('table',1760,700,44);
text('day 2: the source holds 540 bookings, 65 of them new or changed',90,975,42,'start');
signature();
