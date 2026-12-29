"""Puts every Ming county of 1461 into its prefecture of 1820. The source is the imperial handbook of 1820 (嘉慶重修一統志): it names every county under its prefecture, tells its history since the Ming, and lists the counties that were given up since.
1. By name: the county stands in the handbook under the same signs, once in its province (the two books write some signs differently, see SAME in handbook_1820_counties.py).
2. By hand: ming_counties_by_hand.csv, for counties that were renamed, raised to a prefecture, joined to another one, or whose sign the scan lost. It gives the entry of 1820, or the words of the handbook that settle it. This script looks both up and stops if one is not there.
Nothing is placed by its neighbours. One county cannot be placed by the book, 海門縣: see doubt(). Needs ming_counties_1461.csv, handbook_1820_counties.csv and yi1820.pkl. Writes ming_counties_1820.csv.
china_doubt.csv marks the prefectures whose number the books do not settle:
- a county or state stands in the book of 1461 without a number: the range gets wider by one more county of that Ming prefecture, as large as the largest tenth.
- a part of the counties of 1820 were a guard, native land or land beyond the wall in the Ming, for which the book gives no number (OWN_LAND). Half of them or more: its li are not used, the prefecture counts as one without a count. Fewer: the li are used, and the range gets wider as if those counties had been as large as the others.
- 海門縣, 田州 and three prefectures with a garrison or native offices beside their counties: see doubt()."""
import re, pickle, bisect, numpy as np, pandas as pd
from handbook_1820_counties import norm
PROVINCES = {'直隸':(1,5), '江蘇 安徽':(6,18), '山西':(19,21), '山東':(22,25), '河南':(26,31), '陝西 甘肅':(32,37), '浙江':(38,48), '江西':(49,58), '湖北 湖南':(59,66), '四川':(67,73), '福建':(74,78), '廣東':(79,82), '廣西':(83,85), '雲南':(86,87), '貴州':(88,88)}
of = {c: p.split() for p, (a, b) in PROVINCES.items() for c in range(a, b+1)}
def book():
    """the handbook as one text without spaces, and the volume and page of every place in it"""
    flat, mark = pickle.load(open('yi1820.pkl', 'rb')); keep = [i for i, c in enumerate(flat) if c not in ' \n\u3000\r\t']; text = norm(''.join(flat[i] for i in keep))
    cut = {j for m in re.finditer('><', text) for j in (m.start(), m.start()+1)}; at = [i for j, i in enumerate(keep) if j not in cut]; starts = [m[0] for m in mark]
    return ''.join(c for j, c in enumerate(text) if j not in cut), lambda j: mark[bisect.bisect(starts, at[j])-1][1:]
# Where handbook_1820_counties.py does not get the words on the Ming: the book leaves out the sign 明, or a note stands in between, or they stand in the history of the whole prefecture
WORDS = {('雅州', '蘆山縣'): '洪武初復置蘆山縣屬雅州本朝因之', ('承天府', '荆門州'): '明洪武初以州治長林縣省入屬荆州府嘉靖十年改屬承天府', ('靖州', '靖州'): '洪武三年升靖州府九年降爲州', ('鎮安府', '鎮安府'): '明洪武二年改鎮安府屬廣西布政使司'}
def place():
    m = pd.read_csv('ming_counties_1461.csv'); K = pd.read_csv('handbook_1820_counties.csv').fillna({'since_the_ming': ''}); H = pd.read_csv('ming_counties_by_hand.csv').fillna(''); text, where = book()
    hand = {(h.ming_prefecture, h.county): h for h in H.itertuples()}; assert len(hand) == len(H); out = []
    for r in m.itertuples():
        h = hand.pop((r.ming_prefecture, r.county), None)
        if h:
            e = K[(K.prefecture == h.prefecture_1820) & (K.county == norm(h.county_1820))] if h.county_1820 else None; j = text.find(norm(h.words)) if h.words else -1
            assert (e is None or len(e) == 1) and (not h.words or j >= 0) and (h.county_1820 or h.words), h
            v, p = where(j) if j >= 0 else (int(e.volume.iloc[0]), int(e.page.iloc[0])); out.append((h.prefecture_1820, 'hand', h.county_1820, v, p, h.words or e.since_the_ming.iloc[0])); continue
        c = K[(K.county == r.county) & K.province.isin(of[r.chapter])]
        if len(c) > 1: c = c[[r.ming_prefecture in t for t in c.since_the_ming]]
        assert len(c) == 1, (r, c)
        c = c.iloc[0]; out.append((c.prefecture, 'name', c.county, c.volume, c.page, c.since_the_ming))
    assert not hand, hand
    for n, k in enumerate(zip(m.ming_prefecture, m.county)):
        if k in WORDS: j = text.find(norm(WORDS[k])); assert j >= 0, k; out[n] = (*out[n][:3], *where(j), WORDS[k])
    P = pd.read_csv('prefectures_1820.csv'); two = P[P.prefecture.duplicated(keep=False)].prefecture.unique()   # 太平府 is a prefecture in Anhui and another one in Guangxi
    m = pd.concat([m, pd.DataFrame(out, columns='prefecture_1820 found_by county_1820 volume page words'.split())], axis=1)
    m['PrefID'] = [int(P[(P.prefecture == p) & (P.province.isin(of[c]) | (p not in two))].PrefID.iloc[0]) for p, c in zip(m.prefecture_1820, m.chapter)]; return m
# Where the li do not settle the number of a prefecture. doubt = half the width of the 80 % range that comes on top, as a logarithm; empty = the li are not used at all
NO_NUMBER = [('靈璧縣', '鳳陽府', 49, 'its number is missing in the text'), ('上思州', '南寧府', 156, 'its number cannot be read, and 遷隆峒, a small native post, has none'), ('懷安縣', '福州府', 54, 'it has no number, because it was given up before the text that we read was printed'),
             ('羅定州', '肇慶府', 146, 'it has no number, and the two counties that have one were founded in 1577'), ('龍州', '龍安府', 141, 'this state, later 平武縣, has no number, only three counties beside it')]   # county, Ming prefecture, prefecture of 1820 (volume 42, page 80, and volume 176, page 73; the other three: 明一統志, chapters 74, 81 and 70). These have none either, and nothing needs a mark for them: 長武縣 was founded later out of a county that has one; 天柱縣 was a garrison post until 1597; 新寧州 was founded later on land of 宣化縣, in a prefecture that is marked for 上思州; 下雷州 (chapter 85) was founded later and lies in a prefecture whose li are not used; 屏山縣 stands in OWN_LAND; 遵義縣 and four others in Zunyi (chapter 72) and the states of 太平府 in Guangxi lie in prefectures whose li are not used
# Land that a guard or a native office held in the Ming, without a number in the book of 1461, by prefecture of 1820. For 豐鎮廳 and 寧遠廳 the book says nothing about the Ming: they lay beyond the wall. In every prefecture that has li, each county of 1820 without li of its own stands in one of these four lists, after its history in the book
OWN_LAND = {36: '豐鎮廳 陽高縣 天鎮縣', 59: '岷州 洮州廳', 126: '靖遠縣', 202: '宣恩縣 來鳳縣 咸豐縣 利川縣', 209: '右玉縣 寧遠廳 左雲縣 平魯縣', 213: '西隆州 西林縣', 263: '屏山縣 馬邊廳 雷波廳', 266: '天全州 清溪縣 打箭鑪廳', 267: '定邊縣 靖邊縣', 277: '長樂縣 鶴峰州', 287: '秀山縣 酉陽州', 288: '榆林縣 懷遠縣',
            307: '奉議州 歸順州 向武土州 都康土州 上映土州 下雷土州 小鎮安廳', 318: '左州 養利州 安平土州 萬承土州 全茗土州 龍英土州 佶倫土州 結安土州 鎮遠土州 都結土州 思州土州 上下凍土州 羅白土縣 明江廳'}
# Guards, forts and offices that stood on the land of a county that has li, so nothing is missing there
IN_A_COUNTY = {208: {'寧河縣': '寶坻縣'}, 283: {'臨榆縣': '撫寧縣'}, 232: {'天津縣': '靜海縣'}, 215: {'金山縣': '華亭縣: a market town 72 li from the prefecture, which had only this county and 上海縣 then'}, 39: {'海陽縣': '萊陽縣', '榮成縣': '文登縣'}, 250: {'寧陝廳': '長安縣 and others'}, 77: {'留壩廳': '鳳縣'}, 159: {'定海縣': '鎮海縣, the old 定海縣'},
               235: {'潼關廳': '華陰縣'}, 129: {'安福縣': '慈利縣', '永定縣': '慈利縣'}, 305: {'開平縣': '恩平縣 and others'}}
# Cut out of counties that have li, or the new name of an old seat, or a county whose li stand under another sign (see ming_counties_1820.csv)
CUT_OUT = {218: '元和縣 新陽縣 昭文縣 震澤縣', 215: '婁縣 奉賢縣 南匯縣 川沙廳', 18: '陽湖縣 金匱縣 荆溪縣', 88: '阜寧縣', 271: '甘泉縣 儀徵縣 東臺縣', 225: '鎮洋縣 寶山縣', 234: '如皋縣', 49: '鳳臺縣', 279: '阜陽縣', 171: '永濟縣 虞鄉縣', 46: '平遙縣', 181: '博山縣', 248: '惠民縣', 276: '蘭山縣', 16: '菏澤縣', 23: '淮寧縣', 250: '孝義廳', 77: '定遠廳', 257: '安康縣', 235: '大荔縣', 15: '長武縣', 126: '皋蘭縣', 94: '廬陵縣 蓮花廳', 277: '東湖縣', 84: '清泉縣', 291: '芷江縣', 286: '新田縣', 72: '嘉禾縣', 314: '江北廳', 99: '峨邊廳', 54: '屏南縣', 53: '福鼎縣', 67: '花縣', 92: '陸豐縣 連平州', 19: '豐順縣', 305: '鶴山縣', 157: '南雄州', 101: '鎮平縣 嘉應州', 71: '龍勝廳', 156: '新寧州'}
SEE_DOUBT = {49: '靈壁縣', 74: '海門廳', 141: '平武縣', 146: '羅定州', 156: '上思州', 210: '田州土州'}   # marked in NO_NUMBER or in doubt()
OFF_THE_MAP = (264, 296)   # 宣化府 and 雜谷廳 are not in the map of 1393
# Native offices of the Ming that the book of 1820 lists beside the counties, for every prefecture that has some. Only two of them need a mark of their own, see doubt()
OFFICES = {144: 'marked', 147: 'marked', 141: 'heirs of 龍州, which is marked', 183: 'cut out of a county in 1492', 210: 'set up in 1528 on land of 思恩軍民府 and, for 都陽, 定羅 and 下旺, of 田州, which is marked', 263: 'by 屏山縣, see OWN_LAND', 266: 'on the land of 天全州, 清溪縣 and 打箭鑪廳, see OWN_LAND'}
def doubt(m):
    li = m.groupby('PrefID').li.sum(); d = [(i, round(float(np.log(1+m.li[m.ming_prefecture == p].quantile(.9)/li[i])), 3), f'{c}: {why}') for c, p, i, why in NO_NUMBER]
    # 海門縣 lay 100 li east of 通州 (明一統志, chapter 12). The sea took its land, in 1672 the rest was joined to 通州, and in 1768 Haimen Ting was founded on sandbanks that had risen there (volume 35, pages 76 and 112). So the book does not say
    # on whose ground of 1820 its people had lived. They stay with Haimen Ting, whose ground lies east of 通州 as theirs did, but up to half of them, or all of them, may belong to 通州: both are marked
    sea = li[74]; d += [(74, round(float(np.log(2)), 3), '海門縣: the sea took its land, and the ground of 1820 rose from the sea at a time that the book does not tell'), (234, round(float(np.log(1+sea/li[234])), 3), '海門縣: its last land was joined to it in 1672, so a part of its people may have lived here')]
    # 田州 was a prefecture of its own in 1393, and its number is missing: it is taken to be as large as 思恩軍民府 beside it, the largest native land of that chapter
    d.append((210, round(float(np.log(1+m.li[(m.county == '思恩軍民府')].item()/li[210])), 3), '田州: this state has no number in the text'))
    # Land of its own beside the counties, for which the book of 1820 has no county either: 九姓長官司 in 瀘州 (volume 150, page 108) and 西固城 in 階州 (明一統志, chapter 37, under 岷州衛; volume 98, pages 144 and 151) are taken to be as large as one of the counties there.
    # For eight of the nine native offices in 茂州, all but 靜州, the book gives the households of the time when they joined the Qing, 2,996 together, and 4,071 for the two counties at first (volume 152, pages 15 to 19)
    d += [(144, round(float(np.log(5/4)), 3), '九姓長官司: native land of the Ming beside its 4 counties, without a number'), (106, round(float(np.log(4/3)), 3), '西固城: a garrison of the Ming beside its 3 counties, without a number'), (147, round(float(np.log(1+2996/4071)), 3), 'nine native offices beside its 2 counties, without a number')]
    K = pd.read_csv('handbook_1820_counties.csv').fillna({'since_the_ming': ''}); there = K.PrefID.isin(li.index) & ~K.province.isin(['雲南', '貴州']) & ~K.PrefID.isin(OFF_THE_MAP)
    assert set(K.PrefID[there & K.county.str.contains('司$') & K.since_the_ming.str.contains('明')]) == set(OFFICES)   # no native office may be overlooked
    K = K[K.county.str.contains('[縣州廳]$') & there]; have = set(zip(m.PrefID, m.county_1820)); K['no'] = [(p, c) not in have for p, c in zip(K.PrefID, K.county)]
    for i, x in K.groupby('PrefID'):
        own = OWN_LAND.get(i, '').split(); known = own + list(IN_A_COUNTY.get(i, {})) + CUT_OUT.get(i, '').split() + SEE_DOUBT.get(i, '').split()
        assert sorted(known) == sorted(x.county[x.no]), (i, sorted(set(known) ^ set(x.county[x.no])))   # every county of 1820 without li has its reason
        if own: d.append((int(i), np.nan if len(own)/len(x) >= .5 else round(float(np.log(len(x)/(len(x)-len(own)))), 3), (f'{len(own)}' if len(own) > 3 else ', '.join(own)+f': {len(own)}')+f' of its {len(x)} counties of 1820 {"was" if len(own) == 1 else "were"} {"guards or land beyond the wall" if i in (36, 209) else "a guard or native land"} in the Ming, without a number'))
    return pd.DataFrame([(1393, *x) for x in d], columns='year region doubt why'.split())
if __name__ == '__main__':
    m = place(); m['chapter ming_prefecture county kind li prefecture_1820 PrefID found_by county_1820 volume page words'.split()].to_csv('ming_counties_1820.csv', index=False)
    print(len(m), 'counties:', m.found_by.value_counts().to_dict(), '; li placed by hand', round(100*m.li[m.found_by == 'hand'].sum()/m.li.sum(), 1), '%')
    core = lambda s: re.sub('軍民|[府州縣]$|指揮使司$', '', s); q = m[[f == 'name' and core(a) not in w and core(a) not in p for f, a, w, p in zip(m.found_by, m.ming_prefecture, m.words, m.prefecture_1820)]]
    print('by name, but the entry does not name the Ming prefecture (read one by one):', len(q)); print(' '.join(f'{a}{b}>{c}' for a, b, c in zip(q.ming_prefecture, q.county, q.prefecture_1820)))
    d = doubt(m); d.to_csv('china_doubt.csv', index=False); print(d.to_string())
