// size: 2000x1100
// out: images/stage3/polite_clients/01_retry_loop.png
// Reader gets: send, check, wait and send again, with only two ways out of the loop.
highlight(610,800,340,130);                       // the wait is what makes a client polite
rect(620,130,320,140);text('send',780,220,64);
rect(1000,470,320,140);text('check',1160,560,64);
rect(620,800,320,140);text('wait',780,890,64);
arrow([[945,210],[1120,290],[1165,460]]);
arrow([[1160,620],[1110,790],[950,870]],{stroke:BLUE});
text('503 or 429,',1180,800,42,'start');text('tries left',1180,850,42,'start');
arrow([[610,860],[420,540],[610,210]]);text('try again',410,550,48,'end');
arrow([[1180,465],[1280,330],[1450,250]]);
rect(1460,150,450,190);text('200:',1685,225,52);text('return the body',1685,295,52);
arrow([[1325,540],[1420,525],[1520,590]]);
rect(1460,600,450,260);text('last try, or 400:',1685,690,48);text('raise the error',1685,775,52);
signature();
