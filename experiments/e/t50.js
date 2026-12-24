const c=(x,y,r,n,s)=>stroke(Array.from({length:n*24},(_,i)=>[x+Math.cos(i*.262)*r*(1+.1*Math.sin(i*.4)),y+Math.sin(i*.262)*r*(1+.1*Math.cos(i*.31))]),s);
c(3.0,3.4,.25,7,4);
for(let i=0;i<8;i++)stroke([[.4,1.2+i%3*.12],[2,1.5-i%2*.3],[3.5,1.25+i%4*.1]].slice()[i%2?'reverse':'slice'](),.35);
for(let i=0;i<5;i++)stroke([[.35,4.75],[.9,5.4],[1.6,5.78],[2.4,5.5],[3.4,5.1]],.9);
stroke([[1.9,6.7],[1.7,6.0],[1.75,5.0]],.7);stroke([[3.3,6.2],[2.9,5.4],[2.5,4.8]],.7);
await shot('rub');await keep('r');return stats()
