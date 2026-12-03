"""Invisible ETIB PARFUM mark for site photos (no visible watermark).
embed(rgba) adds a faint key-derived noise pattern to textured areas; score(rgb, mask) returns a z-score
(~0 for foreign images, above ~4 = marked). Survives screenshots, rescaling and recompression of the whole picture; cropping removes it.
Check a suspicious image: python3 etib_mark.py check <image> <original published file>"""
import numpy as np, cv2, hashlib
KEY='ETIB PARFUM'
def pattern(h,w,cell=6,key=KEY):
    gh,gw=max(4,h//cell),max(4,w//cell)
    seed=int(hashlib.sha256(f'{key}|{gh}x{gw}'.encode()).hexdigest()[:8],16)
    g=np.random.default_rng(seed).choice([-1.0,1.0],size=(gh,gw)).astype(np.float32)
    p=cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC)
    return hp(p)
def hp(x,s=4.0): return x-cv2.GaussianBlur(x,(0,0),s)
def luma(rgb): return (rgb[...,:3].astype(np.float32)@np.array([.299,.587,.114],np.float32))
def weight(y):
    tex=cv2.GaussianBlur(np.abs(hp(y,2.0)),(0,0),3); m=np.clip((tex-1.0)/7,0.06,1.2)   # only where the photo has texture
    gx=cv2.Sobel(y,cv2.CV_32F,1,0);gy=cv2.Sobel(y,cv2.CV_32F,0,1);edge=cv2.dilate((np.hypot(gx,gy)>400).astype(np.uint8),np.ones((5,5),np.uint8))
    return np.where(edge>0,m*0.15,m)   # no ripples along sharp edges (labels, glass contours)
def embed(rgba,amp=None):
    a=rgba.astype(np.float32); h,w=a.shape[:2]; p=pattern(h,w); p/=p.std()+1e-6
    y=luma(a); m=weight(y)
    if amp is None: amp=3.6 if a.shape[2]==4 else 4.6   # bottles: smaller textured area, a bit stronger
    if a.shape[2]==4: m*= (a[...,3]>200)
    d=(amp*m*p)[...,None]
    a[...,:3]=np.clip(a[...,:3]+d,0,255); return a.astype(np.uint8)
def score(rgb,mask=None):
    """z-score of the ETIB pattern in an image (same size as the published file). ~0 for foreign images, >4 = marked."""
    h,w=rgb.shape[:2]; p=pattern(h,w); y=luma(rgb); m=weight(y); y=hp(y)
    if mask is not None: m=m*mask
    wp=m*p; num=float((wp*y).sum()); den=float(np.sqrt((wp*wp).sum()*np.mean((y-y.mean())**2)))+1e-9
    return num/den/np.sqrt(36.0)


if __name__ == '__main__':
    import sys
    from PIL import Image
    if sys.argv[1] == 'check':
        orig = Image.open(sys.argv[3]).convert('RGBA'); o = np.array(orig); m = o[..., 3] > 200
        sus = Image.open(sys.argv[2]).convert('RGB').resize(orig.size, Image.LANCZOS)   # whole picture, any scale; crops are not supported
        z = score(np.array(sus), m)
        print(f'z = {z:.1f} →', 'метка ETIB найдена' if z > 4 else ('возможно (слабый сигнал)' if z > 2.5 else 'метки нет'))
