"""smoother.py: the flat plate that finishes fondant. It goes over the sheet in broad passes, and only what it has been over looks finished."""
from reel import *
LONG = .30; ROWS = [(3.75, 1, 0.), (2.35, -1, .10), (1.0, 1, .20), (-.35, -1, .30), (-1.7, 1, .40), (-3.0, -1, .50), (-4.25, 1, .58)]      # height on the board, which way, when it starts
def passes(t):
    """How finished each spot is (0 to 1) and the small ridge the plate pushes in front of it."""
    done, edge = np.zeros(GX.shape), np.zeros(GX.shape)
    for k, (y, way, a) in enumerate(ROWS):
        if t <= a: continue
        v = (GY - y - .16 * np.sin(GX * .8 + k * 1.7)) / .82 + .05 * soft(.5, 120 + k); p = (t - a) / LONG; front = -2.9 + 6.6 * (p * p * (3 - 2 * p) if p < 1 else 1); s = front - GX * way - .25 * v ** 2; across = step(1.12, .86, np.abs(v))
        done = np.maximum(done, step(0, .55, s) * across)
        if p < 1: edge += .020 * np.exp(-((s + .06) / .10) ** 2) * across
    return done, edge
def finished(h, on):
    """The finished sheet. It lies as if there were no button until the yellow is pressed on to it."""
    import home; bare = home.ice('fondant', 'bare')[0]; return bare + (h - bare) * step(.70, 1, on)
