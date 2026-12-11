#!/bin/sh
# 8面の紙面を作り直す。このフォルダの中で実行する。
#   sh rebuild.sh            … paper/index.html を作り直すだけ
#   sh rebuild.sh shot 2 fin … 作り直したうえで、各面の画像を out/ に出す（倍率2、名前に fin を付ける）
set -e
cd "$(dirname "$0")"
python3 -I scripts/build8.py && python3 -I scripts/post8.py && python3 -I scripts/post9_spread.py && python3 -I scripts/post10_fit.py
if [ "$1" = "shot" ]; then mkdir -p out; python3 -I scripts/shot_paper8.py paper/index.html out ${2:-1} ${3:-d8}; fi
