// size: 2000x900
// out: images/stage3/when_requests_fail/01_growing_waits.png
// Reader gets: after each failure the client waits twice as long, then it succeeds.
highlight(300,430,450,60); highlight(750,430,900,60);   // the growing gaps, drawn to scale
arrow([[80,460],[1000,458],[1930,460]]);text('time',1890,530,40,'middle',GREY);
[[300,'503'],[750,'503'],[1650,'200']].forEach(([x,s])=>{
  text('request',x,190,52);
  arrow([[x,220],[x+8,310],[x,420]],{strokeWidth:2.6});
  ell(x,460,26,26,{fill:INK,fillStyle:'solid'});
  rect(x-90,580,180,120);text(s,x,662,70);
});
text('wait 1 s',525,390,58);text('wait 2 s',1200,390,58);
text('server is busy',300,760,40,'middle',GREY);text('still busy',750,760,40,'middle',GREY);
text('here are the rows',1650,760,40,'middle',GREY);
signature();
