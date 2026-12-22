// size: 2000x900
// out: images/stage8/choosing_a_tool/01_control_and_cost.png
// Reader gets: four options on one scale, from most control and work to least work and most cost.
highlight(560,500,380,150);
arrow([[1000,430],[500,425],[90,430]]); arrow([[1000,430],[1500,435],[1910,430]]);
text('more control, more work',90,320,58,'start'); text('less work, more cost',1910,320,58,'end');
[250,750,1250,1750].forEach(x=>line(x,400,x,465,{strokeWidth:4}));
const items=[['your own','script'],['a library','(dlt)'],['a platform you','host (Airbyte)'],['a paid service','(Fivetran)']];
items.forEach((t,i)=>lines(t,250+i*500,550,52,70,'middle'));
text('this course: script, then dlt',500,760,48); arrow([[250,720],[230,680],[240,650]]); arrow([[750,720],[770,690],[755,650]]);
signature();
