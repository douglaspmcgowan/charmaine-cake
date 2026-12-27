let a=7;const R=()=>(a=(a*16807)%2147483647)/2147483647;
const part=1;if(part)await back('m'+(part-1));for(let k=0;k<part*20*7;k++)R();for(let i=0;i<20;i++){const t=R()*6.28,q=1.0+R()*1.1,x=1.95+Math.cos(t)*q*1.1,y=4.3+Math.sin(t)*q*1.3,b=R()*6.28,L=.5+R()*2,j=[R(),R(),R()];stroke([[x,y],[x+Math.cos(b)*L*.5+j[0]*.4,y+Math.sin(b)*L*.5+j[1]*.4],[x+Math.cos(b)*L,y+Math.sin(b)*L]],.12+j[2]*.5,0,22)}
await keep('m'+part);await shot(''+(part+1)*20);return stats()
