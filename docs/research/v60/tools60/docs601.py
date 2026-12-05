# -*- coding: utf-8 -*-
"""v6.0.1 문서 — v6.0 백업(_work60/live_v60_backup.json)과 현재 data/live/spitz.json을 비교해 실제 바뀐 것만 적는다."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE / 'tools'))
import live_render as LV

J = lambda p: json.loads((HERE / p).read_text(encoding='utf-8'))
OLD, NEW = J('_work60/live_v60_backup.json'), J('data/live/spitz.json')
ST = J('_work60/stats60.json')
OUT = HERE / 'docs/research/v60'
fd = lambda d: (d or '—').replace('-', '.')
OC, NC = {c['id']: c for c in OLD['concerts']}, {c['id']: c for c in NEW['concerts']}
OV, NV = {v['slug']: v for v in OLD['videos']}, {v['slug']: v for v in NEW['videos']}
RENAME = {'c-festivarena-bonus': 'c2014-07-09-budokan', 'c-gogo8': 'c2022-11-13-pia-arena-mm', 'c2021-10-obihiro': 'c2021-10-26-obihiro'}
EVK = LV.EV_KO


def oev(c):
    b = c.get('basis')
    return {'user': '운영자 소장 목록(당시 「외부 대조 전」)', 'official': '공식 자료', 'external': '외부 자료'}.get(b, b)


# ---------------------------------------------------------------- 날짜 정정 보고서
r = ['# LIVE_DATE_CORRECTION_REPORT — 운영자 검증 공연·발매 정보 반영 (v6.0.1, 2026-12-05)', '',
     '근거: 아카이브 운영자가 직접 검증해 제공한 공연일·공연장·발매일·특전 음원 정보(STEP 07.1, 출처 ID `operator_v601`). 공식 웹 자료에 없다는 이유로 미확인 처리하지 않고 **운영자 검증**으로 반영했다. 공식 발표 정보로 표시하지 않으며, 공식 발표 여부(`officialAnnounced`)와 운영자 검증 여부(`operatorVerified`)를 따로 기록한다.', '',
     '## 1. 공연 기록 변경', '', '| v6.0 ID | v6.0.1 ID | 공연일 (전 → 후) | 공연장 (전 → 후) | 근거 (전 → 후) |', '|---|---|---|---|---|']
seen = set()
for oid, o in OC.items():
    nid = RENAME.get(oid, oid)
    n = NC.get(nid)
    if not n:
        r.append('| `%s` | (삭제) | | | |' % oid)
        continue
    seen.add(nid)
    if (o.get('date'), o.get('venue')) != (n.get('date'), n.get('venue')) or oid != nid or o.get('basis') != n.get('basis') or set(n.get('evidence', [])) - {o.get('basis')}:
        r.append('| `%s` | `%s` | %s → %s | %s → %s | %s → %s |' % (oid, nid, fd(o.get('date')), fd(n.get('date')), o.get('venue') or '—', n.get('venue') or '—', oev(o), LV.ev_text(n)))
for nid in NC:
    if nid not in seen and nid not in OC:
        r.append('| (신규) | `%s` | %s | %s | %s |' % (nid, fd(NC[nid].get('date')), NC[nid].get('venue'), LV.ev_text(NC[nid])))
r += ['', 'ID가 바뀐 공연 3건은 녹음(performance) ID·수록 항목의 `concert` 참조를 모두 함께 바꿨다. 페이지 앵커(`디스크-번호`)는 공연 ID와 무관해 그대로다.', '',
      '## 2. 작품·판 날짜 변경', '', '| 작품 | 항목 | 전 | 후 | 근거 |', '|---|---|---|---|---|']
for slug, n in NV.items():
    o = OV[slug]
    if o.get('date') != n.get('date'):
        r.append('| %s | 발매일 | %s | %s | %s |' % (n['title'], o.get('dateNote') or fd(o.get('date')), fd(n.get('date')), '운영자 검증' if n.get('dateBasis') == 'operator' else '공식'))
    for oe, ne in zip(o['editions'], n['editions']):
        if oe.get('date') != ne.get('date'):
            r.append('| %s | 판 「%s」 발매일 | %s | %s | %s |' % (n['title'], ne['label'], fd(oe.get('date')) if oe.get('date') else '표기 없음', fd(ne.get('date')), '운영자 검증' if ne.get('dateBasis') == 'operator' else '공식'))
r += ['', '## 3. 작품별 확인 결과', '']
chk = [('横浜サンセット2013', 'yokohama-sunset-2013', 'c2013-09-14-yokohama-akarenga', '공연 2013／09／14 · 23곡 영상 수록 순서 = 운영자 검증(바꾸지 않음). 현장 공연 순서는 따로 다루며 미확정 — 이용자 투고(LiveFans)와의 1~9곡 차이는 연구용 검토 목록에만 기록'),
       ('JAMBOREE 3 "小さな生き物"', 'jamboree-3', 'c2014-02-18-omiya-sonic-city', '발매 2015／07／01(공식) · 공연 2014／02／18 · 22곡 유지'),
       ('FESTIVARENA 日本武道館', 'festivarena-2014', 'c2014-07-10-budokan', '발매 2016／01／01(공식) · 본편 2014／07／10 · 특전 LIVE CD 09 不思議·10 青い車 = 2014／07／09 日本武道館(운영자 검증, 공식 페이지는 「別日収録」) — デラックスエディション 특전으로 본편과 구분'),
       ('醒めない', 'samenai-2016', 'c2016-09-13-chiba-bunka', '발매 2017／05／03 · 공연 2016／09／13 千葉県文化会館(공식 + 운영자 검증)'),
       ('THIRTY30FIFTY50', 'thirty30fifty50', 'c2017-08-24-yokohama-arena', '발매 2017／12／27 · 본편 2017／08／24 · 특전 10 ハチの針·11 恋のうた = 2017／08／23(기존 날짜 유지, CD 트랙 번호 추가)'),
       ('NEW MIKKE', 'new-mikke-2021', 'c2021-06-19-pia-arena-mm', '발매 2022／10／19 · 본편 2021／06／19 · 특전 11 花と虫·12 ブービー = ホール公演ゲネプロ音源 @小平市民文化会館(관객 공연 아님, 녹음일 미확인 — 날짜를 만들지 않음)'),
       ('猫ちぐらの夕べ', 'nekochigura-2020', 'c2020-11-26-tokyo-garden-theater', '발매 2022／10／19 · 공연 2020／11／26 東京ガーデンシアター'),
       ('GO!GO!スカンジナビア vol.8', 'go-go-scandinavia-8', 'c2022-11-13-pia-arena-mm', '발매 2023／02／22(BD·DVD) · 공연 2022／11／13 ぴあアリーナMM — 본편 23곡 녹음·발매순 정렬·상세 페이지·곡 미니 카드·내보내기에 반영, 「발매일 미표기」 문구 제거'),
       ('劇場版 優しいスピッツ', 'yasashii-spitz-obihiro', 'c2021-10-26-obihiro', '녹화 2021／10／26 旧双葉幼稚園園舎(촬영용 세션 분류 유지) · 방송 2022／01／29 · 극장판 2023／06／02 · 패키지 2024／06／19 — 네 날짜 분리')]
for name, slug, cid, note in chk:
    c = NC[cid]
    r.append('- **%s** — %s. 데이터: `%s` %s %s, 근거 %s.' % (name, note, cid, LV.fdw(c.get('date')) if c.get('date') else '녹음일 미확인', c.get('venue'), LV.ev_text(c)))
r += ['', '## 4. 개인 제공 트랙 목록의 신뢰도 갱신', '',
      '- 『ジャンボリー・デラックス』 곡별 공연 11건(1991~1998): 근거 「운영자 소장 목록 · 외부 대조 전」 → **운영자 검증**. 공식 발표 정보로 표시하지 않음.',
      '- 『放浪隼純情双六』 공연 5건: 공식 자료 + 운영자 검증(두 근거가 일치).',
      '- 横浜サンセット2013·JAMBOREE 3: 운영자 검증 + 외부 자료.',
      '- 출처 기록(`user_setlists`, `user_library`)은 지우지 않고 공개 표기를 「운영자 검증 자료」로 바꿨다. 전체 공연 세트리스트·MC·영상 편집 관계는 이 자료로 확정하지 않았다.', '',
      '## 5. 바뀐 화면·내보내기', '',
      '- 상세 페이지 기본 정보: 운영자 검증 값 옆에 작은 근거 표기(공식 자료만이면 표기 없음). 세션은 「녹화일·녹화 장소」, ゲネプロ는 「녹음일 미확인·녹음 장소」.',
      '- 공연 정보: 근거를 속성별로(공식 자료 · 운영자 검증 · 외부 자료) 함께 표시.',
      '- 세트리스트 복사·TXT: 공연 머리에 「- 근거:」 줄, 특전 음원은 CD 트랙 번호, ゲネプロ는 특수 표기, 세션은 「- 녹화일 / 녹화 장소 / 유형」.',
      '- 디스코그래피: GO!GO! vol.8 카드 「2023.02.22」, 발매순 정렬에서 帯広(2024) 다음·NEW MIKKE(2022) 앞. 검색에 「ぴあアリーナMM」 등 수록 공연장 반영.',
      '- 곡 항목 「라이브·영상 수록」: CD에만 실린 특전 음원(FESTIVARENA 2곡·THIRTY 2곡·NEW MIKKE ゲネプロ 2곡)도 표시(「특전 음원」 표기). 미니 카드 블록 %d개.' % ST['live']['relLiveBlocksPublic'], '',
      '## 6. 남은 확인 항목(운영자 자료에도 없는 것)', '',
      '- LIVE CD 3종의 디스크 번호와 본편 곡의 CD 트랙 번호 — 공식 페이지에 디스크 구분 없음(2026-12-05 재열람).',
      '- NEW MIKKE ゲネプロ 음원 녹음일.',
      '- 横浜サンセット2013 현장 공연 순서, 본편·앙코르 경계.',
      '- JAMBOREE 1·2 녹음 공연, 放浪隼 2003/2013 디스크 구성, 일부 품번 표기, あかりちゃん·アナキスト·晴れの日はプカプカプー 원곡 정보.']
(OUT / 'LIVE_DATE_CORRECTION_REPORT.md').write_text('\n'.join(r) + '\n', encoding='utf-8')

# ---------------------------------------------------------------- CD 트랙 번호 감사
t = ['# LIVE_TRACK_NUMBER_AUDIT — LIVE CD 디스크별 트랙 번호 (v6.0.1)', '',
     '구분해 관리하는 번호: **Disc Number**(몇 번째 CD) · **Disc Track Number**(그 CD 안의 번호, `discTrack`) · **전체 연속 번호**(작품 전체 수록곡 순서, `seq`) · **내부 번호**(`no`, 앵커 `cd-NN`의 기준 — 바꾸지 않음) · **영상 본편 트랙 번호**(영상 디스크의 `no`) · **특전 여부**(`bonus`).', '',
     'v6.0은 특전 음원을 본편 다음 연속 번호(26·27 등)로 표시했다. v6.0.1은 화면·복사·TXT 모두 실제 CD 트랙 번호(운영자 검증)를 쓰고, 연속 번호는 보조 표기로만 남긴다.', '',
     '| 작품 | 곡 | 녹음 | Disc | Disc Track | 전체 연속 | 내부 no / 앵커 | 특전 |', '|---|---|---|---|---|---|---|---|']
for slug in ('festivarena-2014', 'thirty30fifty50', 'new-mikke-2021'):
    v = NV[slug]
    for d in v['discs']:
        for it in d.get('extra', []):
            c = NC[it['concert']]
            t.append('| %s | %s | %s %s | 미확인 | %02d | %d | %d / `%s` | 예 |' % (v['title'], it['title'], LV.fdw(c.get('date')) if c.get('date') else '녹음일 미확인', c.get('venue'),
                                                                        it['discTrack'], it['seq'], it['no'], LV.anchor(d, it)))
t += ['', '## 디스크 구성 확인', '',
      '- 공식 영상 페이지(video-15·17·19, 2026-12-05 재열람): LIVE CD를 디스크 구분 없이 한 목록으로 적고, 특전곡에는 트랙 번호가 없다(FESTIVARENA 「別日収録·합계 27곡」, THIRTY 「2017.8.23 at 横浜アリーナ」, NEW MIKKE 「ホール公演ゲネプロ音源 ＠小平市民文化会館」).',
      '- 판매처·데이터베이스 검색으로도 디스크별 곡 목록을 찾지 못했다.',
      '- 그래서 특전곡의 CD 트랙 번호는 운영자 검증 값으로 보존하고, **디스크 번호와 본편 곡들의 CD 트랙 번호는 만들지 않았다**. 본편 곡은 영상 본편 번호(01~)로만 표시하며 CD 번호로 표시하지 않는다.',
      '- 영상 디스크 번호(본편 01~, 앙코르 EN 표기)는 공식 표기 그대로다.', '',
      '## 시험', '', '- 화면: FESTIVARENA `#cd-26`·`#cd-27`이 「09」「10」으로 표시되고 보조 줄에 「전체 연속 26/27번째 · 디스크 번호 미확인」.',
      '- 복사·TXT: `09 不思議 [Live at 日本武道館, 2014／07／09]` 등 6줄이 운영자 제공 형식과 같다(TEST_REPORT_v6.0.1).']
(OUT / 'LIVE_TRACK_NUMBER_AUDIT.md').write_text('\n'.join(t) + '\n', encoding='utf-8')

# ---------------------------------------------------------------- CHANGELOG
LS = ST['live']
ch = f"""# CHANGELOG v6.0.1 — STEP 07.1 (2026-12-05)

v6.0의 디자인·콘텐츠·URL·앵커를 그대로 두고, 날짜·공연장·특전 음원 번호·곡 연결만 데이터와 빌드 구조에서 고쳤다(HTML 문구만 고친 곳 없음). 기존 GitHub 저장소와 Git 이력은 수정하지 않았다.

## 데이터
- 근거 모델: 공연 기록에 `evidence`(공식 자료·운영자 검증·외부 자료, 복수), `officialAnnounced`, `operatorVerified` 추가. 대표 근거 `basis`의 `user` → `operator`.
- 운영자 검증 반영: FESTIVARENA 특전 2곡 2014.07.09 日本武道館, GO!GO! vol.8 발매 2023.02.22·수록 2022.11.13 ぴあアリーナMM, 帯広 녹화 2021.10.26, 横浜·JAMBOREE 3·醒めない·THIRTY·NEW MIKKE·猫ちぐら 근거 보강, ジャンボリー・デラックス 곡별 공연 11건 운영자 검증으로 갱신.
- 공연 ID 3건 변경(모든 참조 갱신): c-festivarena-bonus → c2014-07-09-budokan, c-gogo8 → c2022-11-13-pia-arena-mm, c2021-10-obihiro → c2021-10-26-obihiro.
- 특전 음원 CD 트랙 번호(`discTrack`)·전체 연속 번호(`seq`)·특전 여부(`bonus`) 분리. 디스크 번호는 미확인으로 둠.
- ゲネプロ 음원: `recordingType: ホール公演ゲネプロ音源`, 관객 공연 아님, 녹음일 없음 유지.
- 곡 별칭: 「ドルフィン・ラブ」 → 『Crispy!』 「ドルフィン・ラヴ」(곡 ID ドルフィンラヴ). 곡 레지스트리 278곡 그대로.
- 출처 `operator_v601` 추가, 공식 영상 페이지 3곳 재열람 기록.

## 화면·내보내기
- `tools/live_render.py`: 근거 표기(기본 정보·공연 정보·TXT), 세션 「녹화일·녹화 장소」, ゲネプロ 특수 표기(`11 花と虫（ホール公演ゲネプロ音源）「Live at 小平市民文化会館, SPITZ JAMBOREE TOUR 2019-2020 “MIKKE”」`), 특전곡 CD 트랙 번호, CD 전용 특전 음원을 곡 미니 카드에 포함.
- 디스코그래피: GO!GO! vol.8 발매일 표시·정렬, 「발매일 미표기」 제거.

## 수치(변경 후)
- 영상 {LS['videos']} · 판 {LS['editions']} · 공연 기록 {LS['concertRecords']}(날짜 있음 {LS['datedConcerts']}) · 운영자 검증 포함 공연 {LS['operatorVerifiedConcerts']}(그중 공식 자료 없이 운영자 검증 {LS['operatorOnlyConcerts']}) · 공연 녹음 {LS['performances']} · 곡 연결 녹음 {LS['performancesLinkedToSongs']} · 레지스트리 밖 제목 {len(LS['unmatched'])}
- 곡 미니 카드: 곡 {LS['songsWithLiveBlock']}개 · 블록 {LS['relLiveBlocksPublic']}개

## 코드
- `tools/live_render.py`, `tools/test_site.py`(v601 시험), `data/live/spitz.json`, `data/songs/spitz-overrides.json`, 연구용 `docs/research/v60/tools60/make_live60.py`(재생성해도 같은 결과 — 시험으로 확인).
"""
(HERE / 'docs/CHANGELOG_v6.0.1.md').write_text(ch, encoding='utf-8')
print('ok')
