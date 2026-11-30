import cv2, time, sys, numpy as np
A='/mnt/user-data/attachments/4e2a7adb-d9d1-55f9-8098-6e0e73499dc0/'
model=sys.argv[2]; scale=2
sr=cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel('/tmp/claude-0/-home-claude/4e2a7adb-d9d1-55f9-8098-6e0e73499dc0/scratchpad/sr/%s_x2.pb'%model.upper()); sr.setModel(model,2)
n=sys.argv[1]; t=time.time(); im=cv2.imread(A+n+'-image.jpg') if not n.endswith('.png') else cv2.imread(n)
im=cv2.fastNlMeansDenoisingColored(im,None,3,3,7,21)
H,W=im.shape[:2]; T=256; P=12; out=np.zeros((H*2,W*2,3),np.float32)
for y in range(0,H,T):
    for x in range(0,W,T):
        y0,x0=max(0,y-P),max(0,x-P); y1,x1=min(H,y+T+P),min(W,x+T+P)
        u=sr.upsample(im[y0:y1,x0:x1])
        out[y*2:min(H,y+T)*2, x*2:min(W,x+T)*2]=u[(y-y0)*2:(y-y0)*2+(min(H,y+T)-y)*2,(x-x0)*2:(x-x0)*2+(min(W,x+T)-x)*2]
cv2.imwrite(n.replace('.png','')+'_sr.png',np.clip(out,0,255).astype(np.uint8)); print(n,model,(H,W),round(time.time()-t),'s')
