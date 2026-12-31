cd /home/claude/roinha; python3 mh/geo.py 2>&1 | tail -7 && python3 mh/pinta.py 2>&1 | tail -2 && python3 mh/verhabo.py 2>&1 | grep -i error; python3 -c "
from PIL import Image
a=[Image.open(f'/tmp/h{i}.png').convert('RGB') for i in range(4)]; w,h=a[0].size; o=Image.new('RGB',(w*2,h*2)); [o.paste(x,(i%2*w,i//2*h)) for i,x in enumerate(a)]; o.save('/tmp/h.png')"
