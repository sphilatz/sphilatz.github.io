#!/usr/bin/env python3
"""가사 발음 대조용 참고 읽기 (연구용 도구, v5.5)

일본어 원문을 형태소 분석(fugashi + unidic-lite)으로 읽고, 사이트 표기 규칙에 맞춘 한글 발음을 만든다.
교차 검토에서 '두 판본 중 어느 쪽이 사전 읽기와 맞는가'를 가려내는 참고용일 뿐, 이 결과를 그대로 판본에 쓰지 않는다.
(시적 읽기·영어 가사·실제 가창 발음은 사전 읽기와 다를 수 있다.)

표기 규칙(기존 사이트 판본의 관례):
  · 장음은 모음을 겹쳐 쓴다(よう→요오, ー→앞 모음 반복). 단 え단+い는 '에이'(せい→세이)
  · っ → ㅅ받침, ん → ㄴ받침, 조사 は→와 · へ→에 · を→오
  · ちゃ·ちゅ·ちょ → 차·추·초, じゃ·じゅ·じょ → 자·주·조, つ → 츠, ず·づ → 즈
"""
import re, unicodedata

CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG = ' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'


def syl(c, v, j=' '):
    return chr(0xAC00 + (CHO.index(c) * 21 + JUNG.index(v)) * 28 + JONG.index(j))


def decomp(ch):
    o = ord(ch) - 0xAC00
    if not (0 <= o < 11172):
        return None
    return CHO[o // 588], JUNG[(o % 588) // 28], JONG[o % 28]


def add_final(s, j):
    if not s:
        return s
    d = decomp(s[-1])
    if not d or d[2] != ' ':
        return s
    return s[:-1] + syl(d[0], d[1], j)


V = {'a': 'ㅏ', 'i': 'ㅣ', 'u': 'ㅜ', 'e': 'ㅔ', 'o': 'ㅗ', 'ya': 'ㅑ', 'yu': 'ㅠ', 'yo': 'ㅛ', 'wa': 'ㅘ', 'we': 'ㅞ', 'wi': 'ㅟ', 'wo': 'ㅝ', 'ye': 'ㅖ'}
# 가타카나 → (초성, 모음키)
K = {}
for row, c in (('アイウエオ', 'ㅇ'), ('カキクケコ', 'ㅋ'), ('ガギグゲゴ', 'ㄱ'), ('サシスセソ', 'ㅅ'), ('ザジズゼゾ', 'ㅈ'), ('タチツテト', 'ㅌ'),
               ('ダヂヅデド', 'ㄷ'), ('ナニヌネノ', 'ㄴ'), ('ハヒフヘホ', 'ㅎ'), ('バビブベボ', 'ㅂ'), ('パピプペポ', 'ㅍ'), ('マミムメモ', 'ㅁ'),
               ('ラリルレロ', 'ㄹ')):
    for ch, v in zip(row, 'aiueo'):
        K[ch] = (c, v)
K.update({'ス': ('ㅅ', 'eu'), 'ズ': ('ㅈ', 'eu'), 'ヅ': ('ㅈ', 'eu'), 'ツ': ('ㅊ', 'eu'), 'チ': ('ㅊ', 'i'), 'ヂ': ('ㅈ', 'i'), 'ジ': ('ㅈ', 'i'),
          'ヤ': ('ㅇ', 'ya'), 'ユ': ('ㅇ', 'yu'), 'ヨ': ('ㅇ', 'yo'), 'ワ': ('ㅇ', 'wa'), 'ヲ': ('ㅇ', 'o'), 'ヴ': ('ㅂ', 'u')})
V['eu'] = 'ㅡ'
SMALL = {'ャ': 'ya', 'ュ': 'yu', 'ョ': 'yo', 'ァ': 'a', 'ィ': 'i', 'ゥ': 'u', 'ェ': 'e', 'ォ': 'o'}
PLAIN_Y = {'ㅊ', 'ㅈ'}           # ちゃ→차, じゃ→자 (외래어 표기 관례)
VOWEL_OF = {'ㅏ': 'ㅏ', 'ㅑ': 'ㅏ', 'ㅘ': 'ㅏ', 'ㅣ': 'ㅣ', 'ㅟ': 'ㅣ', 'ㅜ': 'ㅜ', 'ㅠ': 'ㅜ', 'ㅡ': 'ㅜ', 'ㅔ': 'ㅔ', 'ㅖ': 'ㅔ', 'ㅞ': 'ㅔ', 'ㅗ': 'ㅗ', 'ㅛ': 'ㅗ', 'ㅝ': 'ㅗ'}
VSYL = {'ㅏ': '아', 'ㅣ': '이', 'ㅜ': '우', 'ㅔ': '에', 'ㅗ': '오'}


def kata2hangul(k):
    k = unicodedata.normalize('NFKC', k)
    k = ''.join(chr(ord(c) + 0x60) if 'ぁ' <= c <= 'ゖ' else c for c in k)
    out, i = '', 0
    while i < len(k):
        c = k[i]
        nx = k[i + 1] if i + 1 < len(k) else ''
        if c == 'ッ':
            out = add_final(out, 'ㅅ'); i += 1; continue
        if c == 'ン':
            out = add_final(out, 'ㄴ'); i += 1; continue
        if c == 'ー':
            d = decomp(out[-1]) if out else None
            if d:
                out += VSYL.get(VOWEL_OF.get(d[1], 'ㅏ'), '')
            i += 1; continue
        if c in K:
            cho, v = K[c]
            if nx in SMALL:
                sv = SMALL[nx]
                if sv in ('ya', 'yu', 'yo'):
                    v = sv[1] if cho in PLAIN_Y else sv
                    if c in 'イ':
                        v = sv
                elif c in 'ウ' and sv in 'ieo':
                    v = 'w' + sv
                elif c in 'フ':
                    cho, v = 'ㅍ', sv          # ファ·フィ → 파·피
                elif c in 'テデ' and sv == 'i':
                    v = 'i'                     # ティ → 티
                elif c in 'トド' and sv == 'u':
                    v = 'u'
                elif c in 'シジチ' and sv == 'e':
                    v = 'e'
                else:
                    v = sv
                i += 1
            out += syl(cho, V[v])
            i += 1; continue
        if c in SMALL:
            out += VSYL.get(V[SMALL[c]], ''); i += 1; continue
        out += c; i += 1
    return out


_T = None


def tagger():
    global _T
    if _T is None:
        import fugashi
        _T = fugashi.Tagger()
    return _T


def reading(ja):
    """일본어 한 줄 → 참고 한글 발음(띄어쓰기 없음). 형태소마다 발음형을 이어 붙인 뒤 한 번에 한글로 바꾼다
    (っ·ん·ー가 형태소 경계에 걸려도 받침·장음이 빠지지 않게). 분석기가 읽지 못한 가나는 글자 그대로, 영문 등은 그대로 둔다."""
    buf = []
    for w in tagger()(ja):
        f = w.feature
        kana, pron = getattr(f, 'kana', None), getattr(f, 'pron', None)
        if not pron or pron == '*':
            sf = w.surface
            if all('ぁ' <= c <= 'ゖ' or 'ァ' <= c <= 'ヺ' or c == 'ー' for c in sf):
                buf.append(''.join(chr(ord(c) + 0x60) if 'ぁ' <= c <= 'ゖ' else c for c in sf))
            else:
                buf.append(sf)
            continue
        if kana and kana != '*' and len(kana) == len(pron):
            p = ''.join(('イ' if (ch == 'ー' and kana[j] == 'イ' and j and kana[j - 1] in 'エケゲセゼテデネヘベペメレ') else ch) for j, ch in enumerate(pron))
        else:
            p = pron
        buf.append(p)
    return kata2hangul(''.join(buf))


def expand_dash(s):
    """'토-이' 식 장음 → '토오이' 식(앞 모음 반복)"""
    out = ''
    for c in s:
        if c in '-ーｰ~〜' and out:
            d = decomp(out[-1])
            if d:
                out += VSYL.get(VOWEL_OF.get(d[1], 'ㅏ'), '')
                continue
        out += c
    return out


def key(s):
    """비교용 정규화: 장음 기호 펼침, 공백·문장부호 제거, 쵸→초 등 표기 변이 통일"""
    s = unicodedata.normalize('NFKC', s)
    s = expand_dash(s)
    s = re.sub(r'[\s\.,!?…、。「」『』"\'“”‘’()\[\]·~〜♪]', '', s)
    out = ''
    for c in s:
        d = decomp(c)
        if d and d[0] in 'ㅊㅈ' and d[1] in 'ㅑㅠㅛ':
            c = syl(d[0], {'ㅑ': 'ㅏ', 'ㅠ': 'ㅜ', 'ㅛ': 'ㅗ'}[d[1]], d[2])
        out += c
    return out.lower()


if __name__ == '__main__':
    import sys
    for line in sys.argv[1:]:
        print(reading(line))
