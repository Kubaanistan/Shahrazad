"""入口のページで使う画像を作る。
  python3 -I scripts/make_site_assets.py <1面の画像> <出力フォルダ> <号のファイル名（例 dai1gou）>
作るもの：
  <出力フォルダ>/bg.png                … 背景に敷き詰める壁紙の一枚（紺地に金の八芒星）
  <出力フォルダ>/thumbs/<号>_1men.jpg  … 一覧に出す1面の小さな画像
"""
import sys, math, pathlib
from PIL import Image, ImageDraw

src = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2]); name = sys.argv[3]
(out / 'thumbs').mkdir(parents=True, exist_ok=True)

# 壁紙：昔のホームページらしく、輪郭をぼかさずに描く。
T = 80
NAVY, NAVY2, GOLD, GOLD2 = (10, 18, 62), (16, 28, 88), (201, 162, 39), (120, 96, 30)
im = Image.new('RGB', (T, T), NAVY)
d = ImageDraw.Draw(im)

def star(cx, cy, r, fill, outline):
    """正方形を二つ、45度ずらして重ねた八芒星。"""
    for rot in (0, 45):
        pts = [(cx + r * math.cos(math.radians(rot + 45 + 90 * k)), cy + r * math.sin(math.radians(rot + 45 + 90 * k))) for k in range(4)]
        d.polygon(pts, fill=fill, outline=outline)
    for rot in (0, 45):
        pts = [(cx + r * math.cos(math.radians(rot + 45 + 90 * k)), cy + r * math.sin(math.radians(rot + 45 + 90 * k))) for k in range(4)]
        d.line(pts + [pts[0]], fill=outline, width=1)

# 中央の大きな星と、四隅の星（敷き詰めると隅どうしがつながって一つの星になる）。
for (cx, cy) in [(T / 2, T / 2), (0, 0), (T, 0), (0, T), (T, T)]:
    star(cx, cy, 22, NAVY2, GOLD)
    star(cx, cy, 9, NAVY, GOLD2)
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=GOLD)
# 星と星をつなぐ細い線。
for (x0, y0, x1, y1) in [(T / 2, 0, T / 2, 12), (T / 2, T - 12, T / 2, T), (0, T / 2, 12, T / 2), (T - 12, T / 2, T, T / 2)]:
    d.line([x0, y0, x1, y1], fill=GOLD2, width=1)
im.quantize(colors=8).save(out / 'bg.png', optimize=True)

# 1面の小さな画像。
p = Image.open(src).convert('RGB')
w = 560
p.resize((w, round(p.height * w / p.width)), Image.LANCZOS).save(out / 'thumbs' / (name + '_1men.jpg'), quality=82, optimize=True)
print('ok', (out / 'bg.png').stat().st_size, (out / 'thumbs' / (name + '_1men.jpg')).stat().st_size)
