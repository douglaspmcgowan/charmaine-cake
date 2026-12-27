"""logo.py: the name piped in raspberry icing, for the Endless Table. python logo.py out.webp"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
kit.reset(3); o, h = wire("Charmaine’s Cakes", 1.0, .062, mat('gloss', '#b3203a')); [put(x, x.location, (0, 0, 0)) for x in o]
kit.studio(el=89.5, size=1200, samples=16, pad=1.06)('' + sys.argv[1] + ''); m = Image.open('' + sys.argv[1] + '.webp'); a = np.asarray(m)[..., 3] > 170; y, x = np.where(a); m.crop((x.min() - 8, y.min() - 8, x.max() + 9, y.max() + 9)).resize((620, round(620 * (np.ptp(y) + 17) / (np.ptp(x) + 17)))).save(sys.argv[1], quality=88)
