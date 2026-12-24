# remove the game's drifting "On Cooldown..." text from the mega-kill shot, letters only
import cv2,numpy as np,glob
F={int(p[-8:-4]):cv2.imread(p) for p in sorted(glob.glob('bak/mega_*.jpg'))}; X0,X1=1670,2170
Y={344:884,345:881,346:878,347:874,348:871,350:864,351:860,352:857,354:849,356:841,357:837,359:829,361:820,362:816,364:807,366:797,367:793,369:783,371:773,373:763,374:758,376:747,378:735,379:728}; Y.update({343:887,342:890,341:894})
M=(cv2.imread('g.jpg',0)>127).astype(np.uint8)*255; K=cv2.dilate(M,cv2.getStructuringElement(2,(11,11)))
for i,im in F.items():
    if i in Y:
        y=Y[i]; m=np.zeros(im.shape[:2],np.uint8); m[y:y+60,X0:X1]=K; a,b=im.max(2).astype(int),im.min(2).astype(int); keep=cv2.dilate(((a-b>110)&(a>170)).astype(np.uint8),np.ones((9,9),np.uint8)); keep[y:y+60,X0+130:]=0; m[(keep>0)]=0; s=slice(y-25,y+85),slice(X0-25,X1+25); im=im.copy(); q=cv2.inpaint(im[s],m[s],5,cv2.INPAINT_TELEA); im[s]=q
    cv2.imwrite(f'up2/mega_{i:04d}.jpg',im,[1,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
