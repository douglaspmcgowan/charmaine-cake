TOUCH.down(1.9,4.4);TOUCH.move([2.9,4.6]);wait(.35);await shot('leanR');TOUCH.move([1.0,4.4]);wait(.35);await shot('leanL');TOUCH.up();wait(1.5);
if(TOUCH.X.kind=='frosting'){stroke([[3.2,6.2],[2.8,5.6],[2.3,4.9]],.8);stroke([[.6,5.9],[.9,5.4],[1.3,4.8]],.8)}else{stroke([[.4,3.4],[.6,2.6],[1.0,1.7]],.5,1)}
await shot('push');if(TOUCH.hand)TOUCH.up();TOUCH.press.on=1;wait(.3);await shot('press');TOUCH.press.on=0;wait(.8);await shot('after');return [TOUCH.lean,TOUCH.press,TOUCH.X.awake-TOUCH.X.time]
