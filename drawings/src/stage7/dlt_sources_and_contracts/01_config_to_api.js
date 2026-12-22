// size: 2000x1150
// out: images/stage7/dlt_sources_and_contracts/01_config_to_api.png
// Reader gets: each part of the config describes one part of the request or of the answer.
text('your config',300,80,50); text('what goes over the wire',1330,80,50);
[['auth',150],['paginator',390],['data_selector',630],['incremental',870]].forEach(([t,y])=>{rect(80,y,440,150);text(t,300,y+92,52);});
rect(780,130,1160,320);
text('request',1900,180,36,'end',GREY);
highlight(815,222,800,56);
lines(['GET /v2/bookings?limit=100','Authorization: Bearer learn-key','&updated_since=2019-01-01T00:00:00Z','&cursor=MjAyMC0wMS0w...'],820,200,40,70);
rect(780,540,1160,500);
text('answer',1900,590,36,'end',GREY);
lines(['{','  "data": [','    {"id": 1, ...,','     "updated_at": "2019-12-30T..."},','    ...','  ],','  "next_cursor": "MjAyMC0wMS0w..."','}'],820,610,40,56);
arrow([[520,225],[650,235],[805,260]]);
arrow([[520,450],[660,440],[805,412]]);
arrow([[520,480],[680,780],[835,940]]);
arrow([[520,710],[660,690],[850,668]]);
arrow([[520,920],[680,870],[880,780]]);
text('(from incremental)',1530,340,36,'start',BLUE);
signature();
