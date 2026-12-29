"""Which county lay in which prefecture in 1820: every county that the handbook (嘉慶重修一統志) describes, with volume and page of the scan, so that anybody can look it up.
Needs yi1820.pkl (from handbook_1820_text.py). Writes handbook_1820_counties.csv.
Checked against every heading that gives the size of its land (東西距): in the prefectures of the map of 1393, without Yunnan and Guizhou, only 遷隆峒 is not here, a native post of 南寧府 (volume 176, page 101).
A sign that the scan lost is □. prefectures_1820.csv gives every prefecture the number that it has in the list of Zheng and Wu."""
import re, pickle, bisect, pandas as pd
# signs that the two old books write in more than one way
SAME = dict('''眀明 髙高 懐懷 衞衛 夀壽 寿壽 㤗泰 濵濱 亷廉 㢘廉 䖍虔 䕫夔 劒劍 劔劍 劎劍 逺遠 寜寧 寕寧 甯寧 徳德 隂陰 縂總 鄊鄉 鄕鄉 郷鄉 冝宜 乆久 荘莊 贑贛 㑹會 㣲微 厯歷 曆歷 歴歷 黄黃 緜綿 㟁岸 塩鹽 鹻鹼 宻密 寳寶 峯峰 閒間 閑間 邱丘 榖穀 稾藁 稿藁 䝉蒙 畧略 襃褒 臯皋 雎睢 温溫 呉吳 强強 内內 叙敘 凉涼 眞真 鎭鎮 靑青 鷄雞 淸清 𥳑簡 陜陝 恵惠 虚虛 豊豐 随隨 汜氾 淛浙 閺閿 闅閿 卭邛 兖兗 栁柳 栢柏 巌巖 岩巖 澂澄 秘祕 闗關 関關 臈臘 葢蓋 㐮襄 羙美 慿憑 凭憑 晋晉 為爲 滙匯 鳯鳳 蘓蘇 疏疎 羗羌 潜潛 静靜 即卽 豋登 逰游 遊游 賔賓 濬浚 歩步 冨富 舘館 朐胊 増增 掲揭 筦莞 邉邊 縁緣 禄祿 隠隱 未米 渑澠 黾黽 雒洛 栖棲 峩峨 楡榆 磘瑤 郞郎 戸戶 户戶 逹達 衮袞 㫤昌 茘荔 祈祁 于於 谿溪 涞淶 渉涉 脩修 愽博 遥遙 徴徵 皐皋 䑓臺 𤋮熙 砦寨 㠄嶍'''.split())
norm = lambda s: ''.join(SAME.get(c, c) for c in str(s))
# headings that the text on Wikisource has lost or that stand under the name of the province: volume: prefecture
HEAD = {4:'順天府',6:'保定府',12:'大名府',24:'江寧府',26:'蘇州府',36:'安慶府',46:'太原府',57:'濟南府',68:'開封府',82:'西安府',100:'杭州府',113:'南昌府',123:'武昌府',131:'長沙府',141:'成都府',154:'福州府',164:'廣州府',172:'桂林府',178:'雲南府',185:'貴陽府'}
# names that begin with a number, which looks like the count of counties before it
LOST = {('潼川府','臺縣'):'三臺縣', ('代州','臺縣'):'五臺縣', ('邠州直隸州','水縣'):'三水縣', ('鎮安府','小鎮安'):'小鎮安廳'}   # the last one is an office without the sign 廳, volume 177, page 74
# provinces whose heading is lost: first and last volume
PROVINCE = {'江蘇':(24,35), '陝西':(82,91), '湖南':(131,139)}
def entries():
    flat, mark = pickle.load(open('yi1820.pkl', 'rb')); at = [m[0] for m in mark]
    page = lambda i: mark[bisect.bisect(at, i)-1][1:]
    heads = [(m.start(), m[1]) for m in re.finditer(r'(?:^|\n)[ \u3000]*([^\s<>︹︺]{1,8}?[府州廳㕔])[ \u3000]*<在', flat)]
    prov = [(m.start(), m[1]) for m in re.finditer(r'(?:^|\n)[ \u3000]*([^\s<>︹︺]{1,6})統部', flat)]
    # the part on the history of a prefecture, 建置沿革, names its counties one after the other; the first one of a province is that of the province itself
    start = [m.start() for m in re.finditer(r'(?:︹|一|\n)\s*建\s*置\s*沿\s*革\s*(?:︺|\s)?', flat)]; start = [a for k, a in enumerate(start) if k == 0 or a-start[k-1] > 30]; out = []; old = None
    for a in start:
        head = [h for h in heads if h[0] < a][-1:]; p = [x for x in prov if x[0] < a][-1:]; vol, pg = page(a)
        if not p or not 3 < vol < 190 or 18 <= vol <= 23: continue
        first = p[0][0] != old; old = p[0][0]
        end = min(x for x in (flat.find('︹', a+8), flat.find('形勢︺', a+8), flat.find('\n　形勢', a+8)) if x > 0); body = flat[a:end]
        near = head and a-head[0][0] < 700
        name = head[0][1] if near else HEAD.get(vol)
        if name is None or (first and not near and body.count('<在') < 3): continue
        name = norm(re.sub('32隸', '直隸', name.replace('㕔', '廳'))); keep = [(k, c) for k, c in enumerate(body) if c not in ' \n\u3000\r\t']; text = ''.join(c for _, c in keep).replace('><', '\0\0')
        seen = []
        for m in re.finditer(r'(?:^|>|\0\0|[^<>\0])*?([^<>\0，]{1,9}?[縣州廳㕔司]|小鎮安)<((?:在|府東|附郭|附府|倚郭|府治|舊[爲為][^<>]{2,5}在)[^>]*)', text):
            n = re.sub(r'^.*(?:總督|隸焉|雁門郡治|屬西寧府|[縣州廳司][一二三四五六七八九十]+)(?=.{2,})', '', norm(m[1]).replace('㕔', '廳').replace('廰', '廳')); n = LOST.get((name, n), n)
            if n == '善無縣': continue   # the seat of a commandery of the Han, named in the history of 代州
            v, q = page(a+keep[m.start(1)][0]); seen.append(n)
            out.append((v, q, p[0][1], name, n, m[2].replace('\0\0', '')))
        if not name.endswith('府'): out.append((vol, pg, p[0][1], name, re.sub('州直隸州$', '州', name).replace('直隸', ''), text))   # a prefecture of the lower kind is a county too
    d = pd.DataFrame(out, columns='volume page province prefecture county text'.split())
    for p, (a, b) in PROVINCE.items(): d.loc[d.volume.between(a, b), 'province'] = p
    return d
def told(text):
    """what the book says of a county from the Ming on: the words that name its prefecture then and now"""
    t = norm(re.sub(r'[\s\u3000]', '', text)); a = [m.start() for m in re.finditer('明(?!帝|堂|年|昌|珍|玉|德|道|州|縣|元|中|統志|史)', t)]; now = t.find('本朝'); a = [k for k in a if now < 0 or k < now] or a; return t[a[-1]:][:90] if a else ''
if __name__ == '__main__':
    d = entries(); P = pd.read_csv('prefectures_1820.csv').set_index(['province', 'prefecture']).PrefID; d['PrefID'] = pd.array([P[a, b] for a, b in zip(d.province, d.prefecture)], 'Int64'); d['since_the_ming'] = d.text.map(told)
    d.drop(columns='text').to_csv('handbook_1820_counties.csv', index=False); print(len(d), 'counties in', d.groupby(['province', 'prefecture']).ngroups, 'prefectures')
