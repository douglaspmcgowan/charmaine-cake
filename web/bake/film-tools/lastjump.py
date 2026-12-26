# lastjump.py: how much of the picture changes between a film's last two frames, in percent. A film that suddenly gains its paint at the end fails (over 4).
import subprocess,json,sys,os,numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/../../assets/make/'; P=np.array([238,159,174])/255; bad=0
for q in json.load(open(D+'index.json')):
    w,h=q['w'],q['h']; v=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',D+q['file'],'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,h,2*w,3)[-2:]/255.
    a,b=[f[:,:w]*f[:,w:,:1]+P*(1-f[:,w:,:1]) for f in v]; j=(np.abs(b-a).max(2)>.18).mean()*100
    if j>4: bad+=1; print('%s jumps at the end: %.1f'%(q['file'],j))
print('films that jump at the end:',bad); sys.exit(bad>0)
