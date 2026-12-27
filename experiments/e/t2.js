for(let i=0;i<4;i++)stroke([[.4,1.2+i%3*.12],[2,1.5-i%2*.3],[3.5,1.25+i%4*.1]].slice()[i%2?'reverse':'slice'](),.35);
for(let i=0;i<3;i++)stroke([[.8,7.25+i*.08],[2,7.5-i%2*.2],[3.2,7.3+i*.05]].slice()[i%2?'reverse':'slice'](),.35);
const c=[];for(let i=0;i<60;i++)c.push([3.25+Math.cos(i*.4)*.2*(1+.1*Math.sin(i*.4)),3.4+Math.sin(i*.4)*.2]);stroke(c,1.5);
await shot('rub');await keep('r');return stats()
