// size: 2000x1050
// out: images/stage1/files_as_text/01_raw_then_staging.png
// Reader gets: raw keeps the text as typed; staging gives types and fixes 12,5.
const table=(x,title,cells,tag)=>{
  text(title,x+250,250,48);
  [['city','district','pct'],...cells].forEach((r,i)=>{const y=300+i*110;
    [[0,200],[200,170],[370,130]].forEach(([dx,w],j)=>{rect(x+dx,y,w,110,{strokeWidth:i?2.6:1.8,roughness:1});text(r[j],x+dx+w/2,y+70,i?44:36,'middle',i?INK:GREY);});});
  text(tag,x+250,720,36,'middle',GREY);
};
highlight(405,412,105,100);                     // the value that needs care
table(30,'listings.csv',[['Hanio','002','12,5']],'a hand-typed sheet (listing 2)');
table(720,'raw_listings',[['Hanio','002','12,5']],'all text, nothing fixed');
table(1410,'stg_listings',[['Hanio','002','12.50']],'pct is DECIMAL(5,2)');
arrow([[545,465],[625,440],[705,465]]); text('load',625,410,44);
arrow([[1235,465],[1315,440],[1395,465]],{stroke:BLUE}); text('cast',1315,410,44,'middle',BLUE);
text('district is still text: 002, not 2',1000,900,46);
signature();
