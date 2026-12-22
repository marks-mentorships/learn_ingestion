// size: 2000x1100
// out: images/stage2/http_requests/01_request_and_answer.png
// Reader gets: you send a request with a path, parameters and a key; you read the status code first, then the rows.
highlight(720,640,230,90);                        // the status code of the answer
person(230,900,{pose:'point',look:1,mood:'happy',s:0.85,to:[470,420]});
text('An (Python)',230,985,50);
rect(1600,330,320,480);text('booking',1760,540,56);text('API',1760,610,56);
text('request',1055,100,56);
lines(['GET /v2/bookings?limit=1','Authorization: Bearer learn-key'],640,200,48,80);
arrow([[520,390],[1050,355],[1575,390]]);
text('method and path, parameters after ?, key in a header',1055,450,38,'middle',GREY);
arrow([[1575,790],[1050,830],[520,790]]);
text('200 OK',835,705,60);
ell(835,685,300,130,{stroke:BLUE,strokeWidth:3});
text('{"data": [{"id": 1, ...}], ...}',1035,705,42,'start');
text('answer',1055,935,56);
text('status code first, then the body',1055,995,38,'middle',GREY);
signature();
