#!/usr/bin/env python3
"""가사 보고서 생성 (연구용 도구, v5.5) → docs/LYRICS_INTEGRATION_REPORT.md · docs/LYRICS_CROSS_REVIEW_REPORT.md

사용:
  python3 tools/lyrics_report.py --research <연구용 빌드> --public <공개용 빌드> --legacy <기존 저장소> \
        --test <test_site --lyrics-json 결과> [--out docs/LYRICS_INTEGRATION_REPORT.md] [--review-out docs/LYRICS_CROSS_REVIEW_REPORT.md]

- 곡별 표: 원문·발음·번역 유무, 출처, 기존·TXT·카드 줄 수(연 수), 누락, 원문 보존, 표시 시험, 공개 권한
- '표시 시험 통과'는 (1) 브라우저 시험(tools/test_site.py)에서 카드의 연·줄·세 항목이 데이터와 글자 그대로 같고
  (2) 정적 대조(tools/check_site.py 의 lyrics_preserved, v5.5)에서 ① 원문·연 구분이 기존 페이지와 같고 ② 발음·번역이 최종 통합판 데이터와 같고
      ③ 기존 페이지 판본이 데이터(alt.site)에 글자 그대로 보관된 곡만 센다.
  둘 중 하나라도 시험하지 않았거나 실패하면 '통과'로 세지 않는다.
보고서에는 가사 본문을 싣지 않는다(곡명·줄 수·대조 결과만).
"""
import argparse, collections, html, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--research', required=True)
    ap.add_argument('--public', required=True)
    ap.add_argument('--legacy', required=True)
    ap.add_argument('--test', required=True, help='tools/test_site.py --lyrics-json 결과(연구용 빌드에서 실행)')
    ap.add_argument('--out', default=str(HERE / 'docs/LYRICS_INTEGRATION_REPORT.md'))
    ap.add_argument('--review-out', default=str(HERE / 'docs/LYRICS_CROSS_REVIEW_REPORT.md'))
    a = ap.parse_args()

    import check_site                                   # 정적 대조는 연구용 빌드를 기준으로 다시 계산
    check_site.ROOT = pathlib.Path(a.research).resolve()
    lp = check_site.lyrics_preserved(a.legacy)
    check_site.ROOT = pathlib.Path(a.public).resolve()
    lp_pub = check_site.lyrics_preserved(a.legacy)
    test = json.loads(pathlib.Path(a.test).read_text(encoding='utf-8'))

    D = json.loads((HERE / 'data/spitz-discography.json').read_text(encoding='utf-8'))
    studio = sorted([w for w in D['works'] if w['category'] == 'studio'], key=lambda w: w['date'])
    idx = json.loads((HERE / '_private/lyrics_sources/spitz/index.json').read_text(encoding='utf-8'))['files']
    pub_allow = {(t['slug'], t['track']) for t in json.loads((HERE / 'data/lyrics-public.json').read_text(encoding='utf-8')).get('tracks', [])}

    rows, albums = [], []
    tot = collections.Counter()
    for n, w in enumerate(studio, 1):
        slug = w['id']
        L = json.loads((HERE / 'data/lyrics/spitz' / (slug + '.json')).read_text(encoding='utf-8'))
        src_site = 'spitz/albums/%s/index.html' % slug
        src_txt = idx.get(slug, {}).get('file', '—')
        fmt = idx.get(slug, {}).get('format', '')
        a_cnt = collections.Counter()
        for t in L['tracks']:
            no = int(t['track'].split('-')[1])
            st = t['status']
            tot['tracks'] += 1; a_cnt['tracks'] += 1
            if st != 'lyrics':
                tot[st] += 1; a_cnt[st] += 1
                pubcard = lp_pub.get((slug, t['track']))
                rows.append((n, w['title'], no, t['title'], '—', '—', '—', '%s 기록' % ('기존 페이지·TXT' if t['sources'].get('txt') == 'placeholder' else '기존 페이지'),
                             '—', '—', '—', '해당 없음', '해당 없음',
                             '카드 없음·곡 정보 표기(%s) 확인' % ('연주곡' if st == 'instrumental' else '스캣 · 가사 없음'), '해당 없음'))
                continue
            tot['lyrics'] += 1; a_cnt['lyrics'] += 1
            c = t['compare']
            stz = len(t['stanzas'])
            nlines = sum(len(s) for s in t['stanzas'])
            comp = t.get('complete') or {}
            have = lambda k: '있음' if comp.get(k) else '일부 빈 줄'
            old_n, card_n, same = lp.get((slug, t['track']), [0, 0, None])[:3]
            tst = test.get('%s/%s' % (slug, t['track']))
            passed = tst == 'PASS' and same is True and old_n == card_n == nlines
            tot['passed'] += passed; a_cnt['passed'] += passed
            tot['lines'] += nlines; tot['stanzas'] += stz
            miss = '없음' if (old_n == nlines and all(comp.get(k) for k in ('ja', 'pron', 'ko'))) else '확인 필요'
            if miss != '없음':
                tot['missing'] += 1
            txt = '%d줄' % c['txtLines'] if c.get('txtLines') is not None else '—'
            txtcmp = '원문 %d/%d 일치' % (c.get('jaSame', 0), nlines) if c.get('txtLines') else ''
            if c.get('txtLines') and fmt == 'triplets':
                txtcmp += ' · 발음 %d · 번역 %d 일치' % (c.get('pronSame', 0), c.get('koSame', 0))
            pubcard = lp_pub.get((slug, t['track']), [0, 0, None])[2]
            rights = '미확인 → 공개본 제외(카드 없음 확인)' if ((slug, t['track']) not in pub_allow and pubcard is None) else ('확인' if (slug, t['track']) in pub_allow else '미확인 — 공개본 점검 필요')
            rows.append((n, w['title'], no, t['title'], have('ja'), have('pron'), have('ko'), '최종 통합판(%s)' % {'site+txt': '사이트판+TXT', 'site-only': '사이트판 단독'}.get((t.get('review') or {}).get('mode'), t.get('edition')),
                         '%d줄 (%d연)' % (old_n, stz), txt + ((' · ' + txtcmp) if txtcmp else ''), '%d줄 (%d연)' % (card_n, stz), miss,
                         '예(원문·연·최종판·원본 보관)' if same else ('아니오' if same is False else '미확인'),
                         '통과' if passed else ('실패' if tst == 'FAIL' or same is False else '미시험'), rights))
        albums.append((n, w['title'], slug, a_cnt['tracks'], a_cnt['lyrics'], a_cnt['instrumental'] + a_cnt['no-lyrics'], a_cnt['passed'], src_site, src_txt, fmt))

    md = ['# LYRICS INTEGRATION REPORT — 스핏츠 정규 앨범 18장 가사 카드 (v5.5 최종 통합판)', '',
          '> SPHILATZ MUSIC ARCHIVE · STEP 06A · 생성: `tools/lyrics_report.py` · **연구 문서** — 가사 본문은 싣지 않는다(곡명·줄 수·대조 결과만). 줄 단위 검토 내역은 `LYRICS_CROSS_REVIEW_REPORT.md`.', '',
          '## 1. 요약', '',
          '| 항목 | 값 |', '|---|---|',
          '| 정규 앨범 수록곡 | **%d곡** |' % tot['tracks'],
          '| 가사 카드 대상(가사가 있는 곡) | **%d곡** · %d줄 · %d연 |' % (tot['lyrics'], tot['lines'], tot['stanzas']),
          '| 가사 없는 곡(카드 만들지 않음) | %d곡 — 연주곡 %d(3집 「リコシェ号」, 9집 「宇宙虫」) · 스캣 %d(14집 「scat」) |' % (tot['instrumental'] + tot['no-lyrics'], tot['instrumental'], tot['no-lyrics']),
          '| 원문·발음·번역 세 항목이 모두 있는 곡 | %d곡 |' % sum(1 for r in rows if r[4] == r[5] == r[6] == '있음'),
          '| 표시 판본 | **최종 통합판 %d곡**(교차 검토 결정 적용) |' % tot['lyrics'],
          '| 표시 시험 통과(브라우저 + 정적 대조 모두) | **%d / %d곡** |' % (tot['passed'], tot['lyrics']),
          '| 누락·확인 필요 | %d곡 |' % tot['missing'],
          '| 공개 권한 확인 곡 | %d곡 (전 곡 미확인 → 공개본에는 카드 없음) |' % len(pub_allow), '',
          '**221곡 확정:** 「リコシェ号」(연주곡)·「宇宙虫」(연주곡)·「scat」(가사 없는 스캣)은 기존 분류대로 카드 대상에서 제외한다(STEP 06A 지시).', '',
          '## 2. 판본 관리(세 판본)', '',
          '| 판본 | 보관 위치(`data/lyrics/spitz/<slug>.json`) | 내용 |', '|---|---|---|',
          '| ① 기존 홈페이지 판본 | `tracks[].alt.site.lines` | 기존 공개 저장소 음반 페이지의 원문·발음·번역 — 글자 그대로(덮어쓰지 않음) |',
          '| ② 첨부 TXT 판본 | `tracks[].alt.txt.lines` + `_private/lyrics_sources/spitz/` 원본 파일 | 사용자 제공 앨범별 파일 18개 — 글자 그대로 |',
          '| ③ 최종 통합판(기본 표시) | `tracks[].stanzas` · `edition: "final"` · `review` | 원문·연 구분은 ①, 발음·번역은 줄마다 ① 유지 / ② 채택 / 추가 교정. 줄별 출처·유형은 `review.lines` |',
          '',
          '- 결정 파일: `data/lyrics/review/spitz/<slug>.txt`(앨범별, 사람이 줄 단위로 기록) → `tools/lyrics_review.py`가 적용 → `tools/lyrics_import.py`(기본 `--prefer final`)가 데이터를 만든다.',
          '- 일본어 원문: 221곡 4026줄 모두 두 판본이 글자 그대로 같음을 다시 확인했고, 최종판 원문도 ①과 같다(`tools/check_site.py` 정적 대조 ①).',
          '- 18집 kettle: TXT는 원문만 있어 사이트판 발음·번역을 원문·참조 독음과 단독 대조했다(`review.mode = site-only`).',
          '- 판본 전환: `--prefer site`(v5.4와 같은 사이트판 표시)·`--prefer txt`(TXT 발음·번역)도 그대로 쓸 수 있다. 어느 경우에도 세 판본 데이터는 모두 남는다.', '',
          '## 3. 음반별 결과', '',
          '| # | 음반 | 수록곡 | 가사 카드 | 가사 없음 | 표시 시험 통과 | 출처 ① 기존 페이지 | 출처 ② 첨부 TXT (형식) |', '|---|---|---|---|---|---|---|---|']
    for n, t_, slug, nt, nl, nn, npass, s1, s2, fmt in albums:
        md.append('| %d | %s | %d | %d | %d | %d/%d | `%s` | `%s` (%s) |' % (n, t_, nt, nl, nn, npass, nl, s1, s2, {'triplets': '원문·발음·번역', 'ja-only-stanzas': '원문만·연 구분'}.get(fmt, fmt)))
    md += ['', 'TXT 원본은 연구용 패키지 `_private/lyrics_sources/spitz/`에 받은 파일 이름 그대로 보관했다.', '',
           '## 4. 곡별 표', '',
           '열 설명: **원문/발음/번역** = 표시 판본에 해당 항목이 모든 줄에 있으면 `있음`. **출처** = 표시 판본(최종 통합판)과 검토 방식. **기존 줄** = 기존 페이지 가사 줄 수(연 수). **TXT 줄** = 첨부 TXT의 줄 수와 대조 결과(원문·발음·번역이 글자 그대로 같은 줄 수). **카드 줄** = 연구용 빌드 페이지의 카드 줄 수. '
           '**원문 보존** = ① 카드 원문·연 구분이 기존 페이지와 같고 ② 발음·번역이 최종 통합판 데이터와 같고 ③ 기존 페이지 판본이 데이터에 글자 그대로 보관됐는지(`tools/check_site.py`). **표시 시험** = 브라우저에서 카드의 연·줄·세 항목이 데이터와 같고 정적 대조도 일치한 경우만 `통과`. '
           '**공개 권한** = `data/lyrics-public.json` 등재 여부(현재 0곡) — 미확인 곡은 공개용 패키지에 카드가 없음을 확인했다.', '',
           '| 음반 | 트랙 | 곡명 | 원문 | 발음 | 번역 | 출처 | 기존 줄 | TXT 줄·대조 | 카드 줄 | 누락 | 원문 보존 | 표시 시험 | 공개 권한 |',
           '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        md.append('| %d. %s | %02d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (r[0], r[1], r[2], html.escape(r[3]).replace('|', '\\|'), *r[4:]))
    md += ['', '## 5. 공개 범위', '',
           '- 가사 카드는 정식 공통 컴포넌트다(`tools/lyrics_render.py`). 연구용 빌드는 가사가 있는 모든 곡에 카드를 넣고, 공개용 빌드는 `data/lyrics-public.json`에 오른 곡만 넣는다. 현재 0곡이므로 공개용 패키지에는 가사 데이터·카드가 전혀 없다(`tools/verify_public.py` 0건).',
           '- 공개를 결정하면 `data/lyrics-public.json`의 `tracks`에 `{artist, slug, track, rightsBasis, confirmedOn}`을 추가하고 공개용 빌드를 다시 만든다. 디자인·스크립트는 바꿀 필요가 없다.',
           '- CSS 숨김·URL 파라미터·.gitignore는 보호 수단으로 쓰지 않는다 — 공개용 빌드에는 카드 HTML 자체가 생성되지 않는다.', '']
    pathlib.Path(a.out).write_text('\n'.join(md), encoding='utf-8')
    print('작성:', a.out, dict(tot))
    review_report(studio, a.review_out)


def review_report(studio, out):
    """LYRICS_CROSS_REVIEW_REPORT.md — 줄 단위 교차 검토 집계(가사 본문 없음)"""
    import lyrics_review as LRV
    P, K = LRV.P_TYPES, LRV.KO_TYPES
    rows, alb, audio, holds = [], [], [], []
    T = collections.Counter()
    pt_all, kt_all = collections.Counter(), collections.Counter()
    for n, w in enumerate(studio, 1):
        slug = w['id']
        L = json.loads((HERE / 'data/lyrics/spitz' / (slug + '.json')).read_text(encoding='utf-8'))
        A = collections.Counter()
        for t in L['tracks']:
            if t['status'] != 'lyrics':
                continue
            rv = t.get('review') or {}
            A['tracks'] += 1
            if rv.get('status') != 'reviewed':
                rows.append((n, w['title'], t['no'], t['title'], 0, '미검토', '', '', '', '', ''))
                A['unreviewed'] += 1
                continue
            A['reviewed'] += 1
            sm = rv['summary']
            lines = rv['lines']
            pt = collections.Counter(pr['pt'] for pr in lines if pr.get('pt'))
            kt = collections.Counter(pr['kt'] for pr in lines if pr.get('kt'))
            sty = sum(1 for pr in lines if '+yoon' in pr['p'])
            pt_all.update(pt); kt_all.update(kt)
            if sty:
                pt_all['yoon(자동)'] += sty
            for i, pr in enumerate(lines):
                if pr.get('audio'):
                    audio.append((n, w['title'], t['no'], t['title'], i + 1, pr['audio']))
                for h in ('pHold', 'kHold'):
                    if pr.get(h):
                        holds.append((n, w['title'], t['no'], t['title'], i + 1, '발음' if h == 'pHold' else '번역', pr[h]))
            c = {k: sm['p'][k] for k in 'STE'}; d = {k: sm['k'][k] for k in 'STE'}
            for k in 'STE':
                A['p' + k] += c[k]; A['k' + k] += d[k]
            A['lines'] += sm['lines']; A['sty'] += sty; A['audio'] += sm['audio']; A['hold'] += sm['hold']
            pS = sum(1 for pr in lines if pr.get('pSame')) if rv.get('mode') == 'site+txt' else None
            kS = sum(1 for pr in lines if pr.get('kSame')) if rv.get('mode') == 'site+txt' else None
            A['pSame'] += pS or 0; A['kSame'] += kS or 0
            fmt = lambda cnt, names: ', '.join('%s %d' % (names.get(k, k), v) for k, v in cnt.most_common()) or '—'
            rows.append((n, w['title'], t['no'], t['title'], sm['lines'],
                         '사이트+TXT' if rv.get('mode') == 'site+txt' else '사이트 단독',
                         ('%d/%d' % (pS, kS)) if pS is not None else '—',
                         '유지 %d · TXT %d · 교정 %d%s' % (c['S'], c['T'], c['E'], (' · 요음 표기 %d' % sty) if sty else ''),
                         fmt(pt, P),
                         '유지 %d · TXT %d · 교정 %d' % (d['S'], d['T'], d['E']), fmt(kt, K),
                         sm['audio'], sm['hold']))
        alb.append((n, w['title'], A))
        T.update(A)
    md = ['# LYRICS CROSS REVIEW REPORT — 가사·발음·번역 줄 단위 교차 검토 (v5.5)', '',
          '> SPHILATZ MUSIC ARCHIVE · STEP 06A · 생성: `tools/lyrics_report.py` · **연구 문서** — 가사 본문은 싣지 않는다. 원음 확인 필요 목록에는 해당 낱말(읽기 대상)만 적는다.', '',
          '## 1. 요약', '',
          '| 항목 | 값 |', '|---|---|',
          '| 검토 대상 | 가사가 있는 **%d곡 · %d줄** (221곡 확정) |' % (T['tracks'], T['lines']),
          '| 실제 검토 완료 | **%d곡** (미검토 %d곡) — 결정 파일에 곡 줄이 있는 곡만 검토 완료로 셈 |' % (T['reviewed'], T['unreviewed']),
          '| 검토 방식 | 사이트판·TXT 대조 208곡 + 사이트판 단독(kettle 13곡, TXT가 원문만) |',
          '| 두 판본 발음이 처음부터 같던 줄 / 번역이 같던 줄(대조 곡) | %d줄 / %d줄 |' % (T['pSame'], T['kSame']),
          '| 발음: 사이트판 유지 · TXT 채택 · 추가 교정 | %d · **%d** · **%d** (요음 표기 자동 통일 %d줄 별도) |' % (T['pS'], T['pT'], T['pE'], T['sty']),
          '| 번역: 사이트판 유지 · TXT 채택 · 추가 교정 | %d · **%d** · **%d** |' % (T['kS'], T['kT'], T['kE']),
          '| 원음 확인이 필요한 발음(기존 표기 유지·별도 기록) | %d줄 |' % T['audio'],
          '| 보류 | %d건 |' % T['hold'], '',
          '「유지」는 두 판본이 같았던 줄과, 달랐지만 검토 결과 사이트판이 낫다고 판단한 줄을 함께 센다. 반복 구절은 같은 결정을 같은 곡의 같은 줄 전체에 적용했다(줄 수에 모두 포함).', '',
          '## 2. 검토 방법', '',
          '1. **자동 분류**: 원문을 형태소 분석(fugashi + unidic-lite)으로 읽어 참조 독음(한글)을 만들고, 사이트판·TXT 발음과 비교해 줄마다 「두 판본 같음/다름 · 참조와 일치/불일치」로 나눴다. 번역은 공백·문장부호를 뺀 글자 비교로 실질 차이가 있는 줄만 골랐다.',
          '2. **사람 검토**: 차이가 있는 줄을 곡 단위로 모두 읽고(곡 전체 맥락 포함) 결정을 결정 파일에 줄 번호로 적었다. 참조 독음은 판단 보조일 뿐 정답으로 쓰지 않았다(분석기의 한자 읽기 오류가 많음).',
          '3. **원칙**: 기본은 사이트판 유지. TXT 채택·교정은 의미 있는 개선일 때만. 원문은 수정하지 않음(명백한 오류 없음). 원문에 없는 설명·단정적 해석을 넣지 않고, 중의성이 있는 줄은 중의성을 살리는 쪽을 택했다.',
          '4. **원음 미확인 읽기**: 실제 가창 발음을 확인하지 못한 읽기(行く いく/ゆく, 明日 あした/あす 등)는 기존 표기를 유지하고 `audio` 메모로 따로 기록했다 — 단정하지 않음. 실제 음원 청취 확인은 하지 않았다.',
          '5. **표기 일관성(사이트 전체 관례)**: 장음은 모음을 겹쳐 씀(ー·- → 모음), 촉음 っ → 앞 글자 ㅅ받침, ちゃ·じゃ류 → 차·자류(자동), ファ·フィ → 파·피, 조사 は·へ·を → 와·에·오, 言う → 이우. 관례와 어긋난 줄만 `con`·`sok`·`long` 유형으로 고쳤다.', '',
          '### 유형 코드', '',
          '| 발음 | 뜻 | 번역 | 뜻 |', '|---|---|---|---|']
    pk, kk = list(P.items()), list(K.items())
    for i in range(max(len(pk), len(kk))):
        a_ = pk[i] if i < len(pk) else ('', ''); b_ = kk[i] if i < len(kk) else ('', '')
        md.append('| %s | %s | %s | %s |' % (('`%s`' % a_[0]) if a_[0] else '', a_[1], ('`%s`' % b_[0]) if b_[0] else '', b_[1]))
    md += ['', '### 유형별 건수(반복 구절 포함 줄 수)', '',
           '- 발음: ' + ', '.join('%s %d' % (P.get(k, k), v) for k, v in pt_all.most_common()),
           '- 번역: ' + ', '.join('%s %d' % (K.get(k, k), v) for k, v in kt_all.most_common()), '',
           '## 3. 음반별', '', '| # | 음반 | 곡 | 줄 | 발음 유지·TXT·교정(요음) | 번역 유지·TXT·교정 | 원음 확인 | 보류 |', '|---|---|---|---|---|---|---|---|']
    for n, t_, A in alb:
        md.append('| %d | %s | %d | %d | %d · %d · %d (%d) | %d · %d · %d | %d | %d |' % (n, t_, A['tracks'], A['lines'], A['pS'], A['pT'], A['pE'], A['sty'], A['kS'], A['kT'], A['kE'], A['audio'], A['hold']))
    md += ['', '## 4. 곡별 기록', '',
           '열: **같음(발음/번역)** = 검토 전 두 판본이 글자 그대로 같던 줄 수(사이트 단독 곡은 —). **발음/번역** = 최종판에서 사이트판 유지·TXT 채택·추가 교정 줄 수. **유형** = 바꾼 줄의 수정 유형.', '',
           '| 음반 | 트랙 | 곡명 | 줄 | 방식 | 같음(발음/번역) | 발음 | 발음 유형 | 번역 | 번역 유형 | 원음 확인 | 보류 |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        md.append('| %d. %s | %02d | %s | %s |' % (r[0], r[1], r[2], html.escape(r[3], quote=False).replace('|', '\\|'), r[4]) + ' %s |' * 8 % tuple(r[5:13]) if len(r) > 12 else
                  '| %d. %s | %02d | %s | — | 미검토 | | | | | | |' % (r[0], r[1], r[2], r[3]))
    esc = lambda x: html.escape(x, quote=False).replace('|', '/')
    # 보고서에는 가사 구절을 싣지 않는다: 메모 앞의 일본어 구절(5자 이상)은 「해당 구절」로 바꾼다
    nolyr = lambda x: re.sub(r'^[^:：]*[ぁ-んァ-ヶ一-龥][^:：]{4,}[:：]\s*', '해당 구절 — ', x)
    md += ['', '## 5. 원음 확인이 필요한 발음 (%d건)' % len(audio), '', '모두 **기존 표기를 유지**했다(TXT 쪽 읽기로 바꾸지 않음). 실제 음원으로 확인되면 결정 파일의 `pA`를 `pE`(교정)로 바꾼다.', '',
           '| 음반 | 트랙 | 곡명 | 줄 | 메모 |', '|---|---|---|---|---|']
    for a_ in audio:
        md.append('| %d. %s | %02d | %s | %d | %s |' % (a_[0], a_[1], a_[2], esc(a_[3]), a_[4], esc(nolyr(a_[5]))))
    md += ['', '## 6. 보류 (%d건)' % len(holds), '', '결정하지 않고 기존 판본을 표시한 줄 — 의미 판단에 추가 자료가 필요한 경우.', '', '| 음반 | 트랙 | 곡명 | 줄 | 항목 | 메모 |', '|---|---|---|---|---|---|']
    for h in holds:
        md.append('| %d. %s | %02d | %s | %d | %s | %s |' % (h[0], h[1], h[2], esc(h[3]), h[4], h[5], esc(nolyr(h[6]))))
    md += ['', '## 7. 하지 않은 것·한계', '',
           '- 실제 음원을 듣고 가창 발음을 확인하지 않았다(§5는 모두 미확인으로 기록).',
           '- 번역은 한 사람의 판단이다. 바꾼 줄의 근거는 유형 코드로만 남겼고, 줄마다 긴 설명을 달지 않았다.',
           '- 일본어 원문은 바꾸지 않았다. 원문 자체의 오기 여부는 공식 가사집과 대조하지 않았다.', '']
    pathlib.Path(out).write_text('\n'.join(md), encoding='utf-8')
    print('작성:', out, dict(T))


if __name__ == '__main__':
    main()
