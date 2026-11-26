import sys
from PIL import Image
fs=sys.argv[1:]
out=Image.new('RGB',(960*2,540*((len(fs)+1)//2)))
for k,f in enumerate(fs):
  im=Image.open(f'/tmp/st_{f}.png').convert('RGB').resize((960,540)); out.paste(im,((k%2)*960,(k//2)*540))
out.save('/tmp/sheet2.jpg',quality=85)
