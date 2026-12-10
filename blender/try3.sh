#!/bin/bash
# usage: blender/try3.sh <id> [...]  -> builds GLB + 4 snaps, then a 2x2 sheet in the scratch dir
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
S="C:/Users/dines/AppData/Local/Temp/claude/s/166463370618/scratchpad/3d"
cd "/c/Users/dines/Downloads/sky diamond/sjc"
for id in "$@"; do
  "$B" -b --factory-startup --python blender/gen_pieces.py -- "$id" --snaps "$S/$id" 2>&1 | grep -E "Error|error|Traceback|line [0-9]|STONES" | head -12
  python -c "
from PIL import Image
v=['front','side','top','three']; ims=[Image.open('$S/$id-'+x+'.png').convert('RGB') for x in v]
s=Image.new('RGB',(1400,1400))
for i,im in enumerate(ims): s.paste(im,((i%2)*700,(i//2)*700))
s.thumbnail((1000,1000)); s.save('$S/$id.jpg')" && echo "sheet $id"
done
