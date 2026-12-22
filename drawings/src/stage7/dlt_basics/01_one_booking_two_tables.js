// size: 2000x1050
// out: images/stage7/dlt_basics/01_one_booking_two_tables.png
// Reader gets: dlt splits one nested booking into two tables, joined by two keys.
text('one booking from the API',380,110,48);
rect(60,150,640,720);
lines(['{','  "id": 5,','  "amount": 530000,','  "contact": {','    "country": "FR",','    "language": "fr"','  },','  "extras": [','    {"code": "motorbike",','     "price": 150000}','  ]','}'],100,210,40,56);
arrow([[720,470],[800,440],[880,400]]);
const table=(x,y,title,cols)=>{text(title,x,y-30,48,'start');let cx=x;cols.forEach(([h,v,w,key])=>{if(key)highlight(cx+5,y+5,w-10,170);rect(cx,y,w,90,{roughness:0.9});rect(cx,y+90,w,90,{roughness:0.9,strokeWidth:2.4});text(h,cx+w/2,y+57,34);text(v,cx+w/2,y+148,36);cx+=w;});};
table(900,230,'raw.bookings',[['id','5',110],['amount','530000',200],['contact__country','FR',340],['_dlt_id','81Ap...',380,true]]);
table(900,650,'raw.bookings__extras',[['code','motorbike',230],['price','150000',200],['_dlt_parent_id','81Ap...',600,true]]);
arrow([[1740,420],[1730,540],[1650,645]],{stroke:BLUE});
text('same value',1490,555,44,'middle',BLUE);
signature();
