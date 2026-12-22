// size: 2000x1050
// out: images/stage0/what_is_ingestion/01_extract_and_load.png
// Reader gets: ingestion is the two steps in the middle, extract and load; modeling and charts come after.
highlight(560,395,640,170);                       // the two steps this course is about
// sources
text('sources',290,110,56);
cyl(90,170,170,170);text("Tuan's",175,240,34);text('app db',175,282,34);
rect(330,190,190,130);text('booking',425,245,40);text('API',425,295,40);
arrow([[265,262],[295,250],[325,256]],{strokeWidth:2.6});
rect(90,420,430,130);text('listings.csv',305,480,44);text('12 rows, typed by hand',305,526,34,'middle',GREY);
rect(90,630,430,130);text('payments_2020-01-10.jsonl',305,690,34);text('39 rows, one file per day',305,736,34,'middle',GREY);
// extract, script, load
arrow([[530,265],[600,310],[650,400]],{strokeWidth:2.6});
arrow([[530,485],[575,476],[618,482]],{strokeWidth:2.6});
arrow([[530,690],[600,650],[650,560]],{strokeWidth:2.6});
text('extract',745,460,64);text('get a copy',745,515,38,'middle',GREY);
arrow([[860,480],[915,470],[970,480]]);
text('load',1080,460,64);text('put it in',1080,515,38,'middle',GREY);
arrow([[1170,480],[1225,470],[1275,480]]);
// warehouse
text('warehouse (DuckDB)',1455,110,52);
cyl(1290,150,330,640);
rect(1325,290,260,110,{strokeWidth:2.6});text('raw_bookings',1455,340,38);text('500 rows',1455,382,34,'middle',GREY);
rect(1325,570,260,110,{strokeWidth:2.6});text('stg_bookings',1455,637,38);
arrow([[1530,405],[1542,485],[1530,562]],{strokeWidth:2.6});text('transform',1515,498,34,'end');
// chart
arrow([[1625,625],[1665,605],[1700,615]],{strokeWidth:2.6});
line(1720,470,1720,700);line(1720,700,1940,700);
[[1740,90],[1790,130],[1840,110],[1890,180]].forEach(([x,h])=>rect(x,700-h,34,h,{strokeWidth:2.4}));
text("Linh's chart",1830,765,40);
// scope
line(95,850,1230,846,{strokeWidth:1.8});text('ingestion: this course',660,915,46);
line(1300,850,1940,846,{strokeWidth:1.8});text('modeling and dashboards: later',1600,915,42,'middle',GREY);
signature();
