# Loader images

WebP with transparent backgrounds and soft contact shadows, path-traced, lit from the upper left. Pixels count from the top left of each image.

## knife.webp, knife-clean.webp

- Size: 720 x 900. Both share one pose. `knife.webp` carries a ridge of chalk buttercream; `knife-clean.webp` is bare.
- Blade tip: (90, 860), lower left. Handle end: (611, 26), upper right.
- Working edge: the lower-right long edge, from (345, 534) at the heel to (155, 851) by the tip. It is 370 px long.
- Middle of the working edge: (250, 692), which is `transform-origin: 34.7% 76.9%`.
- Blade: 481 px from crank to tip, 100 px wide.
- Angle: the tip points 122 degrees clockwise from the +x axis (58 degrees below horizontal, to the left). The working edge faces 32 degrees, down to the right.
- `rotate(-32deg)` points the tip straight down with the working edge facing right, for a stroke spread left to right. `rotate(58deg)` points the tip left with the working edge facing down.
- The shadow turns with the image, so keep rotations small (about 40 degrees at most) if the light must stay upper left.

## cut/00.webp to cut/17.webp

- 720 x 720, one fixed camera, so frames swap in place. About 991 KB in all; each is under 60 KB.
- 00 to 04: the knife comes down for the first cut. 05 and 06: it pulls out and turns. 07 to 09: the second cut. 10 and 11: it lifts away. 12 to 17: the slice slides out, slowing to rest. 17 works as a still.
- 80 to 100 ms a frame reads well; hold 17 for longer. For reduced motion show 17 alone.
- The motion is one way. To loop, cross-fade 17 into 00.

## nozzle.webp

- 360 x 500. Tip pixel: (180, 482), pointing straight down.

## shells.webp

- 1200 x 83, tiles along x. 16 whole shells, 75 px apart, starting on a notch. It has no shadow of its own; the page adds one.
