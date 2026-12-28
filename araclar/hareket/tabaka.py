# tabaka.py EP out : last still of every shot, 12 to a sheet
import glob,sys
from PIL import Image,ImageDraw
F=[g[-1] for d in sorted(glob.glob(f'{sys.argv[1]}/st/*/')) if (g:=sorted(glob.glob(d+'*.png')))];C=6;W=400;H=711
for n in range((len(F)+11)//12):
    G=F[n*12:n*12+12];o=Image.new('RGB',(C*W,((len(G)+5)//6)*H))
    for i,f in enumerate(G): a=Image.open(f).convert('RGB').resize((W,H));ImageDraw.Draw(a).text((5,5),f[-14:-4],fill=(255,255,0));o.paste(a,(i%C*W,i//C*H))
    o.save(f'{sys.argv[2]}_{n}.jpg',quality=88)
print(len(F))
