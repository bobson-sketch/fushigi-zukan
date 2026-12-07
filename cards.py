"""cards.txt を読み、書き方のまちがいを調べる。build.py から使う。単独でも python3 cards.py で調べられる"""
import re, sys
KAN = r'[一-鿿々〆]'
RUBY = re.compile(rf'({KAN}+)\[([ぁ-ゖー]+)\]')
KINDS = dict(E='いきもの', D='きょうりゅう など', P='うんちと おなら', B='からだ', F='たべもの', T='みのまわり', S='そらと ちきゅう')
SRC = dict(nh=('ロンドン自然史博物館', 'https://www.nhm.ac.uk/discover/'), nk=('ナショナル ジオグラフィック キッズ', 'https://kids.nationalgeographic.com/animals/'),
  sd=('サンディエゴ動物園', 'https://animals.sandiegozoo.org/animals/'), nz=('スミソニアン国立動物園', 'https://nationalzoo.si.edu/animals/'),
  en=('Wikipedia 英語版', 'https://en.wikipedia.org/wiki/'), ma=('農林水産省', 'https://www.maff.go.jp/j/heya/kodomo_sodan/'), na=('国立天文台', 'https://www.nao.ac.jp/faq/'),
  jm=('気象庁', 'https://www.jma.go.jp/jma/kishou/know/faq/'), oc=('アメリカ海洋大気庁', 'https://oceanservice.noaa.gov/facts/'), sp=('NASA', 'https://spaceplace.nasa.gov/'),
  ns=('NASA', 'https://science.nasa.gov/'), kh=('KidsHealth', 'https://kidshealth.org/en/kids/'), ml=('MedlinePlus', 'https://medlineplus.gov/'))
HOST = {'clevelandclinic.org': 'クリーブランド・クリニック', 'medlineplus.gov': 'MedlinePlus', 'pref.chiba': '千葉県', 'pref.tochigi': '栃木県', 'meiji.co.jp': '明治', 'mentalfloss.com': 'Mental Floss',
  'lemelson.mit.edu': 'レメルソン MIT', 'jprime.jp': '週刊女性PRIME', 'precious.jp': 'Precious.jp', 'lion.co.jp': 'ライオン', 'alic.go.jp': '農畜産業振興機構', 'gigazine.net': 'GIGAZINE',
  'trafficnews.jp': '乗りものニュース', 'okayama-kanko.jp': '岡山県観光連盟', 'mynavi.jp': 'マイナビニュース', 'watch.impress': 'Impress Watch', 'city.kitakyushu': '北九州市', 'nippon.com': 'nippon.com',
  'lego.com': 'レゴ', 'denso-wave.com': 'デンソーウェーブ', 'npb.go.jp': '国立印刷局', 'pref.wakayama': '和歌山県', 'kuruma-news.jp': 'くるまのニュース', 'kids.gakken': '学研キッズネット',
  'jma.go.jp': '気象庁', 'nasa.gov': 'NASA', 'weather.gov': 'アメリカ国立気象局', 'usgs.gov': 'アメリカ地質調査所'}
def source(k):
    a, _, b = k.partition(':')
    if a in SRC: return SRC[a][0], SRC[a][1] + b
    n = [v for h, v in HOST.items() if h in k]
    assert len(n) >= 1, '出典の名前がない: ' + k
    return n[0], k
kana = lambda t: RUBY.sub(r'\2', t)
def load(path='cards.txt'):
    cards, bad, ids = [], [], set()
    for i, l in enumerate(open(path, encoding='utf-8'), 1):
        l = l.rstrip('\n')
        if not l or l[0] == '#': continue
        f = l.split('|')
        if len(f) != 10: bad.append(f'{i} 行目: 項目が {len(f)} こ'); continue
        id, k, e, q, a, x, y, s, m, src = f
        if id in ids or k not in KINDS or id[0] != k: bad.append(f'{id}: 番号か種類がおかしい')
        ids.add(id)
        for t in (q, a, x, y, s, m):
            z = RUBY.sub('', t)
            if re.search(KAN, z) or '[' in z or ']' in z: bad.append(f'{id}: 読みがない漢字 {t}')
        if len({kana(a), kana(x), kana(y)}) != 3: bad.append(f'{id}: 同じ選択肢')
        cards.append(dict(i=id, e=e, q=q, c=[a, x, y], s=s, m=m, src=source(src)))
    # 図鑑で同じ種類が並ぶように、種類と番号の順にする（cards.txt の中の順は自由）
    cards.sort(key=lambda c: (list(KINDS).index(c['i'][0]) if c['i'][0] in KINDS else 99, c['i']))
    return cards, bad
if __name__ == '__main__':
    c, b = load(); print(len(c), '枚'); print('\n'.join(b) or '書き方のまちがいなし'); sys.exit(bool(b))
