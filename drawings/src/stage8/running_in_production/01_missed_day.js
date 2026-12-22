// size: 2000x1000
// out: images/stage8/running_in_production/01_missed_day.png
// Reader gets: a failed day is picked up by the next run, because the watermark did not move.
highlight(865,340,230,170);
text('a scheduler starts one run a day',1300,200,50);
['mon','tue','wed','thu','fri','sat','sun'].forEach((d,i)=>{
  const x=70+i*270; rect(x,340,200,170); text(d,x+100,410,58);
  text(d==='wed'?'failed':'ok',x+100,480,52);
});
ell(710,425,260,240,{stroke:BLUE,strokeWidth:4});
arrow([[440,540],[680,700],[940,545]]);
text('thu reads the watermark tue saved',690,765,50);
text('and loads wed + thu',690,835,50);
text('watermark stays',400,175,46); text('at tue',400,235,46);
arrow([[540,195],[640,220],[690,300]]);
signature();
