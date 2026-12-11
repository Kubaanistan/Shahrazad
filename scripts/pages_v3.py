# 2面から8面の割り付け（ブロック配置版）。build8.py の最後（組み立ての直前）で読み込まれ、p2 から p8 を上書きする。
# 考え方：面を段や帯で区切らない。面は横12ますの方眼で、記事・写真・広告・小欄はそれぞれ一個のブロックとして
# 方眼の上に置く（どの列からどの列まで、どの行からどの行まで）。罫はブロックの縁にだけ引かれるので、
# 隣り合うブロックの大きさが違えば、線は自然に食い違う。写真は残りの高さを埋め、文字だけのブロックの余りには小さな飾りが入る。
from bs4 import BeautifulSoup

def parts(key, src=None):
    sp = BeautifulSoup(extract(key, src), 'html.parser'); root = sp.find(attrs={'data-read': key})
    d = dict(img='', cap='', h='', deck='', tag='', quote='', ps='')
    f = root.find('figure')
    if f:
        d['img'] = '<span class="im">%s</span>' % f.find('img'); d['cap'] = f.find('figcaption').decode_contents(); f.extract()
    h = root.find(['h2', 'h3']);  d['h'] = h.decode_contents() if h else ''
    for k, c in (('deck', 'deck'), ('tag', 'tagline'), ('quote', 'quote')):
        e = root.find(class_=c); d[k] = str(e) if e else ''
    tx = root.find(class_='tx'); d['ps'] = ''.join(str(p) for p in tx.find_all('p')) if tx else ''
    return d
def inner(block): return block[block.index('>') + 1: block.rindex('</')]
def mini(key, src=None): return inner(extract(key, src)).strip()
def fig(img, cap, cls='', style=''):
    return '<figure class="photo %s" style="%s">%s<figcaption>%s</figcaption></figure>' % (cls, style, img, cap)

def blk(key, c1, c2, r1, r2, html, cls='', tag='article', fin=True):
    dr = ' data-read="%s"' % key if key else ''
    return '<%s class="blk %s" style="grid-area:%d/%d/%d/%d"%s>%s%s</%s>' % (tag, cls, r1, c1, r2 + 1, c2 + 1, dr, html, '<i class="fin" aria-hidden="true"><b></b></i>' if fin else '', tag)
def face(n, blocks, top='', bottom=''):
    return '<section class="face face--%s v2" id="face-p%d" aria-label="%d面">\n%s\n%s<div class="mosaic">\n%s\n</div>\n%s</section>' % (
        'front' if n % 2 else 'back', n, n, runhead(n), top, '\n'.join(blocks), bottom)
def sub(key, html, cls='', tag='div'): return '<%s class="it %s" data-read="%s">%s</%s>' % (tag, cls, key, html, tag)
H4 = lambda key, src=None: re.search(r'<h4.*</(?:p|ul)>', extract(key, src), re.S).group(0)

# ================= 1面の手直し：否決のあとに出た号として、相場とラジオ欄を一つにまとめる =================
_price_all = [tuple(r) for r in price2]
_m = re.search(r'<ul class="price">.*?</ul>', p1, re.S); assert _m
p1 = p1.replace(_m.group(0), '<ul class="price">' + ''.join('<li><b>%s</b>　%s</li>' % r for r in _price_all) + '</ul>')
_m = re.search(r'<li><b>夜8時</b>.*?</li>', p1, re.S); assert _m, 'radio'
p1 = p1.replace(_m.group(0), '<li><b>%s</b><span>%s</span></li>' % (radio2[0], radio2[1]))

# ================= 2面 =================
w = parts('wheat'); g = parts('a-giin'); cn = parts('canteen'); cf = parts('cafe'); ct = parts('cat'); bd = parts('bedouin')
lost_html = mini('lost').replace('</p>', '</p><p class="small">%s</p>' % arts['落とし物'][0], 1)
p2 = face(2, [
  blk('wheat', 1, 7, 1, 2, '<h3 class="hl-xl" style="font-size:38px">カーミシュリーの小麦成金、<br>ホテルを一階まるごと借り切る</h3>%s%s<div class="tx c3" style="margin-top:7px">%s</div>'
      % (w['deck'], fig(w['img'], w['cap'], 'fill', '--minph:330px'), w['ps']), fin=False),
  blk('a-giin', 8, 12, 1, 1, '<h3 class="boxhl" style="font-size:24px">%s</h3>%s<div class="tx">%s</div>' % (g['h'], g['deck'], g['ps'])),
  blk('canteen', 8, 10, 2, 2, '<h3 class="hl-m">%s</h3><div class="tx">%s</div>' % (cn['h'], cn['ps'])),
  blk('', 11, 12, 2, 2, sub('wanted', mini('wanted'), 'first') + sub('feast', mini('feast')), tag='div'),
  blk('portrait', 1, 3, 3, 3, '<h3 class="boxhl" style="font-size:18px">%s</h3><div class="tx small"><p>%s</p></div>' % (portrait_t, portrait)),
  blk('cat', 4, 9, 3, 3, '<div class="side">%s<div class="body">%s<h3 class="hl-m" style="font-size:25px">%s</h3><div class="tx">%s</div></div></div>'
      % (fig(ct['img'], ct['cap'], 'fill', 'flex:0 0 220px'), ct['tag'].replace(' style="margin-top:6px"', ''), ct['h'], ct['ps']), fin=False),
  blk('', 10, 12, 3, 3, sub('lost', lost_html, 'first') +
      E('ad-driver').replace('style="margin-top:2px"', 'style="margin-top:6px"').replace('class="ad ad--dash"', 'class="ad ad--dash grow"'), tag='div', fin=False),
  blk('', 1, 4, 4, 4, sub('paris', '<h3 class="boxhl" style="font-size:18px">パリの映画館までハリウッドだらけ、ダマスカスの仏語通も苦笑い</h3><div class="tx small"><p>%s</p></div>' % paris, 'first', 'article') + sub('cinema', mini('cinema'), 'heavy'), tag='div'),
  blk('', 5, 8, 4, 4, sub('band', '<h3 class="hl-m" style="font-size:21px">%s</h3><div class="tx"><p>%s</p></div>' % (band_t, band), 'first', 'article') + sub('greeting', mini('greeting'), 'heavy'), tag='div'),
  blk('', 9, 12, 4, 4, sub('press', '<h3 class="hl-m" style="font-size:20px">%s</h3><div class="tx">%s</div>' % (press_t, P(press_p)), 'first', 'article') + sub('market', mini('market'), 'heavy'), tag='div'),
  blk('cafe', 1, 12, 5, 5, '<div class="side"><h3 class="boxhl" style="font-size:19px;flex:0 0 250px;align-self:flex-start;margin:0">%s</h3><div class="body tx c3">%s</div></div>' % (cf['h'], cf['ps']), fin=False),
])

# ================= 3面 =================
menu_t, menu_p = A('カフェの品書き'); baths_t, baths_p = A('アレッポの公衆浴場')
ad_ice = extract('ad-ice', p3).replace(' style="margin-top:6px"', '').replace(' style="margin-top:4px"', '').replace('class="ad grow"', 'class="ad grow" style="flex:1"')
ad_photo = extract('ad-photo', p3).replace(' style="margin-top:2px"', '').replace('class="ad ad--dash grow"', 'class="ad ad--dash grow" style="flex:1"')
cal_html = re.search(r'<div class="tagline">.*?</div>\s*<div class="tx small">.*?</div>', E('calendar'), re.S).group(0)
iftar_html = re.search(r'<h4.*?</p>', E('iftar-food'), re.S).group(0)
word2_html = mini('word2', p3).replace('今日のアラビア語', '祝いのアラビア語')
p3 = face(3, [
  blk('victory', 1, 8, 1, 4, '<h2 class="hl-xl" style="font-size:44px">%s</h2>%s<div class="tx c3" style="margin-top:7px">%s</div>'
      % (victory_t, fig(ph(8, '16/9', ''), '否決の知らせに、寝間着のまま通りへ出て万歳を叫ぶ人々。', 'fill', '--minph:400px'), P(victory_p)), 'lead', fin=False),
  blk('parade', 9, 12, 1, 2, '<h3 class="loudhl">%s</h3><div class="tx">%s</div>' % (parade_t.replace('凱旋パレードの車列順で、', '凱旋パレードの車列順で、<br>'), P(parade_p))),
  blk('lady', 9, 12, 3, 6, '%s<h3 class="hl-m" style="font-size:20px;margin-top:6px">%s</h3><div class="tx">%s</div>' % (fig(ph(10, '4/3', ''), '南の街道を行く英国の老婦人。', 'fill', '--minph:220px'), lady_t, P(lady_p)), fin=False),
  blk('sardine', 1, 5, 5, 6, '<div class="side">%s<div class="body"><h3 class="hl-m" style="font-size:21px">%s</h3><div class="tx">%s</div></div></div>'
      % (fig(ph(9, '3/2', ''), '店先に積まれた缶詰。値段は先週の半分である。', 'fill', 'flex:0 0 200px'), sardine_t, P(sardine_p)), fin=False),
  blk('sugar', 6, 8, 5, 6, '<h3 class="boxhl" style="font-size:18px">%s</h3><div class="tx">%s</div>' % (sugar_t, P(sugar_p))),
  blk('', 1, 5, 7, 8, sub('menu', '<h3 class="hl-m">%s</h3><div class="tx c2">%s</div>' % (menu_t, P(menu_p)), 'first', 'article') + sub('word2', word2_html), tag='div'),
  blk('', 6, 8, 7, 8, sub('calendar', cal_html, 'first') + sub('iftar-food', iftar_html), tag='div'),
  blk('', 9, 12, 7, 8, sub('baths', '<h3 class="hl-l" style="font-size:26px">%s</h3><div class="tx">%s</div>' % (baths_t, P(baths_p)), 'first', 'article'), tag='div'),
  blk('', 1, 5, 9, 9, E('ad-sweets').replace('class="ad ', 'class="ad grow '), tag='div', fin=False),
  blk('', 6, 8, 9, 9, ad_ice, tag='div', fin=False),
  blk('', 9, 12, 9, 9, ad_photo, tag='div', fin=False),
  blk('classified2', 1, 12, 10, 10, '<h4 class="mini-h"><span>案内広告</span></h4><ul class="cls cls--row">%s</ul>' % ''.join('<li>%s</li>' % c for c in cls2), tag='div', fin=False),
])

# ================= 4面 =================
p4 = face(4, [
  blk('ronko1', 1, 8, 1, 3, '<div class="tagline"><span class="tag">論考</span></div><h2 class="hl-xl" style="font-size:40px">二十四議席の与党と、不作の年の算盤</h2>%s<div class="tx c3" style="margin-top:7px">%s</div>'
      % (fig(ph(15, '16/9', ''), 'ジャズィーラ地方の麦畑。開墾の機械化が急がれている。', 'fill', '--minph:250px'), P(ronko1_p)), fin=False),
  blk('', 9, 12, 1, 1, toon(1), tag='div'),
  blk('terms4', 9, 12, 2, 2, inner(extract('terms4', p4n)), tag='div'),
  blk('faisal', 9, 12, 3, 3, mini('faisal', p4n), tag='div'),
  blk('', 1, 4, 4, 4, sub('seats', mini('seats', p4n), 'first') + sub('parties', mini('parties', p4n)) + sub('mira', mini('mira', p4n)), tag='div'),
  blk('ronko2', 5, 12, 4, 4, '<div class="tagline"><span class="tag">論考</span></div><h3 class="ctr" style="font-size:34px;padding:6px 0">撤兵から一年、「準加盟」という距離感</h3><div class="tx c3">%s</div>' % P(ronko2_p)),
  blk('monbu', 1, 8, 5, 5, '<h3 class="boxhl" style="font-size:20px">文部省の廊下に「先生」と「学生」の足音</h3><div class="tx c3"><p>%s</p></div>' % monbu),
  blk('plan', 9, 12, 5, 5, mini('plan', p4n), tag='div'),
])

# ================= 5面 =================
letter_html = re.search(r'<div class="letter"[^>]*>.*?\n    </div>', p5n, re.S).group(0).replace('class="letter"', 'class="letter" style="margin:2px 4px 4px 1px"')
clocks_html = mini('clocks', p5n)
cls3 = re.search(r'<ul class="cls cls--row">.*?</ul>', p5n, re.S).group(0)
ad_pencil = extract('ad-pencil', p5n).replace('class="ad"', 'class="ad grow"')
# 色鉛筆の記事：よその土地に線を引いているように読めないよう、二か所を言い換える
_a1 = '一つの部屋ではカイロやリヤド向けに国境と送油管の打ち合わせを書き'
_b1 = '一つの部屋ではカイロやリヤド向けに送油管の通過料の打ち合わせを書き'
_a2 = 'ガリラヤとネゲブの境界線をめぐって、三時間おきに新しい地図を引き直していたせいである。'
_b2 = 'ニューヨークから電報が届くたびに、壁に貼った世界地図の上で、賛成に回りそうな国を赤、反対に回りそうな国を青で塗り分けていたのだが、態度を変える国が出るたびに新しい地図へ塗り直していたせいである。'
assert any(_a1 in t for t in pencil_p) and any(_a2 in t for t in pencil_p)
pencil_p = [t.replace(_a1, _b1).replace(_a2, _b2) for t in pencil_p]
p5 = face(5, [
  blk('herring', 1, 8, 1, 4, '<div class="tagline"><span class="tag">官庁裏話</span></div><h2 class="hl-xl" style="font-size:50px">ラタキア桟橋の異臭騒ぎ</h2>'
      '<p class="deck">北欧から届いた「一トンのおまけ」　見本の木箱ひとつで経済省の一階が空に</p>%s<div class="tx c3" style="margin-top:7px">%s</div>'
      % (fig(ph(16, '16/9', ''), '中庭へ逃げ出した経済省の職員たち。窓はすべて開け放たれた。', 'fill', '--minph:310px'), P(herring)), 'lead', fin=False),
  blk('', 9, 12, 1, 2, toon(2), tag='div'),
  blk('classified3', 9, 12, 3, 3, '<h4 class="mini-h"><span>案内広告</span></h4>' + cls3.replace('cls cls--row', 'cls'), tag='div'),
  blk('clocks', 9, 10, 4, 4, clocks_html, tag='div'),
  blk('', 11, 12, 4, 4, ad_pencil, tag='div', fin=False),
  blk('yawa', 1, 7, 5, 7, '<div class="tagline"><span class="tag tag--green">外交夜話</span></div><h3 class="loudhl">断りの手紙は上から読み、商談は下から読む</h3><div class="tx small c3">%s</div>' % P(yawa)),
  blk('pencil', 8, 12, 5, 7, '<div class="tagline"><span class="tag">マルジェ広場裏</span></div><h3 class="hl-l" style="font-size:27px">不眠の外務省と、消えた色鉛筆</h3><div class="tx c2">%s</div>' % P(pencil_p)),
  blk('ensoku', 1, 12, 8, 8, '<div class="side"><h3 class="hl-m" style="font-size:21px;flex:0 0 270px;align-self:flex-start">南の丘に現れた、妙に足並みのそろう「遠足隊」</h3><div class="body tx c3"><p>%s</p></div></div>' % ensoku, fin=False),
])

# ================= 6面 =================
cl = parts('caliph')
p6 = face(6, [
  blk('mosque', 1, 9, 1, 2, '<h2 class="hl-xl" style="font-size:46px">モスクと市場のあいだ</h2>'
      '<div class="side" style="margin-top:4px">%s<div class="body tx c3">%s</div></div>'
      % (fig(ph(11, '1/1', ''), '帳簿をつけるハミディーエ市場の商人。貸し借りは必ず書き留める。', 'fill', 'flex:0 0 380px'), P(mosque)), fin=False),
  blk('seso', 10, 12, 1, 2, '<div class="tagline"><span class="tag">街角の世相</span></div><h3 class="hl-l" style="font-size:29px;margin-bottom:6px">カフェの「大実業家」と、妻の金の腕輪</h3><div class="tx">%s</div>' % P(seso)),
  blk('', 1, 6, 3, 3, toon(3), tag='div'),
  blk('proverb', 1, 6, 4, 4, mini('proverb', p8), tag='div', fin=False),
  blk('academy', 7, 12, 3, 4, '<h3 class="ctr" style="font-size:28px">学士院と屋上映画館</h3><div class="side"><div class="body tx mid c2">%s</div>%s</div>'
      % (''.join('<p class="sub">%s</p><p>%s</p>' % x for x in academy), fig(ph(12, '2/3', ''), '夏の夜の屋上映画館。折り畳み椅子は夜半まで満席である。', 'fill', 'flex:0 0 230px')), fin=False),
])

# ================= 7面 =================
ad_books = extract('ad-books', p7c)
p7 = face(7, [
  blk('rumi', 1, 8, 1, 3, '<div class="tagline"><span class="tag tag--green">ルーミーを読む</span></div><h2 class="hl-xl" style="font-size:46px">葦笛の寓話</h2>%s<div class="tx small c4" style="margin-top:7px">%s</div>'
      % (fig(ph(13, '1/1', ''), '葦笛（ナーイ）を吹く楽士。', 'fill', '--minph:365px'), P(rumi)), fin=False),
  blk('bedouin', 9, 12, 1, 2, '%s<div style="margin-top:6px">%s</div><h3 class="hl-m" style="font-size:23px">%s</h3><div class="tx">%s</div>' % (fig(bd['img'], bd['cap'], 'fill', '--minph:230px'), bd['tag'], bd['h'], bd['ps']), fin=False),
  blk('', 9, 12, 3, 3, sub('title-note', H4('title-note'), 'first') + sub('numerals', H4('numerals')), tag='div'),
  blk('books', 1, 9, 4, 5, '<h3 class="ctr" style="font-size:28px">サーリヒーエ通りの読書机</h3><div class="side">%s<div class="body row">%s</div></div>'
      % (fig(ph(14, '1/1', ''), 'サーリヒーエ通りの洋書店。パリからの船便は週に一度届く。', 'fill', 'flex:0 0 300px'),
         ''.join('<div class="cell" style="flex:1"><h4 class="bookhl">%s<small>%s</small></h4><div class="tx small"><p>%s</p></div></div>' % x for x in books)), fin=False),
  blk('', 10, 12, 4, 4, ad_books.replace('class="ad grow"', 'class="ad grow" style="flex:1"'), tag='div', fin=False),
  blk('', 10, 12, 5, 5, E('ad-radio').replace('class="ad ', 'class="ad grow '), tag='div', fin=False),
])

# ================= 8面 =================
p8 = face(8, [
  blk('interview', 1, 8, 1, 4, '<div class="tagline"><span class="tag">旅人に聞く</span></div><h3 class="hl-xl" style="font-size:44px">「フランス連合」とは何者か</h3>'
      '<p class="deck">マダガスカルとインドシナに見る「責任の取り方」　イギリスとは違う？</p>%s<div class="tx c3 qa" style="margin-top:7px">%s</div>'
      % (fig(ph(7, '16/9', ''), 'カフェで仏字紙を広げるアルジェリア人の旅人。コーヒーは二杯目。', 'fill', '--minph:430px'), iv_body), fin=False),
  blk('caliph', 9, 12, 1, 3, '%s<div style="margin-top:6px">%s</div><h3 class="hl-l" style="font-size:28px">%s</h3><div class="tx">%s</div>'
      % (fig(cl['img'].replace('<img ', '<img style="object-position:60% 40%" '), cl['cap'], 'fill', '--minph:330px'), cl['tag'], cl['h'], cl['ps']), fin=False),
  blk('classified', 9, 12, 4, 4, re.search(r'<h4.*?</ul>', E('classified'), re.S).group(0), tag='div'),
  blk('', 1, 4, 5, 5, sub('notice', mini('notice'), 'first') + '<div class="row it"><div class="cell" style="flex:1" data-read="letters">%s</div><div class="cell" style="flex:1" data-read="correction">%s</div></div>' % (mini('letters'), mini('correction')) + sub('narghile', H4('narghile')), tag='div'),
  blk('', 5, 6, 5, 5, sub('next', re.search(r'<h4.*?</ul>', E('next'), re.S).group(0), 'first') + sub('desk', re.search(r'<h4.*?</p>', E('desk'), re.S).group(0)), tag='div'),
  blk('', 9, 10, 5, 5, E('ad-cafe').replace(' grow"', ' grow" style="flex:1"'), tag='div', fin=False),
  blk('', 11, 12, 5, 5, E('ad-french').replace('class="ad ', 'class="ad grow '), tag='div', fin=False),
  blk('colophon', 1, 12, 6, 6, '<div class="mid-box">%s</div>' % re.search(r'<h4.*</p>', E('colophon'), re.S).group(0), 'center', tag='div', fin=False),
  blk('', 7, 8, 5, 5, E('ad-soap').replace(' grow"', ' grow" style="flex:1"').replace(' style="margin-top:4px"', ''), tag='div', fin=False),
], bottom='<div class="orn" aria-hidden="true" style="margin-top:8px"></div>\n<p class="colophon"><span class="note" style="font-size:10.8px;color:var(--ink-soft)">本紙は国家ロールプレイゲームの中の架空の新聞です。登場する政治家や歌手の一部は実在の人物ですが、記事と広告はすべて創作で、史実とは関係ありません。</span></p>\n')

p4n, p5n, p6c, p7c = p4, p5, p6, p7
