// size: 2000x1000
// out: images/stage5/idempotent_loads/01_append_or_merge.png
// Reader gets: loading 44 payments twice gives 88 rows with append and stays 44 with merge.
const box=(x,y,s)=>{rect(x,y,500,100,{strokeWidth:2.6});text(s,x+250,y+65,46);};
text('payments_2020-01-11.jsonl, loaded two times',1000,900,44,'middle',GREY);
text('append',520,230,64);
highlight(255,480,530,120);
box(270,340,'44 rows');box(270,490,'88 rows');
text('run 1',200,405,38,'middle',GREY);text('run 2',200,555,38,'middle',GREY);
text('sum(amount) = 155320000',520,720,46);
line(1000,190,1000,820,{strokeWidth:2});
text('merge on payment_id',1480,230,64);
box(1230,340,'44 rows');box(1230,490,'44 rows');
arrow([[1760,540],[1830,470],[1755,390]],{stroke:BLUE});
text('same ids',1850,575,38);
text('sum(amount) = 77660000',1480,720,46);
signature();
