import math
from PIL import Image, ImageDraw
W,H=1080,1920
img=Image.new('RGBA',(W,H),(0,0,0,0))
d=ImageDraw.Draw(img)
cx,cy=W/2,H/2
maxr=((W*W+H*H)**0.5)/2.0
steps=120
# draw large -> small, alpha INCREASES toward center so center is opaque, edges transparent
for i in range(steps,0,-1):
    r=(i/steps)*maxr*1.05
    t=i/steps
    a=int(160*(1-(i-1)/steps))      # i=steps -> ~0 (edge), i=1 -> 160 (center)
    col=(40,95,150,a)
    d.ellipse([cx-r,cy-r,cx+r,cy+r], fill=col)
img.save('/home/user/-/build/glow.png')
# verify center alpha
p=img.getpixel((cx,cy))
print('center pixel', p, 'edge pixel', img.getpixel((20,20)))
