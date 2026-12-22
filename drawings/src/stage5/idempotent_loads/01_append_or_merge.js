// size: 2000x1100
// out: images/stage5/idempotent_loads/01_append_or_merge.png
// Reader gets: loading booking 44 twice doubles it with append and keeps one row with merge.
const row=(x,y)=>{rect(x,y,640,100,{strokeWidth:2.6});text('44   paid   1240000',x+320,y+65,44);};
text('append',520,230,64);
highlight(195,480,660,120);
row(200,340);row(200,490);
text('run 1',130,405,38,'middle',GREY);text('run 2',130,555,38,'middle',GREY);
text('2 rows',520,720,60);
text('sum(amount) = 2480000',520,800,46);
line(1000,190,1000,900,{strokeWidth:2});
text('merge on id',1480,230,64);
row(1160,340);
arrow([[1480,600],[1520,540],[1485,462]],{stroke:BLUE});
text('run 2 finds id 44',1480,650,44);
text('1 row',1480,720,60);
text('sum(amount) = 1240000',1480,800,46);
text('appending the 500 rows of day 1 twice gives 1000',1000,985,44,'middle',GREY);
signature();
