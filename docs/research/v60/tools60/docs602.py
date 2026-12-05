#!/usr/bin/env python3
"""STEP 07.2 (v6.0.2) 문서 — LIVE CD 신규 5종 + 기존 문서의 v6.0.2 절(표식 <!-- v6.0.2 --> 사이를 바꿔 쓴다 — 여러 번 실행해도 같은 결과)

입력: data/live/spitz.json, _work60/research/sources60.jsonl
출력: docs/research/v60/LIVE_CD_*.md 5종, 기존 docs/research/v60 문서 5종의 v6.0.2 절, docs/CHANGELOG_v6.0.2.md,
      docs/{PROJECT_STATE,EDITORIAL_GUIDE,DESIGN_SYSTEM,DISCOGRAPHY_STRUCTURE}.md의 v6.0.2 절
가사·번역 본문은 다루지 않는다."""
import json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE / 'tools'))
import live_render as LV

L = LV.load()
C = {c['id']: c for c in L['concerts']}
V = {v['slug']: v for v in L['videos']}
SRC = {json.loads(l)['id']: json.loads(l) for l in (HERE / '_work60/research/sources60.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
OUT = HERE / 'docs/research/v60'
EVK = L['evidenceCodes']
CDV = [v for v in sorted(L['videos'], key=LV.sort_date) if v.get('cds')]
CDS = [(v, cd) for v in CDV for cd in v['cds']]
TR = [(v, cd, t) for v, cd in CDS for t in cd['tracks']]
SONGS = [x for x in TR if x[2]['kind'] == 'song']
DATE = '2026-12-05'


def ev(codes):
    return ' · '.join(EVK.get(c, c) for c in codes or ['none'])


def cdate(cid):
    c = C.get(cid or '')
    if not c:
        return '—', '—'
    return (c['date'] or ('녹음일 미확인' if c.get('kind') == 'rehearsal' else '미표기')), (c.get('venue') or '—')


def w(path, text):
    path.write_text(text.strip() + '\n', encoding='utf-8')


def section(path, body, marker='v6.0.2'):
    """문서 끝의 <!-- v6.0.2 --> 절을 바꿔 쓴다(없으면 덧붙인다)"""
    s = path.read_text(encoding='utf-8')
    a, b = '<!-- %s --> start' % marker, '<!-- %s --> end' % marker
    blk = '%s\n%s\n%s' % (a, body.strip(), b)
    if a in s:
        s = s[:s.index(a)] + blk + s[s.index(b) + len(b):]
    else:
        s = s.rstrip() + '\n\n' + blk + '\n'
    path.write_text(s.rstrip() + '\n', encoding='utf-8')


def eds_of(v, cd):
    return ' / '.join('%s(%s)' % (e['label'], e.get('catalog') or '—') for e in v['editions'] if e['id'] in cd['editions'])


# ------------------------------------------------------------------ 수치
ST = {'works': len(CDV), 'cds': len(CDS), 'listed': len(TR), 'songs': len(SONGS), 'bonus': sum(1 for x in SONGS if x[2].get('bonus')),
      'se': sum(1 for x in TR if x[2]['kind'] == 'se'), 'shared': sum(1 for x in SONGS if x[2].get('ref')), 'uniq': len({x[2]['perf'] for x in SONGS}),
      'perf': len(L['performances']), 'confirmed': sum(1 for v, cd in CDS if cd['numbering'] == 'confirmed'),
      'phys_min': sum(cd['trackCount'] or cd['songCount'] for v, cd in CDS), 'phys_max': sum(cd['trackCount'] or (cd['songCount'] + cd['seCount']) for v, cd in CDS)}
idx = LV.song_index(L)
ST['cards'] = sum(len(r) for r in idx.values())
ST['card_songs'] = len(idx)
ST['card_sub'] = sum(1 for r in idx.values() for e in r if e['it'] and e['cds'])
ST['card_cdonly'] = sum(1 for r in idx.values() for e in r if not e['it'])
(HERE / '_work60/stats602.json').write_text(json.dumps(ST, ensure_ascii=False, indent=1), encoding='utf-8')

# ------------------------------------------------------------------ 1. LIVE_CD_MASTER
m = ['# LIVE_CD_MASTER (v6.0.2, %s)' % DATE, '',
     '스핏츠 영상 작품에 동봉된 LIVE CD를 **실물 디스크 단위**로 정리한 원장. 원본 데이터는 `data/live/spitz.json`의 `videos[].cds`(생성: `tools60/make_live60.py`의 `CDSPEC`).',
     '음원을 듣거나 영상을 보고 확인한 내용은 없다 — 모두 공식 상품 페이지·판매처·언론·백과사전·운영자 자료의 표기 기준이다.', '',
     '## 요약', '',
     '| 항목 | 값 |', '|---|---|',
     '| LIVE CD 동봉 작품 | %d종 (전체 영상 작품 21종 조사 — 나머지 13종은 CD 동봉 표기 없음) |' % ST['works'],
     '| 고유 CD | %d장 (DVD판·Blu-ray판에 같은 CD가 들어 있는 경우 한 장으로 셈) |' % ST['cds'],
     '| 목록 항목 | %d (곡 %d + 입장 SE %d) |' % (ST['listed'], ST['songs'], ST['se']),
     '| 실물 트랙 수 | %d~%d (입장 SE 2건이 독립 트랙인지 미확인) |' % (ST['phys_min'], ST['phys_max']),
     '| 보너스 트랙 | %d곡 (CD에만 있는 녹음) |' % ST['bonus'],
     '| 영상과 같은 녹음 | %d곡 (영상 항목과 같은 공연 녹음 기록을 가리킴 — 따로 세지 않음) |' % ST['shared'],
     '| CD 고유 녹음(곡) | %d건 · 데이터 전체 공연 녹음 %d건(변화 없음) |' % (ST['uniq'], ST['perf']),
     '| 트랙 번호 확정 CD | %d장 / 미확정 %d장(醒めない·THIRTY CD 1 — 입장 SE 충돌) |' % (ST['confirmed'], ST['cds'] - ST['confirmed']), '',
     '## ID 체계', '',
     '- **Release ID** = 영상 작품 slug(`festivarena-2014`) · **Edition ID** = 판 ID(`dx-bd`) · **Disc ID** = `cd1`·`cd2`(매체 CD의 번호 = `mediaNo`).',
     '- **Track ID** = `<slug>/<cd>/<NN>`(번호 확정) · `<slug>/<cd>/oNN`(번호 미확정 — 곡순) · `<slug>/<cd>/se`(입장 SE). 페이지 앵커 = `cd2-09` · `cd1-o03` · `cd1-se`.',
     '- **Disc Track Number** = `discTrack`(디스크 안 번호, 01부터) · **전체 연속 번호** = `seq`(CD 묶음 전체에서 몇 번째 곡) · **영상 본편 번호** = `ref`가 가리키는 영상 항목.',
     '- **Package Disc Number**(판 안에서 몇 번째 디스크)는 `editions[].discs[].pos`, 인쇄·표기된 번호는 `printed`(확인 못 하면 null) — `LIVE_CD_DISC_TRACK_AUDIT.md` 참고.',
     '- **Song ID** = 곡 레지스트리 ID · **Performance ID** = `<공연 ID>--<곡 ID>`(영상과 공유).', '']
for v in CDV:
    st = v['cdSet']
    m += ['## %s' % v['title'], '',
          '- Release ID `%s` · 동봉 판: %s' % (v['slug'], eds_of(v, v['cds'][0])),
          '- %s' % st['note'],
          '- CD %d장 · 곡 %d · 보너스 %d · 입장 SE %d · 실물 트랙 수 %s' % (st['count'], st['songTotal'], st['bonusTotal'], st['seTotal'], st['trackTotal'] or st['trackTotalNote'])]
    if st.get('officialCount'):
        m.append('- 공식 곡 수 %d — %s' % (st['officialCount']['songs'], st['officialCount']['note']))
    for x in st.get('conflicts', []):
        m.append('- **자료 충돌**: %s' % x)
    if st.get('runtimeNote'):
        m.append('- 재생 시간: %s' % st['runtimeNote'])
    for x in st.get('digital', []):
        m.append('- 배신: %s' % x['note'])
    m.append('')
    for cd in v['cds']:
        m += ['### %s (`%s`)' % (cd['label'], cd['id']), '',
              '- 트랙 수: %s · 곡 %d · 재생 시간: %s%s' % (cd['trackCount'] or cd['trackCountNote'], cd['songCount'], cd['runtime'] or '미확인', (' (%s)' % cd['runtimeNote']) if cd.get('runtimeNote') else ''),
              '- 근거: 수록 구성 %s · 트랙 번호 %s · 재생 시간 %s · 출처 `%s`' % (ev(cd['evidence'].get('contents')), ev(cd['evidence'].get('numbers')), ev(cd['evidence'].get('runtime')), '`, `'.join(cd['sources']))]
        if cd['numbering'] != 'confirmed':
            m.append('- **트랙 번호 미확정**: %s' % cd['numberNote'])
        m += ['', '| 번호 | Track ID | 곡 | Song ID | Performance ID | 영상 같은 녹음 | 공연일 | 공연장 | 보너스 | 앙코르 | 유형 | 전체 연속 |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
        for t in cd['tracks']:
            d, ven = cdate(t.get('concert'))
            m.append('| %s | `%s` | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                t['label'], t['trackId'], t['title'], ('`%s`' % t['song']) if t.get('song') else '—', ('`%s`' % t['perf']) if t.get('perf') else '—(SE)',
                ('`%s`' % t['ref']) if t.get('ref') else ('CD 전용' if t['kind'] == 'song' else '—'), d, ven, 'Bonus Track' if t.get('bonus') else '', t.get('encore') or '',
                '입장 SE(연주곡 아님)' if t['kind'] == 'se' else '곡', t.get('seq') or '—'))
        m.append('')
w(OUT / 'LIVE_CD_MASTER.md', '\n'.join(m))

# ------------------------------------------------------------------ 2. LIVE_CD_DISC_TRACK_AUDIT
a = ['# LIVE_CD_DISC_TRACK_AUDIT (v6.0.2, %s)' % DATE, '',
     '디스크 분할·트랙 번호·판별 물리 디스크 순서를 근거와 함께 점검한 기록. 번호를 만들지 않고, 확인된 것만 번호로 쓴다.', '',
     '## 1. CD별 분할·번호 판정', '',
     '| 작품 | CD | 곡 범위 | 곡 | 트랙 번호 | 분할 근거 | 번호 근거 | 재생 시간 |', '|---|---|---|---|---|---|---|---|']
for v, cd in CDS:
    ss = [t for t in cd['tracks'] if t['kind'] == 'song']
    a.append('| %s | %s | %s ~ %s | %d | %s | %s | %s | %s |' % (v['slug'], cd['label'], ss[0]['title'], ss[-1]['title'], len(ss),
                                                          '01~%02d 확정' % len(ss) if cd['numbering'] == 'confirmed' else '미확정(곡순만)',
                                                          ev(cd['evidence'].get('contents')), ev(cd['evidence'].get('numbers')), cd['runtime'] or '미확인'))
a += ['', '## 2. 입장 SE(SUGINAMI MELODY) 판정', '',
      '| 작품 | 자료 | 표기 | 판정 |', '|---|---|---|---|',
      '| 醒めない | 일본어 위키(검색 발췌) | CD 1: 1 SUGINAMI MELODY ※メンバー入場時のSE · 2 みなと … 13 ヒビスクス | SE를 1번 트랙으로 적음 |',
      '| 醒めない | 駿河屋 내용 일람(검색 발췌) | <CD1> (1)みなと (2)恋する凡人 … | SE 항목 없음 — みなと = 1번 |',
      '| 醒めない | UNIVERSAL MUSIC STORE | 初回盤 2CD 「全24曲収録」 | 곡 수에 SE를 넣지 않음(트랙 수는 말하지 않음) |',
      '| THIRTY | 일본어 위키(검색 발췌) | CD 1: 1 SUGINAMI MELODY ※メンバー入場時のSE · 2 醒めない … 17 夜を駆ける | SE를 1번 트랙으로 적음 |',
      '| THIRTY | 공식 상품 페이지 | LIVE CD 「27曲」 = 본편 25 + 보너스 2 | 곡 수에 SE를 넣지 않음 |',
      '| THIRTY | 운영자 자료 | 「醒めない」를 CD 1 첫 곡으로 적은 판매처 자료가 있음 | 그 판매처 페이지는 열지 못함 |', '',
      '**판정**: 두 작품 모두 SE가 **독립 트랙인지 첫 곡에 붙은 소리인지 확인하지 못했다**. 그래서',
      '- CD 1은 트랙 번호를 확정하지 않고 곡 순서만 `(1)`~`(n)`으로 적는다(데이터 `discTrack: null`, `numbering: order-only`). 트랙 수는 「12 또는 13」 「16 또는 17」로 둔다.',
      '- SE는 `kind: se`로 따로 두고 곡 수·공연 녹음(performances)·곡 페이지의 「라이브·영상 수록」 카드에 넣지 않는다(곡 레지스트리의 SUGINAMI MELODY 곡 ID와는 제목 링크만 연결).',
      '- CD 2는 SE가 없어 번호가 흔들리지 않으므로 01부터 확정(醒めない CD 2 = 일본어 위키 「1 モニャモニャ … 11 ナサケモノ」와 일치, THIRTY CD 2 = 운영자 검증 10·11번과 위키 「10 ハチの針」 일치).',
      '- **공식 곡 수와 트랙 수가 다른 이유**: 공식 곡 수(24·27)는 연주곡만 센 수이고, 일부 자료의 트랙 목록은 입장 SE를 한 줄로 더 적는다. SE가 독립 트랙이면 실물 트랙 수가 곡 수보다 1 많다.', '',
      '## 3. 영상 곡순과 CD 곡순', '',
      '- **とげまる 20102011**: CD 곡순이 영상과 다르다. 영상 본편은 2010·2011 두 공연의 곡을 섞어 19곡으로 배치했고(○● 기호), 초회판 CD는 공연별로 CD 1(2010 · 初恋クレイジー부터 9곡)·CD 2(2011 · 聞かせてよ부터 10곡)로 나뉜다. 근거: 공식 상품 페이지(UPBH-9484)·음악 나탈리 기사(번호 01~09 / 01~10)·TOWER 기사·BOOKOFF 상품 정보.',
      '- **劇場版 優しいスピッツ**: CD 곡순 = 공식 페이지 「CD 15曲(劇場版より)」 목록. 극장판 본편의 실제 곡순은 영상과 대조하지 않았다(영상 목록은 CD 순서로 기록 — 확인 필요 항목).',
      '- 나머지 6종: 판매처·백과사전의 디스크별 목록이 영상 본편 곡순과 같다(2009 = 공식 상품 페이지, 猫ちぐら·NEW MIKKE = 楽天ブックス 디스크별 목록, FESTIVARENA·醒めない·THIRTY = 일본어 위키 곡순).', '',
      '## 4. 옛 번호·앵커 → 새 번호', '',
      '| 작품 | 곡 | v6.0.1 표시 | v6.0.2 | 옛 앵커(유지) | 새 앵커 |', '|---|---|---|---|---|---|']
for v, cd, t in TR:
    for lg in t.get('legacy', []):
        a.append('| %s | %s | CD 트랙 %s · 디스크 번호 미확인 · 전체 연속 %d | %s · Track %s | `#%s` | `#%s` |' % (v['slug'], t['title'], t['label'], t['seq'], cd['label'], t['label'], lg, t['id']))
a += ['', '- v6.0의 `#disc-cd`(LIVE CD 한 덩어리)는 각 작품의 LIVE CD 절 첫머리에 같은 ID의 빈 앵커로 남겼다. とげまる의 `#disc-cd1`·`#disc-cd2`는 그대로 CD 패널 ID다.',
      '- 옛 앵커로 들어오면 스크립트가 그 트랙이 있는 CD 탭을 연다(스크립트가 없으면 모든 CD가 차례로 보여 그대로 이동).', '',
      '## 5. 판별 물리 디스크 구성', '',
      '`editions[].discs` — `pos`(판 안 순서) · `printed`(인쇄·표기 번호, 확인 못 하면 null) · `media` · `mediaNo`(매체별 번호) · `content`(영상 디스크 ID·CD ID, 범위는 `v1:01-13`).',
      '`discBasis`: official = 공식 페이지 번호 표기 · operator = 운영자 자료 표기 · external = 언론·판매처 표기 · logical = 組み枚数·형태로 정한 논리 순서(인쇄 번호 미확인).', '',
      '| 작품 | 판 | 품번 | 장수 | 구성(순서 — 매체 — 내용) | 근거 |', '|---|---|---|---|---|---|']
for v in L['videos']:
    for e in v['editions']:
        if not e.get('discs'):
            continue
        a.append('| %s | %s | %s | %d | %s | %s — %s |' % (v['slug'], e['label'], e.get('catalog') or '—', len(e['discs']),
                                                       ' / '.join('%s — %s — %s' % (d['printed'] or '%d번째' % d['pos'], LV.media_name(v, e, d), '+'.join(d['content']) or '배치 미확인') for d in e['discs']),
                                                       e['discBasis'], e['discNote']))
a += ['', '- 같은 LIVE CD라도 판에 따라 몇 번째 디스크인지가 다르다(예: FESTIVARENA LIVE CD 1 = Blu-ray판 2번째 · DVD판 3번째). 그래서 「CD 1」(매체별 번호)과 「DISC n」(판 안 순서)을 따로 관리한다.',
      '- 통상반 중 디스크 장수 표기를 확인하지 못한 판(醒めない·THIRTY·猫ちぐら·NEW MIKKE 통상반 등)은 구성을 만들지 않았다.', '',
      '## 6. 영상 디스크 분할', '',
      '- FESTIVARENA 본편: DVD판은 2장 — 통상반 DVD(UPBH-1393/4) 기준 DVD 2 = 14 「スワン」부터(TOWER 상품 정보의 Disc 2 곡별 시간 「2 楓 5:16 · 3 愛のことば · 4 正夢」 + Amazon 이용자 리뷰). Blu-ray는 1장. デラックスエディション DVD의 분할 위치는 따로 확인하지 못함.',
      '- 영상 목록은 DVD 2 시작 자리에서 목록을 나눠 표시하고 번호는 바꾸지 않는다.']
w(OUT / 'LIVE_CD_DISC_TRACK_AUDIT.md', '\n'.join(a))

# ------------------------------------------------------------------ 3. LIVE_CD_SOURCE_INDEX
NEW = ['umj_upbh9442', 'umj_upxh9011', 'umj_upbh9548', 'umj_upxh9020', 'umj_upxh9001', 'umj_upbh9484', 'umj_upxh9024', 'umj_news_20171002', 'ums_upxh9020', 'ums_upxh9024',
       'spitzweb_news_4882', 'rakuten_17235574', 'rakuten_17235578', 'rakuten_15183185', 'jawiki_festivarena', 'jawiki_samenai', 'jawiki_thirty', 'jawiki_togemaru',
       'natalie_59810', 'natalie_163718', 'tower_news_20111118', 'hmv_news_1110200054', 'bookoff_0016728655', 'barks_1000120926', 'rockinon_169677',
       'tower_upbh1393', 'amazon_b0170n5xqk', 'surugaya_438003252', 'ototoy_351667', 'user_cd602']
si = ['# LIVE_CD_SOURCE_INDEX (v6.0.2, %s)' % DATE, '',
      'STEP 07.2에서 새로 쓴 출처. 원본 색인은 `working/sources60.jsonl`(전체 %d건). 「열람 방식」은 실제로 읽은 방식이다 — 페이지 본문을 연 것, 검색 결과의 본문 발췌만 본 것, 열지 못한 것을 나눈다.' % len(SRC),
      '같은 데이터를 옮겨 실은 사이트는 독립 근거로 세지 않는다(예: 운영자 예비 자료는 일본어 위키·駿河屋를 바탕으로 정리된 것이라 그 둘과 별개의 근거가 아니다).', '',
      '| ID | 자료 | 발행처 | 종류 | 열람 방식 | 확인한 내용 |', '|---|---|---|---|---|---|']
for k in NEW:
    s_ = SRC[k]
    si.append('| `%s` | %s | %s | %s | %s | %s |' % (k, s_['title'], s_.get('pub') or '—', s_.get('kind') or '—', s_.get('read') or '—', (s_.get('supports') or '').replace('|', '/')))
si += ['', '## 열지 못했거나 일부만 본 자료', '',
       '- 駿河屋 상품·매입 페이지(138018039·438990058·138007895·438003252): 페이지 열기 실패(도구 오류) — 438003252는 검색 결과 발췌만 봄. 운영자 예비 자료가 인용한 나머지 세 페이지는 내용을 직접 확인하지 못함.',
       '- UNIVERSAL MUSIC 상품 페이지 UPXH-9024·UPBH-9484: 페이지 열기 실패 — 검색 결과 발췌로 확인.',
       '- TOWER RECORDS 상품 페이지(4112031·2611295): 4112031은 검색 결과 발췌만 봄, 2611295는 열지 않음.',
       '- 일본어 위키 3개 문서(FESTIVARENA·醒めない·THIRTY): 페이지 가져오기 요약에는 CD 머리·번호가 나오지 않고 곡순만 나왔다. CD 1/CD 2 머리와 번호는 검색 결과 발췌에서 확인 — 도구 읽기 차이로 기록.',
       '- 판매처 리뷰(Amazon)는 이용자 글이라 DVD 분할의 보조 근거로만 썼다.', '',
       '## 일본어 자료 열람 요약', '',
       '- 페이지 본문을 연 자료: UMJ UPBH-9442·UPXH-9011·UPBH-9548·UPXH-9020·UPXH-9001, 楽天ブックス 3건, 音楽ナタリー 59810, 일본어 위키 3건(곡순만).',
       '- 검색 발췌로 본 자료: UMJ UPBH-9484·UPXH-9024·2017-10-02 뉴스, UMS 2건, スピッツ公式サイト 뉴스 4882, 일본어 위키 4건(CD 머리·번호), ナタリー 163718, TOWER 기사·상품, HMV 기사, BOOKOFF, BARKS, rockinon, 駿河屋 438003252, Amazon, OTOTOY 351667.',
       '- 열지 못함: 駿河屋 3건, TOWER 2611295(열지 않음).']
w(OUT / 'LIVE_CD_SOURCE_INDEX.md', '\n'.join(si))

# ------------------------------------------------------------------ 4. LIVE_CD_INTEGRATION_REPORT
ir = ['# LIVE_CD_INTEGRATION_REPORT (v6.0.2, %s)' % DATE, '',
      '## 1. 데이터 구조', '',
      '- v6.0.1까지: LIVE CD를 영상 디스크 옆의 `kind: cd` 디스크로 두고 `sameAs`(같은 녹음 참조)·`sameFilter`(공연 거르기)·`extra`(특전곡)로 표현 — 디스크 분할·디스크 안 번호를 나타낼 수 없었다.',
      '- v6.0.2: `videos[].cds`에 **실물 디스크 단위**로 둔다. 트랙마다 `trackId`·`discTrack`(확정 못 하면 null)·`order`·`label`·`kind`(song/se)·`song`·`perf`·`ref`(영상 같은 녹음)·`seq`·`bonus`·`encore`·`legacy`(옛 앵커).',
      '- 같은 녹음: 영상 항목의 `perf`를 그대로 쓰고 `performances[].appearsIn`에 `{media: CD, disc, no, track, via, viaNo}`로 위치만 더한다 — 공연 녹음 %d건 그대로(새로 만든 기록 0, CD 전용 보너스 6건은 v6.0.1과 같은 ID).' % ST['perf'],
      '- 판별 물리 구성 `editions[].discs`(20개 판), 영상 디스크 분할 `discs[].splits`, CD 묶음 정보 `cdSet`(곡 수·공식 곡 수·충돌·배신).',
      '- 옛 `kind: cd` 디스크 7개 삭제(데이터·생성 코드). 영상 디스크 항목 수 %d(v6.0.1의 465에서 CD 특전 6항목이 CD로 옮겨 가고, 새 영상 항목 2개 — マル秘定点観測資料映像·THE HISTORY 1987→ — 추가).' % sum(len(d.get('items', [])) for v in L['videos'] for d in v['discs']), '',
      '## 2. 화면', '',
      '- 영상 상세 페이지에 **LIVE CD 절**(`#live-cd`): CD마다 탭(스크립트 없으면 모든 CD가 차례로 보임) — 수록 판·물리 위치·공연·트랙 수·재생 시간·근거(구성/번호/재생 시간 따로)·충돌·트랙 목록.',
      '- 트랙 줄: 디스크 안 번호(미확정은 `(n)`), 곡 링크, Bonus Track·EN·입장 SE 태그, 영상 같은 녹음 링크, 다른 공연 녹음이면 공연일·공연장.',
      '- 영상 목록: 같은 녹음이 실린 CD 위치 링크, 판별 실물 디스크 표기, DVD 분할 표시(FESTIVARENA).',
      '- 판 구성: **판별 디스크 구성** 카드 — DISC n — 매체(DVD 1·LIVE CD 1) — 내용 링크, 근거(표기/논리 순서).',
      '- 기본 정보: LIVE CD 장수·트랙 수·동봉 판.', '',
      '## 3. 내보내기', '',
      '- CD별 복사·TXT(`SPHILATZ_<slug>_live-cd1.txt`), LIVE CD 전체 복사·TXT(`_live-cd.txt`, CD마다 `[LIVE CD n]` 머리), 영상 목록 복사·TXT(`_video.txt`), 기존 세트리스트 전체(영상 + LIVE CD).',
      '- 줄 형식 `01 曲名 [Live at 会場, YYYY／MM／DD]` — 번호는 디스크 안 번호(01부터), 전체 연속 번호를 쓰지 않는다. ゲネプロ 음원은 `11 花と虫（ホール公演ゲネプロ音源）「Live at 小平市民文化会館, SPITZ JAMBOREE TOUR 2019-2020 “MIKKE”」`.',
      '- 번호 미확정 CD: `(1) みなと [Live at …]`, 입장 SE는 `SE SUGINAMI MELODY (입장 SE · 연주곡 아님 · 독립 트랙 여부 미확인)`.', '',
      '## 4. 곡 페이지 「라이브·영상 수록」', '',
      '- 공연 녹음 1건 = 카드 1장: 곡 %d개 · 카드 %d장(v6.0.1과 같은 수 — 카드가 늘지 않음). 영상 카드 %d장에 「CD 같은 녹음 · 初回限定盤 · LIVE CD 1 · Track 15」 보조 링크, CD에만 있는 보너스 %d장은 카드가 곧바로 CD 트랙으로 이동.' % (
          ST['card_songs'], ST['cards'], ST['card_sub'], ST['card_cdonly']),
      '- 입장 SE는 카드로 만들지 않는다(연주 녹음이 아님).', '',
      '## 5. 보존', '',
      '- 페이지 100개·URL·기존 앵커(`#v1-NN`·`#cd-26`·`#cd-27`·`#cd-28`·`#disc-cd`·`#disc-cd1`·`#disc-cd2`·`#disc-dx2` 등), 가사·버전 비교·공식 영상·재킷·관련 라이브, C+A+B 디자인·글꼴(Malgun Gothic / Meiryo / Verdana)·라이트/다크·모바일, 공개본/연구본 분리.',
      '- 운영자 검증 날짜·공연장(v6.0.1)은 하나도 미확인으로 돌리지 않았다.', '',
      '## 6. 수치', '',
      '| 항목 | 값 |', '|---|---|'] + ['| %s | %s |' % kv for kv in [
          ('LIVE CD 동봉 작품', ST['works']), ('고유 CD', ST['cds']), ('목록 항목(곡+SE)', '%d (%d + %d)' % (ST['listed'], ST['songs'], ST['se'])),
          ('실물 트랙 수', '%d~%d' % (ST['phys_min'], ST['phys_max'])), ('보너스 트랙', ST['bonus']), ('영상과 같은 녹음', ST['shared']), ('CD 고유 녹음', ST['uniq']),
          ('트랙 번호 확정 CD', '%d / %d' % (ST['confirmed'], ST['cds'])), ('물리 구성을 적은 판', 20), ('공연 녹음(전체)', ST['perf'])]]
w(OUT / 'LIVE_CD_INTEGRATION_REPORT.md', '\n'.join(ir))

# ------------------------------------------------------------------ 5. LIVE_CD_UNVERIFIED_CHECKLIST
u = ['# LIVE_CD_UNVERIFIED_CHECKLIST (v6.0.2, %s)' % DATE, '',
     '확인하지 못한 항목. 페이지에는 「미확인」 또는 괄호 곡순으로만 나타나며 값을 만들지 않았다. 실물 음반(디스크 라벨·뒷면 표기·CD 플레이어 트랙 수)으로 가장 빨리 풀 수 있다.', '',
     '| # | 작품 | 항목 | 현재 상태 | 풀 방법 |', '|---|---|---|---|---|']
rows = [
    ('醒めない', 'LIVE CD 1 입장 SE 독립 트랙 여부 → CD 1 트랙 번호(12 또는 13트랙)', '위키(SE = 1번) ↔ 駿河屋(みなと = 1번) 충돌, 곡순만 표시', '실물 CD 1 트랙 수·뒷면 표기'),
    ('THIRTY30FIFTY50', 'LIVE CD 1 입장 SE 독립 트랙 여부 → CD 1 트랙 번호(16 또는 17트랙)', '위키(SE = 1번) ↔ 운영자 자료의 판매처 사례(醒めない = 1번) 충돌', '실물 CD 1 트랙 수·뒷면 표기'),
    ('FESTIVARENA·醒めない·THIRTY', 'LIVE CD 1/2 분할의 공식·실물 표기', '일본어 위키(검색 발췌) + 운영자 검증 특전곡 번호(FESTIVARENA·THIRTY)', '실물 디스크 라벨'),
    ('猫ちぐら·NEW MIKKE', 'CD별 재생 시간', '판매처 「114分／50分21秒／40分30秒」 「143分／66分59秒／53分21秒」 — 디스크 대응 미명시', '실물 표기·공식 상품 페이지'),
    ('猫ちぐら·NEW MIKKE', 'LIVE CD 분할의 공식 표기', '판매처 한 곳(楽天) 디스크별 목록', '공식 상품 페이지·실물'),
    ('2009·FESTIVARENA·醒めない·THIRTY·Obihiro', 'LIVE CD 재생 시간', '표기 없음', '실물·판매처'),
    ('とげまる', 'CD 2 재생 시간 44:26', '일본어 위키 한 곳(언론 보도 2CD 합계 85分과 맞음)', '실물'),
    ('とげまる', '초회 Blu-ray 보너스 디스크 매체(DVD/Blu-ray)', '공식 상품 페이지 머리 「DVD」 ↔ 판 구성 「2Blu-ray」', '실물'),
    ('とげまる', '초회 Blu-ray 공식 페이지의 CD 목록 표기 오류', '2010 CD 자리에 2011 곡 — UPBH-9484 목록을 따름', '공식 페이지 갱신 여부'),
    ('FESTIVARENA', 'デラックスエディション DVD 2장 분할 위치·マル秘定点観測資料映像의 DVD 위치', '통상반 DVD 분할만 확인', '실물'),
    ('THIRTY', '특전 다큐멘터리 러닝타임(판매처 60分?)·사진집 116쪽/100쪽', '판매처 표기 대응 미명시·자료마다 다름', '실물'),
    ('THIRTY·醒めない·猫ちぐら·NEW MIKKE', '통상반 디스크 장수·구성', '구성을 만들지 않음', '판매처·실물'),
    ('2009', '통상반 UPBH-1239 = DVD 1장', '운영자 자료 기준(공식 상품 페이지 직접 확인 전)', '공식 상품 페이지'),
    ('2009·FESTIVARENA·醒めない·THIRTY·猫ちぐら·NEW MIKKE', '실물 DISC 번호 인쇄 표기', '논리 순서(2009는 운영자 자료 disc-1~4, とげまる는 기사 표기)', '실물'),
    ('劇場版 優しいスピッツ', '극장판 본편 곡순 ↔ CD 곡순', '영상 목록은 CD 순서로 기록', '영상 실물'),
    ('劇場版 優しいスピッツ', 'DVD판 2DVD의 내용 배치', '미확인', '실물'),
    ('NEW MIKKE', 'ゲネプロ 음원 녹음일', '공식·운영자 자료 모두 표기 없음 — 만들지 않음', '공식 발표'),
]
u += ['| %d | %s | %s | %s | %s |' % ((i,) + r) for i, r in enumerate(rows, 1)]
u += ['', '조사 범위 밖(이번에 다루지 않음): 음원의 실제 재생 확인, 영상 시청 확인, 배신 음원의 트랙 구성 세부(FESTIVARENA 배신은 MC·보너스 제외라는 보도만 확인).']
w(OUT / 'LIVE_CD_UNVERIFIED_CHECKLIST.md', '\n'.join(u))

# ------------------------------------------------------------------ 기존 연구 문서의 v6.0.2 절
section(OUT / 'VIDEO_EDITION_AUDIT.md', '\n'.join([
    '## v6.0.2 — 판별 물리 디스크 구성', '',
    '판마다 `editions[].discs`(판 안 순서·인쇄 표기·매체·매체별 번호·내용)를 20개 판에 적었다. 전체 표는 `LIVE_CD_DISC_TRACK_AUDIT.md` 5절.', '',
    '- 2009 初回限定盤: DISC 1 DVD 본편 · DISC 2 DVD 보너스(MC 7 포함 17항목) · DISC 3 LIVE CD 1(14곡) · DISC 4 LIVE CD 2(9곡) — 通常盤은 본편 DVD 1장.',
    '- とげまる 初回: Disc-1 본편 · Disc-2 보너스(2005 ZEPP TOKYO 8곡) · Disc-3 CD(2010) · Disc-4 CD(2011). 通常盤 DISC 1 = 초회와 공통.',
    '- FESTIVARENA: DX Blu-ray 3장(BD+2CD, マル秘定点観測資料映像은 BD에) · DX DVD 4장(2DVD+2CD) · 통상 Blu-ray 1장 · 통상 DVD 2장(DVD 2 = 14 スワン부터).',
    '- 醒めない 初回: 영상 1장(「ハチの針」 부트레그 영상 포함) + CD 2장 = 3장. 통상 DVD 품번 UPBH-1431 확인(보류 해제).',
    '- THIRTY Deluxe: 영상 2장(본편 + 특전 다큐멘터리 「THE HISTORY 1987→」) + CD 2장 = 4장. 사진집 116쪽(상품 페이지) ↔ 100쪽(발표 당시 뉴스) 차이 기록.',
    '- 猫ちぐら·NEW MIKKE 初回: 영상 1장 + CD 2장(판매처 Disc1~3 표기). Obihiro: Blu-ray 1BD+1CD · DVD 2DVD+1CD(DVD 내용 배치 미확인).',
    '- 다른 13종: LIVE CD 동봉 표기 없음(GO!GO! vol.8 공식 페이지에도 CD 표기 없음).']))
section(OUT / 'LIVE_TRACK_NUMBER_AUDIT.md', '\n'.join([
    '## v6.0.2 — 디스크별 실제 번호', '',
    'v6.0.1의 「CD 트랙 번호(운영자 검증) · 디스크 번호 미확인」을 디스크 단위로 바꿨다.', '',
    '| 작품 | 곡 | v6.0.1 | v6.0.2 | 전체 연속(보조) |', '|---|---|---|---|---|'] +
    ['| %s | %s | CD 트랙 %s · 디스크 미확인 | %s Track %s | %d |' % (v['slug'], t['title'], t['label'], cd['label'], t['label'], t['seq']) for v, cd, t in TR if t.get('legacy')] +
    ['', '- 이제 모든 LIVE CD 곡에 디스크 번호가 붙는다(15장). 디스크 안 번호는 13장 확정, 醒めない·THIRTY CD 1은 입장 SE 충돌로 곡순만.',
     '- 관리하는 번호(서로 섞지 않음): Package Disc Number(`editions[].discs[].pos`/`printed`) · Media Type · Media-specific Disc Number(`cds[].mediaNo`) · Disc Track Number(`discTrack`) · 전체 연속 번호(`seq`) · Track ID(`trackId`) · 영상 본편 번호(영상 항목 `no`/`label`) · 앙코르 번호(`encore`).',
     '- 실제 공연 순서는 영상·CD 수록 순서와 따로 다루며 이번 자료로 확정하지 않았다.']))
section(OUT / 'LIVE_RECORDING_RELATION_REPORT.md', '\n'.join([
    '## v6.0.2 — 영상 ↔ LIVE CD 같은 녹음', '',
    '- LIVE CD 곡 %d곡 중 %d곡은 영상 항목과 같은 공연 녹음(`ref`로 영상 항목, `perf` 공유), %d곡은 CD에만 있는 보너스(FESTIVARENA 2 · THIRTY 2 · NEW MIKKE ゲネプロ 2).' % (ST['songs'], ST['shared'], ST['bonus']),
    '- 공연 녹음 기록 %d건 — v6.0.1과 같은 ID 집합(CD로 새로 만든 기록 없음). `appearsIn`에 CD 위치(`media: CD`, `disc`, `no`, `track`, `via`=영상 디스크, `viaNo`=영상 항목)를 더했다.' % ST['perf'],
    '- 「같은 녹음」은 공식·판매처 자료의 「上記○曲」 「disc-1と同楽曲」 「본편과 같은 공연」 표기에 기댄 판단이다(음원 대조는 하지 않음). CD용 믹스·편집 차이 여부는 다루지 않는다.',
    '- 입장 SE 2건은 공연 녹음으로 만들지 않았다.']))
section(OUT / 'CONCERT_SETLIST_AUDIT.md', '\n'.join([
    '## v6.0.2 — 공연별 수록 곡 수 재계산', '',
    '공연 정보의 「이 작품 수록 N곡」을 **고유 녹음 수**(영상과 LIVE CD에 함께 실린 녹음은 한 번)로 바꿨다. 수치는 v6.0.1과 같다(CD 곡은 모두 영상 곡과 같거나 이미 세던 보너스).', '',
    '- 입장 SE(SUGINAMI MELODY)는 醒めない(2016.09.13)·THIRTY(2017.08.24) 공연의 곡 수·세트리스트에 넣지 않는다.',
    '- とげまる 두 공연의 CD 곡순(2010 9곡·2011 10곡)은 영상 수록 순서와 다르다 — 어느 쪽도 실제 공연 순서로 확정하지 않았다.']))
section(OUT / 'LIVE_VIDEO_MASTER.md', '\n'.join([
    '## v6.0.2 — LIVE CD', '',
    'LIVE CD 상세 원장은 `LIVE_CD_MASTER.md`. 작품별 요약:', '',
    '| 작품 | 동봉 판 | CD | 곡 | 보너스 | SE | 번호 |', '|---|---|---|---|---|---|---|'] +
    ['| %s | %s | %d | %s | %d | %d | %s |' % (v['title'], v['cdSet']['editionLabel'] or '전 판', v['cdSet']['count'], ' + '.join(str(c['songCount']) for c in v['cds']),
                                          v['cdSet']['bonusTotal'], v['cdSet']['seTotal'], '확정' if all(c['numbering'] == 'confirmed' for c in v['cds']) else 'CD 1 미확정') for v in CDV] +
    ['', '영상 쪽 변경: FESTIVARENA 특전 영상 이름 「マル秘定点観測資料映像」(약 10분)으로 정정, THIRTY Deluxe 두 번째 영상 디스크 = 특전 다큐멘터리 「THE HISTORY 1987→」(내용 보강), 醒めない 「ハチの針」 = 여러 공연 부트레그 영상(CD 곡 아님).']))

# ------------------------------------------------------------------ 기존 운영 문서의 v6.0.2 절
D = HERE / 'docs'
section(D / 'PROJECT_STATE.md', '\n'.join([
    '## v6.0.2 요약 (STEP 07.2, %s) — 이 절이 v6.0.1 요약보다 우선한다' % DATE,
    '- **성격**: LIVE CD를 실물 디스크 단위로 재현(디자인·페이지 100개·가사·URL·앵커 유지). 데이터 `data/live/spitz.json`의 `videos[].cds`·`editions[].discs`·`discs[].splits`, 화면 `tools/live_render.py`, 탭·내보내기 `assets/v5/sphilatz.js`·`.css`.',
    '- **수치**: LIVE CD 동봉 8종 · 고유 CD %d장 · 곡 %d(보너스 %d) + 입장 SE %d · 실물 트랙 %d~%d · 영상과 같은 녹음 %d · 공연 녹음 %d건(변화 없음) · 곡 카드 %d장(변화 없음, CD 보조 링크 %d).' % (
        ST['cds'], ST['songs'], ST['bonus'], ST['se'], ST['phys_min'], ST['phys_max'], ST['shared'], ST['perf'], ST['cards'], ST['card_sub']),
    '- **새로 확인**: とげまる CD 곡순(영상과 다름), 2009 CD 분할(공식), 猫ちぐら 11/9·NEW MIKKE 16/12(판매처), FESTIVARENA 17/10·醒めない 12/12·THIRTY 16/11(위키 + 운영자 특전 번호), 판별 물리 디스크 구성 20판, FESTIVARENA DVD 분할, 특전 영상 이름·내용.',
    '- **남은 확인**: 醒めない·THIRTY CD 1 입장 SE 독립 트랙 여부(번호 미확정), CD 재생 시간 대부분, 실물 DISC 번호 인쇄, 통상반 장수 일부 — `research/v60/LIVE_CD_UNVERIFIED_CHECKLIST.md`.',
    '- **재생성**: `docs/research/v60/tools60/make_live60.py` → build/release. 문서: `docs602.py` → `testreport602.py <결과 폴더>`.']))
section(D / 'EDITORIAL_GUIDE.md', '\n'.join([
    '## LIVE CD 편집 규칙 (v6.0.2)',
    '- LIVE CD는 **실물 디스크 단위**로 적는다. 트랙 번호는 디스크마다 01부터인 실제 번호이며, 작품 전체 연속 번호를 CD 번호로 쓰지 않는다(연속 번호는 보조 표기).',
    '- DVD판·Blu-ray판에 같은 CD가 들어 있으면 한 번만 적고 동봉 판을 함께 표시한다. 판 안에서 몇 번째 디스크인지(DISC n)와 매체별 번호(LIVE CD 1)는 따로 적는다.',
    '- 인쇄된 DISC 번호를 확인하지 못하면 「n번째 디스크」(논리 순서)로 쓰고 그렇다고 밝힌다.',
    '- 영상 곡순과 CD 곡순을 같다고 가정하지 않는다(예: とげまる 20102011은 다르다). 디스크별 목록 자료가 있을 때만 CD 곡순을 적는다.',
    '- 입장 SE(SUGINAMI MELODY 등)는 연주곡이 아니다 — 곡 수·공연 녹음·곡 카드에 넣지 않는다. 독립 트랙인지 확인되지 않으면 그 CD의 번호를 확정하지 않고 `(n)` 곡순으로 적는다.',
    '- 같은 녹음은 영상 항목과 같은 공연 녹음 기록을 가리킨다(따로 세지 않음). CD에만 있는 녹음만 Bonus Track으로 표시한다.',
    '- 재생 시간은 디스크와의 대응이 명시된 값만 쓴다. 판매처가 여러 시간을 나열만 한 경우 그 사실만 적는다.',
    '- 근거는 속성별(수록 구성·트랙 번호·재생 시간)로: 공식 자료 확인 / 실물 음반 자료 확인 / 운영자 검증 / 외부 자료 교차 확인 / 단일 외부 자료 확인 / 미확인. 같은 데이터를 옮긴 사이트는 독립 근거로 세지 않는다. 충돌은 숨기지 않고 페이지·연구 문서에 함께 적는다.',
    '- 내보내기 줄 형식: `01 曲名 [Live at 会場, YYYY／MM／DD]`. ゲネプロ 음원은 `11 花と虫（ホール公演ゲネプロ音源）「Live at 小平市民文化会館, SPITZ JAMBOREE TOUR 2019-2020 “MIKKE”」`.']))
section(D / 'DESIGN_SYSTEM.md', '\n'.join([
    '## v6.0.2 — LIVE CD 컴포넌트',
    '- `.cd-tabs`(role=tablist, 스크립트가 켤 때만 보임) + `.cd-panel`(role=tabpanel): CD가 2장 이상일 때 탭, 1장이면 패널만. 스크립트가 없으면 모든 패널이 차례로 보인다. 방향키·Home·End로 탭 이동, 주소의 #앵커가 숨은 패널 안을 가리키면 그 탭을 연다.',
    '- `.cd-meta`(수록 판·공연·트랙·재생 시간·근거 5줄), `.cd-warn`(번호 미확정·자료 충돌 — 왼쪽 강조선), `.vlist.cdlist`(영상 목록과 같은 줄 구조), `.tag--bonus`(Bonus Track).',
    '- `.pkg-grid` / `.pkg`: 판별 디스크 구성 카드(DISC n — 매체 — 내용 링크). `.disc-where`: 영상 디스크의 판별 실물 위치. `.vsplit`: 영상 디스크 분할 자리(DVD 2 시작) — 번호는 그대로.',
    '- `.rel-item` + `.rel-sub`: 곡 카드 아래 CD 위치 보조 링크(점선, 「CD」 표지). `.anchor-alias`: 옛 앵커(`#cd-26`, `#disc-cd`)를 새 위치 안에 남기는 빈 요소.',
    '- 내보내기 버튼: `[data-copy-target]`·`[data-txt-target][data-txt-name]`이 가리키는 `<pre>` 글을 그대로 복사·저장(영상 목록·LIVE CD 전체·CD별). 인쇄 시 탭은 숨기고 모든 CD 패널을 보인다.']))
section(D / 'DISCOGRAPHY_STRUCTURE.md', '\n'.join([
    '## 11. LIVE CD (v6.0.2)',
    '- `videos[].cds[]`: `id`(cd1…) · `mediaType` CD · `mediaNo` · `label`(LIVE CD n / CD) · `editions` · `numbering`(confirmed/order-only) · `numberNote` · `trackCount`(미확정이면 null + `trackCountNote`) · `songCount` · `seCount` · `bonusCount` · `runtime` · `runtimeNote` · `evidence{contents,numbers,runtime}` · `sources` · `note` · `tracks[]`.',
    '- `tracks[]`: `id`(앵커) · `trackId` · `no` · `discTrack` · `order` · `label` · `kind`(song/se) · `title` · `song` · `version` · `concert` · `perf` · `ref`(영상 같은 녹음 앵커) · `seq` · `bonus` · `encore` · `legacy`(옛 앵커) · SE는 `independentTrack: null`·`note`.',
    '- `videos[].cdSet`: `count` · `editions` · `editionLabel` · `note` · `trackTotal`/`trackTotalNote` · `songTotal` · `bonusTotal` · `seTotal` · `officialCount` · `runtimeNote` · `conflicts` · `digital` · `sources`.',
    '- `editions[].discs[]`: `pos` · `printed` · `media` · `mediaNo` · `content`(영상 디스크 ID·CD ID, 범위 `v1:01-13`) + `discBasis`(official/operator/external/logical) · `discNote` · `discSources`.',
    '- `videos[].discs[].splits[]`: `before`(이 번호부터) · `label` · `editions` · `evidence` · `sources` · `note`.',
    '- `performances[].appearsIn[]`의 CD 위치: `{video, media: "CD", disc, no, track, via, viaNo}` — via가 있으면 영상 항목과 같은 녹음.',
    '- 최상위 `evidenceCodes`: official 공식 자료 확인 · physical 실물 음반 자료 확인 · operator 운영자 검증 · cross 외부 자료 교차 확인 · single 단일 외부 자료 확인 · none 미확인.']))

# ------------------------------------------------------------------ CHANGELOG
ch = ['# CHANGELOG v6.0.2 — STEP 07.2 (%s)' % DATE, '',
      'LIVE CD를 실물 디스크 단위로 재현했다. 디자인·페이지 100개·URL·앵커·가사·운영자 검증 날짜는 그대로 두고, 데이터 구조와 생성 도구에서 고쳤다(HTML만 손댄 곳 없음).', '',
      '## 데이터', '',
      '- `videos[].cds`: LIVE CD 동봉 8종·고유 CD %d장·곡 %d(보너스 %d) + 입장 SE %d. 디스크마다 01부터인 실제 번호(醒めない·THIRTY CD 1은 SE 충돌로 번호 미확정·곡순만).' % (ST['cds'], ST['songs'], ST['bonus'], ST['se']),
      '- 같은 녹음은 영상 항목의 공연 녹음 기록 공유(%d곡) — 공연 녹음 %d건 그대로. 옛 `kind: cd` 디스크(sameAs·sameFilter·extra) 삭제.' % (ST['shared'], ST['perf']),
      '- `editions[].discs`: 판별 물리 디스크 구성 20판(인쇄 번호를 확인 못 한 판은 논리 순서로 표시). `discs[].splits`: FESTIVARENA DVD 분할.',
      '- とげまる 20102011 CD 곡순 정정 — v6.0.1까지 영상 순서로 걸러 보여 주던 CD 1·2를 실제 CD 순서(初恋クレイジー부터 / 聞かせてよ부터)로.',
      '- FESTIVARENA 특전 영상 「マル秘定点観測資料映像」(약 10분), THIRTY Deluxe 두 번째 영상 디스크 = 특전 다큐멘터리 「THE HISTORY 1987→」, 醒めない 「ハチの針」 = 여러 공연 부트레그 영상(CD 곡 아님), 醒めない 통상 DVD 품번 UPBH-1431 확인.',
      '- 출처 30건 추가(전체 %d): UMJ 상품 페이지 8·뉴스, UMS 2, 공식 사이트 뉴스, 楽天 3, 일본어 위키 4, 음악 나탈리 2, TOWER 2, HMV, BOOKOFF, BARKS, rockinon, Amazon, 駿河屋, OTOTOY, 운영자 자료.' % len(SRC), '',
      '## 화면', '',
      '- 영상 상세 페이지 LIVE CD 절(탭·수록 판·물리 위치·근거 속성별·충돌·SE·Bonus Track), 판별 디스크 구성 카드, 영상 목록의 CD 같은 녹음 링크·실물 위치·DVD 분할 표시, 기본 정보 LIVE CD 줄.',
      '- 곡 페이지 「라이브·영상 수록」: 공연 녹음 1건 = 카드 1장, CD 위치 보조 링크(%d장), CD 전용 보너스는 CD 트랙으로 바로 이동(%d장). 카드 수 %d장 그대로.' % (ST['card_sub'], ST['card_cdonly'], ST['cards']), '',
      '## 내보내기', '',
      '- CD별 복사·TXT, LIVE CD 전체 복사·TXT(`[LIVE CD n]` 머리), 영상 목록 복사·TXT 추가. 기존 세트리스트 전체 형식은 영상 + LIVE CD(디스크별 실제 번호)로 확장.', '',
      '## 코드', '',
      '- `_work60/tools60/make_live60.py`(CDSPEC·PKG·build_cds·apply_pkg), `tools/live_render.py`(LIVE CD 절·판별 구성·내보내기·곡 카드), `assets/v5/sphilatz.js`(탭·범용 복사/TXT), `assets/v5/sphilatz.css`(v6.0.2 블록), `tools/test_site.py`(v602 시험, v60·v601 시험을 새 구조로), `tools/release.py`(README 한 줄).',
      '- 문서: `docs/research/v60/LIVE_CD_MASTER.md` · `LIVE_CD_DISC_TRACK_AUDIT.md` · `LIVE_CD_SOURCE_INDEX.md` · `LIVE_CD_INTEGRATION_REPORT.md` · `LIVE_CD_UNVERIFIED_CHECKLIST.md`, 기존 문서 9종에 v6.0.2 절.', '',
      '기존 GitHub 저장소와 Git 이력은 수정하지 않았다.']
w(D / 'CHANGELOG_v6.0.2.md', '\n'.join(ch))
print('docs602 written', json.dumps(ST, ensure_ascii=False))
