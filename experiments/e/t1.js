stroke([[.5,6.35],[2.0,6.2],[3.3,6.3]],.6);
stroke(Array.from({length:30},(_,i)=>{const a=i/29*2.6;return [.75+.35*Math.cos(a*1.1+2.2)+i*.004,3.1+i*.045]}),1.0);
stroke([[2.75,3.0],[3.55,3.15],[2.95,3.75]],.7);
await shot('fresh');const s=stats();wait(1.2,1/20);await shot('melt');return s
