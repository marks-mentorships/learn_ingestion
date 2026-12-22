// size: 2000x900
// out: images/stage3/when_requests_fail/01_growing_waits.png
// Reader gets: after each failure the client waits twice as long, then it succeeds.
highlight(430,400,240,120); highlight(1010,400,480,120);   // the growing gaps
arrow([[80,460],[1000,458],[1930,460]]);text('time',1890,530,40,'middle',GREY);
[[300,'503'],[800,'503'],[1620,'200']].forEach(([x,s])=>{
  text('request',x,190,52);
  arrow([[x,220],[x+8,310],[x,420]],{strokeWidth:2.6});
  ell(x,460,26,26,{fill:INK,fillStyle:'solid'});
  rect(x-90,580,180,120);text(s,x,662,70);
});
text('wait 1 s',550,370,58);line(350,400,750,400,{strokeWidth:2.4});
text('wait 2 s',1210,370,58);line(850,400,1570,400,{strokeWidth:2.4});
text('server is busy',300,760,40,'middle',GREY);text('still busy',800,760,40,'middle',GREY);
text('here are the rows',1620,760,40,'middle',GREY);
signature();
