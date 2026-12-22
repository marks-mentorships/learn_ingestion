// size: 2000x1100
// out: images/stage7/dlt_cursors/01_the_loop.png
// Reader gets: of the four steps of an incremental load, dlt does three and you write the fetch.
const box=(x,y,t,s)=>{rect(x-30,y,620,210);text(t,x+280,y+90,56);text(s,x+280,y+160,36,'middle',GREY);};
[[130,120],[1310,720],[130,720]].forEach(([x,y])=>highlight(x-10,y+20,580,170));
box(130,120,'read state','last_value = 2020-01-10T23:59:30Z');
box(1310,120,'fetch','updated_since = last_value');
box(1310,720,'load','merge on id: 540 rows');
box(130,720,'save state','last_value = 2020-01-11T22:20:00Z');
arrow([[740,215],[1000,180],[1260,215]]);
arrow([[1600,350],[1640,520],[1600,700]]);
arrow([[1260,835],[1000,870],[740,835]]);
arrow([[400,700],[360,520],[400,350]]);
text('next run',300,540,44,'end',GREY);
text('violet: dlt does it',1000,500,52);
text('fetch: you write it',1000,600,52,'middle',BLUE);
arrow([[1225,575],[1330,490],[1420,355]],{stroke:BLUE});
signature();
