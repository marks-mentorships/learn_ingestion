// size: 2000x1180
// out: images/stage6/schema_drift/01_two_shapes.png
// Reader gets: between booking 570 and 571, nights got a new name and channel appeared.
highlight(1230,975,560,80);                       // the added field
text('booking 570',440,90,60); text('booking 571',1510,90,60);
text('old app',440,135,36,'middle',GREY); text('new app',1510,135,36,'middle',GREY);
rect(160,160,560,840); rect(1230,160,560,920);
const same=[['id','570','571'],['user_id','59','27'],['listing_id','9','7'],['status','paid','paid'],['amount','1680000','2950000'],
  ['contact','{...}','{...}'],['extras','[ ]','[...]'],['created_at','01-12 22:00','01-13 00:20'],['updated_at','01-12 22:00','01-13 00:20']];
same.forEach(([n,a,b],i)=>{const y=225+i*80;
  text(n,190,y,40,'start');text(a,690,y,36,'end',GREY);text(n,1260,y,40,'start');text(b,1760,y,36,'end',GREY);
  line(735,y-12,1215,y-12,{strokeWidth:1.6});});
text('nights',190,945,40,'start');text('4',690,945,36,'end',GREY);
text('night_count',1260,945,40,'start');text('5',1760,945,36,'end',GREY);
arrow([[735,933],[975,975],[1215,933]],{stroke:BLUE,strokeWidth:4});
text('renamed',880,1040,46,'middle',BLUE);
text('channel',1260,1030,40,'start');text('app',1760,1030,36,'end',GREY);
text('added',1190,1042,46,'end');
signature();
