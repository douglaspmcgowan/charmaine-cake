# flat.py OUT frames film...: straight from the mp4, composited on flat pink; below, difference from pink x6
import subprocess,sys,numpy as np,json; from PIL import Image
out,fr,*films=sys.argv[1:]; D=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../assets/make/'; ix={q['file']:q for q in json.load(open(D+'index.json'))}; rows=[]
for f in films:
    q=ix[f+'.mp4']; w,h=q['w'],q['h']; r=subprocess.run(['ffmpeg','-loglevel','error','-i',D+f+'.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; v=np.frombuffer(r,np.uint8).reshape(-1,h,2*w,3)/255.
    P=np.array([238,159,174])/255; o=[]
    for i in map(int,fr.split(',')): a=v[min(i,len(v)-1)]; al=a[:,w:,:1]; o.append(a[:,:w]*al+P*(1-al))
    t=np.concatenate(o,1); rows+= [t, 1-np.clip(np.abs(t-P).max(2,keepdims=True).repeat(3,2)*6,0,1)]
Image.fromarray((np.concatenate(rows)*255).astype('uint8')).save(out)
