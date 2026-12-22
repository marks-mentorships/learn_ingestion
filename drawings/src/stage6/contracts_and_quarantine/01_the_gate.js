// size: 2000x1000
// out: images/stage6/contracts_and_quarantine/01_the_gate.png
// Reader gets: 20 rows arrive, 17 load and 3 are set aside, each with a reason.
highlight(1270,590,650,280);                      // the three rows that were set aside
rect(60,350,400,240); text('20 new rows',260,440,52); text('571 to 590',260,505,40); text('day 4',260,555,36,'middle',GREY);
arrow([[475,470],[560,462],[645,470]]);
// the gate
line(680,250,680,720,{strokeWidth:5}); line(900,250,900,720,{strokeWidth:5}); line(660,255,920,250,{strokeWidth:5});
text('gate',790,210,60);
text('amount a',790,400,40); text('number?',790,450,40);
text('listing_id',790,560,40); text('filled?',790,610,40);
// good
arrow([[915,380],[1080,240],[1255,230]]);
text('17 good',1070,200,48);
cyl(1290,90,300,300); text('bookings',1440,260,48); text('17 rows',1440,320,38,'middle',GREY);
// bad
arrow([[915,600],[1080,730],[1255,730]],{stroke:BLUE,strokeWidth:4});
text('3 bad',1060,790,48);
rect(1290,520,600,360); text('quarantine',1590,575,52);
text('577  amount is not a number',1590,660,36); text('583  listing_id is empty',1590,730,36); text('588  amount is not a number',1590,800,36);
text('17 + 3 = 20',790,860,56);
signature();
