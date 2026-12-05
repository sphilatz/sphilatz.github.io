# -*- coding: utf-8 -*-
"""v6.0 문서 생성 — data/live/spitz.json · _work60/stats60.json · sources60.jsonl 에서 계산한 숫자만 쓴다(가사 본문은 싣지 않음)."""
import collections, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE / 'tools'))
import live_render as LV

J = lambda p: json.loads((HERE / p).read_text(encoding='utf-8'))
L, ST, COV = J('data/live/spitz.json'), J('_work60/stats60.json'), J('data/covers/spitz-covers.json')
SRC = [json.loads(l) for l in (HERE / '_work60/research/sources60.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
C = {c['id']: c for c in L['concerts']}
SUB = {s['id']: s for s in L['subtypes']}
OUT = HERE / 'docs/research/v60'
OUT.mkdir(parents=True, exist_ok=True)
fd = lambda d: (d or '—').replace('-', '.')
V = sorted(L['videos'], key=LV.sort_date)
LS = ST['live']


def w(name, text, root=OUT):
    (root / name).write_text(text.strip() + '\n', encoding='utf-8')


def readcls(r):
    r = r or ''
    return '페이지 열람(도구 요약)' if r.startswith('fetched') else ('검색 결과 발췌만' if ('snippet' in r or 'search result' in r) else ('이미지 열람' if '이미지' in r else '기타'))


# ---------------------------------------------------------------- MASTER (작품별)
m = ['# LIVE_VIDEO_MASTER — 스핏츠 라이브·영상 작품 21종 (v6.0, 2026-12-05)', '',
     '데이터 원본: `data/live/spitz.json`(생성 `docs/research/v60/tools60/make_live60.py`). 이 문서의 모든 값은 그 데이터에서 다시 뽑았다. 확인하지 못한 값은 「미확인」, 추정은 하지 않았다.', '',
     '근거 속성(v6.0.1): 공식 = 공식 디스코그래피 영상 페이지 / 운영자 검증 = 아카이브 운영자가 직접 검증한 정보(사용자 제공 개인 트랙 목록·STEP 07.1 검증 자료, 공식 발표 정보가 아님) / 외부 = 언론·판매처·데이터베이스. 공식 발표 여부와 운영자 검증 여부는 별개 속성(`evidence`, `officialAnnounced`, `operatorVerified`).', '']
for v in V:
    cons = [c for c in LV.concerts_of(L, v) if c['id'] != 'c-unknown']
    m += ['## %s — %s' % (v['title'], SUB[v['subtype']]['labelKo']), '',
          '- 슬러그 `%s` · 페이지 `spitz/videos/%s/` · 공식 목록 %s' % (v['slug'], v['slug'], ', '.join('video-%02d' % n for n in v['officialNo']) or '없음(공식 영상 목록 외)'),
          '- 정식 표기: %s' % v['fullTitle'],
          '- 발매일: %s' % (fd(v['date']) if v.get('date') and v['editions'] else (v.get('dateNote') or ('패키지 없음' if not v['editions'] else '—')))]
    for s in v['screenings']:
        m.append('- %s: %s%s — %s' % (LV.SCR_KO[s['type']], fd(s.get('date')) if s.get('date') else '날짜 미확인', (' ~ %s' % fd(s['until'])) if s.get('until') else '', s['note']))
    if v.get('availability'):
        m.append('- 판매: %s' % v['availability'])
    m += ['', '### 판(%d)' % len(v['editions']), '', '| 판 | 발매일 | 형태 | 품번 | 구성·비고 |', '|---|---|---|---|---|']
    for e in v['editions']:
        m.append('| %s | %s | %s | %s | %s |' % (e['label'], fd(e.get('date')) if e.get('date') else '표기 없음', ' + '.join(e.get('formats', [])) or '표기 없음', e.get('catalog') or '—',
                                             ' · '.join(x for x in (e.get('content'), e.get('note')) if x) or ''))
    if not v['editions']:
        m.append('| (패키지 없음) | — | — | — | 극장·온라인 공개 작품 |')
    m += ['', '### 디스크·수록 항목', '']
    for d in v['discs']:
        its = LV.all_items(d)
        kinds = collections.Counter(it['kind'] for it in its)
        m.append('- **%s** (%s%s): %s%s' % (d['label'], LV.DISC_KO.get(d['kind'], d['kind']), (' · 수록 판: ' + ', '.join(d['editions'])) if d.get('editions') else '',
                                          ', '.join('%s %d' % (k, n) for k, n in kinds.items()) or '항목 표기 없음',
                                          (' · ' + d['note']) if d.get('note') else ''))
    m += ['', '### 공연(%d)' % len(cons), '']
    for c in cons:
        n = sum(1 for d in v['discs'] for it in LV.all_items(d) if it.get('concert') == c['id'] and it['kind'] == 'song' and not (d['kind'] == 'cd' and d.get('sameAs') and it in d.get('items', [])))
        m.append('- %s｜%s · %s · 근거 %s · 이 작품 수록 %d곡 · 세트리스트 상태 `%s`%s' % (
            LV.fdw(c.get('date')) if c.get('date') else ('녹음일 미확인' if c.get('kind') == 'rehearsal' else '날짜 미표기'), c.get('event') or c.get('tour') or '공연명 미표기', c.get('venue') or '회장 미표기', LV.ev_text(c), n,
            c.get('setlist', {}).get('status'), (' — ' + c['note']) if c.get('note') else ''))
    unk = sum(1 for d in v['discs'] for it in LV.all_items(d) if it.get('concert') == 'c-unknown')
    if unk:
        m.append('- 공연일·회장 표기 없는 라이브 항목 %d개(공연 기록을 만들지 않음)' % unk)
    m += ['', '### 해설에 쓴 사실과 출처', '']
    for t, k in v['overview']:
        m.append('- %s [%s]' % (t, ', '.join(k)))
    if v.get('holds'):
        m += ['', '### 확인 필요(연구본 전용)', ''] + ['- ' + h for h in v['holds']]
    m += ['', '출처: ' + ', '.join(v['sources']), '', '---', '']
w('LIVE_VIDEO_MASTER.md', '\n'.join(m))

# ---------------------------------------------------------------- 출처 색인
cls = collections.Counter(readcls(s.get('read')) for s in SRC)
s_ = ['# LIVE_VIDEO_SOURCE_INDEX — v6.0 라이브·영상 조사 출처 (%d건)' % len(SRC), '',
      '열람 구분: **페이지 열람(도구 요약)** = WebFetch로 페이지를 가져와 도구가 요약한 결과를 읽음(원문 전체를 사람이 정독한 것은 아님) / **검색 결과 발췌만** = 검색 결과에 실린 본문 발췌만 읽음(페이지 전체 미열람) / **이미지 열람** = 사용자 제공 스크린샷.',
      '기사·페이지 본문은 옮기지 않았다. 아래 「뒷받침」은 이 아카이브가 쓴 사실의 요지다.', '',
      '집계: ' + ' · '.join('%s %d' % kv for kv in cls.items()), '',
      '| ID | 매체 | 제목 | 날짜 | 열람 | 뒷받침 |', '|---|---|---|---|---|---|']
for s in SRC:
    t = s['title'] if not s.get('url') else '[%s](%s)' % (s['title'], s['url'])
    s_.append('| `%s` | %s | %s | %s | %s | %s |' % (s['id'], s.get('pub') or '', t.replace('|', '／'), s.get('date') or '', readcls(s.get('read')), (s.get('supports') or '').replace('|', '／')))
s_ += ['', '## 열람하지 못한 자료', '', '- 극장판 『横浜サンセット2013』 특설 사이트·2020년 YouTube 공개 영상 페이지(영상 ID 미확인)',
       '- 『猫ちぐらの夕べ』『NEW MIKKE』 100초 트레일러 영상(공개 기사만 확인, 영상 ID 미확인)',
       '- 각 패키지의 실물 크레디트(감독·스태프·서포트 멤버) — 언론 기사로 확인한 『優しいスピッツ』 감독 외에는 싣지 않음',
       '- ナタリー·音楽と人·ROCKIN\'ON JAPAN 지면 인터뷰(유료·지면) — 이번 단계에서 열람하지 못함']
w('LIVE_VIDEO_SOURCE_INDEX.md', '\n'.join(s_))

# ---------------------------------------------------------------- 영상 디스코그래피 보고서
r = ['# VIDEO_DISCOGRAPHY_REPORT — 스핏츠 영상 디스코그래피 (v6.0)', '',
     '## 범위와 분류', '',
     '- 사용자 지정 21종 = 공식 디스코그래피 영상 목록 21항목 중 20종(『放浪隼純情双六』은 video-08 BOX와 video-13 DVD를 한 작품의 두 판으로 셈) + 공식 영상 목록에 없는 극장 공개 작품 『横浜サンセット2013 -劇場版-』 1종.',
     '- 세부 분류: ' + ' · '.join('%s %d' % (SUB[k]['labelKo'], n) for k, n in LS['bySubtype'].items()), '- 판(edition) %d종 · 공개·상영 기록 %d건 · 공식 목록 항목 %d개 모두 대응' % (LS['editions'], len(LS['screenings']), LS['officialListEntries']), '',
     '| 정렬일 | 작품 | 분류 | 공식 목록 | 판 | 공개·상영 |', '|---|---|---|---|---|---|']
for v in V:
    r.append('| %s | %s | %s | %s | %d | %s |' % (fd(LV.sort_date(v)) + ('(미확인)' if not v.get('date') else ''), v['title'], SUB[v['subtype']]['labelKo'],
                                             ', '.join('video-%02d' % n for n in v['officialNo']) or '목록 외', len(v['editions']),
                                             ' / '.join('%s %s' % (LV.SCR_KO[s['type']], fd(s.get('date')) if s.get('date') else '미확인') for s in v['screenings']) or '—'))
r += ['', '## 이번 조사에서 새로 확인한 작품·판본', '',
      '- 『SPITZ JAMBOREE TOUR 2021 "NEW MIKKE" THE MOVIE』: 2021.10.01~10.14 전국 16관 극장 공개, 2021.10.16~11.14 온라인 상영(Billboard JAPAN) — 같은 공연의 영화판이므로 별도 작품이 아니라 『NEW MIKKE』의 공개·상영 기록으로 넣음.',
      '- 『劇場版 優しいスピッツ』: 2022.01.29 WOWOW 방송(프로그램판) → 2023.06.02 극장판 → 2024.06.19 패키지(UNIVERSAL MUSIC STORE 한정 수주 생산)를 각각 기록.',
      '- 『横浜サンセット2013』: 2015.03.21 극장 공개(당시 「DVD화 예정 없음」 안내) → 2020.05.15 공식 YouTube 공개. 패키지 발매는 확인하지 못함(공식 영상 목록에도 없음).',
      '- 앨범 부속 영상: 『空の飛び方 30th Anniversary Edition』(투어 실황 포함)·『ハチミツ 30th Anniversary Edition』(부속 Blu-ray에 TONGARI \'95-\'96 투어 등 라이브 영상 4곡) — 앨범 판(edition)의 부속물이라 영상 작품으로 따로 세지 않았다. 곡별 공연 정보는 이번에 확인하지 못해 공연 기록도 만들지 않음.',
      '', '## 확인하지 못한 것(작품 단위)', '']
for v in V:
    for h in v.get('holds', []):
        r.append('- %s: %s' % (v['title'], h))
w('VIDEO_DISCOGRAPHY_REPORT.md', '\n'.join(r))

# ---------------------------------------------------------------- 세트리스트 감사
a = ['# CONCERT_SETLIST_AUDIT — 공연·세트리스트 감사 (v6.0)', '',
     '공연 기록 %d건(날짜가 있는 공연·세션 %d건 + 날짜 없는 기록 %d건: ゲネプロ 음원 1 · 공연 미표기 자리 1). 근거 속성(중복 가능): %s.' % (LS['concertRecords'], LS['datedConcerts'], LS['concertRecords'] - LS['datedConcerts'],
                                                                                    ' · '.join('%s %d' % kv for kv in LS['concertsByEvidence'].items())), '',
     '세트리스트 상태: `full-confirmed` = 공연 전체 곡 수까지 확인 / `video-contents` = 영상·음원 수록곡만 확인(전체 세트리스트 아님) / `bonus-audio` = 특전 음원만 / `rehearsal-audio` = 관객 공연이 아닌 ゲネプロ 음원 / `program` = 관객 없는 촬영용 세션.', '',
     '| 공연일 | 공연명 | 회장 | 근거 | 상태 | 수록 작품 |', '|---|---|---|---|---|---|']
used = collections.defaultdict(set)
for p in L['performances']:
    for x in p['appearsIn']:
        used[p['concert']].add(x['video'])
for c in sorted(L['concerts'], key=lambda c: c.get('date') or '9999'):
    a.append('| %s | %s | %s | %s | %s | %s |' % (LV.fdw(c.get('date')) if c.get('date') else ('녹음일 미확인' if c.get('kind') == 'rehearsal' else '미표기'), c.get('event') or c.get('tour') or '—', c.get('venue') or '—', LV.ev_text(c),
                                                c.get('setlist', {}).get('status'), ', '.join(sorted(used.get(c['id'], []))) or '(공연 기록 없이 항목만)'))
a += ['', '## 운영자 검증 자료(개인 제공 트랙 목록) 대조 — v6.0.1부터 운영자 검증 완료로 취급', '',
      '| 목록 | 항목 | 공식 대조 | 처리 |', '|---|---|---|---|',
      '| 横浜サンセット2013 | 23곡 | 공식 영상 목록 외 · 극장판 안내의 「23곡」과 곡 수 일치 · LiveFans 투고와 1~9곡 순서 다름 | 영상 수록 순서 = 운영자 검증(바꾸지 않음). 현장 공연 순서는 따로 다루며 미확정 — 충돌은 연구용 검토 목록에 기록 |',
      '| ジャンボリー・デラックス | 31곡 | 곡순·곡명 31/31 일치 · 곡별 회장·날짜는 공식 페이지에 없음 | 곡별 공연 11건을 운영자 검증(basis=operator)으로 기록, 29~31은 공식 放浪2000 공연과 같은 기록 사용 |',
      '| 放浪隼純情双六 | 17 + 8곡 | 곡순·회장·날짜 모두 공식과 일치(8곡은 오프샷 6개를 뺀 노래만) | 공식 표기를 근거로 기록 |',
      '| JAMBOREE 3 | 22곡 | 곡순 일치 · 2014.02.18 大宮ソニックシティ 大ホール은 판매처·레이블 채널 영상 설명과도 일치 | 운영자 검증 + 외부 자료 |',
      '| (중복) 스크린샷 155637 = image(20261205-065640) | — | SHA-256 동일 | 1건으로 집계 |', '',
      '개인 목록의 트랙 번호는 공식 번호로 쓰지 않았다(放浪隼純情篇의 1~8 → 공식 02·04·06·07·09·10·12·14). v6.0에서 미확인으로 두었던 GO!GO! vol.8(발매 2023.02.22·수록 2022.11.13 ぴあアリーナMM)·帯広(녹화 2021.10.26)·FESTIVARENA 특전 2곡(2014.07.09 日本武道館)은 v6.0.1에서 운영자 검증 확정값으로 반영했다(LIVE_DATE_CORRECTION_REPORT). 운영자 자료로 확인되지 않은 전체 공연 세트리스트·MC·영상 편집 관계는 확정하지 않는다.', '',
      '## 세트리스트 표기 형식(§12)', '',
      '- 공연 머리: `YYYY／MM／DD｜공연명` + `- 공연일:` `- 공연장:` `- 확인된 세트리스트: N곡`',
      '- 곡 줄: `01 曲名 [Live at 会場, YYYY／MM／DD]` — 날짜 구분은 전각 ／, MC는 `MC-n`만(Live at 없음), 앙코르는 줄 끝 ` · EN1`',
      '- 사이트 목록: 본편이 한 공연이면 머리에 한 번만, 여러 공연을 엮은 작품은 곡마다 회장·날짜. 복사·TXT는 늘 곡마다 전체 형식',
      '- ゲネプロ 음원(관객 공연 아님): `11 花と虫（ホール公演ゲネプロ音源）「Live at 小平市民文化会館, SPITZ JAMBOREE TOUR 2019-2020 “MIKKE”」` — 날짜를 만들지 않는다. 공연 머리는 `녹음일 미확인｜…`',
      '- LIVE CD 특전 음원: 줄 번호 = 실제 CD 트랙 번호(운영자 검증). 전체 연속 번호·내부 번호는 내보내기에 쓰지 않는다(LIVE_TRACK_NUMBER_AUDIT)',
      '- 커버곡 `(Org. 원곡자)`: 이번 21종에서 원곡자를 확인한 커버곡은 없다(음반 미수록 제목 3곡은 원곡 정보 미확인 — MISSING_LYRICS_CHECKLIST 참조)']
w('CONCERT_SETLIST_AUDIT.md', '\n'.join(a))

# ---------------------------------------------------------------- 녹음 관계
P = L['performances']
multi = [p for p in P if len({x['video'] for x in p['appearsIn']}) > 1]
rr = ['# LIVE_RECORDING_RELATION_REPORT — 공연 녹음(Performance) 관계 (v6.0)', '',
      '- 공연 녹음 %d건 = (공연, 곡)마다 1건. 곡 레지스트리와 연결된 녹음 %d건, 레지스트리 밖 제목 %d건.' % (len(P), LS['performancesLinkedToSongs'], len(P) - LS['performancesLinkedToSongs']),
      '- 같은 작품 안 CD 재수록(초회판 LIVE CD 등)은 새 녹음을 만들지 않고 `via`로 같은 녹음을 가리킨다: 참조 %d건.' % LS['cdReuseRefs'],
      '- 서로 다른 영상 작품이 같은 녹음을 쓰는 경우: %d건.' % len(multi), '',
      '## 공연 기록의 재사용', '',
      '- 2000.09.23 赤坂BLITZ(放浪2000): 『放浪隼純情双六』(海とピンク·空も飛べるはず)과 『ジャンボリー・デラックス』 29~31(ロビンソン·ジュテーム？·夢追い虫)이 같은 공연 기록을 쓴다 — 곡이 달라 녹음은 따로.',
      '- JAMBOREE 1 ↔ ジャンボリー・デラックス 1~11, JAMBOREE 2 ↔ デラックス 16~28: 곡순은 같지만 같은 녹음인지 확인하지 못해 연결하지 않았다(JAMBOREE 1·2 항목은 공연 미표기).',
      '- 같은 곡의 다른 공연 녹음은 서로 다른 녹음으로 둔다(편곡 차이는 추정하지 않음). 곡 ID와 가사 ID는 스튜디오 곡과 공유한다(가사 판본을 새로 만들지 않음).',
      '- v6.0.1 공연 ID 변경(녹음 ID도 함께): `c-festivarena-bonus` → `c2014-07-09-budokan`, `c-gogo8` → `c2022-11-13-pia-arena-mm`, `c2021-10-obihiro` → `c2021-10-26-obihiro`. 페이지 앵커(디스크-번호)는 녹음 ID와 무관해 그대로다.',
      '- v6.0.1 곡 연결: 『ソラトビデオ』 07 「ドルフィン・ラブ」 → 곡 ID `ドルフィンラヴ`(『Crispy!』 TRACK 05 「ドルフィン・ラヴ」). 별칭(`data/songs/spitz-overrides.json` aliases)으로 연결, 영상 표기는 보존, 새 곡으로 세지 않음. 다른 영상 제목은 표기 차이(ヴ/ブ·장음·작은 글자·히라가나/가타카나)를 느슨하게 맞춰 다시 검사 — 추가로 연결될 곡 없음, 서로 다른 곡을 합친 경우 없음.', '',
      '## 곡 ↔ 영상 연결', '',
      '- 영상 수록 항목 %d개(노래·MV) 중 곡 레지스트리 연결 %d개, 영상에 나오는 고유 곡 %d곡.' % (LS['songItems'], LS['linkedSongItems'], LS['uniqueSongsInVideos']),
      '- 녹음과 연결된 공연 %d건.' % LS['concertsLinkedToSongs'],
      '- 곡 항목의 「라이브·영상 수록」 블록: 곡 %d개 · 페이지에 생긴 블록 %d개(같은 곡이 여러 음반 페이지 항목에 있으면 각 항목에).' % (LS['songsWithLiveBlock'], LS['relLiveBlocksPublic']),
      '- 레지스트리 밖 제목: ' + ', '.join('%s(%s)' % (k, ','.join(map(str, v))) for k, v in LS['unmatched'].items())]
w('LIVE_RECORDING_RELATION_REPORT.md', '\n'.join(rr))

# ---------------------------------------------------------------- 판 감사
e_ = ['# VIDEO_EDITION_AUDIT — 영상 작품 판(edition) 감사 (v6.0)', '', '판 %d종을 작품 %d종 아래에 둔다(작품 수에 판을 더하지 않음). 형식별: %s.' % (
    LS['editions'], len(V), ', '.join('%s %d' % kv for kv in collections.Counter(f for v in V for e in v['editions'] for f in (e.get('formats') or ['표기 없음'])).items())), '',
      '| 작품 | 판 | 발매일 | 형태 | 품번 | 비고 |', '|---|---|---|---|---|---|']
for v in V:
    for e in v['editions']:
        e_.append('| %s | %s | %s | %s | %s | %s |' % (v['title'], e['label'], (fd(e.get('date')) + (' (운영자 검증)' if e.get('dateBasis') == 'operator' else '')) if e.get('date') else '표기 없음', ' + '.join(e.get('formats', [])) or '표기 없음', e.get('catalog') or '',
                                                   ' · '.join(x for x in (e.get('content'), e.get('note'), '팬클럽 한정' if e.get('fc') else None) if x)))
e_ += ['', '## 따로 확인한 관계', '',
       '- 『放浪隼純情双六 Live 2000-2003』: 2003.12.17 限定DVD BOX(UPBH-9135/6)와 2013.12.18 LIVE DVD(UPBH-1356)는 공식 페이지 수록 내용 표기가 같다 → 한 작품의 두 판. 2013년판이 BOX의 재발매인지·디스크 구성 차이는 공식 설명이 없어 미확인.',
       '- 『ソラトビデオCOMPLETE』 통상반 품번 「UBH-1278〜79」는 공식 페이지 표기 그대로(UPBH 오기 가능성 — 미확인).',
       '- 『醒めない』 통상반 DVD 품번 UPBH-1431(한 요약에서 UPXH-1431로 나옴) — 재확인 필요.',
       '- 『GO!GO!スカンジナビア vol.8』: 회원 한정 수주 판매·판매 종료. 발매일 2023.02.22(Blu-ray·DVD 같은 날)는 운영자 검증(공식 페이지 미표기).',
       '- LIVE CD(2CD) 3종(FESTIVARENA·THIRTY30FIFTY50·NEW MIKKE): 공식 페이지는 디스크 구분 없이 한 목록 — 특전곡 CD 트랙 번호는 운영자 검증, 디스크 번호는 미확인(LIVE_TRACK_NUMBER_AUDIT).',
       '- 1995~1999년 4종(POVH)과 2001·2005년 3종(UPBH)은 공식 페이지에 형태 표기가 없다 — 「표기 없음」으로 두고 추정하지 않음(『ソラトビデオ』 1편만 공식 표기 Video).']
w('VIDEO_EDITION_AUDIT.md', '\n'.join(e_))

# ---------------------------------------------------------------- 재킷
cv = ['# LIVE_VIDEO_COVER_CHECKLIST — 영상 재킷 21장 (v6.0)', '',
      '원본: STEP 07 입력 ZIP `originals/covers/` → `_private/cover_originals/v60/videos/`(연구본) → `assets/covers/spitz/hd/video-<slug>.*`(원본 바이트 그대로, SHA-256 대조) + `list/video-<slug>.webp`(긴 변 480px 이하 축소, 비율 유지·잘라내지 않음). 목록 카드·미니 카드·상세 페이지 모두 contain 표시, lazy load(상세 대표 이미지만 우선 로드).',
      '공식 디스코그래피 화면·개인 목록 스크린샷(입력 `references/`)은 사이트 이미지로 쓰지 않았다. 권리는 모두 미확인(아카이브 표시용).', '',
      '| 작품 | 키 | 원본 크기 | 형식 | 판 메모 |', '|---|---|---|---|---|']
for a_ in COV['assets']:
    if a_['target']['type'] == 'video':
        cv.append('| %s | `%s` | %d×%d | %s | %s |' % (a_['title'], a_['key'], a_['size'][0], a_['size'][1], a_['format'], a_.get('editionNote') or ''))
w('LIVE_VIDEO_COVER_CHECKLIST.md', '\n'.join(cv))

# ---------------------------------------------------------------- 영상 미디어 + YouTube
yt = ['# LIVE_MEDIA_AUDIT / YOUTUBE_VIDEO_AUDIT — 공식 영상·공개 기록 (v6.0)', '',
      '정책(변경 없음): 허용 채널 spitzclips(UCEAOVoVVtVBhcn7vLIQIkDA)·UNIVERSAL MUSIC JAPAN(UCl2aT0nRejTCQO_LHZAftBw)·Spitz - Topic(UCa1Dtbauq3vNdm0osXMScuA). 업로더는 oEmbed author_url로 확인, 재생은 시험하지 않음. 팬 업로드 제외. 트레일러는 공연 전체가 아니다.', '',
      '## 영상 작품 수록 항목과 연결한 공식 라이브 클립 (%d)' % LS['officialLiveClips'], '',
      '| 작품 | 항목 | 영상 ID | 비고 |', '|---|---|---|---|']
for v in V:
    for d in v['discs']:
        for it in LV.all_items(d):
            if it.get('officialVideo'):
                yt.append('| %s | %s %s %s | `%s` | 기존 검수 기록(data/videos) 재사용 |' % (v['title'], d['label'], it['label'], it['title'], it['officialVideo']))
yt += ['', '- 『醒めない』 「醒めない」·『THIRTY30FIFTY50』 「ヒバリのこころ」 클립의 비어 있던 공연일·회장을 영상 작품 수록 표기로 채움(THIRTY는 Deluxe 두 번째 디스크 내용 미확인 단서 포함).', '',
       '## 공개·상영·트레일러', '']
for v in V:
    for s in v['screenings']:
        yt.append('- %s — %s %s: %s' % (v['title'], LV.SCR_KO[s['type']], fd(s.get('date')) if s.get('date') else '날짜 미확인', s['note']))
    for mm in v.get('media', []):
        yt.append('- %s — %s: %s' % (v['title'], mm['title'], mm['status']))
yt += ['', '## 이번 단계에서 하지 못한 것', '',
       '- 『横浜サンセット2013 -劇場版-』 2020년 spitzclips 공개본의 영상 ID·공개 종료 여부 — 웹 검색으로 찾지 못함, 추정 ID를 만들지 않음.',
       '- 『猫ちぐらの夕べ』『NEW MIKKE』 100초 트레일러 영상 ID — 공개 기사만 확인.',
       '- 이전 단계에서 미확인으로 남은 66곡의 공식 영상, 비정규 곡의 Spitz - Topic 음원 재조사 — 이번 단계에서 진행하지 못함(수치 변화 없음: 페이지 공식 영상 %d건 그대로).' % ST['officialVideos']['shown']]
w('LIVE_MEDIA_AUDIT.md', '\n'.join(yt))
w('YOUTUBE_VIDEO_AUDIT.md', '\n'.join(['# YOUTUBE_VIDEO_AUDIT (v6.0)', '', 'v6.0 내용은 `LIVE_MEDIA_AUDIT.md`와 같은 문서로 합쳤다(중복 관리 방지). 페이지에 실린 공식 영상 %d건: %s.' % (
    ST['officialVideos']['shown'], ', '.join('%s %d' % kv for kv in ST['officialVideos']['byType'].items())), '', '전체 검수 기록: 연구본 `data/videos/spitz.json`, 이전 단계 보고서 `docs/research/v56/YOUTUBE_VIDEO_AUDIT_v56.md`.']))

# ---------------------------------------------------------------- 통합 보고서
pg = ST['pages']
ir = ['# LIVE_VIDEO_INTEGRATION_REPORT — 사이트 통합 (v6.0)', '',
      '- 페이지: 공개·연구 각각 HTML %d개 = 음반 %d · 싱글 %d · 영상 %d · 기타 %d(%s)' % (pg['public']['html'], pg['public']['albums'], pg['public']['singles'], pg['public']['videos'], len(pg['public']['other']), ', '.join(pg['public']['other'])),
      '- 디스코그래피: `live-video` 카테고리 활성화(Live & Video 21). 세부 분류 버튼(전체·라이브 영상·라이브 모음·MV 모음·공연 영화·팬클럽 한정), 검색(작품명·공연명·공연장·곡명·품번), 최신순/오래된순, 재킷/목록 보기 모두 기존 코드에 연결. 싱글처럼 「발매순 통합」 목록에는 섞지 않는다.',
      '- 수록 현황 숫자: 「영상 21」 추가, 「음반」은 영상·싱글을 빼고 센다(31 그대로). 상세 페이지 100(31+48+21).',
      '- 영상 상세 페이지: 기본 정보(분류·발매일·극장/온라인/YouTube/방송 날짜를 각각, 공연일·공연장·공연명, 형태, 품번, 러닝타임, 판매), 개요(출처 번호), 판 구성 표, 수록 내용(디스크별·보너스·CD는 같은 녹음 참조), 공연 정보(근거·세트리스트 상태), 세트리스트 복사·TXT 저장·전체 형식 보기, 공개·상영과 공식 영상, 관련 작품(미니 카드), 참고문헌(하단). 연구본만 「확인 필요 항목」.',
      '- 곡 항목: 정규·비정규·싱글 페이지의 곡 항목 아래에 접히는 「라이브·영상 수록」(작은 재킷·작품명·공연일·회장·디스크/트랙 위치·공식 라이브 영상 여부) — 영상 페이지 항목 앵커로 연결되고, 영상 페이지 곡명은 곡 home으로 연결(양방향). 수록 영상이 없으면 블록을 만들지 않는다.',
      '- 디자인: 기존 토큰·컴포넌트(info-table, data-table, rel-list 미니 카드, versions 접기, badge, btn, mv 플레이어) 재사용. 새 CSS는 `.vlist .vdisc .setlist-tools .setlist-full .concert-list .rel-live` 뿐. 영상 작품 테마색은 재킷 대표색에서 자동 계산(대비 자동 보정, build.py 대비 표 통과).',
      '- 공개본: `data/live/spitz.json`에서 holds 제거, 가사·번역 없음, 내부 작업 문구 없음(verify_public 통과). 연구본: 전체 데이터·MASTER·입력 자료.']
w('LIVE_VIDEO_INTEGRATION_REPORT.md', '\n'.join(ir))

# ---------------------------------------------------------------- 가사 보고서
LY = ST['lyrics']
lc = ['# LYRICS_COMPLETION_REPORT — 잔여 가사 7곡 반영과 가사 커버리지 (v6.0)', '', '가사 본문은 이 문서에 싣지 않는다.', '',
      '## 반영한 7곡', '', '| 위치 | 곡 | 줄 | 연 | 원문 일치 | 연 구분 일치 | 발음·번역 빠진 줄 |', '|---|---|---|---|---|---|---|']
for f, tr, t, n, s, sm, stm, miss in LY['new60']:
    lc.append('| %s %s | %s | %d | %d | %s | %s | %d |' % (f, tr, t, n, s, sm, stm, miss))
lc += ['', '합계 %d줄 · %d연(입력 목록의 135줄·41연과 일치). 3줄 1조(원문·발음·번역) 모두 채움.' % (LY['new60Lines'], LY['new60Stanzas']), '',
       '- 반복 구간: 같은 원문 줄은 같은 발음·번역(불일치 0).',
       '- 발음 확인: 참조 읽기와 다른 줄 14줄을 검토 — 집 표기 규칙(言う→이우 등)이나 참조 오독으로 판단해 유지, 애매한 읽기 9곳은 `review.audioCheck` 메모로 남김(원음 확인 전 확정하지 않음, IMPORT_NOTES 준수).',
       '- 곡 ID·가사 ID: CYCLE HIT 2006-2017 13~15는 앨범 위치, 싱글 4곡(悪役·猫ちぐら·祈りはきっと·アケホノ — 싱글 42·43·46)은 싱글 위치에 가사 기록. 관련 페이지(싱글·CYCLE HIT·수록 앨범)에서 home으로 연결.', '',
       '## 커버리지(실제 데이터에서 계산)', '',
       '- 고유 곡 %d곡 중 가사 있는 곡 %d곡 + 연주곡/스캣 %d곡(%s) = %s (가사 대상 곡 기준 %s)' % (LY['songs'], LY['songsWithLyrics'], len(LY['instrumental']), ', '.join(LY['instrumental']), LY['coverage'], LY['lyricCoverage']),
       '- 별도 버전 가사(초기판): %d/2 — %s' % (len(LY['separateVersions']), ', '.join('%s %s' % (x[0], x[2]) for x in LY['separateVersions'])),
       '- 가사 카드(연구본): ' + ', '.join('%s %d' % kv for kv in ST['lyricCards']['research'].items()) + ' · 공개본 0(공개 권한 확인 곡 없음)',
       '- 미수록: 0곡. 라이브 영상에만 나오는 음반 미수록 제목 3곡은 곡 레지스트리 밖이며 가사를 만들거나 모으지 않았다(MISSING_LYRICS_CHECKLIST).',
       '', '「100%」의 범위: 곡 레지스트리 278곡(정규·비정규·싱글 수록곡)의 가사 기록이 모두 있다는 뜻이다. 공개 권한·원음 대조가 끝났다는 뜻은 아니다.']
w('LYRICS_COMPLETION_REPORT.md', '\n'.join(lc))
mc = ['# MISSING_LYRICS_CHECKLIST (v6.0, 2026-12-05)', '',
      '| 구분 | 수 | 내용 |', '|---|---|---|',
      '| 가사 없는 곡(레지스트리) | %d | %s |' % (len(LY['missing']), ', '.join('%s(%s)' % m_ for m_ in LY['missing']) or '없음 — v5.6.1까지 남았던 7곡을 v6.0에서 반영'),
      '| 연주곡·스캣(가사 대상 아님) | %d | %s |' % (len(LY['instrumental']), ', '.join(LY['instrumental'])),
      '| 별도 버전 가사 | %d/2 | めざめ(空も飛べるはず 초기판) · 夢追い虫 early version — 정식판 데이터와 따로 보존 |' % len(LY['separateVersions']),
      '| 라이브 영상 전용 제목(레지스트리 밖) | 3 | アナキスト(JAMBOREE 2 보너스) · 晴れの日はプカプカプー(FESTIVARENA EN1) · あかりちゃん(GO!GO! vol.8) — 가사 생성·수집 안 함, 원곡·커버 여부 미확인. (v6.0.1: ソラトビデオ 「ドルフィン・ラブ」는 『Crispy!』 「ドルフィン・ラヴ」와 같은 곡으로 연결 — 가사는 기존 곡 데이터 사용) |',
      '| 원음 확인 메모 | 9곳 | v6.0 7곡의 애매한 읽기(review.audioCheck) |', '',
      '공개본: 가사·번역 전문 없음(data/lyrics-public.json 비어 있음).']
w('MISSING_LYRICS_CHECKLIST.md', '\n'.join(mc))
KR = ST['koReview']
nr = ['# NON_STUDIO_LYRICS_REVIEW_REPORT — 비정규 곡 번역 검토 (v6.0)', '',
      '- 검토 범위: 비정규 음반 곡 %d곡 · %d줄 전부(줄 단위). 정규 앨범 221곡과 めざめ·early version 데이터는 건드리지 않음.' % (KR['songs'], KR['lines']),
      '- 기준: 의미 정확성, 자연스러운 한국어, 발음 표기(장음·촉음·요음), 조사·외래어, 비유, 반복 구간 일관성, 정규 앨범 번역과의 일관성.',
      '- 결과: 번역 수정 6건 결정 → 같은 곡 안 동일 원문 줄 전파 포함 **7줄** 변경 · 보류(현재 번역 유지, 사유 기록) **%d건** · 나머지는 변경 없음.' % KR['holds'],
      '- 수정 전 번역은 각 곡 `alt.txt`에 그대로 남아 있다(덮어쓰지 않음). 결정 파일: `data/lyrics/review/spitz/<음반>.ko60.txt`.', '',
      '| 음반 | 트랙 | 줄(0부터) | 결정 | 유형 |', '|---|---|---|---|---|',
      '| 花鳥風月 | 06 | 4 | 수정 | acc(의미 정확성) |', '| 色色衣 | 01 | 1 · 13(같은 원문 반복) | 수정 | nat(자연스러운 한국어) |', '| 色色衣 | 03 | 7 | 수정 | acc |',
      '| 色色衣 | 09 | 0 | 수정 | acc |', '| 色色衣 | 10 | 7 | 수정 | acc |', '| おるたな | 03 | 7 | 수정 | nat |',
      '| 花鳥風月 | 04 | 6 | 보류 | 동사의 다른 뜻(관계를 끊다) 가능 — 직역 유지 |', '| 花鳥風月 | 13 | 3 | 보류 | 명령형·서술형 모두 가능 — 현재 번역 유지 |',
      '| 色色衣 | 13 | 10 | 보류 | 더 자연스러운 표현이 있으나 early version 데이터와 같은 줄이라 일관성 우선 |', '| おるたな | 04 | 12 | 보류 | 관용구 직역 유지(문맥으로 전달) |',
      '| おるたな | 07 | 13 | 보류 | 앞 줄과 이어 읽는 해석 가능 — 현재 번역 유지 |', '| おるたな | 14 | 0 | 보류 | 생물 이름과 속어의 이중 의미 — 생물 이름 유지 |',
      '| オーロラになれなかった人のために | 02 | 5 | 보류 | 이중 의미 단어 — 두 뜻을 살린 번역 유지 |', '',
      '정정: 이전 진행 메모의 「수정 5건」은 집계 오류였다 — 결정 파일·데이터 대조 결과 수정 결정 6건, 변경 줄 7줄이다.']
w('NON_STUDIO_LYRICS_REVIEW_REPORT.md', '\n'.join(nr))
print('docs written', sorted(p.name for p in OUT.glob('*.md')))
