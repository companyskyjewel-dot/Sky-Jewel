#!/bin/bash
# builds every shoot3 piece (GLB + check sheet); log in the scratch dir
S="C:/Users/dines/AppData/Local/Temp/claude/s/166463370618/scratchpad/3d"
cd "/c/Users/dines/Downloads/sky diamond/sjc"
ids=$(node -e "console.log(require('./src/data/pieces.json').pieces.filter(x=>x.shoot===3).map(x=>x.id).join(' '))")
for id in ${@:-$ids}; do
  echo "== $id"
  bash blender/try3.sh "$id"
done
