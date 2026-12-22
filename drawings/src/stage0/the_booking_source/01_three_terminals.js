// size: 2000x1050
// out: images/stage0/the_booking_source/01_three_terminals.png
// Reader gets: the API runs in one terminal, you ask it from another, and your tables live in one file.
const w=600, x1=50, x2=700, x3=1350, y=170, h=400;
highlight(x2+35,265,520,75);                        // the program that has to keep running
[[x1,'course'],[x2,'API'],[x3,'your commands']].forEach(([x,name],i)=>{
  text((i+1)+'. '+name,x+w/2,120,56);
  frame(x,y,w,h,'terminal');
});
lines(['$ ingestion-learn','l  lesson','v  check','n  next'],x1+40,320,40,62);
lines(['$ python -m source.api','Booking API, day 1','port 8765','leave it running'],x2+50,320,40,62);
lines(['$ curl -s','  127.0.0.1:8765/health','{"status": "ok", ...}','$ python -m source.warehouse','  "SHOW TABLES"'],x3+30,310,36,58);
// ask the API
arrow([[1345,590],[1185,680],[1030,590]],{stroke:BLUE});
text('HTTP request',1190,740,44,'middle',BLUE);
// read the warehouse file
arrow([[1660,590],[1690,660],[1665,730]]);
text('SQL',1735,670,44,'start');
cyl(1500,750,320,200);
text('work/warehouse.duckdb',1480,880,44,'end');
text('made by your first load',1480,935,34,'end',GREY);
signature();
