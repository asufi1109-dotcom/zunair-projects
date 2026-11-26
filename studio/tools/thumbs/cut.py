from rembg import remove, new_session
from PIL import Image
import sys
s=new_session("isnet-general-use")
for n in sys.argv[1:]:
    im=Image.open("src/"+n).convert("RGB")
    out=remove(im,session=s,alpha_matting=True)
    bb=out.getbbox(); out=out.crop(bb)
    out.save("cut_"+n.split('.')[0]+".png"); print(n,out.size)
