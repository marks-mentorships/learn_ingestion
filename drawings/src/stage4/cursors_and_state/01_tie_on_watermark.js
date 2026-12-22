// size: 2000x1100
// out: images/stage4/cursors_and_state/01_tie_on_watermark.png
// Reader gets: 501 has the same updated_at as the watermark, so ">" loses it and ">=" gets it.
highlight(660,75,680,80);
line(80,560,1920,556);text('updated_at',1890,520,40,'end',GREY);
line(1000,560,1000,610,{strokeWidth:2.6});
text('watermark = 23:59:30',1000,130,56);
line(330,540,330,580);text('23:59:00',330,625,40);
line(1620,540,1620,580);text('00:10:00',1620,625,40);
[[500,515],[499,435],[498,355]].forEach(([n,y])=>{ell(1000,y,112,74);text(''+n,1000,y+12,34);});
ell(1000,245,104,104,{stroke:BLUE,strokeWidth:4});text('501',1000,258,40);
text('same second, but it shows up',1085,235,40,'start');text('only after run 1',1085,285,40,'start');
text('run 1 got 498, 499, 500',930,450,40,'end',GREY);
ell(1620,500,116,80);text('502',1620,512,36);
// > starts after the mark
arrow([[1045,690],[1400,740],[1800,700]]);
line(1000,665,1000,720,{strokeWidth:2.4});
text('updated_at > watermark',1440,800,46);text('502, 503, ...  501 is lost',1440,860,46);
// >= starts on the mark
arrow([[1000,885],[1400,945],[1800,890]]);
line(1000,860,1000,912,{strokeWidth:2.4});
text('updated_at >= watermark',1000,1000,46);text('498, 499, 500 again, 501, 502, ...',1000,1055,40);
signature();
