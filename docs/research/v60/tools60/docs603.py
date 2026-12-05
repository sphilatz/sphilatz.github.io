#!/usr/bin/env python3
"""STEP 07.3 (v6.0.3) 문서 — 운영자 직접 검증 1차 자료(정식 발매 LIVE CD 원본 추출·공식 부클릿) 반영

LIVE_CD_* 5종을 v6.0.3 기준으로 다시 쓰고, 새 문서 2종(OPERATOR_VERIFICATION_REPORT · DURATION_AUDIT)과 CHANGELOG_v6.0.3,
기존 문서의 <!-- v6.0.3 --> 절을 만든다(여러 번 실행해도 같은 결과). 가사·번역 본문은 다루지 않는다.
docs602.py는 v6.0.2 시점 기록용이라 다시 돌리지 않는다."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE / 'tools'))
import live_render as LV

L = LV.load()
C = {c['id']: c for c in L['concerts']}
V = {v['slug']: v for v in L['videos']}
SRC = {json.loads(l)['id']: json.loads(l) for l in (HERE / '_work60/research/sources60.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
OPIN = json.loads((HERE / '_private/research_inputs/v603/operator_live_cd_data.json').read_text(encoding='utf-8'))
OUT = HERE / 'docs/research/v60'
D = HERE / 'docs'
EVK = L['evidenceCodes']
CDV = [v for v in sorted(L['videos'], key=LV.sort_date) if v.get('cds')]
CDS = [(v, cd) for v in CDV for cd in v['cds']]
TR = [(v, cd, t) for v, cd in CDS for t in cd['tracks']]
SONGS = [x for x in TR if x[2]['kind'] == 'song']
DATE = '2026-12-05'
mmss, hms = LV.mmss, LV.hms


def ev(codes):
    return ' · '.join(EVK.get(c, c) for c in codes or ['none'])


def cdate(cid):
    c = C.get(cid or '')
    if not c:
        return '—', '—'
    return (c['date'] or ('녹음일 미확인' if c.get('kind') == 'rehearsal' else '미표기')), (c.get('venue') or '—')


def w(path, text):
    path.write_text(text.strip() + '\n', encoding='utf-8')


def section(path, body, marker='v6.0.3'):
    s = path.read_text(encoding='utf-8')
    a, b = '<!-- %s --> start' % marker, '<!-- %s --> end' % marker
    blk = '%s\n%s\n%s' % (a, body.strip(), b)
    s = (s[:s.index(a)] + blk + s[s.index(b) + len(b):]) if a in s else (s.rstrip() + '\n\n' + blk + '\n')
    path.write_text(s.rstrip() + '\n', encoding='utf-8')


def edl(v, eid):
    e = next((e for e in v['editions'] if e['id'] == eid), None)
    return '%s(%s)' % (e['label'], e.get('catalog') or '—') if e else eid


ST = {'works': len(CDV), 'cds': len(CDS), 'tracks': len(TR), 'songs': len(SONGS), 'bonus': sum(1 for x in SONGS if x[2].get('bonus')),
      'se': sum(1 for x in TR if x[2]['kind'] == 'se'), 'shared': sum(1 for x in SONGS if x[2].get('ref')), 'uniq': len({x[2]['perf'] for x in SONGS}),
      'perf': len(L['performances']), 'sec': sum(t['duration'] for _, _, t in TR), 'main': sum(t['duration'] for _, _, t in SONGS if not t.get('bonus')),
      'bonus_sec': sum(t['duration'] for _, _, t in SONGS if t.get('bonus')), 'se_sec': sum(t['duration'] for _, _, t in TR if t['kind'] == 'se')}
idx = LV.song_index(L)
ST['cards'] = sum(len(r) for r in idx.values())
ST['card_sub'] = sum(1 for r in idx.values() for e in r if e['it'] and e['cds'])
ST['input_sec'] = sum(t['durationSeconds'] for d in OPIN['discs'] for t in d['tracks'])
FIX = [(v, cd, t) for v, cd, t in TR if t.get('durationFix')]
(HERE / '_work60/stats603.json').write_text(json.dumps(ST, ensure_ascii=False, indent=1), encoding='utf-8')

# ------------------------------------------------------------------ LIVE_CD_MASTER
m = ['# LIVE_CD_MASTER (v6.0.3, %s)' % DATE, '',
     '스핏츠 영상 작품 동봉 LIVE CD 15장의 원장. 원본 데이터 `data/live/spitz.json`의 `videos[].cds`(생성 `tools60/make_live60.py`).',
     '**v6.0.3 기준 근거**: 트랙 번호·순서·재생 시간 = 운영자가 소장한 정식 발매판(Blu-ray판, 2009는 DVD판) 동봉 CD를 ODD로 직접 추출한 데이터(운영자 직접 검증 1차 자료), '
     '공연일·공연장 = 운영자가 공식 부클릿으로 확인. Claude가 직접 본 것은 운영자 제공 스크린샷 15장과 구조화 데이터다(실물 CD·TOC·부클릿 원본은 보지 않음). 음원을 듣거나 영상을 보고 확인한 내용은 없다.', '',
     '## 요약', '', '| 항목 | 값 |', '|---|---|'] + ['| %s | %s |' % kv for kv in [
         ('LIVE CD 동봉 작품', '%d종 (영상 작품 21종 중)' % ST['works']), ('고유 CD', '%d장' % ST['cds']),
         ('트랙(실물 CD 기준)', '%d = 곡 %d + 입장 SE %d' % (ST['tracks'], ST['songs'], ST['se'])),
         ('곡 내역', '본편 공연곡 %d + 보너스 트랙 %d' % (ST['songs'] - ST['bonus'], ST['bonus'])),
         ('영상과 같은 녹음 / CD 전용 녹음', '%d / %d (공연 녹음 전체 %d건 변화 없음)' % (ST['shared'], ST['bonus'], ST['perf'])),
         ('전체 재생 시간', '%s (%d초) = 본편 공연곡 %s + 보너스 %s + 입장 SE %s' % (hms(ST['sec']), ST['sec'], hms(ST['main']), hms(ST['bonus_sec']), hms(ST['se_sec']))),
         ('트랙 번호 확정', '15장 전부 (v6.0.2에서 미확정이던 醒めない·THIRTY CD 1 해결)')]] + ['',
     '## ID 체계', '',
     '- Release ID = 영상 작품 slug · Edition ID = 판 ID · Disc ID = `cd1`·`cd2`(`mediaNo`) · Track ID = `<slug>/<cd>/<NN>`(NN = 실제 CD 트랙 번호) · 앵커 = `cd1-NN`.',
     '- v6.0.2의 곡순 ID·앵커(`<slug>/cd1/oNN`·`cd1-oNN`)와 SE ID(`<slug>/cd1/se`·`cd1-se`)는 `legacyTrackIds`·`legacy`로 새 트랙에 남겼다(옛 링크 동작).',
     '- `seq` = CD 묶음 전체에서 몇 번째 **곡**인지(입장 SE는 세지 않음) · `ref` = 같은 녹음이 실린 영상 항목 · `perf` = 공연 녹음 ID(영상과 공유).', '']
for v in CDV:
    st = v['cdSet']
    m += ['## %s' % v['title'], '',
          '- Release ID `%s` · 동봉 판: %s · **실물 확인 판: %s**' % (v['slug'], ' / '.join(edl(v, e) for e in st['editions']), edl(v, st['verifiedEdition'])),
          '- %s' % st['note'],
          '- CD %d장 · %d Tracks · %s — 곡 %d(보너스 %d) · 입장 SE %d' % (st['count'], st['trackTotal'], st['runtime'], st['songTotal'], st['bonusTotal'], st['seTotal'])]
    if st.get('officialCount'):
        m.append('- 공식 곡 수 %d — %s' % (st['officialCount']['songs'], st['officialCount']['note']))
    for x in st.get('resolved', []):
        m.append('- 확인: %s' % x)
    for x in st.get('conflicts', []):
        m.append('- 자료 충돌: %s' % x)
    for x in st.get('digital', []):
        m.append('- 배신: %s' % x['note'])
    m.append('')
    for cd in v['cds']:
        m += ['### %s (`%s`) — %d Tracks · %s' % (cd['label'], cd['id'], cd['trackCount'], cd['runtime']), '',
              '- 근거: 수록 구성 %s · 트랙 번호 %s · 재생 시간 %s' % (ev(cd['evidence']['contents']), ev(cd['evidence']['numbers']), ev(cd['evidence']['runtime'])),
              '- v6.0.2까지의 외부 대조: 구성 %s · 번호 %s(출처 `%s`)' % (ev(cd['externalEvidence'].get('contents')), ev(cd['externalEvidence'].get('numbers')), '`, `'.join(s for s in cd['sources'] if s != 'operator_rip_v603'))]
        if cd.get('runtimeExternal'):
            m.append('- 외부 재생 시간 %s (차이 %+d초) — %s' % (cd['runtimeExternal'], cd['runtimeDiff'], cd.get('runtimeNote') or ''))
        m += ['', '| 번호 | Track ID | 곡 | 시간 | Song ID | Performance ID | 영상 같은 녹음 | 공연일 | 공연장 | 구분 | 앙코르 | 연속 | 옛 앵커 |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
        for t in cd['tracks']:
            d, ven = cdate(t.get('concert'))
            kind = '입장 SE(연주곡 아님)' if t['kind'] == 'se' else ('Bonus Track' if t.get('bonus') else '본편')
            m.append('| %s | `%s` | %s%s | %s%s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                t['label'], t['trackId'], t['title'], (' (파일 「%s」)' % t['fileTitle']) if t.get('fileTitle') else '', t['durationText'], ' ※정정' if t.get('durationFix') else '',
                ('`%s`' % t['song']) if t.get('song') else '—', ('`%s`' % t['perf']) if t.get('perf') else '—', ('`%s`' % t['ref']) if t.get('ref') else ('CD 전용' if t['kind'] == 'song' else '—'),
                d, ven, kind, t.get('encore') or '', t.get('seq') or '—', ' '.join('`%s`' % x for x in t.get('legacy', [])) or ''))
        m.append('')
w(OUT / 'LIVE_CD_MASTER.md', '\n'.join(m))

# ------------------------------------------------------------------ LIVE_CD_DISC_TRACK_AUDIT
a = ['# LIVE_CD_DISC_TRACK_AUDIT (v6.0.3, %s)' % DATE, '',
     '디스크 분할·트랙 번호·판별 물리 디스크 순서 점검. v6.0.3에서 운영자 직접 검증 1차 자료(정식 발매 CD 원본 추출)로 15장의 분할·번호·순서를 모두 확정했다.', '',
     '## 1. CD별 판정(v6.0.3)', '',
     '| 작품 | CD | 트랙 | 첫 트랙 ~ 끝 트랙 | 번호 | 재생 시간 | v6.0.2 상태 | 실물 자료와 외부 자료 |', '|---|---|---|---|---|---|---|---|']
prev = {('samenai-2016', 'cd1'): '번호 미확정(SE 충돌, 곡순만)', ('thirty30fifty50', 'cd1'): '번호 미확정(SE 충돌, 곡순만)'}
for v, cd in CDS:
    tt = cd['tracks']
    a.append('| %s | %s | %d | %s %s ~ %s %s | 01~%02d 확정 | %s | %s | %s |' % (v['slug'], cd['label'], cd['trackCount'], tt[0]['label'], tt[0]['title'], tt[-1]['label'], tt[-1]['title'], cd['trackCount'],
                                                                     cd['runtime'], prev.get((v['slug'], cd['id']), '확정(외부 자료: %s)' % ev(cd['externalEvidence'].get('numbers'))),
                                                                     '일치' + ((' · 외부 재생 시간 %s(%+d초)' % (cd['runtimeExternal'], cd['runtimeDiff'])) if cd.get('runtimeExternal') else '')))
a += ['', '## 2. 입장 SE(SUGINAMI MELODY) 판정 — 해결', '',
      '| 작품 | 자료 | 표기 | 판정 |', '|---|---|---|---|',
      '| 醒めない | **운영자 원본 CD 추출(1차 자료)** | 01 「イントロ」 1:38 · 02 みなと … 13 ヒビスクス | **SE = 독립 트랙 01 (확정)** |',
      '| 醒めない | 일본어 위키(검색 발췌) | 1 SUGINAMI MELODY ※メンバー入場時のSE · 2 みなと … 13 ヒビスクス | 실물과 같다 |',
      '| 醒めない | 駿河屋 내용 일람(검색 발췌) | (1)みなと (2)恋する凡人 … | SE를 적지 않음 — 실물과 다름(곡만 적은 목록) |',
      '| 醒めない | UNIVERSAL MUSIC STORE | 「全24曲収録」 | 연주곡 수 — 트랙 수(25)와 다른 이유는 SE |',
      '| THIRTY | **운영자 원본 CD 추출(1차 자료)** | 01 「Opening SE」 1:27 · 02 醒めない … 17 夜を駆ける | **SE = 독립 트랙 01 (확정)** |',
      '| THIRTY | 일본어 위키(검색 발췌) | 1 SUGINAMI MELODY ※メンバー入場時のSE · 2 醒めない … 17 夜を駆ける | 실물과 같다 |',
      '| THIRTY | 공식 상품 페이지 | LIVE CD 「27曲」 | 연주곡 수 — 트랙 수(28)와 다른 이유는 SE |',
      '| THIRTY | 운영자 예비 자료가 전한 판매처 사례 | 「醒めない」 = CD 1 첫 곡 | 실물과 다름(그 판매처 페이지는 열지 못함) |', '',
      '- SE는 `kind: se`로 두고 곡 수·공연 녹음(performances)·곡 카드에 넣지 않는다. 트랙 번호·트랙 수·재생 시간 합계에는 넣는다.',
      '- SE 이름: 사이트 표시는 일본어 위키 표기 「SUGINAMI MELODY」(`titleSource`), 소장 파일 태그 「イントロ」·「Opening SE」는 `fileTitle`로 따로 둔다 — 공식 트랙명 표기는 확인하지 못함.',
      '- 증거 수준: 「SE가 원본 CD에서 독립 트랙으로 추출된다」는 운영자 직접 검증(실물 CD 추출) — 확정. Claude는 그 추출 결과의 스크린샷만 대조했다.', '',
      '## 3. 영상 곡순과 CD 곡순', '',
      '- 15장 모두 실물 CD 순서가 v6.0.2 데이터의 CD 순서와 같다(185/185). とげまる CD는 영상 본편과 곡순이 다르다(실물에서도 확인).',
      '- 劇場版 優しいスピッツ: CD 순서는 실물·공식 페이지 모두 같다. 극장판 영상의 실제 편집 순서는 여전히 대조하지 않았다.', '',
      '## 4. 앵커·ID 변경과 호환', '',
      '| 작품 | 트랙 | v6.0.2 앵커·ID | v6.0.3 앵커·ID |', '|---|---|---|---|']
for v, cd, t in TR:
    if t.get('legacyTrackIds'):
        a.append('| %s | %s %s | `#%s` · `%s` | `#%s` · `%s` |' % (v['slug'], t['label'], t['title'], t['legacy'][0], t['legacyTrackIds'][0], t['id'], t['trackId']))
a += ['', '- 옛 앵커는 새 트랙 안의 빈 요소로 남겨 그대로 이동한다(스크립트는 그 트랙이 있는 CD 탭을 연다). v6.0의 `#cd-26`·`#cd-27`·`#cd-28`, v6.0.2의 `#disc-cd`도 유지.',
      '- 곡 카드의 CD 보조 링크는 새 앵커(`#cd1-02` …)를 가리킨다.', '',
      '## 5. 판별 물리 디스크 구성', '',
      '운영자 실물 자료는 **Blu-ray판(2009는 DVD판) 동봉 CD**다. 패키지 안 DISC 번호·DVD판 구성은 이 자료로 바꾸지 않았다(Blu-ray판 번호를 DVD판에 옮기지 않음).', '',
      '| 작품 | 판 | 품번 | 장수 | 구성(순서 — 매체 — 내용) | 근거 |', '|---|---|---|---|---|---|']
for v in L['videos']:
    for e in v['editions']:
        if e.get('discs'):
            a.append('| %s | %s | %s | %d | %s | %s — %s |' % (v['slug'], e['label'], e.get('catalog') or '—', len(e['discs']),
                                                           ' / '.join('%s — %s — %s' % (d['printed'] or '%d번째' % d['pos'], LV.media_name(v, e, d), '+'.join(d['content']) or '배치 미확인') for d in e['discs']),
                                                           e['discBasis'], e['discNote']))
a += ['', '- 운영자 폴더 이름(「Disc I」·「[Disc 1]」·「Bonus Disc [Disc I]」)은 운영자의 정리 이름이라 인쇄된 DISC 번호의 근거로 쓰지 않았다.']
w(OUT / 'LIVE_CD_DISC_TRACK_AUDIT.md', '\n'.join(a))

# ------------------------------------------------------------------ LIVE_CD_SOURCE_INDEX
NEW = ['umj_upbh9442', 'umj_upxh9011', 'umj_upbh9548', 'umj_upxh9020', 'umj_upxh9001', 'umj_upbh9484', 'umj_upxh9024', 'umj_news_20171002', 'ums_upxh9020', 'ums_upxh9024',
       'spitzweb_news_4882', 'rakuten_17235574', 'rakuten_17235578', 'rakuten_15183185', 'jawiki_festivarena', 'jawiki_samenai', 'jawiki_thirty', 'jawiki_togemaru',
       'natalie_59810', 'natalie_163718', 'tower_news_20111118', 'hmv_news_1110200054', 'bookoff_0016728655', 'barks_1000120926', 'rockinon_169677',
       'tower_upbh1393', 'amazon_b0170n5xqk', 'surugaya_438003252', 'ototoy_351667', 'user_cd602']
si = ['# LIVE_CD_SOURCE_INDEX (v6.0.3, %s)' % DATE, '',
      'LIVE CD 작업(STEP 07.2·07.3) 출처. 원본 색인 `working/sources60.jsonl`(전체 %d건). 우선순위(EDITORIAL_GUIDE v6.0.3): ① 정식 발매 실물 음반·공식 부클릿 기반 운영자 직접 검증 ② 공식 홈페이지·음반사 ③ 일본 판매처 ④ 일본어 위키·음악 DB ⑤ 기타.' % len(SRC), '',
      '## 1. 운영자 직접 검증 1차 자료(v6.0.3)', '',
      '| ID | 자료 | 확인 주체 | Claude가 본 것 | 확인한 내용 |', '|---|---|---|---|---|',
      '| `operator_rip_v603` | 정식 발매 LIVE CD 원본 추출 데이터·공식 부클릿 | 운영자(소장 Blu-ray판 동봉 CD — 2009는 DVD판 — 를 ODD로 직접 추출, 부클릿으로 공연일·공연장 확인) | 스크린샷 15장(`_private/research_inputs/v603/screenshots/`) · JSON·CSV 185행 — 실물 CD·TOC·부클릿 원본은 보지 않음 | %s |' % SRC['operator_rip_v603']['supports'], '',
      '## 2. 외부 자료(STEP 07.2 — 실물 자료와 대조해 모두 보존)', '',
      '| ID | 자료 | 발행처 | 종류 | 열람 방식 | 확인한 내용 |', '|---|---|---|---|---|---|']
for k in NEW:
    s_ = SRC[k]
    si.append('| `%s` | %s | %s | %s | %s | %s |' % (k, s_['title'], s_.get('pub') or '—', s_.get('kind') or '—', s_.get('read') or '—', (s_.get('supports') or '').replace('|', '/')))
si += ['', '## 3. 실물 자료와 외부 자료 대조 결과', '',
       '- 곡순·분할: 외부 자료(공식·판매처·위키)의 15장 분할·곡순은 실물 CD와 모두 같다. 駿河屋 醒めない 목록은 SE를 적지 않은 점만 다르다.',
       '- 재생 시간: 외부 표기가 있던 6장(とげまる 2·猫ちぐら 2·NEW MIKKE 2)은 실물 추출 합계보다 2~9초 길다 — `LIVE_CD_DURATION_AUDIT.md`.',
       '- 운영자 예비 자료(`user_cd602`, STEP 07.2)는 일본어 위키·駿河屋를 바탕으로 한 정리라 독립 근거로 세지 않았다. v6.0.3 실물 자료와는 분할·곡순이 같다.', '',
       '## 4. 열지 못했거나 일부만 본 자료(STEP 07.2)', '',
       '- 駿河屋 3건(138018039·438990058·138007895) 열지 못함, 438003252는 검색 발췌만. UMJ UPXH-9024·UPBH-9484는 검색 발췌. TOWER 2611295 열지 않음.',
       '- 일본어 위키 3건은 페이지 가져오기 요약에 CD 머리·번호가 나오지 않아 검색 발췌로 확인 — 이제는 실물 자료로 대체되어 보조 근거.',
       '- STEP 07.3 지시에 따라 외부 재생 시간·트랙 표기를 다시 조사하지 않았다.']
w(OUT / 'LIVE_CD_SOURCE_INDEX.md', '\n'.join(si))

# ------------------------------------------------------------------ LIVE_CD_OPERATOR_VERIFICATION_REPORT (신규)
o = ['# LIVE_CD_OPERATOR_VERIFICATION_REPORT (v6.0.3, %s)' % DATE, '',
     '## 1. 자료의 성격', '',
     '- 운영자가 직접 구매·소장한 정식 발매 DVD·Blu-ray 작품의 동봉 LIVE CD를 ODD(광학 드라이브)로 직접 추출한 결과물의 폴더 목록(스크린샷 15장)과, 그 내용을 v6.0.2 ID에 연결한 JSON·CSV.',
     '- 트랙 번호·순서 = 원본 CD의 실제 번호·순서, 디스크 구분 = 실제 음반 구성, 재생 시간 = 추출 파일의 표시 시간(초 단위), 공연일·공연장 = 소장 영상 작품의 공식 부클릿 확인. Blu-ray 발매 작품은 Blu-ray판 기준(2009는 DVD판).',
     '- 임의 분할·병합·재편집 없는 자료라는 운영자 설명에 따라 **운영자 직접 검증 1차 자료(Primary Source)** 로 취급했다(EDITORIAL_GUIDE v6.0.3).',
     '- 구분: 실물 CD·TOC·부클릿을 확인한 주체는 운영자다. Claude는 스크린샷과 구조화 데이터를 대조했고, 실물이나 음원 자체를 보거나 듣지 않았다.', '',
     '## 2. Claude가 한 대조', '',
     '- 스크린샷 SHA-256 15/15 = JSON 기재값. JSON ↔ CSV 185행 모든 필드 일치.',
     '- JSON의 트랙 ID·곡명·공연 녹음 ID·공연 ID·날짜·공연장 ↔ v6.0.2 데이터 185/185 일치(「Ｐ」는 파일 표기 「P」).',
     '- 스크린샷의 #·파일 이름·제목·길이 열 ↔ JSON 185행 한 줄씩 대조, 길이 열은 확대 합성 이미지로 다시 대조.',
     '- **찾은 추출 오류 %d건** — 스크린샷 값으로 정정:' % len(FIX)]
for v, cd, t in FIX:
    o.append('  - %s %s 트랙 %s 「%s」: 입력 %s(%d초) → 스크린샷 **%s(%d초)** · %s' % (v['slug'], cd['label'], t['label'], t['title'], mmss(t['durationFix']['input']), t['durationFix']['input'], t['durationText'], t['duration'], t['durationFix']['note']))
o += ['  - 영향: NEW MIKKE CD 2 합계 55:18(입력) → **53:18**. 입력 README의 「NEW MIKKE CD 2는 판매처 시간과 합계가 다르다」는 이 오류 때문이었고, 정정 뒤 판매처 53分21秒와 3초 차.',
      '- 입력 전체 합계 %d초 → 정정 뒤 %d초(%s).' % (ST['input_sec'], ST['sec'], hms(ST['sec'])), '',
      '## 3. 반영 결과', '',
      '| 항목 | v6.0.2 | v6.0.3 |', '|---|---|---|',
      '| 醒めない CD 1 | 트랙 「12 또는 13」, 곡순 (1)~(12) | **13 Tracks · 51:57** — 01 입장 SE(1:38) · 02 みなと ~ 13 ヒビスクス |',
      '| THIRTY CD 1 | 트랙 「16 또는 17」, 곡순 (1)~(16) | **17 Tracks · 73:13** — 01 입장 SE(1:27) · 02 醒めない ~ 17 夜を駆ける |',
      '| 전체 트랙 | 183~185(SE 미확정) | **185**(곡 183 + SE 2) |',
      '| 트랙별 재생 시간 | 없음 | **185개 전부**(초 정수 저장, MM:SS 표시) |',
      '| CD별 재생 시간 | とげまる 2장만(외부 표기) | **15장 전부**(트랙 시간 합계) + 외부 표기 6건 따로 보존 |',
      '| 분할·곡순 근거 | 공식·판매처·위키(일부 단일 출처) | 정식 발매 실물 음반 확인(원본 CD 직접 추출) — 외부 자료는 대조 근거로 유지 |',
      '| 공연일·공연장 근거 | 공식·운영자·외부 | + 공식 부클릿 확인(운영자) — 값 변화 없음 |', '',
      '## 4. 판본', '',
      '| 작품 | 실물 확인 판 | 같은 CD를 공유하는 판 | DVD판에 대한 판단 |', '|---|---|---|---|']
for v in CDV:
    st = v['cdSet']
    others = [edl(v, e) for e in st['editions'] if e != st['verifiedEdition']]
    o.append('| %s | %s | %s | %s |' % (v['title'], edl(v, st['verifiedEdition']), ' / '.join(others) or '—',
                                       '판 구성 표기로 같은 CD로 봄(실물 대조 안 함) · 패키지 DISC 번호는 옮기지 않음' if others else '—'))
o += ['', '## 5. 이 자료로도 확정하지 않은 것', '',
      '- 실제 CD TOC·프레임 단위 재생 시간(파일 표시 시간은 초 단위) · Blu-ray/DVD 패키지에 인쇄된 DISC 번호 · DVD판의 정확한 분할 위치 · 영상 작품의 실제 편집 순서 · ゲネプロ 음원 녹음일 · 확인되지 않은 영상 특전의 러닝타임 · 입장 SE의 공식 트랙명.']
w(OUT / 'LIVE_CD_OPERATOR_VERIFICATION_REPORT.md', '\n'.join(o))

# ------------------------------------------------------------------ LIVE_CD_DURATION_AUDIT (신규)
du = ['# LIVE_CD_DURATION_AUDIT (v6.0.3, %s)' % DATE, '',
      '재생 시간 = 운영자가 정식 발매 CD를 직접 추출한 파일의 표시 시간(초 단위 정수로 저장, 화면 MM:SS). CD 합계 = 트랙 시간의 합. 영상 본편 러닝타임에는 쓰지 않는다.', '',
      '## 1. CD별', '', '| 작품 | CD | 트랙 | 합계 | 본편 공연곡 | 보너스 | 입장 SE | 외부 표기 | 차이 |', '|---|---|---|---|---|---|---|---|---|']
for v, cd in CDS:
    du.append('| %s | %s | %d | **%s** (%d초) | %s | %s | %s | %s | %s |' % (v['slug'], cd['label'], cd['trackCount'], cd['runtime'], cd['durationTotal'], mmss(cd['durationMain']),
                                                               mmss(cd['durationBonus']) if cd['durationBonus'] else '—', mmss(cd['durationSE']) if cd['durationSE'] else '—',
                                                               cd.get('runtimeExternal') or '—', ('%+d초' % cd['runtimeDiff']) if cd.get('runtimeExternal') else '—'))
du += ['', '## 2. 작품별·전체', '', '| 작품 | CD | 합계 | 본편 공연곡 | 보너스 | 입장 SE |', '|---|---|---|---|---|---|']
for v in CDV:
    st = v['cdSet']
    du.append('| %s | %d | %s | %s | %s | %s |' % (v['slug'], st['count'], st['runtime'], hms(st['durationMain']), hms(st['durationBonus']) if st['durationBonus'] else '—', hms(st['durationSE']) if st['durationSE'] else '—'))
du += ['| **전체** | %d | **%s** (%d초) | %s | %s | %s |' % (ST['cds'], hms(ST['sec']), ST['sec'], hms(ST['main']), hms(ST['bonus_sec']), hms(ST['se_sec'])), '',
       '## 3. 외부 표기와의 차이', '',
       '- 차이가 있는 6장 모두 실물 추출 합계가 2~9초 **짧고**, 차이가 그 CD의 트랙 수보다 작다(とげまる 9트랙 −8 · 10트랙 −9 · 猫ちぐら 11트랙 −2 · 9트랙 −5 · NEW MIKKE 16트랙 −6 · 12트랙 −3).',
       '- 파일마다 초 단위로 표시된 시간을 더하면, 초 미만이 버려지는 만큼(트랙당 1초 미만) 합계가 짧아질 수 있다 — 차이의 크기·방향과 맞는 설명이지만 표시 방식(반올림·내림)은 확인하지 않았다.',
       '- 어느 쪽도 고치지 않았다: 사이트의 CD 재생 시간 = 실물 추출 합계, 외부 표기는 `runtimeExternal`·`runtimeDiff`로 출처와 함께 따로 표시.',
       '- 猫ちぐら·NEW MIKKE 판매처는 시간을 디스크 구분 없이 나열했는데(114分／50分21秒／40分30秒 · 143分／66分59秒／53分21秒) 실물 합계와 순서대로 맞아, 표기 순서로 CD에 대응시켰다(그렇다고 적음).',
       '- NEW MIKKE CD 2: 입력 데이터의 ブービー 4:52는 스크린샷 2:52의 추출 오류 — 정정 뒤 53:18(판매처 53分21秒, −3초).', '',
       '## 4. 트랙별(185)', '', '| 작품 | CD | 번호 | 곡 | 시간 | 초 |', '|---|---|---|---|---|---|']
du += ['| %s | %s | %s | %s | %s%s | %d |' % (v['slug'], cd['id'], t['label'], t['title'], t['durationText'], ' ※정정' if t.get('durationFix') else '', t['duration']) for v, cd, t in TR]
w(OUT / 'LIVE_CD_DURATION_AUDIT.md', '\n'.join(du))

# ------------------------------------------------------------------ LIVE_CD_INTEGRATION_REPORT
ir = ['# LIVE_CD_INTEGRATION_REPORT (v6.0.3, %s)' % DATE, '',
      'v6.0.2에서 만든 LIVE CD 구조(`videos[].cds`, 판별 `editions[].discs`)를 그대로 두고, 운영자 직접 검증 1차 자료로 번호·재생 시간·근거를 보정했다.', '',
      '## 1. 데이터(v6.0.3)', '',
      '- 트랙: `duration`(초 정수) · `durationText`(MM:SS) · SE `independentTrack: true`·`fileTitle`·`titleSource` · 옛 ID `legacyTrackIds` · 옛 앵커 `legacy` · 정정 기록 `durationFix`.',
      '- CD: `numbering` 15장 모두 `confirmed`, `trackCount` 확정, `durationTotal`·`runtime`(합계)·`runtimeBasis`·`durationMain`·`durationBonus`·`durationSE`, 외부 시간 `runtimeExternal`·`runtimeDiff`, `verifiedEdition`(실물 확인 판), `evidence`(실물 근거)·`externalEvidence`(v6.0.2 외부 근거 보존).',
      '- 묶음(`cdSet`): `durationTotal`·`runtime`(H:MM:SS)·분류별 합계·`resolved`(해결 기록)·`verifiedEdition`.',
      '- 공연: LIVE CD 곡이 있는 12건의 `evidence`에 `booklet`(공식 부클릿 확인 — 운영자) 추가 · `bookletVerified`. 날짜·공연장 값은 바뀌지 않음.',
      '- 공연 녹음 %d건·곡 카드 %d장 그대로(SE·재생 시간 추가로 늘어난 기록 없음).' % (ST['perf'], ST['cards']), '',
      '## 2. 화면', '',
      '- CD 탭·머리: 「LIVE CD 1 · 13 Tracks · 51:57」 형식. 절 머리: 「2장 · 25 Tracks · 1:43:43」.',
      '- 트랙 목록 오른쪽에 재생 시간 열(고정폭 숫자, 오른쪽 정렬 — 모바일도 화면 안).',
      '- 근거는 절 단위 한 번: 「정식 발매 실물 음반 확인 — 원본 CD 직접 추출 · 공식 부클릿 확인(운영자 직접 검증)」 + 실물 확인 판. CD마다 짧은 근거 한 줄(외부 대조 출처).',
      '- 재생 시간 줄: 합계 + 「트랙별 표시 시간 합계」 + 외부 표기·차이(있을 때).',
      '- 입장 SE 줄: 「입장 SE」 태그, 연주곡이 아님, 이름 출처·소장 파일 태그.', '',
      '## 3. 내보내기', '',
      '- 파일 이름용 목록(CD별·LIVE CD 전체·세트리스트 전체): 형식 그대로 `01 曲名 [Live at 会場, YYYY／MM／DD]` — 재생 시간을 넣지 않는다. 입장 SE는 `01 SUGINAMI MELODY（入場SE）`(Live at 없음). 醒めない·THIRTY CD 1은 SE 포함 실제 번호(곡은 02부터).',
      '- 새 「재생 시간 포함 복사·TXT」(`SPHILATZ_<slug>_live-cd_duration.txt`): 같은 줄 끝에 탭 + MM:SS, CD 머리에 트랙 수·합계, 끝에 분류별 합계.', '',
      '## 4. 곡 카드', '',
      '- CD 보조 링크: 「같은 녹음 · 初回限定盤 · LIVE CD 1 · Track 02 · 4:36」 — 새 번호·재생 시간. 醒めない·THIRTY CD 1의 28곡 링크를 모두 시험으로 확인. CD 전용 보너스 카드도 재생 시간 표시.', '',
      '## 5. 보존', '',
      '- 페이지 100개·URL·앵커(옛 앵커 포함)·가사·번역·공식 영상·재킷·디자인·글꼴·라이트/다크·모바일·공개/연구 분리. 운영자 제공 스크린샷·JSON·CSV는 연구본 `_private/research_inputs/v603/`에만.']
w(OUT / 'LIVE_CD_INTEGRATION_REPORT.md', '\n'.join(ir))

# ------------------------------------------------------------------ LIVE_CD_UNVERIFIED_CHECKLIST
u = ['# LIVE_CD_UNVERIFIED_CHECKLIST (v6.0.3, %s)' % DATE, '',
     '## A. v6.0.3에서 해결(운영자 직접 검증 1차 자료)', '',
     '| # | 항목 | v6.0.2 | 해결 |', '|---|---|---|---|']
res = [('醒めない CD 1 입장 SE 독립 트랙 여부·트랙 번호', '12 또는 13 — 곡순만', '독립 트랙 01 · 13 Tracks(01~13)'),
       ('THIRTY CD 1 입장 SE 독립 트랙 여부·트랙 번호', '16 또는 17 — 곡순만', '독립 트랙 01 · 17 Tracks(01~17)'),
       ('FESTIVARENA·醒めない·THIRTY CD 분할의 실물 근거', '일본어 위키 + 운영자 특전 번호', '실물 CD 분할 확인'),
       ('猫ちぐら·NEW MIKKE CD 분할의 근거', '판매처 한 곳', '실물 CD 분할 확인'),
       ('CD별 재생 시간(13장 미확인)', 'とげまる 2장만 외부 값', '15장 모두 트랙 합계'),
       ('猫ちぐら·NEW MIKKE 판매처 시간의 디스크 대응', '대응 미명시', '실물 합계와 순서대로 맞음(2~6초 차)'),
       ('트랙별 재생 시간', '없음', '185개'),
       ('LIVE CD 공연일·공연장의 실물 근거', '공식·운영자·외부', '+ 공식 부클릿 확인(운영자)')]
u += ['| %d | %s | %s | %s |' % ((i,) + r) for i, r in enumerate(res, 1)]
u += ['', '## B. 여전히 확인하지 못한 것', '', '| # | 작품 | 항목 | 현재 상태 | 풀 방법 |', '|---|---|---|---|---|']
rows = [
    ('전체', '실제 CD TOC·프레임 단위 재생 시간', '파일 표시 시간(초 단위) 합계 사용 — 외부 표기와 2~9초 차', 'TOC 읽기(EAC 로그 등)'),
    ('醒めない·THIRTY', '입장 SE의 공식 트랙명', '사이트는 일본어 위키 「SUGINAMI MELODY」, 파일 태그는 イントロ·Opening SE', '실물 뒷면·부클릿 트랙 표기'),
    ('전체(DVD판이 있는 7종)', 'DVD판 동봉 CD의 실물 대조', '판 구성 표기로 Blu-ray판과 같은 CD로 봄', 'DVD판 실물'),
    ('2009·FESTIVARENA·醒めない·THIRTY·猫ちぐら·NEW MIKKE·Obihiro', 'Blu-ray·DVD에 인쇄된 물리 DISC 번호', '논리 순서(2009는 운영자 자료 disc-1~4, とげまる는 기사 표기)', '실물 패키지'),
    ('FESTIVARENA', 'デラックスエディション DVD 2장 분할 위치·マル秘定点観測資料映像의 DVD 위치', '통상반 DVD 분할만 확인', '실물'),
    ('Obihiro', 'DVD판 2DVD의 내용 배치', '미확인', '실물'),
    ('Obihiro', '극장판 영상의 실제 편집 순서 ↔ CD 순서', '영상 목록은 CD 순서로 기록', '영상 실물'),
    ('NEW MIKKE', 'ゲネプロ 음원 녹음일', '공식·운영자·부클릿 모두 표기 없음 — 만들지 않음', '공식 발표'),
    ('THIRTY', '특전 다큐멘터리 러닝타임·사진집 쪽수(116/100)', '판매처 표기 대응 미명시·자료마다 다름', '실물'),
    ('とげまる', '초회 Blu-ray 보너스 디스크 매체(DVD/Blu-ray) · 공식 페이지 CD 목록 표기 오류', '충돌 기록', '실물·공식 페이지'),
    ('2009', '통상반 UPBH-1239 = DVD 1장', '운영자 자료 기준', '공식 상품 페이지'),
    ('THIRTY·醒めない·猫ちぐら·NEW MIKKE', '통상반 디스크 장수·구성', '만들지 않음', '판매처·실물'),
]
u += ['| %d | %s | %s | %s | %s |' % ((i,) + r) for i, r in enumerate(rows, 1)]
w(OUT / 'LIVE_CD_UNVERIFIED_CHECKLIST.md', '\n'.join(u))

# ------------------------------------------------------------------ 기존 문서의 v6.0.3 절
section(OUT / 'VIDEO_EDITION_AUDIT.md', '\n'.join([
    '## v6.0.3 — 실물 확인 판', '',
    '운영자 직접 검증 1차 자료(소장 정식 발매 CD 원본 추출)는 Blu-ray판 기준(2009는 DVD판)이다. 판별 실물 확인 판(`cdSet.verifiedEdition`):', ''] +
    ['- %s: %s' % (v['title'], edl(v, v['cdSet']['verifiedEdition'])) for v in CDV] +
    ['', '- DVD판과 Blu-ray판은 판 구성 표기로 같은 LIVE CD를 공유한다고 보고 같은 데이터를 쓴다(DVD판 실물은 대조하지 않음).',
     '- Blu-ray판에서 정한 패키지 DISC 순서를 DVD판에 옮기지 않았다. 패키지 구성(`editions[].discs`)은 v6.0.2 그대로.']))
section(OUT / 'LIVE_TRACK_NUMBER_AUDIT.md', '\n'.join([
    '## v6.0.3 — SE 포함 실제 번호 확정', '',
    '- 15장 모두 디스크마다 01부터 실제 번호 확정. 醒めない·THIRTY CD 1은 입장 SE가 01이고 곡은 02부터(v6.0.2의 괄호 곡순 (1)~(n)을 대체).',
    '- 전체 연속 번호(`seq`)는 곡만 센다(SE 제외) — FESTIVARENA·THIRTY 보너스 「전체 연속 26·27」 그대로.',
    '- 옛 앵커 `cd1-se`·`cd1-oNN`은 새 트랙(`cd1-01`·`cd1-(NN+1)`) 안에 남겼다. 전체 대응표는 `LIVE_CD_DISC_TRACK_AUDIT.md` 4절.']))
section(OUT / 'LIVE_RECORDING_RELATION_REPORT.md', '\n'.join([
    '## v6.0.3', '',
    '- 실물 CD 185트랙 대조 결과 영상과 같은 녹음 177곡·CD 전용 보너스 6곡·입장 SE 2 — v6.0.2 연결 그대로. 공연 녹음 325건, 새로 만든 기록 없음.',
    '- 입장 SE는 실물 CD의 독립 트랙이지만 연주 녹음이 아니므로 공연 녹음으로 만들지 않았다.']))
section(OUT / 'CONCERT_SETLIST_AUDIT.md', '\n'.join([
    '## v6.0.3 — 공식 부클릿 근거', '',
    '- LIVE CD 곡이 있는 공연 12건의 공연일·공연장에 「공식 부클릿 확인(운영자)」 근거를 더했다(값 변화 없음). ゲネプロ 음원은 장소·유형만 해당, 녹음일은 여전히 없음.',
    '- 입장 SE는 공연 곡 수·세트리스트에 넣지 않는다(실물 CD 트랙 수에는 들어감 — 醒めない 25트랙/24곡, THIRTY 28트랙/27곡).']))
section(OUT / 'LIVE_VIDEO_MASTER.md', '\n'.join([
    '## v6.0.3 — LIVE CD 재생 시간', '',
    '| 작품 | CD | 트랙 | 재생 시간 |', '|---|---|---|---|'] +
    ['| %s | %d | %d | %s |' % (v['title'], v['cdSet']['count'], v['cdSet']['trackTotal'], ' + '.join(c['runtime'] for c in v['cds']) + (' = %s' % v['cdSet']['runtime'] if len(v['cds']) > 1 else '')) for v in CDV]))
section(D / 'EDITORIAL_GUIDE.md', '\n'.join([
    '## 운영자 직접 검증 1차 자료 (v6.0.3 — 영구 원칙)',
    '- 운영자가 직접 구매·소장한 **정식 발매 음반·영상물**의 부클릿, 원본 CD 직접 추출 데이터(ODD), 실물 패키지 정보는 **운영자 직접 검증 1차 자료(Primary Source)** 다. 신뢰도가 낮은 보조 자료나 개인 목록으로 다루지 않는다.',
    '- 같은 판본의 물리 디스크 구성·수록 음원 우선순위: ① 정식 발매 실물 CD·공식 부클릿 기반 운영자 직접 검증 ② 공식 홈페이지·음반사 ③ 일본 음반 판매처 ④ 일본어 위키·음악 DB ⑤ 기타 팬사이트·개인 기록. 외부 자료가 달라도 실물에서 확인한 값을 쓴다.',
    '- 트랙 번호·순서·디스크 구분 = 원본 CD 그대로, 재생 시간 = 추출 파일 표시 시간(초 정수 저장, MM:SS 표시), 디스크 재생 시간 = 트랙 시간의 합. 초 단위 표시에 따른 몇 초 오차를 이유로 미확인 처리하지 않는다.',
    '- 확정된 1차 자료를 외부 자료로 다시 조사해 대체하지 않는다. 다른 외부 값(공식·판매처 재생 시간 등)은 지우지 않고 출처와 함께 따로 둔다.',
    '- 판본: 운영자 자료는 그 판(Blu-ray판 등) 기준이다. 다른 판(DVD판)에 같은 CD가 들어 있다는 근거가 있을 때만 데이터를 공유하고, 패키지 DISC 번호·DVD판 구성은 따로 확인 전까지 옮기지 않는다.',
    '- 공개 표기: 「정식 발매 실물 음반 확인」 · 「공식 부클릿 확인」 · 「원본 CD 직접 추출 데이터」 · 「운영자 직접 검증」. 모호한 「운영자 소장 목록」 표기는 쓰지 않는다. 근거는 절 단위로 한 번 적고 트랙마다 반복하지 않는다.',
    '- 연구 문서에는 「운영자가 확인한 것」(실물·TOC·부클릿)과 「Claude가 직접 본 것」(스크린샷·구조화 데이터)을 나눠 적는다. 구조화 데이터와 스크린샷이 다르면 스크린샷 값을 쓰고 정정 기록을 남긴다.',
    '- 1차 자료도 풀지 못하는 것(실제 TOC·프레임 단위 시간, 인쇄된 DISC 번호, DVD판 분할, 영상 편집 순서, 녹음일이 없는 음원 등)은 무리하게 확정하지 않는다.',
    '- 입장 SE: 실물에서 독립 트랙이면 트랙 번호·트랙 수·재생 시간 합계에 넣고, 공연곡 수·공연 녹음·곡 카드에는 넣지 않는다. 공식 공연곡 수와 SE를 포함한 실제 트랙 수를 구분해 적는다. 내보내기 줄은 `01 曲名（入場SE）`(Live at 없음).',
    '- 내보내기: 파일 이름용 목록(`01 曲名 [Live at 会場, YYYY／MM／DD]`)에는 재생 시간을 넣지 않고, 재생 시간 포함 형식을 따로 둔다.']))
section(D / 'PROJECT_STATE.md', '\n'.join([
    '## v6.0.3 요약 (STEP 07.3, %s) — 이 절이 v6.0.2 요약보다 우선한다' % DATE,
    '- **성격**: 운영자 직접 검증 1차 자료(소장 정식 발매 LIVE CD 원본 추출 데이터·공식 부클릿)로 LIVE CD 데이터 최종 보정. 디자인·페이지 100개·URL·앵커·가사 유지.',
    '- **수치**: LIVE CD 8종 · 15장 · **185트랙**(곡 183 = 본편 177 + 보너스 6, 입장 SE 2) · 트랙별 재생 시간 185개 · CD별 합계 15건 · 전체 %s · 공연 녹음 %d건·곡 카드 %d장(변화 없음).' % (hms(ST['sec']), ST['perf'], ST['cards']),
    '- **해결**: 醒めない CD 1 = 13 Tracks(SE 01), THIRTY CD 1 = 17 Tracks(SE 01), 15장 분할·번호 실물 확인, 재생 시간 전부. 입력 데이터 추출 오류 1건(NEW MIKKE CD 2-12 ブービー 4:52 → 스크린샷 2:52) 정정.',
    '- **영구 원칙**: EDITORIAL_GUIDE 「운영자 직접 검증 1차 자료 (v6.0.3)」 — 정식 발매 실물·부클릿 기반 운영자 자료가 같은 판본의 디스크 구성·수록 음원에서 최우선. 앞으로 같은 성격의 자료에도 같은 원칙.',
    '- **남은 확인**: 실제 TOC·프레임 단위 시간, 입장 SE 공식 트랙명, DVD판 실물, 인쇄된 DISC 번호, DVD 분할, 영상 편집 순서, ゲネプロ 녹음일, 특전 영상 러닝타임 — `research/v60/LIVE_CD_UNVERIFIED_CHECKLIST.md`.',
    '- **입력 보관**: 운영자 스크린샷·JSON·CSV·지시서는 연구본 `_private/research_inputs/v603/`(공개본 없음).',
    '- **재생성**: `make_live60.py`(운영자 입력 + `OPERATOR_FIX`) → build/release. 문서 `docs603.py` → `testreport603.py <결과 폴더>`.']))
section(D / 'DESIGN_SYSTEM.md', '\n'.join([
    '## v6.0.3 — LIVE CD 재생 시간',
    '- `.cdlist li`: 3열 그리드(번호 · 곡 · 재생 시간). `.dur` = 고정폭 숫자(tabular-nums), 오른쪽 정렬, 줄바꿈 없음 — 모바일(≤560px)도 같은 3열, 글자만 작게.',
    '- CD 탭·패널 머리 작은 글씨 「13 Tracks · 51:57」, 절 머리 배지 「2장 · 25 Tracks · 1:43:43」(1시간 이상은 H:MM:SS).',
    '- `.cd-evidence`: 절 단위 근거 한 줄(굵은 「근거」 + 회색 본문). `li.is-se`: 입장 SE 줄은 곡명을 회색으로.',
    '- 「재생 시간 포함 복사·TXT」 버튼은 LIVE CD 절 끝, 파일 이름용 목록 버튼과 분리.']))
section(D / 'DISCOGRAPHY_STRUCTURE.md', '\n'.join([
    '## 12. LIVE CD 재생 시간·실물 근거 (v6.0.3)',
    '- 트랙: `duration`(초 정수) · `durationText`(MM:SS) · `durationFix{input, note}`(구조화 입력을 스크린샷 값으로 정정한 경우) · `fileTitle`(소장 파일 표기가 다를 때) · SE `independentTrack`·`titleSource` · `legacyTrackIds`.',
    '- CD: `numbering`(15장 모두 confirmed) · `verifiedEdition` · `durationTotal` · `runtime`(MM:SS) · `runtimeBasis` · `durationMain`·`durationBonus`·`durationSE` · `runtimeExternal`·`runtimeExternalSources`·`runtimeDiff`(초) · `evidence`(실물) · `externalEvidence`(외부 대조).',
    '- `cdSet`: `verifiedEdition` · `durationTotal` · `runtime`(H:MM:SS) · 분류별 합계 · `resolved` · `runtimeExternal`(판매처 나열 표기).',
    '- `evidenceCodes`: physical 정식 발매 실물 음반 확인 · rip 원본 CD 직접 추출 데이터 · booklet 공식 부클릿 확인 · operator 운영자 직접 검증 · official · cross · single · none. 공연 `evidence`에도 booklet.']))
rd = OUT / 'README.md'
section(rd, '\n'.join([
    '## v6.0.3 (STEP 07.3) 문서',
    '- 새 문서: `LIVE_CD_OPERATOR_VERIFICATION_REPORT.md`(운영자 1차 자료의 성격·대조·정정·판본) · `LIVE_CD_DURATION_AUDIT.md`(트랙 185·CD 15·외부 표기 차이)',
    '- 다시 쓴 문서: `LIVE_CD_MASTER` · `LIVE_CD_DISC_TRACK_AUDIT` · `LIVE_CD_SOURCE_INDEX` · `LIVE_CD_INTEGRATION_REPORT` · `LIVE_CD_UNVERIFIED_CHECKLIST`(v6.0.3 기준)',
    '- v6.0.3 절: VIDEO_EDITION_AUDIT · LIVE_TRACK_NUMBER_AUDIT · LIVE_RECORDING_RELATION_REPORT · CONCERT_SETLIST_AUDIT · LIVE_VIDEO_MASTER',
    '- 입력 원본: `_private/research_inputs/v603/`(스크린샷 15·JSON·CSV·README·지시서·대조 기록) · 도구 `tools60/docs603.py`·`testreport603.py` · 시험 결과 `test_results_v603/`']))

# ------------------------------------------------------------------ CHANGELOG
ch = ['# CHANGELOG v6.0.3 — STEP 07.3 (%s)' % DATE, '',
      '운영자 직접 검증 1차 자료(소장 정식 발매 LIVE CD를 ODD로 직접 추출한 데이터·공식 부클릿)로 LIVE CD 데이터를 최종 보정했다. 디자인·페이지 100개·URL·앵커·가사·번역·공식 영상은 그대로다.', '',
      '## 데이터', '',
      '- 醒めない CD 1 = 13 Tracks(01 입장 SE 1:38 · 02 みなと ~ 13 ヒビスクス), THIRTY CD 1 = 17 Tracks(01 입장 SE 1:27 · 02 醒めない ~ 17 夜を駆ける) — 미확정 번호 해제. 전체 185트랙(곡 183 + SE 2).',
      '- 트랙별 재생 시간 185개(초 정수), CD별 합계 15건, 작품·전체 합계(본편 공연곡·보너스·SE 따로). 전체 %s.' % hms(ST['sec']),
      '- 외부 재생 시간(とげまる 40:39·44:26, 猫ちぐら 50:21·40:30, NEW MIKKE 66:59·53:21)은 `runtimeExternal`·차이와 함께 따로 보존.',
      '- 입력 데이터 추출 오류 1건 정정: NEW MIKKE CD 2-12 「ブービー」 4:52 → 스크린샷 2:52(CD 2 합계 53:18).',
      '- 근거 코드 추가: 정식 발매 실물 음반 확인 · 원본 CD 직접 추출 데이터 · 공식 부클릿 확인 · 운영자 직접 검증. LIVE CD 공연 12건에 공식 부클릿 확인 근거(값 변화 없음).',
      '- 옛 ID·앵커 호환: `cd1-se`·`cd1-oNN` → `cd1-01`·`cd1-(NN+1)`(새 트랙 안에 유지).',
      '- 공개 출처 표기: 운영자 자료 이름을 「운영자 직접 검증 — 소장 정식 발매 영상물…」로, v6.0.1 출처 이름의 내부 작업 표기 제거.',
      '- 해결된 확인 필요 항목 정리(SE·번호·재생 시간·분할), 남은 항목 갱신.', '',
      '## 화면·내보내기', '',
      '- CD 머리 「LIVE CD 1 · 13 Tracks · 51:57」, 트랙 목록 오른쪽 재생 시간 열, 절 단위 근거 한 줄, 실물 확인 판 표시, 외부 재생 시간과 차이 표시.',
      '- 파일 이름용 목록은 형식 그대로(재생 시간 없음). 입장 SE 줄 `01 SUGINAMI MELODY（入場SE）`. 새 「재생 시간 포함 복사·TXT」.',
      '- 곡 카드 CD 보조 링크에 새 트랙 번호·재생 시간(예: 「LIVE CD 1 · Track 02 · 4:36」). 카드 수 %d장 그대로.' % ST['cards'], '',
      '## 코드', '',
      '- `make_live60.py`(운영자 입력 읽기·대조·`OPERATOR_FIX`·SE 번호·재생 시간·근거), `tools/live_render.py`, `assets/v5/sphilatz.css`, `tools/test_site.py`(v603 시험, v602 시험 갱신), 문서 `docs603.py`.',
      '- 문서: 새 `LIVE_CD_OPERATOR_VERIFICATION_REPORT.md`·`LIVE_CD_DURATION_AUDIT.md`, LIVE_CD_* 5종 다시 씀, 기존 문서 9종 v6.0.3 절.', '',
      '기존 GitHub 저장소와 Git 이력은 수정하지 않았다.']
w(D / 'CHANGELOG_v6.0.3.md', '\n'.join(ch))
print('docs603', json.dumps(ST, ensure_ascii=False))
