# 2ページ版（index_2page.html）から部品を取り出し、8ページ版を組み立てる
import re, pathlib
base = pathlib.Path('paper/index_2page.html').read_text(encoding='utf-8')
src2 = pathlib.Path('inputs/fdc32236-attachment.txt').read_text(encoding='utf-8')

def extract(key, s=None):
    if s is None: s = base   # 差し替え後の本文を読むため、呼ぶたびに今の base を見る
    m = re.search(r'<(article|div)\b[^>]*data-read="%s"[^>]*>' % re.escape(key), s); assert m, key
    tag = m.group(1); i = m.end(); depth = 1
    for t in re.finditer(r'<(/?)%s\b' % tag, s[i:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return s[m.start(): i + t.end() + 1]
    raise ValueError(key)

# ---- 三つ目の添付：政治論考と、既存記事の修正 ----
src3 = pathlib.Path('inputs/d96e7eb7-attachment.txt').read_text(encoding='utf-8')
arts3 = {}
for b in re.split(r'^■ ', src3, flags=re.M)[1:]:
    ls = [l.strip() for l in b.strip().split('\n') if l.strip() and not l.startswith('【')]
    arts3[ls[0]] = ls[1:]
def A3(prefix):
    k = [x for x in arts3 if x.startswith(prefix)]; assert len(k) == 1, prefix; return k[0], arts3[k[0]]
def swap_p(key, new):
    # data-read が key の記事の本文（最初の段落）を、修正後の文に差し替える
    global base
    blk = extract(key, base); m = re.search(r'<p>.*?</p>', blk[blk.index('class="tx'):], re.S); assert m, key
    base = base.replace(blk, blk.replace(m.group(0), '<p>%s</p>' % new, 1), 1)
swap_p('wheat', A3('カーミシュリーの小麦成金')[1][0])
swap_p('dict', A3('将校クラブで')[1][0])
swap_p('canteen', A3('議会の食堂で')[1][0])
E = extract

# ---- 二つ目の添付：否決のあとの記事と小さな欄 ----
arts = {}
for b in re.split(r'^■ ', src2, flags=re.M)[1:]:
    ls = [l.strip() for l in b.strip().split('\n') if l.strip() and not l.startswith('【')]
    arts[ls[0]] = ls[1:]
def A(prefix):
    k = [x for x in arts if x.startswith(prefix)]; assert len(k) == 1, prefix; return k[0], arts[k[0]]
def P(ps): return ''.join('<p>%s</p>' % t for t in ps)
def brief(key, prefix, hl='hl-s', small=True):
    t, ps = A(prefix)
    return '<article class="it" data-read="%s"><h3 class="%s">%s</h3><div class="tx%s">%s</div></article>' % (key, hl, t, ' small' if small else '', P(ps))
PHOTO = {7: ('カフェの丸い卓で新聞を広げて読む旅人', '58% 50%'), 8: ('夜の通りで寝間着のまま両手を挙げて喜ぶ男たち', '68% 50%'),
         9: ('店先に積まれた缶詰と、一つを客に差し出す店の主人', '34% 50%'), 10: ('街道を歩く日よけ帽の老婦人と、汗をぬぐう巡査', '56% 50%'),
         11: ('市場の店先で帳簿に書き込む老商人と、それをのぞき込む客たち', '50% 50%'), 12: ('夜の屋上で幕に映る映画を見る観客と、遠くの尖塔', '50% 38%'),
         13: ('中庭の敷物に座って葦笛を吹く老楽士', '50% 20%'), 14: ('書店の平台の前で本を立ち読みする二人の学生と、奥の店主', '50% 45%'),
         15: ('麦畑を進む古いトラクターと、手前で鎌を使う農民たち', '50% 44%'), 16: ('縞模様の石の建物の中庭で、ハンカチで鼻を押さえて立つ職員たち', '50% 62%')}
# 写真11から16は、届いたら paper/photos/pN.jpg を置き、ここに（説明, 切り出し位置）を足す
def ph(n, ratio, label):
    if n in PHOTO and pathlib.Path('paper/photos/p%d.jpg' % n).exists():
        return '<span class="im"><img src="photos/p%d.jpg" alt="%s" style="object-position:%s"></span>' % (n, PHOTO[n][0], PHOTO[n][1])
    return '<div class="ph" style="aspect-ratio:%s"><b>写真%d（差し替え予定）</b><span>%s</span></div>' % (ratio, n, label)

victory_t, victory_p = A('真夜中の勝利速報')
parade_t, parade_p = A('凱旋パレード')
sardine_t, sardine_p = A('買い占め商人')
sugar_t, sugar_p = A('ミーダーン地区')
press_t, press_p = A('騒動を当て込んだ')
lady_t, lady_p = A('砂漠バスで来た')
price2 = [l.split(' ', 1) for l in arts3['相場']]
cls2 = [l.lstrip('☞ ').strip() for l in arts['案内広告']]
radio2 = arts['今夜のラジオ（ダマスカス放送）'][0].split(' ', 1)

# ---- 旅人に聞く（本文に貼られた原稿） ----
iv_intro = 'ウマイヤ・モスク近くのカフェで、アルジェリアからベイルート経由で来たという旅人と同席した。フランスの新聞もよく読んでいるというので、コーヒーを一杯おごって、シリア政府が準加盟している「フランス連合」について話を聞いた。'
iv_qa = [
 ('ちまたではスペインのような帝国主義が国際的に流行っている。フランスもそれに乗って、植民地を維持しようと躍起になっているように見えるが。',
  '「一見するとそう見えるが、よく見ればそうでもない。たとえばマダガスカルでは、主権は完全にマダガスカルの手に戻った。フランスが政治に介入する兆しもないし、ただ独立のための支援を続けている。フランスはフランスで、植民地にした国々の責任を背負おうとしているんじゃないかと私は見ている」'),
 ('インドシナでは共産主義者の蜂起もあったと聞くが。',
  '「あれも大部分は植民地の打破が目的だったようだ。結局、フランスとの交渉によって独立したし、しかもただ独立させただけじゃない。隣のタイに対して領土の返還まで求めている。不思議じゃないか？ イギリスは独立させても領土問題には無頓着で、なんなら勝手にしろという始末だ。イギリスとフランスを比べると、そういう責任の取り方に違いがあるように思えてくるんだ」'),
 ('いまもう一つ話題になっているユダヤとパレスチナの問題では、フランスはどう出るだろうか。',
  '「確定とは言えないが、フランスは味方になってくれるさ。なんたってフランス連合の盟主であり、シリアと盟友なんだから」'),
]
iv_end = '横で話を聞いていたカフェの常連たちは、独立までの因縁もあってフランスを褒めるくだりでは半信半疑の顔をしていたが、イギリスの悪口のところだけは全員が深く頷いていた。'
iv_body = '<p>%s</p>' % iv_intro + ''.join('<p class="q">――%s</p><p>%s</p>' % qa for qa in iv_qa) + '<p>%s</p>' % iv_end

# ---- 1面：見出しまわりから本文の段まではそのまま。下段と目次だけ手直し ----
i1 = base.index('<section class="face face--front"'); i2 = base.index('<!-- ================================ 裏面')
p1 = base[i1:i2].rstrip()
p1 = p1.replace('id="face-front" aria-label="表面"', 'id="face-p1" aria-label="1面"')
m = re.search(r'<ul class="idx">.*?</ul>', p1, re.S)
idx = [('アッバース、アサリ両議員の再戦','1面'),('病欠のバラーズィー議員と賭博台','2面'),('真夜中の勝利速報と、思わぬ窓','3面'),('論考　二十四議席の与党','4面'),('ラタキア桟橋の異臭騒ぎ','5面'),('モスクと市場のあいだ','6面'),('ルーミーを読む','7面'),('旅人に聞く　フランス連合とは','8面')]
p1 = p1[:m.start()] + '<ul class="idx">' + ''.join('<li><span>%s</span><span>%s</span></li>' % x for x in idx) + '</ul>' + p1[m.end():]
# 暦と「断食明けの一口」は3面へ、ことわざの帯は4面へ移す
cal = re.search(r'  <div class="cell" style="flex:0 0 226px">.*?\n  </div>\n(?=  <div class="cell col" style="flex:0 0 232px">)', p1, re.S); assert cal
p1 = p1.replace(cal.group(0), '')
p1 = p1.replace('<div class="cell" style="flex:0 0 512px">', '<div class="cell" style="flex:1">').replace('<div class="box" data-read="founding">', '<div class="box box--two" data-read="founding">')
i_c = p1.index('  <div class="cell" style="flex:1" data-read="classified">'); j_c = p1.index('</ul>', i_c); j_c = p1.index('</div>', j_c) + len('</div>\n')
p1 = p1[:i_c] + p1[j_c:]
i_r = p1.index('    <div class="row grow it heavy">'); j_r = p1.index('  </div>\n  <!-- 中の段')
p1 = p1[:i_r] + p1[j_r:]
p1 = p1.replace('<article class="it lead" data-read="lead">', '<article class="it lead stretch" data-read="lead">')
# 石鹸と運転教習の広告は他の面に移したので、1面からは外す
for k in ('ad-soap', 'ad-driver'):
    blk = extract(k, p1); assert blk in p1; p1 = p1.replace(blk, '')
strip = re.search(r'<div class="strip" data-read="proverb">.*?</div>\n', p1, re.S); assert strip
p1 = p1.replace(strip.group(0), '')

def runhead(n): return '<div class="orn" aria-hidden="true"></div>\n<div class="runhead"><span>第%d面</span><span class="name ar" lang="ar">ليالي شهرزاد</span><span>シャハラザードの夜　1947年8月　第1号</span></div>' % n

# ---- 本文に貼られた原稿：ファイサル王の短報二本、街角の世相、風刺画三点 ----
portrait_t = '古道具屋でファイサル王の肖像画が値上がり'
portrait = 'マルダム首相が独立後初めて一九一八年のファイサル王政府を記念する式典を開き、アンマンとバグダードへ親善使節を送ると発表してからというもの、旧市街の古道具屋では、倉庫の奥で埃をかぶっていたファイサル王の古い肖像画や絵葉書が急に売れはじめた。きのうまで共和制の美徳ばかり説いていたダマスカスの名士たちのなかにも、急に「じつは一九一八年の秋、王の馬車のすぐ横を走ったことがある」と昔話を持ち出す者が増えている。一方、イラクとの商いが多いアレッポの商人たちはもっと実務的で、「王様だろうが大統領だろうが、バグダード行きの荷物の関税が安くなるなら肖像画の十枚くらい店に飾る」と笑っているそうだ。'
band_t = '音楽隊、二十九年前の楽譜を探して大慌て'
band = '記念式典の開催が決まった前夜、ダマスカスの軍楽隊ではちょっとした騒ぎが起きた。式典にふさわしい当時の行進曲の楽譜が見当たらず、年配の楽長が夜通し倉庫の木箱をひっくり返す羽目になったのである。ようやく見つかった楽譜は虫に食われて所々が読めなくなっており、当日は途中から怪しい音色が混じっていたが、来賓の議員たちは誰も気づかずに神妙な顔で拍手をしていたという。'
seso = [
 'ダマスカスのカフェで水たばこをふかしながら、「わしの新しい運送会社」「わしのジャズィーラの農場」と景気のいい話をぶつ男は多い。だが、その元手がどこから出たのかを少し辿ってみると、たいていは奥方の嫁入り道具の金の腕輪か、妻の実家から相続した畑の上がりに突き当たる。',
 'イスラムの法では、結婚しても妻の財産はあくまで妻ひとりのものであり、夫が勝手に手をつけることはできない。生活費を稼ぐのは夫の務めと決まっている。ところが現実の商売となると、銀行の頭取に頭を下げるより、奥方に頭を下げて無利子で用立ててもらう方が手っ取り早い。カーミシュリーでトラクターを買い入れたある商人も、外では「わしの決断で機械化に踏み切った」と胸を張っているが、機械の購入契約書に並んでいたのは奥方の名前であり、月末になると帳簿を抱えて居間で奥方の機嫌をうかがっているという。',
 'ハミディーエ市場の金細工師に話を聞くと、「店の景気がいいときは奥方が腕輪を買いに来る。景気が傾くと、今度はご主人が奥方に付き添われて同じ腕輪を売りに来る。誰が本当の社長かは、店の秤がいちばんよく知っている」と苦笑いしていた。']
# 風刺画は、届いたら paper/photos/tN.jpg を置く（N は 1 から 3）
TOON = {1: ('両面使いの額縁', '壁の額縁をあわてて裏返す名士', '「アンマンからの使節がお見えです！」', '独立国の名士たるもの、客に合わせて壁の飾りも素早く変えねばならぬ'),
        2: ('北欧からの贈り物', '桟橋に並ぶトラックと、悪臭を上げる缶詰の山', '', 'トラックは小麦を運ぶが、おまけの缶詰は誰が運ぶのか'),
        3: ('本当の頭取', 'カフェで大口をたたく紳士と、窓の向こうで金を数える奥方', '「わしが銀行を動かすのだ」', 'ダマスカスで最も信用のある銀行は、たいてい自宅の奥の間にある')}
def toon(n):
    title, label, voice, cap = TOON[n]
    if pathlib.Path('paper/photos/t%d.jpg' % n).exists():
        pic = '<span class="im"><img src="photos/t%d.jpg" alt="風刺画。%s"></span>' % (n, label)
    else:
        pic = '<div class="ph" style="aspect-ratio:4/3"><b>風刺画%d（差し替え予定）</b><span>%s</span></div>' % (n, label)
    return ('<figure class="photo toon" data-read="toon%d" data-slot="t%d"><div class="toon-h"><span>風刺画</span><b>%s</b></div>%s<figcaption>%s%s</figcaption></figure>'
            % (n, n, title, pic, ('<i>%s</i>' % voice) if voice else '', cap))

# ---- 2面 ----
paris = 'アメリカとフランスのあいだで結ばれた「ビドー・マーシャル協定」により、フランスの借金が棒引きになる代わりに、パリの映画館にもアメリカ映画がどっと流れ込むことになったという。ダマスカスでフランス語の新聞や雑誌を気取って読んでいる連中は、「これでパリの文化もアメリカに押されるのか」と嘆いているが、市内の映画館の支配人たちはむしろ涼しい顔だ。どうせダマスカスの観客は、フランスの理屈っぽい芝居よりも、カウボーイが撃ち合ったり楽団が歌ったりする活劇の方が喜ぶからである。「どこの国の映画だろうが、切符が売れればそれが一番だ」というのが本音のところらしい。'
def cell_to_it(html): return re.sub(r'^<div class="cell"[^>]*data-read', '<div class="it" data-read', html)
p2 = '''<section class="face face--back" id="face-p2" aria-label="2面">
%s
<div class="row main grow">
  <div class="col k1">
    %s
    <article class="it heavy" data-read="press"><h3 class="hl-m" style="font-size:19px">%s</h3><div class="tx">%s</div></article>
    <article class="it heavy" data-read="portrait"><h3 class="boxhl" style="font-size:18px">%s</h3><div class="tx small"><p>%s</p></div></article>
    %s
    %s
  </div>
  <div class="col k2">
    %s
    %s
    <div class="row it dbl">
      %s
      %s
    </div>
    <div class="row it heavy">
      %s
      %s
    </div>
  </div>
  <div class="col k3">
    %s
    %s
    <article class="it heavy" data-read="paris"><h3 class="boxhl" style="font-size:18px">パリの映画館までハリウッドだらけ、ダマスカスの仏語通も苦笑い</h3><div class="tx small"><p>%s</p></div></article>
    <article class="it" data-read="band"><h3 class="hl-s">%s</h3><div class="tx small"><p>%s</p></div></article>
    %s
    %s
  </div>
</div>
</section>''' % (runhead(2), E('cat').replace('class="it first"', 'class="it first stretch"'), press_t, P(press_p), portrait_t, portrait, E('market'),
                 E('ad-driver').replace(' grow"', '"'),
                 E('a-giin'), E('wheat').replace('class="it heavy"', 'class="it heavy stretch"'), E('canteen'), E('cafe'), E('lost'), E('wanted'),
                 E('bedouin').replace('class="it first"', 'class="it first stretch"'), E('cinema'), paris, band_t, band,
                 E('greeting').replace('class="it first"', 'class="it"'), E('feast'))

# ---- 3面：続報 ----
p3 = '''<section class="face face--front" id="face-p3" aria-label="3面">
%s
<div class="banner">続報　分割案否決のあと</div>
<div class="row main grow">
  <div class="col b1">
    <article class="it lead first stretch" data-read="victory">
      <h2 class="hl-xl" style="font-size:44px">%s</h2>
      <figure class="photo pano" data-slot="p8">%s<figcaption>否決の知らせに、寝間着のまま通りへ出て万歳を叫ぶ人々。</figcaption></figure>
      <div class="tx c3" style="margin-top:7px">%s</div>
    </article>
    <div class="row it heavy">
      <article class="cell" style="flex:1" data-read="sugar"><h3 class="boxhl" style="font-size:19px">%s</h3><div class="tx">%s</div></article>
      <article class="cell" style="flex:1" data-read="menu"><h3 class="hl-m">%s</h3><div class="tx">%s</div></article>
    </div>
    <div class="row it dbl">
      <div class="cell" style="flex:1" data-read="lost2"><h4 class="mini-h"><span>落とし物</span></h4><p class="small">%s</p></div>
      <div class="cell" style="flex:1" data-read="radio2"><h4 class="mini-h"><span>今夜のラジオ</span></h4><ul class="prog"><li><b>%s</b><span>%s</span></li></ul></div>
      <div class="cell" style="flex:1.15" data-read="calendar">%s</div>
      <div class="cell" style="flex:1" data-read="iftar-food">%s</div>
    </div>
  </div>
  <div class="col b2">
    <article class="it first" data-read="parade"><h3 class="loudhl">%s</h3><div class="tx">%s</div></article>
    <article class="it dbl stretch" data-read="sardine">
      <figure class="photo" data-slot="p9">%s<figcaption>店先に積まれた缶詰。値段は先週の半分である。</figcaption></figure>
      <h3 class="hl-m" style="margin-top:6px;font-size:19px">%s</h3>
      <div class="tx">%s</div>
    </article>
    %s
    <div class="ad grow" data-read="ad-ice" style="margin-top:6px">
      <span class="ad-ar" lang="ar">شراب التوت</span>
      <b>氷と蜜の店</b>
      <p>桑の実、あんず、ばら水。削りたての氷にお好みの蜜をかけます。遠い国の名前がお望みなら、それもお付けします。</p>
      <small>ハミディーエ市場　入口わき</small>
    </div>
  </div>
  <div class="col b3">
    %s
    <article class="it stretch" data-read="lady">
      <figure class="photo" data-slot="p10">%s<figcaption>南の街道を行く英国の老婦人。</figcaption></figure>
      <h3 class="hl-s" style="margin-top:5px">%s</h3>
      <div class="tx small">%s</div>
    </article>
    <div class="it heavy" data-read="price2"><h4 class="mini-h"><span>相場（否決のあと）</span></h4><ul class="price">%s</ul></div>
    <div class="it" data-read="word2"><h4 class="mini-h"><span>今日のアラビア語</span></h4><p class="small"><span class="ar" lang="ar" style="font-size:19px;font-weight:700">مبروك</span>（マブルーク）　「おめでとう」の意。否決の夜から、町じゅうでこの言葉が飛び交っている。</p></div>
    <div class="ad ad--dash grow" data-read="ad-photo" style="margin-top:2px">
      <b>記念写真</b>
      <p>歓迎パレードの日のご予約は、お早めに。二台目の車に乗られる方は、とくにお急ぎください。</p>
      <small>マルジェ広場　写真館</small>
    </div>
  </div>
</div>
<div class="row low">
  <div class="cell" style="flex:1" data-read="classified2"><h4 class="mini-h"><span>案内広告</span></h4><ul class="cls cls--row">%s</ul></div>
</div>
</section>''' % (runhead(3), victory_t, ph(8, '16/9', '真夜中の祝賀の通り'), P(victory_p),
                 sugar_t, P(sugar_p), A('カフェの品書き')[0], P(A('カフェの品書き')[1]),
                 arts['落とし物'][0], radio2[0], radio2[1],
                 re.search(r'<div class="tagline">.*?</div>\s*<div class="tx small">.*?</div>', E('calendar'), re.S).group(0),
                 re.search(r'<h4.*?</p>', E('iftar-food'), re.S).group(0),
                 parade_t.replace('凱旋パレードの車列順で、', '凱旋パレードの車列順で、<br>'), P(parade_p),
                 ph(9, '3/2', '市場に積まれたイワシの缶詰'), sardine_t, P(sardine_p), E('ad-sweets').replace(' grow"', '"'),
                 brief('baths', 'アレッポの公衆浴場').replace('class="it"', 'class="it first"', 1),
                 ph(10, '4/3', '街道を歩く英国の老婦人'), lady_t, P(lady_p),
                 ''.join('<li><b>%s</b>　%s</li>' % tuple(r) for r in price2),
                 ''.join('<li>%s</li>' % c for c in cls2))

# ---- 4面：政治の論考（三つ目の添付から） ----
ronko1_t, ronko1_p = A3('論考：二十四議席')
ronko2_t, ronko2_p = A3('論考：撤兵から一年')
pencil_t, pencil_p = A3('マルジェ広場裏')
monbu = '七月の総選挙で初議席を得た復興党（バアス党）の創設者、ミシェル・アフラク氏が教育相に入ると見られ、文部省の官僚たちがそわそわしているという。これまでは古い名望家や官僚出身者が座っていた椅子に、パリ帰りの教師や若い党員たちが乗り込んでくるというのだから無理もない。古参の視学官は「これからは教科書にアラブの統一だの社会主義だのが並ぶのか、それともまずは赤鉛筆の使い道から教えることになるのか」と茶をすすっているが、若い書記官たちのあいだではすでに「明日から背広の襟を正して、講義でも受ける気分で出勤しよう」とひそひそ話が交わされているそうだ。'
p4n = '''<section class="face face--back" id="face-p4" aria-label="4面">
%s
<div class="row main grow">
  <div class="col" style="flex:0 0 716px">
    <article class="it first stretch" data-read="ronko1">
      <div class="tagline"><span class="tag">論考</span></div>
      <h2 class="hl-xl" style="font-size:42px">二十四議席の与党と、<br>不作の年の算盤</h2>
      <figure class="photo pano" data-slot="p15">%s<figcaption>ジャズィーラ地方の麦畑。開墾の機械化が急がれている。</figcaption></figure>
      <div class="tx c3" style="margin-top:7px">%s</div>
    </article>
    <article class="it heavy" data-read="monbu"><h3 class="boxhl" style="font-size:20px">文部省の廊下に「先生」と「学生」の足音</h3><div class="tx c3">%s</div></article>
    <div class="row it dbl">
      <div class="cell" style="flex:1.2" data-read="seats">
        <h4 class="mini-h"><span>新しい議会の勢力</span></h4>
        <div class="seats" role="img" aria-label="定数127の内訳。国民党24、復興党5、無所属47、野党系51。"><span class="sk1" style="flex:24"></span><span class="sk2" style="flex:5"></span><span class="sk3" style="flex:47"></span><span class="sk4" style="flex:51"></span></div>
        <ul class="seatkey"><li><i class="sk1"></i><b>国民党</b>　24</li><li><i class="sk2"></i><b>復興党</b>　5</li><li><i class="sk3"></i><b>無所属</b>　47</li><li><i class="sk4"></i><b>人民党など野党系</b>　51</li></ul>
        <p class="small" style="margin-top:3px">定数は百二十七で、過半数は六十四議席である。国民党と復興党を合わせても二十九議席にしかならない。</p>
      </div>
      <div class="cell" style="flex:1" data-read="mira">
        <h4 class="mini-h"><span>小麦の買い上げ</span></h4>
        <ul class="terms">
          <li><b>価格</b><span>一トンにつき三百四十ポンドで買い上げる。</span></li>
          <li><b>数量</b><span>今年は約十万トンを見込み、倉庫には八万トンの在庫がある。</span></li>
          <li><b>機関</b><span>買い上げ機関は財務省に移り、来年六月まで続く。</span></li>
        </ul>
      </div>
      <div class="cell" style="flex:1.15" data-read="plan">
        <h4 class="mini-h"><span>産業投資計画のあらまし</span></h4>
        <ul class="terms terms--w6">
          <li><b>ラタキア</b><span>国の事業として港を建設する。</span></li>
          <li><b>ホムス</b><span>送油管の通過料を原油で受け取り、製油所を建てる。</span></li>
          <li><b>ジャズィーラ</b><span>未掘削の区画を外国の石油会社に開く。</span></li>
          <li><b>ハマー</b><span>水力発電と肥料の自給を検討する。</span></li>
        </ul>
      </div>
    </div>
  </div>
  <div class="col" style="flex:1">
    <article class="it first" data-read="ronko2">
      <div class="tagline"><span class="tag">論考</span></div>
      <h3 class="ctr" style="font-size:27px">撤兵から一年、<br>「準加盟」という距離感</h3>
      <div class="tx c2">%s</div>
      <p class="quote">今年の外交は、看板よりも実利で動いている。</p>
    </article>
    <div class="it" data-read="terms4">
      <div class="box" style="margin:4px 2px 2px">
        <h3><span>準加盟にあたって確かめた四点</span></h3>
        <ol class="small"><li>両国の主権は平等である。</li><li>シリアは外交と防衛の義務を負わない。</li><li>シリアは議会の決議で脱退できる。</li><li>合意なしに外国の基地を置かない。</li></ol>
      </div>
    </div>
    <div class="it heavy" data-read="parties">
      <h4 class="mini-h"><span>議会の顔ぶれ早わかり</span></h4>
      <ul class="terms">
        <li><b>国民党</b><span>クーワトリー大統領とマルダム首相の与党で、ダマスカスの名望家が中心である。</span></li>
        <li><b>人民党</b><span>アレッポを地盤とする野党で、北部の商工業者に支持が厚い。</span></li>
        <li><b>復興党</b><span>教師のアフラク氏らが率いる新しい党で、今回はじめて議席を得た。</span></li>
        <li><b>無所属</b><span>地方の地主や部族長が多く、法案ごとに賛否を決める。</span></li>
      </ul>
    </div>
    <div class="row it dbl grow">
      <div class="cell" style="flex:0 0 292px">%s</div>
      <div class="cell" style="flex:1" data-read="faisal"><h4 class="mini-h"><span>ファイサル王のアラブ政府とは</span></h4><p class="small">一九一八年の秋、オスマン軍が退いたダマスカスに、メッカの太守フサインの子ファイサルがアラブ政府を立てた。一九二〇年の春にはシリア王に推されたが、その夏にフランス軍がマイサルーンの峠で王の軍を破ったので、王国は四か月ほどで終わったのである。ファイサルはのちにイラクの王となり、兄のアブドゥッラーはトランスヨルダンを治めた。この政府を記念する式典がハーシム家への敬意になるのは、そのためである。</p></div>
    </div>
  </div>
</div>
</section>''' % (runhead(4), ph(15, '16/9', 'ジャズィーラ地方の麦畑とトラクター'), P(ronko1_p), '<p>%s</p>' % monbu, P(ronko2_p), toon(1))

# ---- 5面：外務省と官庁の裏話（本文に貼られた原稿） ----
yawa = [
 '国連の採決に先立って、外務省が世界各国へ送った協力要請に対する返書には、それぞれの国柄がじつによく表れていたらしい。なかでも書記官たちのあいだで「商人の鑑」として語り草になっているのが、オランダ王国から届いた一通である。',
 'ダマスカス側は、オランダ領東インドに暮らす数千万のムスリム世論にも触れつつ、採決での棄権を丁重に求めた。これに対するハーグからの返書は、前半だけを読めば実に厳粛なものだった。アメリカ合衆国をはじめとする関係国との協議を踏まえ、わが国は分割案に賛成する方針を決めたので、残念ながらシリアの要請には応えられないと記されている。',
 'ところが手紙はそこで終わらず、紙も改めぬまま後半で急に声の調子が変わる。シリア北東部の油田開発には強い関心があり、ロイヤル・ダッチ・シェルとの協議を進めたいので、開発権の条件と資料をさっそく送ってほしい、パレスチナ問題での意見の違いが両国の経済関係を妨げないよう願っている、と結ばれていたのである。これを読んだ老書記官は「イギリス人はお説教で石油を取りに来るが、オランダ人は断り状の余白で見積もりを頼んでくる。むしろ清々しい」と感心していたという。',
 'その一方で、街のカフェの常連たちを一番困惑させたのは、分割案に賛成演説をぶったタイ王国である。ウマイヤ・モスク脇のカフェでは、老人たちが水たばこを回しながら「天地開闢このかた、シリア人とシャム人が喧嘩したことが一度でもあったか」と一晩考え込み、きっとバンコクの役人が地図を読み違えたのだろうという結論に落ち着いた。',
 'もっと身近なところでは、トルコとの合意でイスケンデルン港のシリア貨物優遇が決まったという知らせが、発表その日のうちにアレッポの隊商宿を駆け巡った。この一年、ベイルート港の高い荷役料に泣かされてきたアレッポの輸入商たちは大喜びでピスタチオ菓子の大皿を注文していたが、オリエント・パレス・ホテルの二階に泊まっていたベイルートの回漕問屋の代理人は、ニュースを聞くやいなや二日早く宿を引き払った。帰り際に帳場で「ダマスカスはアラブの兄弟愛を忘れた」と憤慨していたそうだが、要するに五分（ごぶ）の仲介手数料が惜しかっただけである。']
herring = [
 '国連の採決で分割案に反対票を投じてくれたスウェーデン王国から、北東部の小麦を運ぶための農業用トラック五十台を約十二万五千ドルで買い付ける話がまとまった。値段も手頃で結構な商談なのだが、いま経済省と税関の役人たちが青ざめているのは、トラックの方ではなく、先方が好意で「ついでにつけてくれた」一トンの缶詰のことである。',
 '事の起こりは、本荷の船便より一足先に、見本として届いた小さな木箱だった。「シュールストレミング」という北欧伝統のニシンの塩漬け缶詰だと聞き、先週市場に出回ったポルトガル産のイワシ缶のようなものだろうと思った経済省の若い書記が、昼休みに給湯室で缶切りを当てた。缶が妙に丸く膨らんでいるのを不審がる者はいたが、止める者はいなかったという。',
 '次の瞬間、書記の袖に黄色い汁が飛び散り、五分後にはその階の職員が全員、中庭へ逃げ出していた。隣の課の守衛はマルジェ広場の下水管が破裂したと思って水道局へ走り、中庭のいちじくの木の下で昼寝をしていた野良猫が二匹、塀を飛び越えて逃げたまま三日経っても戻ってこない。',
 'ただちに北欧事情に詳しい通訳が呼ばれ、「地中海の暑さで荷が腐ってしまったらしい」と先方に問い合わせたところ、返ってきた答えは役人たちをさらに震え上がらせた。その缶詰は最初からそういう匂いの食べ物であり、本国の人間でも決して屋内で開けることはなく、しかもまったく同じ缶詰がいま本国で一トン分、トラック五十台と一緒に船へ積み込まれているというのである。',
 '一トンといえばおおよそ二千缶である。トラックはカーミシュリーの農場に今すぐ必要だから契約を断るわけにもいかないが、ラタキア港の倉庫番たちは噂を聞きつけて今から受け取りを渋っている。省内では「国連で分割案に賛成した国々の公使を招く晩餐会の前菜に出してはどうか」という意見が出た一方、担当官の一人は三杯目のコーヒーをすすりながら「どうせ頼むならノルウェーに鮭の養殖でも習うんだった」とぼやいていたそうである。']
ensoku = '国連での採決を前に、パレスチナのガリラヤやネゲヴの荒れ地で、お揃いの運動着を着た若者たちが集団で長距離ハイキングをしているという噂が、国境を越えて伝わってきた。ユダヤ機関が進める青少年の体育・野外活動計画だそうだが、ダマスカスのカフェで話を聞いた旅人によると、ただのピクニックにしては隊列の整い方や歩幅が妙に揃っているらしい。水筒と地図をぶら下げて炎天下の丘を歩く姿を見た国境近くの村人は、「遠足にしては真剣すぎるし、かといって軍隊と呼ぶにはまだ少し青い。いったいどこまで歩くつもりなんだろうな」と首をひねっていたという。'
p5n = '''<section class="face face--front" id="face-p5" aria-label="5面">
%s
<div class="row main grow">
  <div class="col" style="flex:0 0 660px">
    <article class="it lead first stretch" data-read="herring">
      <div class="tagline"><span class="tag">官庁裏話</span></div>
      <h2 class="hl-xl" style="font-size:46px">ラタキア桟橋の異臭騒ぎ</h2>
      <p class="deck">北欧から届いた「一トンのおまけ」　見本の木箱ひとつで経済省の一階が空に</p>
      <figure class="photo pano" data-slot="p16">%s<figcaption>中庭へ逃げ出した経済省の職員たち。窓はすべて開け放たれた。</figcaption></figure>
      <div class="tx c3" style="margin-top:7px">%s</div>
    </article>
    <div class="row it heavy">
      <article class="cell" style="flex:1" data-read="ensoku"><h3 class="hl-m" style="font-size:20px">南の丘に現れた、妙に足並みのそろう「遠足隊」</h3><div class="tx">%s</div></article>
      <div class="cell" style="flex:1">%s</div>
    </div>
  </div>
  <div class="col" style="flex:0 0 300px">
    <article class="it first" data-read="yawa">
      <div class="tagline"><span class="tag tag--green">外交夜話</span></div>
      <h3 class="loudhl">断りの手紙は上から読み、<br>商談は下から読む</h3>
      <div class="tx">%s</div>
    </article>
  </div>
  <div class="col" style="flex:1">
    <article class="it first" data-read="pencil">
      <div class="tagline"><span class="tag">マルジェ広場裏</span></div>
      <h3 class="hl-m" style="font-size:20px">不眠の外務省と、消えた色鉛筆</h3>
      <div class="tx small">%s</div>
    </article>
    <div class="letter" data-read="letter">
      <h4>ハーグからの返書（あらまし）</h4>
      <p><b>前半</b>関係国との協議を踏まえ、わが国は分割案に賛成する方針を決めた。貴国の要請には応えられない。</p>
      <div class="fold">ここから後半</div>
      <p><b>後半</b>北東部の油田開発には強い関心がある。開発権の条件と資料を、さっそく送られたい。</p>
    </div>
    <div class="it dbl" data-read="clocks">
      <h4 class="mini-h"><span>七時間の時差</span></h4>
      <div class="clocks"><figure><svg viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="36" fill="none" stroke="currentColor" stroke-width="3"/><line x1="40" y1="7" x2="40" y2="13" stroke="currentColor" stroke-width="2.4" transform="rotate(0 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(30 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(60 40 40)"/><line x1="40" y1="7" x2="40" y2="13" stroke="currentColor" stroke-width="2.4" transform="rotate(90 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(120 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(150 40 40)"/><line x1="40" y1="7" x2="40" y2="13" stroke="currentColor" stroke-width="2.4" transform="rotate(180 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(210 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(240 40 40)"/><line x1="40" y1="7" x2="40" y2="13" stroke="currentColor" stroke-width="2.4" transform="rotate(270 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(300 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(330 40 40)"/><line x1="40" y1="40" x2="40" y2="21" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" transform="rotate(0 40 40)"/><line x1="40" y1="40" x2="40" y2="11" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="40" cy="40" r="3" fill="currentColor"/></svg>ニューヨーク<small>正午</small></figure><figure><svg viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="36" fill="none" stroke="currentColor" stroke-width="3"/><line x1="40" y1="7" x2="40" y2="13" stroke="currentColor" stroke-width="2.4" transform="rotate(0 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(30 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(60 40 40)"/><line x1="40" y1="7" x2="40" y2="13" stroke="currentColor" stroke-width="2.4" transform="rotate(90 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(120 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(150 40 40)"/><line x1="40" y1="7" x2="40" y2="13" stroke="currentColor" stroke-width="2.4" transform="rotate(180 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(210 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(240 40 40)"/><line x1="40" y1="7" x2="40" y2="13" stroke="currentColor" stroke-width="2.4" transform="rotate(270 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(300 40 40)"/><line x1="40" y1="7" x2="40" y2="10" stroke="currentColor" stroke-width="1.2" transform="rotate(330 40 40)"/><line x1="40" y1="40" x2="40" y2="21" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" transform="rotate(210 40 40)"/><line x1="40" y1="40" x2="40" y2="11" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="40" cy="40" r="3" fill="currentColor"/></svg>ダマスカス<small>午後七時</small></figure></div>
      <p class="small">国連で昼の採決が始まるころ、ダマスカスは夕食どきである。夜の採決の結果は、こちらの夜明け前に届く。</p>
    </div>
    <div class="ad" data-read="ad-pencil">
        <b>文房具と製図用品</b>
        <p>赤と青の色鉛筆、ただいま品切れです。次の入荷は来週の船便になります。塗り絵は在庫がございます。</p>
        <small>サーリヒーエ通り　文房具店</small>
      </div>
  </div>
</div>
<div class="row low">
  <div class="cell" style="flex:1" data-read="classified3"><h4 class="mini-h"><span>案内広告</span></h4><ul class="cls cls--row"><li>譲ります。北欧産ニシンの缶詰、近く約二千缶。屋外で開けられる方に限ります。経済省倉庫係まで。</li><li>求む。中庭から逃げた猫二匹の行方をご存じの方。いちじくの木の下でお待ちします。経済省守衛室。</li><li>ベイルート港の荷役でお困りの輸入商の方へ。イスケンデルン経由の見積もりを承ります。アレッポ隊商宿内、回漕店。</li></ul></div>
</div>
</section>''' % (runhead(5), ph(16, '16/9', '中庭へ逃げ出した役所の職員たち'), P(herring), '<p>%s</p>' % ensoku, toon(2), P(yawa), P(pencil_p))

# ---- 文化の面に載せる原稿（本文に貼られたもの） ----
mosque = [
 'カフェの客に「クルアーンでいちばん長い節は何の話か」と尋ねると、たいてい預言者の奇跡か最後の審判だろうと答える。実際には第2章282節、通称「負債の節」で、金の貸し借りの手続きを細かく定めた一節である。期限を決めて金を貸すときは、金額と期日を正確に書き留め、公平な書記に書かせ、証人を二人立てること。ただし市場の店先で品物と現金をその場でやり取りする商いなら、いちいち書かなくてもよいと続く。ハミディーエ市場の商人たちは、この一節だけはどの学者よりも忠実に守っているが、帳簿を閉じた途端にほかの節を忘れがちなのが難点である。',
 '金の貸し借りについては聖典の教えをきっちり守るダマスカスの住人も、第49章12節となると急に耳が遠くなる。そこでは他人の秘密を詮索することや陰口が厳しく戒められており、陰口を叩くのは「死んだ兄弟の肉を食べるようなものだ」とまで書かれている。実は創刊号を出してから、編集部にこの一節を書き写した手紙が二通届いた。あらかじめ弁明しておくと、某省の幹部が夜中によその窓から顔を出した話は公共の記録であって、断じて陰口ではない。少なくとも、宗教裁判所の判事から呼び出し状が届くまではそういうことにしておく。',
 '編集部宛ての当てこすりは読者からだけでなく、階下の印刷所からも届く。先週、植字工の親方が編集長の机の前の壁に、預言者の言行録（ハディース）の一節を墨で書いて貼りつけた。「労働者の汗が乾く前に、その賃金を払え」という有名な言葉である。支払い能力があるのに給金を遅らせるのは不正だという意味だが、八月のダマスカスでは夕方まで職人の汗が乾かない。おかげで本紙の会計係も、日没までは支払いを待ってもらえる理屈になっている。',
 '働き方に関する預言者の言葉をもう一つ挙げておきたい。「たとえ世界の終わりが来ようとも、手にナツメヤシの苗木があるなら、立ち上がる前にそれを植えよ」という言行録である。明日どうなるか分からない時勢でも、大騒ぎして手を止めるなという教えだ。近ごろカフェや議会では、国連の採決がどう転ぶかで毎週この世の終わりが来るような演説が飛び交っているが、郊外のグータ農園に出れば、農夫たちはいつも通り黙って苗を植えている。預言者の言葉をよく知っているのは、どうやら議事堂の先生方より農夫の方らしい。']
rumi = [
 '十三世紀の詩人ジャラールッディーン・ルーミーといえば、ペルシア語で詩を書きアナトリアのコニヤで暮らした人物として知られるが、若いころアレッポとダマスカスの学院に何年も留学していたことは案外知られていない。大著『精神的マスナヴィー』は、葦原から切り離された葦笛が故郷を恋うて鳴る有名な詩で幕を開け、そのあとにいくつもの寓話が続く。',
 'そのなかに、暗い部屋に入れられた象の話がある。インドから来た象を見ようと人々が暗闇で手探りをするが、鼻を掴んだ男は「象とは水道管のようなものだ」と言い、耳を触った男は「うちわだ」と主張し、脚を抱えた男は「柱に違いない」と言い張って譲らない。もしめいめいが蝋燭を一本持っていれば、言葉の食い違いは消えただろうとルーミーは結んでいる。先週の議会の予算審議を傍聴したかぎりでは、あの議場には蝋燭を持っている者が一人もいなかったようである。',
 'ここでは暗闇が争いの原因だったが、『マスナヴィー』の第2巻には、真っ昼間に言葉の違いだけで殴り合いになる男たちが出てくる。ペルシア人とアラブ人とトルコ人とギリシア人の四人が旅の途中で一枚の銀貨を手に入れ、何を買うかで口論になった。ペルシア人は「アングールを買う」と言い、アラブ人は「いや、イナブだ」と譲らず、トルコ人は「ウズムがいい」、ギリシア人は「イスタフィルにしろ」と叫んでつかみ合いになる。四つの言葉はどれも「ぶどう」の意味なのだが、互いの言葉を知らないせいで拳が飛ぶという話である。近ごろの国際会議には優秀な通訳がついているはずだが、それでも似たような騒ぎが起きているところを見ると、問題は言葉だけではなかったらしい。',
 'では言葉をたくさん知っていれば賢いかというと、ルーミーはそうも言わない。第1巻に、自慢屋の文法学者が小舟に乗る話がある。学者は櫂を漕ぐ船頭に「お前はこれまでに文法を学んだことがあるか」と尋ねた。「いいえ」と答えると、学者は鼻で笑って「それは人生の半分を無駄にしたな」と言った。やがて風が強まり、舟が渦に巻かれて沈みかけると、今度は船頭が青ざめた学者に尋ねる。「旦那、泳ぎ方は習ったかね」「いや、知らん」「それならあんたの人生はまるごと無駄になったな。この舟はもう沈む」。目下、将校クラブで夜なべしてフランス語の動詞の活用を暗記している若い将校たちには、あまり聞かせない方がいい話である。']
books = [
 ('王朝は三代で滅びる', 'イブン・ハルドゥーン', 'いまから五百五十年ほど前、ティムールの大軍がダマスカスを包囲したとき、城壁の上から縄で吊り下ろされて敵陣へ交渉に向かった学者がいる。名著『歴史序説』を書いたイブン・ハルドゥーンである。彼の本によれば、新しい王朝は砂漠の部族のような強い連帯感によって打ち立てられるが、都会に定住して贅沢を覚えると連帯がゆるみ、おおよそ三代、百二十年ほどで滅びるという。また、政府が自ら商売に手を出すと民間の商人が立ち行かなくなり、結局は税収まで減るとも書いている。カーミシュリーから出てきて自動車を三台まとめて買った小麦成金の一族はまだ一代目だから、この本に従うなら、心配すべきは孫の代ということになる。'),
 ('東洋人か、地中海人か', 'ターハー・フサイン', 'そのイブン・ハルドゥーンの社会哲学をテーマに、三十年前にパリのソルボンヌ大学で博士号を取ったのが、エジプトの盲目の文豪ターハー・フサインである。彼はのちに『エジプト文化の未来』という本を書き、アラブの知識人のあいだに大論争を巻き起こした。エジプトやシリアのように地中海に面した土地の文化は、インドや中国のような「東洋」ではなく、古くからギリシアやフランスと同じ「地中海文明」の仲間だという主張である。だからヨーロッパの学問や制度を取り入れても、よその真似にはならないと彼は言う。ダマスカスの民族主義者たちはこの議論を聞くとすぐに顔をしかめるが、そういう人にかぎってフランス仕立ての背広を着てパリの雑誌を脇に抱えているのは妙な話である。'),
 ('封鎖された町の夏', 'カミュ『ペスト』', '同じ地中海の向こう岸から、今年の六月にパリで出たばかりの小説が船便でサーリヒーエ通りの洋書店に届いた。著者のアルベール・カミュは仏領アルジェリア生まれの若い作家で、題名は『ペスト』という。アルジェリアの港町オランに突然ペストが発生し、町の門が閉じられて外の世界と切り離される物語である。小説のなかには威勢のいい英雄は出てこない。混乱に乗じて闇取引で儲ける商人がおり、書類の形式ばかり気にする役人がおり、神の罰だと説教する神父がいて、ただ黙々と病人を診つづける医師がいる。シリア大学の学生たちはパリの流行を追うつもりで買っているようだが、国連の採決前にイワシの缶詰を買い占めた商人や、役所の窓口の顔を思い浮かべれば、ダマスカスの話として読んでもさほど違和感はない。')]
academy = [
 ('電話を何と呼ぶか　アラビア語アカデミーの苦心', 'ウマイヤ・モスクのすぐ北側に、1919年に創設されたアラブ世界でいちばん古い言語院、アラビア語アカデミーの建物がある。静かな中庭の奥では、老学者たちが集まって、西洋から入ってくる新しい道具に正しいアラビア語の名前をつける仕事を続けている。たとえば電話には、古典語で「姿の見えない呼び声」を意味する「ハーティフ」という語を当てた。ラジオは「広めるもの」という意味の「ミズヤーア」で、カイロやダマスカスの学者たちのあいだでは、パンに肉を挟んだサンドイッチまで古典の語根を使って言い換えようと議論になったことがある。どれも苦心の作には違いないが、アカデミーの門を一歩出れば、通りの子どもも議員もみんな「テレフォン」で電話をかけ、「サンダウィッシュ」をかじっている。'),
 ('銀幕のなかの見知らぬ「東洋」', 'アカデミーの老先生たちが「西洋の言葉に町が荒らされる」と嘆いている一方で、若い文化人たちが頭を抱えているのは、西洋の映画のなかに出てくるわれわれの姿である。夏の夜、ビルの屋上にある野外映画館へ行って、ダマスカスやバグダードを舞台にしたハリウッドの冒険映画を観てみるがいい。銀幕のなかの男たちは一人残らず頭に大きなターバンを巻いて反り返った刀を差し、宮殿の池のまわりでは薄絹の女たちが昼間から踊っていて、路面電車に乗る者もいなければ新聞を読む者もいない。先週、木の折り畳み椅子でこの映画を観ていたシリア大学の講師が、隣の友人に「俺たちは背広にネクタイを締めて座っているのに、アメリカ人はいつまで魔法の絨毯を探しているんだ」とぼやいていた。もっとも、その屋上席も夜半まで満員だったから、切符を売る商売にかけては向こうの方が一枚上手である。')]

# ---- 6面：モスクと市場のあいだ、学士院と屋上映画館 ----
p6c = '''<section class="face face--back" id="face-p6" aria-label="6面">
%s
<div class="row main grow">
  <div class="col" style="flex:0 0 740px">
    <article class="it first stretch" data-read="mosque">
      <h2 class="hl-xl" style="font-size:44px">モスクと市場のあいだ</h2>
      <figure class="photo pano" data-slot="p11">%s<figcaption>帳簿をつけるハミディーエ市場の商人。貸し借りは必ず書き留める。</figcaption></figure>
      <div class="tx c3" style="margin-top:7px">%s</div>
    </article>
  </div>
  <div class="col" style="flex:1">
    <article class="it first stretch" data-read="academy">
      <h3 class="ctr" style="font-size:27px">学士院と屋上映画館</h3>
      <figure class="photo" data-slot="p12">%s<figcaption>夏の夜の屋上映画館。折り畳み椅子は夜半まで満席である。</figcaption></figure>
      <div class="tx c2" style="margin-top:7px">%s</div>
    </article>
  </div>
</div>
<div class="row low">
  <article class="cell" style="flex:1" data-read="seso">
    <div class="tagline"><span class="tag">街角の世相</span></div>
    <h3 class="hl-l" style="font-size:30px">カフェの「大実業家」と、妻の金の腕輪</h3>
    <div class="tx c3">%s</div>
  </article>
  <div class="cell" style="flex:0 0 344px">%s</div>
</div>
</section>''' % (runhead(6), ph(11, '16/9', '帳簿をつける市場の商人'), P(mosque),
                 ph(12, '4/3', '夜の屋上映画館'), ''.join('<p class="sub">%s</p><p>%s</p>' % x for x in academy), P(seso), toon(3))

# ---- 7面：ルーミーを読む、サーリヒーエ通りの読書机 ----
p7c = '''<section class="face face--front" id="face-p7" aria-label="7面">
%s
<div class="row main grow">
  <div class="col" style="flex:0 0 590px">
    <article class="it first stretch" data-read="rumi">
      <div class="tagline"><span class="tag tag--green">ルーミーを読む</span></div>
      <h2 class="hl-xl" style="font-size:44px">葦笛の寓話</h2>
      <figure class="photo pano" data-slot="p13">%s<figcaption>葦笛（ナーイ）を吹く楽士。</figcaption></figure>
      <div class="tx c3" style="margin-top:7px">%s</div>
    </article>
  </div>
  <div class="col" style="flex:1">
    <article class="it first stretch" data-read="books">
      <h3 class="ctr" style="font-size:27px">サーリヒーエ通りの読書机</h3>
      <figure class="photo pano" data-slot="p14">%s<figcaption>サーリヒーエ通りの洋書店。パリからの船便は週に一度届く。</figcaption></figure>
      <div class="row" style="margin-top:7px">%s</div>
    </article>
  </div>
</div>
<div class="row low">
  <div class="cell col" style="flex:0 0 260px"><div class="ad grow" data-read="ad-books"><b>洋書店</b><p>パリ発行の新聞・雑誌、船便にて毎週入荷。仏語辞書の予約も承ります。</p><small>サーリヒーエ通り</small></div></div>
  <div class="cell" style="flex:1" data-read="title-note">%s</div>
  <div class="cell" style="flex:1" data-read="numerals">%s</div>
  <div class="cell col" style="flex:0 0 268px">%s</div>
</div>
</section>''' % (runhead(7), ph(13, '16/9', '葦笛を吹く楽士'), P(rumi),
                 ph(14, '16/9', '洋書店の店先'),
                 ''.join('<div class="cell" style="flex:1"><h4 class="bookhl">%s<small>%s</small></h4><div class="tx"><p>%s</p></div></div>' % x for x in books),
                 re.search(r'<h4.*?</p>', E('title-note'), re.S).group(0), re.search(r'<h4.*</p>', E('numerals'), re.S).group(0), E('ad-radio'))

# ---- 8面（最終面）：旅人に聞く、カリフ、結び ----
cal8 = E('caliph').replace('class="it first"', 'class="it first stretch"', 1)
_fig = re.search(r'<figure class="photo inphoto">.*?</figure>', cal8, re.S).group(0)
cal8 = cal8.replace(_fig, '').replace('<div class="tx c2">', _fig.replace('photo inphoto', 'photo pano').replace('<img ', '<img style="object-position:50% 38%" ') + '\n      <div class="tx c2" style="margin-top:7px">', 1)
p8 = '''<section class="face face--back" id="face-p8" aria-label="8面">
%s
<div class="row main grow">
  <div class="col" style="flex:0 0 620px">
    <article class="it first stretch" data-read="interview">
      <div class="tagline"><span class="tag">旅人に聞く</span></div>
      <h3 class="hl-l" style="font-size:38px">「フランス連合」とは何者か</h3>
      <p class="deck">マダガスカルとインドシナに見る「責任の取り方」　イギリスとは違う？</p>
      <figure class="photo pano" data-slot="p7">%s<figcaption>カフェで仏字紙を広げるアルジェリア人の旅人。コーヒーは二杯目。</figcaption></figure>
      <div class="tx c3 qa" style="margin-top:7px">%s</div>
    </article>
    <div class="row it heavy">
      <div class="cell" style="flex:1" data-read="next">%s</div>
      <div class="cell" style="flex:1" data-read="desk">%s</div>
    </div>
  </div>
  <div class="col" style="flex:1">
    %s
    <div class="row it heavy">
      <div class="col" style="flex:1">
        %s
        %s
        %s
        <div class="it" data-read="narghile">%s</div>
        <div class="it" data-read="proverb"><h4 class="mini-h"><span>今日のことわざ</span></h4><p class="small"><span class="ar" lang="ar" style="font-size:19px;font-weight:700">القرد بعين أمّه غزال</span>　「猿も母親の目には羚羊（かもしか）に見える」。日本でいう親の欲目である。</p></div>
        %s
      </div>
      <div class="col" style="flex:0 0 262px">
        <div class="it first" data-read="classified">%s</div>
        %s
        %s
      </div>
    </div>
  </div>
</div>
<div class="row low">
  <div class="cell" style="flex:1" data-read="colophon">%s</div>
</div>
<div class="orn" aria-hidden="true" style="margin-top:8px"></div>
<p class="colophon"><span class="note" style="font-size:10.8px;color:var(--ink-soft)">本紙は国家ロールプレイゲームの中の架空の新聞です。登場する政治家や歌手の一部は実在の人物ですが、記事と広告はすべて創作で、史実とは関係ありません。</span></p>
</section>''' % (runhead(8), ph(7, '16/9', 'カフェで新聞を広げる旅人'), iv_body,
                 re.search(r'<h4.*?</ul>', E('next'), re.S).group(0), re.search(r'<h4.*?</p>', E('desk'), re.S).group(0),
                 cal8,
                 E('letters').replace('class="it"', 'class="it first"', 1), cell_to_it(E('notice')), cell_to_it(E('correction')),
                 re.search(r'<h4.*?</p>', E('narghile'), re.S).group(0),
                 E('ad-soap').replace(' grow"', '"'),
                 re.search(r'<h4.*?</ul>', E('classified'), re.S).group(0), E('ad-french'), E('ad-cafe').replace(' grow"', '"'),
                 re.search(r'<h4.*</p>', E('colophon'), re.S).group(0))

# ---- 割り付けのやり直し（2面から8面を上書きする） ----
exec(open('scripts/pages_v3.py', encoding='utf-8').read())

# ---- 全体を組み立てる ----
head = base[:base.index('<div class="zoomer" id="zoomer">')]
tail_i = base.index('<style>\n.bar{'); tail = base[tail_i:]
# 裏面用に書いてあった部品の指定（.runhead ほか）を取り出して共通の指定に足す
back_css = re.search(r'<style>\n\.runhead\{.*?</style>', base, re.S).group(0)
body = '''<div class="zoomer" id="zoomer">
<main class="stage" id="stage">
<div class="sheets" id="sheets">
<div class="sheet" id="sheetA">
%s
%s
%s
</div>
<div class="sheet" id="sheetB">
%s
%s
</div>
<div class="sheet" id="sheetC">
%s
%s
</div>
<div class="sheet" id="sheetD">
%s
%s
</div>
</div>
</main>
</div>

''' % (p1, back_css, p2, p3, p4n, p5n, p6c, p7c, p8)
out = head + body + tail
pathlib.Path('paper/index.html').write_text(out, encoding='utf-8')
print(len(out), out.count('data-read='))
