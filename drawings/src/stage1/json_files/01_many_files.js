// size: 2000x1050
// out: images/stage1/json_files/01_many_files.png
// Reader gets: three daily files become one table, and every row remembers its file.
highlight(1225,290,330,610);
[['payments_2020-01-10.jsonl','39 rows',190],['payments_2020-01-11.jsonl','44 rows',430],['payments_2020-01-12.jsonl','36 rows',670]].forEach(([f,n,y])=>{
  rect(50,y,600,150);text(f,350,y+68,38);text(n,350,y+120,34,'middle',GREY);});
arrow([[660,265],[745,340],[825,447]]);
arrow([[660,505],[745,560],[825,643]]);
arrow([[660,745],[745,780],[825,839]]);
text('raw_payments: 119 rows',1400,240,52);
const cols=[[840,380,'payment_id'],[1220,340,'source_file'],[1560,400,'loaded_at']];
const rows=[['payment_id','source_file','loaded_at'],['pay_0001','...01-10.jsonl','time of load'],['...','...',"..."],['pay_0040','...01-11.jsonl','time of load'],['...','...','...'],['pay_0119','...01-12.jsonl','time of load']];
rows.forEach((r,i)=>cols.forEach(([x,w],j)=>{const y=300+i*98;rect(x,y,w,98,{strokeWidth:i?2.4:3,roughness:0.9});text(r[j],x+w/2,y+62,i?36:40);}));
signature();
