// size: 2000x1200
// out: images/stage2/pagination/01_shift_and_cursor.png
// Reader gets: a new row shifts page numbers so a row repeats; a cursor continues after the last row you got.
const box=(x,y,s,w=150)=>{rect(x,y,w,100,{strokeWidth:2.8});text(s,x+w/2,y+65,48);};
const dots=(x,y)=>text('...',x,y+65,48);
highlight(685,345,180,135);                              // the repeated booking
text('page numbers',60,70,56,'start');
text('page 1',250,180,46,'end');
box(280,110,'500');box(440,110,'499');dots(645,110);box(700,110,'451');
text('newest first',920,180,38,'start',GREY);
text('501 arrives, all rows shift by one',920,305,44,'start');
text('page 2',600,430,46,'end');
box(700,360,'451');box(860,360,'450');dots(1070,360);box(1130,360,'402');
arrow([[775,350],[755,295],[775,235]],{stroke:BLUE});
text('451 again',735,305,48,'end');
line(60,540,1940,536,{strokeWidth:1.8});
text('cursor',60,630,56,'start');
text('page 1',250,775,46,'end');
box(280,705,'1');box(440,705,'2');dots(650,705);box(730,705,'49');box(890,705,'51');
text('oldest change first',1100,775,38,'start',GREY);
text('next_cursor: "after booking 51"',965,925,48,'middle');
arrow([[965,810],[975,840],[965,870]],{strokeWidth:2.6});
text('page 2',250,1070,46,'end');
box(280,1000,'52');box(440,1000,'53');dots(650,1000);box(730,1000,'101');
arrow([[960,950],[940,1030],[900,1050]],{strokeWidth:2.6});
text('rows added later land at the end',1000,1070,44,'start');
signature();
