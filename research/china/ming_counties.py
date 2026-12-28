"""明一統志 (1461): number of li (nominally 110 households) of every county, and the prefecture under which the book lists it. Writes ming_counties_1461.csv.
A number stands in one of two places: in the note under the name of a county, or in the main text at the head of a prefecture or state. The second is the land
that it ruled itself, such as the 130 li of 徐州 beside those of its four counties. Of Yunnan and Guizhou (chapters 86 to 88) only the notes are read: their li are not used."""
import re, sqlite3, pandas as pd
from numerals import value, CH
from handbook_1820_counties import norm
N = '(['+CH+'有]+)'
# prefectures whose heading is lost in the text of Wikisource, by chapter
HEAD = {12:'揚州府', 13:'淮安府', 22:'濟南府', 26:'開封府', 32:'西安府', 49:'南昌府', 74:'福州府'}
# names that the text gives with a wrong sign, seen from the note beside them
WRONG = {(30,'浙川縣'):'淅川縣', (85,'桂林縣'):'桂平縣', (86,'嵩盟州'):'嵩明州', (58,'二贛縣'):'贛縣'}
# made in 1595 out of the state's own land, which has its own number of 1461 at the head of the state
LATER = {(21,'汾陽縣')}
def clean(n):
    """the name of a county without the words of the list before it, such as 領縣五"""
    n = re.sub(r'^.*(?:領縣.|領州.*?縣[一二三四五六七八九十]*|縣[一二三四五六七八九十]+(?=.{2,3}[縣州]$)|領.?縣[一二三四五六七八九十]+|上縣三十|[一二三四五六七八九]縣[一二三四五六七八九十]+(?=.{2,})|.*指揮使司(?=.{2,3}州$))', '', n)
    return norm(n)
def ming():
    out = []
    for t, s in sorted(sqlite3.connect('pages.db').execute("select title,text from p where title like '明一統志 (四庫全書本)/卷%'").fetchall()):
        vol = int(re.search(r'卷(\d+)$', t)[1]); pref = ''; heads = []
        for a, b in ((r'\{\{SKchar2?\|\d+\}\}', '□'), (r'\{\{YL\|([^{}]*)\}\}', r'\1'), (r'\{\{SK anchor\|([^{}]*)\}\}', r'§\1')): s = re.sub(a, b, s)
        for m in re.finditer(r'([^\s{}|]{0,60})\{\{SK notes\|([^{}]*)\}\}', s):   # units look like: 名縣 (note ... 編户N里)
            name, note = m[1].split('§')[-1], m[2]
            if re.search('[府州司]$', name) and re.match('東(西|至|南|北)|(在|東).{0,12}[至界]', note) and '編' not in note[:400]: pref = name[-12:]; heads.append((m.start(), pref))
            q = re.search(r'編\s*[户戶戸民]\s*'+N+'(?:零)?里', note) or re.search(r'編\s*一'+'(十八)'+'里', note)   # one county, 泰順縣, without the word for households
            if q and (vol, clean(name[-12:])) not in LATER: out.append((vol, pref, name[-12:], value(q[1].replace('有', ''))[0], m.start(), 'county'))
        if vol > 85: continue
        main = re.sub(r'\{\{SK notes\|[^{}]*\}\}', lambda m: '·'*len(m[0]), s)   # the main text alone
        for m in re.finditer(r'編\s*[户戶戸民]\s*(['+CH+r'有零\s]+)里', main):
            head = [h for p, h in heads if p < m.start()][-1]; own = re.search(r'§([^§·{}\s]{1,4}[州縣])\s*建置沿革[^§]*$', main[:m.start()]); head = own[1] if own else head   # small native states stand without a note
            out.append((vol, head, head, value(re.sub(r'[有零\s]', '', m[1]))[0], m.start(), 'own land'))
    d = pd.DataFrame(out, columns='chapter ming_prefecture county li pos kind'.split()).sort_values(['chapter', 'pos'], kind='stable').reset_index(drop=True)
    d['ming_prefecture'] = [HEAD[v] if v in HEAD and (not re.fullmatch('[^□]{2,4}[府州]', p) or p == '□州府') else p for v, p in zip(d.chapter, d.ming_prefecture)]
    d['ming_prefecture'] = d.ming_prefecture.map(norm).str.replace('^.*指揮使司(?=.)', '', regex=True); d['county'] = [WRONG.get((v, clean(n)), clean(n)) for v, n in zip(d.chapter, d.county)]; return d
if __name__ == '__main__':
    d = ming(); d.drop(columns='pos').to_csv('ming_counties_1461.csv', index=False); print(len(d), 'units in', d.chapter.nunique(), 'chapters,', d.li.sum(), 'li, without a number', d.li.isna().sum()); print(d.groupby('kind').li.agg(['size', 'sum']))
