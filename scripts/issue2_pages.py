"""第2号の面ごとの定義。 python3 -I scripts/issue2_pages.py <面の番号>
オブジェクトの位置と大きさをここで決め、組み立てと撮影は issue2_common.py に任せる。
"""
import sys, re
sys.path.insert(0, 'scripts')
from issue2_common import *

def gy(n): return n * L          # 行の格子（面の上の端が起点）

def photo(id_, article, no, caption, **kw):
    d = dict(id=id_, kind='photo', article=article, img='photos/2gou_p%02d.jpg' % no, caption=caption)
    d.update(kw); return d

def page1():
    title = next(l for l in PACK.split('\n') if l.startswith('#### ■ 「栄転」'))[7:]
    main, deck = title.split(' ― ')
    sub = pack_field('「栄転」の裏に消えた', '副見出し').split(' ', 1)
    tenki = re.search(r'\*\*天気：\*\*\s*(.*)', PACK).group(1)
    idx = [('消えた十二万ポンド', 1), ('元外相に聞く', 3), ('パレスチナ　賛否の論考二本', 4), ('インド宿の三つの茶卓', 6), ('「紅い城」の曾孫', 7),
           ('巡礼帰りの土産話', 7), ('旅人に聞く　タイの夫婦', 8), ('長いスカートと夫の財布', 9), ('読者の詩壇', 9), ('「監督官」のその後', 10)]
    mast = ('<div class="orn" aria-hidden="true"></div><div class="mastrow">'
            '<div class="ear"><div class="it first"><div class="issue"><b>第2号</b>定価 5ピアストル<span class="ar" lang="ar" style="display:block;font-size:14px">الثمن ٥ قروش</span></div></div>'
            '<div class="it"><h4 class="mini-h"><span>天気</span></h4><p class="small">' + tenki + '</p></div></div>'
            '<header class="mast"><h1><span class="name-ar ar" lang="ar">ليالي شهرزاد</span><span class="name-jp">シャハラザードの夜</span></h1>'
            '<p class="kind"><i class="star" aria-hidden="true"></i><span>中東ゴシップ紙</span><i class="star" aria-hidden="true"></i></p>'
            '<p class="motto">夜明けが来る前に、すべての秘密を暴きましょう。</p></header>'
            '<div class="ear"><div class="it first"><h4 class="mini-h"><span>本号の主な記事</span></h4><ul class="idx">'
            + ''.join('<li><span>%s</span><span>%d面</span></li>' % t for t in idx) + '</ul></div></div></div>'
            '<div class="dateline"><span>ダマスカス発行　第2号</span><span>1947年12月</span><span class="ar" lang="ar">كانون الأول ١٩٤٧ — محرم / صفر ١٣٦٧ هـ</span></div>')
    BOTTOM = CH - 26
    TB = gy(53) + 8                     # 下の帯（風刺画と寸評）の上の端
    hitokoto = pack_paras('編集長シャハラザードのひとこと')[0]
    objects = [
      dict(id='mast', kind='runhead', x=0, y=0, w=CW, html=mast),
      dict(id='scoop-hl', kind='headline', article='scoop', c=[1, 5], y=dict(below='mast', gap=10),
           html='<div class="tagline" style="margin-bottom:2px"><span class="tag">政治・内閣刷新</span></div><h1 class="hl-xl" style="font-size:50px;margin:0">' + main + '</h1>'),
      dict(id='scoop-deck', kind='headline', article='scoop', c=[1, 5], y=dict(below='scoop-hl', gap=3), html='<p class="deck">' + deck + '</p>'),
      dict(id='scoop-sub', kind='headline', article='scoop', c=[1, 2], y=dict(below='scoop-deck', gap=10), html='<p class="sub">' + sub[0] + '<br>' + sub[1] + '</p>'),
      photo('scoop-face', 'scoop', 2, '前国防相のシャラーバーティー氏。', c=[2, 2], y=dict(below='scoop-sub', gap=10), bottom=gy(36) - 8, pos='50% 25%'),
      photo('scoop-ph', 'scoop', 1, 'カブーンの後方倉庫で封印を解かれた木箱。出てきたのは錆びた中古の部品と、底の裂けた軍靴だった。', c=[3, 5], y=dict(below='scoop-deck', gap=10), bottom=gy(36) - 8, pos='40% 70%'),
      dict(id='toon1', kind='photo', cls='toon', article='toon1', img='photos/2gou_t1.jpg', c=[1, 2], y=TB, bottom=BOTTOM - 6,
           caption='兵士の靴底より先に、前大臣の言い訳の底が抜けた', why='風刺画は面の下の端に置き、スクープの本文は上で止める'),
      dict(id='hitokoto', kind='box', article='hitokoto', c=[3, 5], y=TB, bottom=BOTTOM - 6, why='寸評は面の下の端に置き、スクープの本文は上で止める',
           html='<div class="in hitokoto yoko"><div class="tagline"><span class="tag">寸評</span></div><h3 class="hl-m">編集長シャハラザードのひとこと</h3><p>' + hitokoto + '</p></div>'),
      dict(id='tsuzuku', kind='mini', article='scoop', noread=True, c=[5, 5], y=gy(52), h=22, gapY=0, html='<p class="tsuzuku">（2面へつづく）</p>'),
      dict(id='kotowari', kind='mini', article='kotowari', c=[1, 5], y=BOTTOM, h=26,
           html='<p class="kotowari">本紙は国家ロールプレイゲームの中の架空の新聞です。記事と広告は創作で、写真と絵はすべて作りものです。</p>'),
      dict(id='scoop-tx', kind='flow', article='scoop', c=[1, 5], y=gy(14), bottom=gy(53), carry='2面', paras=pack_paras('「栄転」の裏に消えた')),
    ]
    return build(1, objects, G=0)

def runhead(n):
    return dict(id='runhead', kind='runhead', x=0, y=0, w=CW,
                html='<div class="orn" aria-hidden="true"></div><div class="runhead"><span>第%d面</span><span class="name ar" lang="ar">ليالي شهرزاد</span><span>シャハラザードの夜　1947年12月　第2号</span></div>' % n)

def linked(after_title, label):
    """記事に連動する小さな項目（案内広告、落とし物など）の文面。"""
    i = PACK.index(next(l for l in PACK.split('\n') if l.startswith('#### ') and after_title in l))
    return re.search(r'\*\*🔗連動・%s[^*]*\*\*\s*(.*)' % re.escape(label), PACK[i:]).group(1).strip()

def rule(id_, y): return dict(id=id_, kind='rule', x=0, y=y, w=CW, h=1)

SOBA = [('小麦', '不作の影響で高値がつづいている。政府の買い上げは一トン三百四十ポンドのまま変わらない。'),
        ('石鹸', 'ハイファ向けの出荷がつづき、町では品薄のまま高い。'),
        ('イワシ缶', 'まだ余っている。乾物屋では、一個買うともう一個ついてくる。'),
        ('冬蜜柑', 'ヤッファの初物が例年どおり届き、値は落ち着いている。'),
        ('羅紗', '長いスカートの流行で冬物のウール地が飛ぶように売れ、値上がりしている。'),
        ('中古の軍靴', '買い手がつかず暴落した。紙の芯が入ったものには、値がつかない。'),
        ('ストーブ', '初火の季節に入り、金物屋は煙突まで強気の値をつけている。')]
BANGUMI = [('日没', 'クルアーンの朗誦'),
           ('夜7時', '東方の外電（ヒジャーズ駅裏の宿では、この時間だけ三つの卓が一つになります）'),
           ('夜8時', '婦人の時間「冬の編み物」（お話は名流夫人がなさいます。実際に編んだ方のお名前は紹介されません）'),
           ('夜8時半', '官報の時間（前国防相の人事については、今夜も「適材適所」の一語だけが読み上げられる見込みです）'),
           ('夜9時', '歌謡の時間（マリー・ジュブラーン出演予定。局は念のためレコードも用意しています）')]

def page2():
    import json
    G = 76
    g = lambda n: G + n * L
    r1 = json.loads((ROOT / 'out/2gou_p01_report.json').read_text(encoding='utf-8'))
    sc = next(f for f in r1['flows'] if f['id'] == 'scoop-tx')       # 1面に入りきらなかったスクープの残り
    otoshi = linked('「栄転」の裏に消えた', '落とし物')
    ad = linked('「栄転」の裏に消えた', '案内広告').split('／☞ ')[1]
    assert ad.startswith('ラタキア産葉タバコの公正な買い付け・格付け相談承ります。'), ad
    LW = colx(2) + COLW                                              # 左の二段の幅
    objects = [
      runhead(2),
      # 左の二段：スクープの続き、議会食堂、マドリード、落とし物、広告
      dict(id='cont-hl', kind='headline', article='scoop', noread=True, c=[1, 2], y=g(0),
           html='<p class="kara">1面からつづく</p><h2 class="h2s" style="font-size:20px">「栄転」の裏に消えた十二万ポンド</h2>'),
      dict(id='cont-tx', kind='flow', article='scoop', c=[1, 2], y=dict(below='cont-hl', gap=6), bottom=g(19), paras=sc['rest'], contFirst=sc['restCont']),
      dict(id='r1', kind='rule', x=0, y=g(19) + 11, w=LW, h=1),
      dict(id='shokudo-hl', kind='headline', article='shokudo', c=[1, 2], y=g(20),
           html='<div class="tagline" style="margin-bottom:3px"><span class="tag">短報</span></div><h2 class="h2s" style="font-size:25px">議会食堂で凍りついた国民党席、笑いを噛み殺すアレッポとスワイダー</h2>'),
      dict(id='shokudo-tx', kind='flow', article='shokudo', c=[1, 2], y=dict(below='shokudo-hl', gap=6), bottom=g(36), paras=pack_paras('議会食堂で凍りついた')),
      dict(id='r2', kind='rule', x=0, y=g(36) + 11, w=LW, h=1),
      dict(id='madrid-hl', kind='headline', article='madrid', c=[1, 2], y=g(37),
           html='<div class="tagline" style="margin-bottom:3px"><span class="tag">軍</span></div><h2 class="h2s" style="font-size:21px">マドリードの銃声を聞いて、将校クラブから政党新聞が消えた朝</h2>'),
      dict(id='madrid-tx', kind='flow', article='madrid', c=[1, 2], y=dict(below='madrid-hl', gap=6), bottom=g(49), paras=pack_paras('マドリードの銃声を聞いて')),
      dict(id='otoshi', kind='mini', cls='otoshi', article='otoshi', c=[1, 2], y=g(50),
           html='<h4 class="mini-h"><span>落とし物</span></h4><p class="small">' + otoshi + '</p>'),
      dict(id='ad-tabako', kind='ad', article='ad-tabako', c=[1, 2], y=dict(below='otoshi', gap=12), bottom=g(64),
           html='<div class="ad ad--dash"><b>ラタキア産葉タバコの公正な買い付け・格付け相談承ります</b><p class="small">特定の老舗仲介人を通さずとも輸出できます。</p><small>ラタキア自由港・通商実務窓口</small></div>'),
      # 右の三段：新国防相の写真と相場、将校クラブ、ラジオと広告
      photo('ph04', 'scoop', 4, '新任のアトラシュ国防相。書類上の帳簿だけで判を押すのを拒み、後方倉庫を抜き打ちで検分させた。', c=[3, 4], y=g(0), bottom=g(22) - 2, pos='12% 40%'),
      dict(id='soba', kind='mini', cls='dan', article='soba', c=[5, 5], y=g(0),
           html='<h4 class="mini-h"><span>相場</span></h4><ul class="price">' + ''.join('<li><b>%s</b>　%s</li>' % t for t in SOBA) + '</ul>'),
      dict(id='r3', kind='rule', x=colx(3), y=g(22) + 11, w=CW - colx(3), h=1),
      photo('ph03', 'club', 3, '今朝の将校クラブ。新聞を囲んだ若手将校から、久しぶりに明るい笑い声が上がった。', c=[3, 5], y=g(23), bottom=g(41), pos='50% 45%'),
      dict(id='club-hl', kind='headline', article='club', c=[3, 5], y=dict(below='ph03', gap=8),
           html='<h2 class="h2s" style="font-size:28px">「これぞ文民のけじめ」<span class="deck2" style="font-size:16px;margin-left:10px">将校クラブの沈黙を破った拍手</span></h2>'),
      dict(id='club-tx', kind='flow', article='club', c=[3, 5], y=dict(below='club-hl', gap=4), lines=7, paras=pack_paras('「これぞ文民のけじめ」')),
      dict(id='r4', kind='rule', x=colx(3), y=g(51) + 11, w=CW - colx(3), h=1),
      dict(id='bangumi', kind='mini', cls='dan yoko2', article='bangumi', c=[3, 4], y=g(52),
           html='<h4 class="mini-h"><span>今夜のラジオ（ダマスカス放送）</span></h4><ul class="prog">' + ''.join('<li><b>%s</b><span>%s</span></li>' % t for t in BANGUMI) + '</ul>'),
      dict(id='ad-boots', kind='ad', article='ad-boots', c=[5, 5], y=g(52), bottom=g(64),
           html='<div class="ad"><b>頑丈な軍用長靴・本革ブーツ</b><p class="small">一足から誠実に仕立てます。紙芯や古靴のすり替えは一切いたしません。なお、お支払いはベイルートの幽霊会社ではなくダマスカスの店頭で。</p><small>旧市街・アルメニア人靴職人通り</small></div>'),
    ]
    return build(2, objects, G=G)

def tag(t): return '<div class="tagline" style="margin-bottom:3px"><span class="tag">%s</span></div>' % t
def h2(t, size): return '<h2 class="h2s" style="font-size:%spx">%s</h2>' % (size, t)
def hl(id_, article, c, y, html): return dict(id=id_, kind='headline', article=article, c=c, y=y, html=html)
def flow(id_, article, c, y, paras, **kw):
    d = dict(id=id_, kind='flow', article=article, c=c, y=y, paras=paras); d.update(kw); return d
def hrule(id_, y, c1=1, c2=5): return dict(id=id_, kind='rule', x=colx(c1), y=y, w=colx(c2) + COLW - colx(c1), h=1)
G2 = 76
def g(n): return G2 + n * L

ED_HITOKOTO = 'セーヌ川の水をたっぷり飲んできたとおぼしき、威勢のよいご投書である。英国の新聞が今なお十九世紀の眼鏡を外せずにいるというご指摘には、インドのポンド凍結騒ぎを見たダマスカスの商人たちも膝を打つに違いない。もっとも、去年までバラダ川のほとりに居座っていた「一番手」のフランス殿も、決して気前よく荷物をまとめたわけではないし、当のシリア政府は先日、その「二番手」のロンドン殿とポンド払いの兵器購入で手を握ったばかりである。――と偉そうに書いてはみたが、当の本紙も今号、英国発の立派なメディア殿から色刷りの全面広告を頂戴して冬の灯油代を稼いでいるのだから、人のことは言えないのである。 一番手であれ二番手であれ、西洋の旦那方には二度と家賃を取り立てにだけは来てほしくないものだ（広告料のお持ち込みなら、いつでも歓迎いたします）。'.replace('である。 一番手', 'である。一番手')
BUTAI_AD = 'なお、今号の紙面をめくって「おや、いつもの墨一色の安新聞に、えらく立派な色刷りの頁が挟まっているではないか」と目を丸くされた読者も多いことと存じます。英国発の先鋭メディア『The Royal World Network』殿より、今号限りの全面広告ならびに定期広告のご出稿を賜り、わざわざベイルートの石版印刷所へ色刷りの別刷りを誂えて綴じ込んだ次第です。おかげさまで階下の印刷所の灯油代と、冬のストーブ修理費が無事に賄えました。もっとも、あちらの面ではロンドンの新聞屋殿に威勢よく噛みつくご投書もそのまま載せております。言論は言論、広告料は広告料――それが旧市街の路地裏の流儀でございます。'
AD_CREDIT = '※本頁は英国『The Royal World Network』殿のご出稿による特別色刷り全面広告（第2号限定）です。なお、紙面の編集方針および茶店の噂話の内容とは一切関係ございません。'

def page3():
    iv = pack_paras('元外相に聞く：')
    uk = pack_paras('英国ぞ、何するものぞ')
    assert uk[0] == '投稿：フランス帰りの男'
    ed = ED_HITOKOTO
    B = 43
    objects = [
      runhead(3),
      hl('iv-hl', 'iv', [1, 5], g(0), tag('元外相に聞く') + '<h1 class="h1b" style="font-size:42px">「横断幕では綿花は運べぬのだよ」</h1><p class="deck2" style="font-size:16px">' + pack_field('元外相に聞く：', '副見出し') + '</p>'),
      photo('ph05', 'iv', 5, '冬の午後、書斎で取材に応じるナイーム・アンターキー前外相。', c=[3, 5], y=dict(below='iv-hl', gap=10), bottom=g(19) - 6, pos='50% 35%'),
      flow('iv-tx', 'iv', [1, 5], dict(below='iv-hl', gap=8), iv, bottom=g(B), qa=True),
      hrule('r1', g(B) + 11),
      hl('uk-hl', 'uk', [1, 5], g(B + 1), tag('読者欄・街の毒舌') + '<h2 class="h2s" style="font-size:30px">英国ぞ、何するものぞ！！<span class="deck2" style="font-size:15px;margin-left:10px">十九世紀の夢から醒めぬロンドンの新聞屋どもへ</span></h2><p class="byline">投稿：フランス帰りの男</p>'),
      dict(id='uk-ed', kind='box', article='uk-ed', c=[4, 5], y=g(64) - 6 - 286, h=286, why='編集部の返事は記事の右下の角に置き、投書の本文がそれを避ける',
           html='<div class="in tosho"><h5>編集部よりひとこと</h5><p style="font-size:12.6px;line-height:19px">' + ed + '</p></div>'),
      flow('uk-tx', 'uk', [1, 5], dict(below='uk-hl', gap=6), uk[1:], bottom=g(64)),
    ]
    return build(3, objects, G=G2)

def toon(id_, article, no, caption, **kw):
    d = dict(id=id_, kind='photo', cls='toon', article=article, img='photos/2gou_t%d.jpg' % no, caption=caption); d.update(kw); return d
def ad(id_, c, y, b, p_, small, cls='', **kw):
    d = dict(id=id_, kind='ad', article=id_, c=c, y=y, html='<div class="ad %s"><b>%s</b><p class="small">%s</p><small>%s</small></div>' % (cls, b, p_, small)); d.update(kw); return d
def otoshi(id_, c, y, text, **kw):
    d = dict(id=id_, kind='mini', cls='otoshi', article=id_, c=c, y=y, html='<h4 class="mini-h"><span>落とし物</span></h4><p class="small">' + text + '</p>'); d.update(kw); return d

KAISETSU_P = [
  ('アラブ高等委員会とは', 'パレスチナのアラブ人勢力を代表する機関として一九三六年の大ストライキの際に発足した。イギリスの弾圧と内部対立でいったん機能を失ったが、一九四六年六月、シリアの保養地ブルーダーンで開かれたアラブ連盟の特別会議によって再編された。議長は空席のまま、エルサレムの大ムフティーであるアミーン・アル＝フサイニー師が実質的な首班を務めてきた。'),
  ('大ムフティーとは何者か', '本来はイスラム法についての質問に答える高位の法学者（ムフティー）のうち、エルサレムの最高位にある者を指す。アミーン・アル＝フサイニー師は一九二一年に二十代でこの職に就き、聖地の管理権と豊富な宗教財団（ワクフ）の資金を背景にパレスチナ最大の政治指導者となった。一九三七年にイギリスの逮捕を逃れて脱出し、大戦中の欧州滞在を経て、戦後はカイロを拠点に活動していた。この秋ダマスカスに滞在したのち、聖地メッカへの巡礼に出立した。'),
  ('フサイニー家とナシャーシービー家', 'ともにエルサレムで何百年も続く名門で、オスマン朝の昔から市長や要職をめぐって激しく競い合ってきた。強硬な反英・独立路線を掲げるフサイニー家に対し、ラーギブ・アン＝ナシャーシービー氏を中心とするナシャーシービー家は実務的・穏健な路線を取り、トランスヨルダンのアブドゥッラー国王とも近いとされる。パレスチナの政治が一つにまとまりにくい理由のひとつである。')]

def page4():
    e1 = pack_paras('論考：「否」の先を担えぬ'); e2 = pack_paras('論考：防波堤を遠ざけて')
    objects = [
      runhead(4),
      photo('ph06', 'pal', 6, 'この秋、ウマイヤ・モスクで団結を説いた大ムフティー、アミーン・アル＝フサイニー師。', c=[1, 2], y=g(0), bottom=g(19) - 6, pos='55% 50%'),
      dict(id='kaisetsu', kind='box', article='kaisetsu', c=[3, 5], y=g(0), bottom=g(19) - 6,
           html='<div class="in">' + tag('解説') + '<div class="kaisetsu cols3">' + ''.join('<div><h5>%s</h5><p>%s</p></div>' % t for t in KAISETSU_P) + '</div></div>'),
      hrule('r1', g(19) + 11),
      hl('e1-hl', 'e1', [1, 5], g(20), tag('論考　その一') + h2('「否」の先を担えぬ指導部と、主権のけじめ', 30)),
      flow('e1-tx', 'e1', [1, 5], dict(below='e1-hl', gap=6), e1, bottom=g(41)),
      hrule('r2', g(41) + 11),
      hl('e2-hl', 'e2', [1, 5], g(42), tag('論考　その二') + h2('防波堤を遠ざけて誰を招き入れるのか', 30)),
      flow('e2-tx', 'e2', [1, 5], dict(below='e2-hl', gap=6), e2, bottom=g(64)),
    ]
    return build(4, objects, G=G2)

def page5():
    ura = pack_paras('官庁裏話：煙突から'); uwasa = pack_paras('街の噂：茶店の壁の'); mikan = pack_paras('大砲より先に蜜柑の')
    parts = linked('大砲より先に蜜柑の', '案内広告＆落とし物').split('／☞ ')
    assert parts[0].startswith('☞ 電話線の修理・復旧を承ります。') and parts[1].startswith('落とし物：'), parts
    objects = [
      runhead(5),
      toon('toon2', 'ura', 2, 'お菓子もストーブも礼儀も満点であった。ただ、電話だけは旅立つ朝まで風邪をひいていたらしい', c=[3, 5], y=g(0), bottom=g(19) - 4),
      hl('ura-hl', 'ura', [1, 2], g(0), tag('官庁裏話') + h2('煙突から煙は出たが、最後まで鳴らなかった電話', 25)),
      photo('ph07', 'ura', 7, '師の滞在中、屋敷の前には内務省の憲兵が昼夜交代で立っていた。', c=[2, 2], y=dict(below='ura-hl', gap=10), h=316, pos='50% 40%'),
      flow('ura-tx', 'ura', [1, 5], dict(below='ura-hl', gap=6), ura, bottom=g(29)),
      hrule('r1', g(29) + 11),
      # 街の噂
      hl('uwasa-hl', 'uwasa', [1, 3], g(30), tag('街の噂') + h2('茶店の壁の画鋲の跡と、胸をなでおろす蜜柑商人', 26)),
      photo('ph16', 'uwasa', 16, 'ウマイヤ・モスク裏の茶店の壁。切り抜き写真は剥がされ、画鋲の跡だけが残った。', c=[2, 3], y=dict(below='uwasa-hl', gap=10), h=278, pos='50% 45%'),
      flow('uwasa-tx', 'uwasa', [1, 3], dict(below='uwasa-hl', gap=6), uwasa, bottom=g(58)),
      ad('ad-denwa', [1, 3], g(59), '電話線の修理・復旧を承ります', '先月まで「原因不明の故障」が続いていたアブー・ルンマーネ地区の一部屋敷も、現在は無事開通しております。', '市内電気工事店', bottom=g(64)),
      # 蜜柑のトラック
      photo('ph08', 'mikan', 8, 'ヤッファの初物オレンジを積んだトラック。整備工たちは板バネとエンジンの点検に追われている。', c=[4, 5], y=g(30), bottom=g(46), pos='50% 50%'),
      hl('mikan-hl', 'mikan', [4, 5], dict(below='ph08', gap=8), h2('大砲より先に蜜柑のトラックが国境を越えた', 21) + '<p class="deck2">ヤッファの「休戦木箱」と徹夜の整備工</p>'),
      flow('mikan-tx', 'mikan', [4, 5], dict(below='mikan-hl', gap=6), mikan, lines=9),
      otoshi('otoshi5', [4, 5], dict(below='mikan-tx', gap=14), parts[1][len('落とし物：'):]),
    ]
    return build(5, objects, G=G2)

TIMUR_BOX = ('最後のムガル皇帝とティムール家', 'ムガル帝国は、十四世紀の末から十五世紀の初めにかけてデリーやダマスカスまで攻め込んだ中央アジアの征服者ティムールの子孫バーブルが、一五二六年にインドで開いた王朝であり、王家はティムール家を名乗ってきた。最後の皇帝バハードゥル・シャー二世は「ザファル」の号をもつ詩人でもあったのだが、一八五七年の大反乱で担ぎ上げられたために、翌年イギリスによって廃位され、ビルマのラングーンへ流されて、一八六二年にその地で没した。')

def fubutsu():
    return re.findall(r'^  \* \*\*(.+?)：\*\* (.+)$', PACK, flags=re.M)[:3]

def page6():
    india = pack_paras('茶卓は三つ、敵は二つ')
    parts = linked('麻袋の船で来た', '案内広告＆落とし物').split('／☞ ')
    assert parts[0].startswith('☞ カルカッタ直輸入') and parts[2].startswith('落とし物：'), parts
    fb = fubutsu(); assert [t for t, _ in fb] == ['ストーブの季節', '冬の一杯', '東門通りの十二月'], fb
    B = 39
    objects = [
      runhead(6),
      hl('india-hl', 'india', [1, 5], g(0), tag('インド動乱') + '<h1 class="h1b" style="font-size:40px">茶卓は三つ、敵は二つ</h1><p class="deck2" style="font-size:16px">ヒジャーズ駅裏の「インド宿」で睨み合う避難民たち</p>'),
      photo('ph09', 'india', 9, 'ヒジャーズ駅裏の巡礼宿の中庭。避難民たちは三つの卓に分かれて座っている。', c=[3, 5], y=dict(below='india-hl', gap=10), bottom=g(23) - 6, pos='50% 50%'),
      flow('india-tx', 'india', [1, 5], dict(below='india-hl', gap=8), india, bottom=g(B)),
      hrule('r1', g(B) + 11),
      toon('toon3', 'india', 3, '仲直りの秘訣は、もっと嫌いな相手を二人見つけることである', c=[1, 3], y=g(B + 1), bottom=g(60) - 4),
      otoshi('otoshi6', [1, 3], g(60) + 6, parts[2][len('落とし物：'):]),
      dict(id='fubutsu', kind='box', article='fubutsu', c=[4, 5], y=g(B + 1),
           html='<div class="in fubutsu">' + tag('冬の風物詩') + ''.join('<h5>%s</h5><p>%s</p>' % t for t in fb) + '</div>'),
      ad('ad-cha', [4, 5], dict(below='fubutsu', gap=12), 'カルカッタ直輸入・上等紅茶ならびに黄麻袋、入荷しました', '店先での国境線のご議論はお静かに願います。', 'ミーダーン入口・東方茶舗', bottom=g(64)),
    ]
    return build(6, objects, G=G2)

def page7():
    timur = pack_paras('麻袋の船で来た'); hajj = pack_paras('ソヴリン金貨とアメリカ車')
    parts = linked('麻袋の船で来た', '案内広告＆落とし物').split('／☞ ')
    assert parts[1].startswith('ペルシア語・ウルドゥー語の古い詩帳、装丁承ります。'), parts
    B = 41
    objects = [
      runhead(7),
      hl('timur-hl', 'timur', [1, 5], g(0), tag('インド動乱') + '<h1 class="h1b" style="font-size:38px">麻袋の船で来た「紅い城」の曾孫</h1><p class="deck2" style="font-size:16px">カルカッタから届いたティムール家の静かな詩帳</p>'),
      photo('ph10', 'timur', 10, 'ダマスカスに着いたベーダール・バフト氏とスルターナー夫人。当主は古い革鞄を自分の手で提げていた。', c=[4, 5], y=dict(below='timur-hl', gap=10), bottom=g(25) - 6, pos='22% 40%'),
      dict(id='timur-box', kind='box', article='timur', c=[4, 5], y=g(25) + 4,
           html='<div class="in kaisetsu one">' + tag('解説') + '<h5>%s</h5><p>%s</p></div>' % TIMUR_BOX),
      ad('ad-seihon', [4, 5], dict(below='timur-box', gap=12), 'ペルシア語・ウルドゥー語の古い詩帳、装丁承ります', '五百年前のダマスカス包囲の貸し借りは一切問いません。', 'ウマイヤ・モスク脇・古書製本所', cls='ad--dash', bottom=g(B)),
      flow('timur-tx', 'timur', [1, 3], dict(below='timur-hl', gap=8), timur, bottom=g(B)),
      hrule('r1', g(B) + 11),
      hl('hajj-hl', 'hajj', [1, 3], g(B + 1), tag('巡礼帰り') + '<h2 class="h2s" style="font-size:28px">ソヴリン金貨とアメリカ車<span class="deck2" style="font-size:15px;margin-left:10px">大巡礼から戻った商人の土産話</span></h2>'),
      photo('ph12', 'hajj', 12, 'ダマスカスのヒジャーズ駅。巡礼帰りの連中が口を揃えてこぼしていた駅である。', c=[4, 5], y=g(B + 1), bottom=g(B + 12), pos='50% 55%'),
      photo('ph17', 'hajj', 17, '秤に載せられた金貨と銀貨。', c=[3, 3], y=dict(below='hajj-hl', gap=10), h=174, pos='50% 50%'),
      flow('hajj-tx', 'hajj', [1, 5], dict(below='hajj-hl', gap=6), hajj, bottom=g(64)),
    ]
    return build(7, objects, G=G2)

OLD = (ROOT / 'drafts/dai2gou_muke_genko.txt').read_text(encoding='utf-8').split('\n')

def page8():
    thai = pack_paras('旅人に聞く：役場の紙切れ')
    objects = [
      runhead(8),
      hl('thai-hl', 'thai', [1, 5], g(0), tag('旅人に聞く') + '<h1 class="h1b" style="font-size:38px">役場の紙切れのはずが、メッカの巡礼着に</h1><p class="deck2" style="font-size:16px">' + pack_field('旅人に聞く：役場の紙切れ', '副見出し') + '</p>'),
      photo('ph11', 'thai', 11, pack_field('旅人に聞く：役場の紙切れ', '写真説明'), c=[1, 5], y=dict(below='thai-hl', gap=10), bottom=g(30) - 6, pos='50% 60%'),
      flow('thai-tx', 'thai', [1, 5], g(30), thai, bottom=g(64), qa=True),
    ]
    return build(8, objects, G=G2)

def page9():
    bazaar = pack_paras('冬の慈善バザー'); skirt = pack_paras('パリの「長いスカート」'); kosui = pack_paras('金曜はバラ油')
    poems = re.findall(r'^\d\. \*\*(.+?)\*\*（(.+?)）\n\s+`(.+?) / (.+?)`\n\s+【訳】(.+)$', PACK, flags=re.M)
    assert len(poems) == 4, len(poems)
    shidan = ''.join('<div><h5>%s</h5><p class="by">%s</p><p class="ar" lang="ar" dir="rtl">%s<br>%s</p><p class="yaku">【訳】%s</p></div>' % t for t in poems)
    objects = [
      runhead(9),
      hl('bazaar-hl', 'bazaar', [1, 3], g(0), tag('暮らし') + h2('冬の慈善バザー、毛糸の靴下より熱い「寄付金番付」', 24)),
      photo('ph13', 'bazaar', 13, 'アブー・ルンマーネ地区の慈善の集まり。広間の壁には、寄付金額の一覧表が貼り出される。', c=[1, 3], y=dict(below='bazaar-hl', gap=8), bottom=g(20) - 6, pos='50% 40%'),
      flow('bazaar-tx', 'bazaar', [1, 3], g(20), bazaar, lines=11),
      hrule('r1', g(31) + 11, 1, 3),
      hl('kosui-hl', 'kosui', [1, 3], g(32), h2('金曜はバラ油、水曜の夜はパリの匂い', 27) + '<p class="deck2">理髪師に罪を着せた某議員</p>'),
      flow('kosui-tx', 'kosui', [1, 3], dict(below='kosui-hl', gap=6), kosui, bottom=g(50)),
      hl('skirt-hl', 'skirt', [4, 5], g(0), tag('流行') + h2('パリの「長いスカート」に、保守派が早合点して夫が泣く', 23)),
      flow('skirt-tx', 'skirt', [4, 5], dict(below='skirt-hl', gap=6), skirt, lines=15),
      photo('ph18', 'skirt', 18, '新市街の洋品店の飾り窓に並んだ、パリふうの長いスカート。', c=[4, 5], y=dict(below='skirt-tx', gap=10), bottom=g(50) - 2, pos='50% 40%'),
      hrule('r2', g(50) + 11),
      dict(id='shidan', kind='mini', article='shidan', c=[1, 5], y=g(51) - 4,
           html='<div class="seclabel" style="margin-bottom:4px">読者の詩壇　古典の名句、今月の借り物</div><div class="shidan">' + shidan + '</div>'),
    ]
    return build(9, objects, G=G2)

def page10():
    sono = re.findall(r'^\* \*\*(.+?)：\*\* (.+)$', PACK[PACK.index('#### ■ 創刊号「次号予告」のその後'):PACK.index('#### ■ 読者投書')], flags=re.M)
    assert len(sono) == 3, sono
    sono_paras = []
    for t, b in sono: sono_paras += ['■' + t, b]
    letters = []
    for n in (225, 227, 229, 231):
        m = re.match(r'■ (\S+) (.+) （(.+?)）$', OLD[n - 1]); r = re.match(r'【編集部より】 (.+)$', OLD[n]); assert m and r, n
        letters.append((m.group(1), m.group(2), m.group(3), r.group(1)))
    teisei = [re.match(r'(\S+) (.+)$', OLD[n - 1]).groups() for n in (234, 235, 236)]
    butai = [OLD[237], BUTAI_AD, OLD[238]]; assert OLD[236] == '★ 編集部より（舞台裏）' and butai[0].startswith('今号の締め切り')
    A1, B0, B1, C0 = g(21), g(22), g(48), g(49)
    objects = [
      runhead(10),
      dict(id='sono-label', kind='headline', article='sono', c=[1, 5], y=g(0), html='<div class="seclabel">創刊号「次号予告」のその後</div>'),
      photo('ph14', 'sono', 14, '向かいの鶏肉屋の店先に座り込んだ「監督官」。', c=[1, 2], y=g(2), bottom=g(16) - 2, pos='25% 30%'),
      dict(id='yokoku', kind='mini', cls='dan yokoku', article='yokoku', c=[1, 2], y=g(16) + 6,
           html='<h4 class="mini-h"><span>次号予告</span></h4><ul><li>新連載「路地裏の旦那衆 ― カバダーイと夜の街角」</li><li>つなげないアラビア文字改革と、看板書道家</li><li>無帽の若者と、バールーディー氏の国民帽</li></ul>'),
      photo('ph15', 'sono', 15, 'ようやく登院したバラーズィー議員。', c=[5, 5], y=g(2), bottom=g(17), pos='50% 30%'),
      flow('sono-tx', 'sono', [3, 5], g(2), sono_paras, bottom=A1, marks=[['■', 'lt', True]]),
      hrule('r1', A1 + 11),
      dict(id='tosho-label', kind='headline', article='tosho', c=[1, 4], y=B0, html='<div class="seclabel">読者の投書</div>'),
    ] + [
      dict(id='tosho%d' % (k + 1), kind='mini', cls='tosho', article='tosho', c=[k + 1, k + 1], y=B0 + 40,
           html='<h5>%s</h5><p>%s</p><p class="by">（%s）</p><p class="rp"><b>編集部より</b>　%s</p>' % letters[k]) for k in range(4)
    ] + [
      dict(id='butai', kind='mini', cls='butai', article='butai', c=[5, 5], y=B0,
           html='<div class="seclabel" style="margin-bottom:6px">編集部より（舞台裏）</div>' + ''.join('<p>%s</p>' % t for t in butai)),
      hrule('r2', B1 + 11, 1, 4),
      dict(id='teisei', kind='mini', cls='tosho', article='teisei', c=[1, 3], y=C0,
           html='<div class="seclabel" style="margin-bottom:5px">訂正とお詫び</div><div class="teisei">' + ''.join('<div><h5>%s</h5><p>%s</p></div>' % t for t in teisei) + '</div>'),
      photo('ph19', 'butai', 19, '配達少年の新聞の束の上で昼寝をする「監督官」。', c=[4, 4], y=C0, bottom=CH - 22 - 4 - 57 - 6, pos='35% 50%'),
      dict(id='musubi', kind='mini', article='musubi', c=[1, 5], y=CH - 22 - 4 - 57,
           html='<div class="musubi" style="border-top:3px double var(--rule);padding-top:4px"><p class="ar" lang="ar">وأدرك شهرزادَ الصباحُ فسكتت عن الكلام المباح</p><p class="small">「シャハラザードは夜が明けたのを知り、許された語りをやめた」。『千夜一夜物語』で一夜の話を結ぶ決まり文句である。本紙も、ここで今号の筆を置く。</p></div>'),
      dict(id='tsukurimono', kind='mini', article='kotowari', c=[1, 5], y=CH - 22, h=22,
           html='<p class="kotowari">本紙に載っている写真と絵は、すべて作りものです。実在の人物を写した本物の写真は、一枚もありません。</p>'),
    ]
    return build(10, objects, G=G2)

def page11():
    """綴じ込みの全面広告（英国の担当者からの出稿）。色だけ紙に合わせ、図柄と文字はそのまま。"""
    objects = [
      dict(id='ad-rwn', kind='runhead', layer=1, cls='adfull', article='ad-rwn', x=-PAD['l'], y=-PAD['t'], w=W, h=H, bleed=True, html='<div class="waku"><img src="photos/2gou_ad_rwn.jpg" alt=""></div><svg viewBox="0 0 1032 1534" aria-hidden="true"><rect x="26" y="26" width="980" height="1482" fill="none" stroke="#a51628" stroke-width="10"/><rect x="42" y="42" width="948" height="1450" fill="none" stroke="#171512" stroke-width="2"/></svg>'),
      dict(id='ad-credit', kind='mini', article='ad-rwn', x=30, w=924, y=CH - 68, html='<p class="adcredit" style="font-size:10.8px">' + AD_CREDIT + '</p>'),
    ]
    return build(11, objects, G=0)

def page12():
    """色刷りの別刷りの裏に入れる、国内の卸商の全面広告（創刊号から続くイワシ缶の話）。絵は図形で描く。"""
    import math
    cx, cy, R = 516, 430, 900
    rays = ''
    for k in range(0, 36, 2):
        a0, a1 = math.radians(k * 10 - 5), math.radians(k * 10 + 5)
        rays += '<polygon points="%d,%d %.1f,%.1f %.1f,%.1f" fill="#e0aa2e" opacity=".55"/>' % (cx, cy, cx + R * math.cos(a0), cy + R * math.sin(a0), cx + R * math.cos(a1), cy + R * math.sin(a1))
    def can(x, y, w, h, col, sw=3):
        r = h * 0.28
        return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s" stroke="#171512" stroke-width="%s"/>' % (x, y, w, h, r, col, sw)
                + '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="none" stroke="#171512" stroke-width="1.5" opacity=".7"/>' % (x + h * .14, y + h * .14, w - h * .28, h - h * .28, r * .6))
    pile = ''
    cols = ['#e0aa2e', '#b23a2a', '#1d5560']
    w, h, gap = 112, 46, 8
    for row, n in enumerate((7, 6, 5)):
        x0 = 516 - (n * w + (n - 1) * gap) / 2
        for k in range(n):
            pile += can(x0 + k * (w + gap), 1290 - row * (h + 6), w, h, cols[(k + row) % 3])
    fish = '<g transform="translate(%d,%d)"><path d="M-150,0 C-95,-52 60,-52 120,0 C60,52 -95,52 -150,0 Z" fill="#1d5560"/><path d="M112,0 L178,-46 L160,0 L178,46 Z" fill="#1d5560"/><circle cx="-104" cy="-8" r="9" fill="#ece3cd"/><circle cx="-104" cy="-8" r="4" fill="#171512"/><path d="M-66,-30 C-50,-8 -50,8 -66,30" fill="none" stroke="#ece3cd" stroke-width="4"/><path d="M-20,-14 H70 M-20,2 H84 M-20,18 H70" stroke="#ece3cd" stroke-width="3" opacity=".8"/></g>'
    big = ('<g transform="translate(516,440) rotate(-8)">'
           '<rect x="-300" y="-170" width="600" height="340" rx="70" fill="#171512" opacity=".28" transform="translate(14,16)"/>'
           '<rect x="-300" y="-170" width="600" height="340" rx="70" fill="#e0aa2e" stroke="#171512" stroke-width="7"/>'
           '<rect x="-270" y="-140" width="540" height="280" rx="48" fill="#ece3cd" stroke="#171512" stroke-width="3"/>'
           '<g clip-path="url(#iwc)"><rect x="-270" y="-140" width="540" height="62" fill="#b23a2a"/><rect x="-270" y="78" width="540" height="62" fill="#b23a2a"/></g>'
           '<rect x="-270" y="-140" width="540" height="280" rx="48" fill="none" stroke="#171512" stroke-width="3"/>'
           + fish % (0, 0) +
           '<g transform="translate(300,-120)"><rect x="-8" y="-70" width="16" height="96" rx="6" fill="#ece3cd" stroke="#171512" stroke-width="4"/><circle cx="0" cy="-88" r="22" fill="none" stroke="#171512" stroke-width="9"/></g>'
           '</g>')
    frame = '<rect x="26" y="26" width="980" height="1482" fill="none" stroke="#b23a2a" stroke-width="10"/><rect x="42" y="42" width="948" height="1450" fill="none" stroke="#171512" stroke-width="2"/>'
    svg = '<svg class="e" viewBox="0 0 1032 1534" aria-hidden="true"><defs><clipPath id="iwk"><rect x="42" y="42" width="948" height="668"/></clipPath><clipPath id="iwc"><rect x="-270" y="-140" width="540" height="280" rx="48"/></clipPath></defs><g clip-path="url(#iwk)">' + rays + '</g>' + frame + big + pile + '</svg>'
    html = ('<div class="iwashi">' + svg +
            '<p class="kou">【全面広告】</p>'
            '<p class="t arab ar" lang="ar" dir="rtl">سردين</p>'
            '<div class="maru"><span>たしかに</span><b>三万個</b><span>仕入れました</span></div>'
            '<p class="t dai">イワシ缶、まだあります。</p>'
            '<p class="t obi">一個お買い上げで、もう一個おつけします</p>'
            '<p class="t bun">いざという時に備えて、倉庫いっぱいに仕入れた品です。<br>いざという時が来なかっただけで、中身は上等です。<br>冬の保存食にも、旅の弁当にも、ご近所への贈り物にもなります。<br>猫のいるご家庭には、とくにおすすめいたします。<br>一箱（百個）でお求めの方には、もう一箱おつけします。</p>'
            '<p class="t mise">ブズーリーエ市場　乾物卸<small>店の名は伏せますが、倉庫をご覧になればすぐに分かります。</small></p>'
            '<p class="t chu">※この面は、英国の広告の裏が空いていたため、編集部が格安でお貸ししたものです。色刷りの代金は、あちらのご出稿で済んでおります。</p>'
            '</div>')
    objects = [dict(id='ad-iwashi', kind='runhead', layer=1, x=-PAD['l'], y=-PAD['t'], w=W, h=H, bleed=True, html=html)]
    return build(12, objects, G=0)

if __name__ == '__main__':
    {k: v for k, v in globals().items() if False} or {int(k[4:]): v for k, v in globals().items() if k.startswith('page') and k[4:].isdigit()}[int(sys.argv[1])]()
