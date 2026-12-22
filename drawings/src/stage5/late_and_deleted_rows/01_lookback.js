// size: 2000x1050
// out: images/stage5/late_and_deleted_rows/01_lookback.png
// Reader gets: bookings 121 and 122 are behind the watermark, and a 3 hour lookback reaches them.
// 19:00 is x=200, one hour is 420
const X=(h,m)=>200+((h-19)*60+m)*7;
highlight(X(19,20),500,X(22,20)-X(19,20),130);
line(120,565,1900,565);
[19,20,21,22,23].forEach(h=>{line(X(h,0),550,X(h,0),580);text(h+':00',X(h,0),690,40,'middle',GREY);});
text('2020-01-11, updated_at',1000,760,44,'middle',GREY);
[[20,15,'121',300],[20,40,'122',170]].forEach(([h,m,id,y])=>{
  ell(X(h,m),565,30,30,{fill:INK,fillStyle:'solid'});
  line(X(h,m),545,X(h,m),y+75,{strokeWidth:2});
  text('booking '+id+', '+h+':'+m,X(h,m)+(id==='121'?-20:20),y,46,id==='121'?'end':'start');
  text('shows up on day 3',X(h,m)+(id==='121'?-20:20),y+50,36,id==='121'?'end':'start',GREY);
});
line(X(22,20),230,X(22,20),630,{stroke:BLUE,strokeWidth:4});
text('watermark 22:20',X(22,20),190,48);
line(X(19,20),810,X(22,20),810,{strokeWidth:2.4});
line(X(19,20),785,X(19,20),835);line(X(22,20),785,X(22,20),835);
text('lookback, 3 hours',(X(19,20)+X(22,20))/2,885,56);
text('from 19:20',X(19,20),940,40,'middle',GREY);
signature();
