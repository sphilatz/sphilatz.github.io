#!/usr/bin/env python3
"""공식 영상 검수 보고서 (연구용 도구, v5.5) → docs/research/YOUTUBE_VIDEO_AUDIT.md

data/videos/spitz.json(검수 기록)과 data/artists.json(허용 채널·영상 유형)으로 224곡 전체 표를 만든다.
사용:  python3 tools/video_report.py [--out docs/research/YOUTUBE_VIDEO_AUDIT.md]
"""
import collections, html, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent.parent


def main(out):
    V = json.loads((HERE / 'data/videos/spitz.json').read_text(encoding='utf-8'))
    A = json.loads((HERE / 'data/artists.json').read_text(encoding='utf-8'))
    sp = next(a for a in A['artists'] if a['id'] == 'spitz')
    VT = A['videoTypes']
    kinds = set(sp['channelPolicy']['allowedKinds'])
    allowed = {c['channelId']: c for c in sp['officialChannels'] if c.get('kind') in kinds}
    D = json.loads((HERE / 'data/spitz-discography.json').read_text(encoding='utf-8'))
    studio = sorted([w for w in D['works'] if w.get('category') == 'studio'], key=lambda w: w['date'])
    keep = collections.defaultdict(list)
    for v in V['videos']:
        if v.get('action') in ('keep', 'replace') and v.get('channelId') in allowed and v.get('type') in VT:
            keep[(v['slug'], v['track'])].append(v)
    for k in keep:
        keep[k].sort(key=lambda v: (VT[v['type']]['order'], v.get('order', 1)))
    unconf = {(u['slug'], u['track']): u for u in V.get('topicUnconfirmed06A', [])}
    bytype = collections.Counter(v['type'] for vs in keep.values() for v in vs)
    bych = collections.Counter(allowed[v['channelId']]['name'] for vs in keep.values() for v in vs)
    ntr = sum(len(w['tracks']) for w in studio)
    md = ['# YOUTUBE VIDEO AUDIT — 스핏츠 정규 앨범 18장 공식 영상 (v5.5)', '',
          '> SPHILATZ MUSIC ARCHIVE · STEP 06A · 생성: `tools/video_report.py` · 원본 기록 `data/videos/spitz.json`, 채널 정책 `data/artists.json`', '',
          '## 1. 요약', '', '| 항목 | 값 |', '|---|---|',
          '| 조사 대상 | 정규 앨범 수록곡 **%d곡** 전체 |' % ntr,
          '| 페이지에 넣은 공식 영상 | **%d편** — %s |' % (sum(bytype.values()), ' · '.join('%s %d' % (VT[t]['label'], n) for t, n in sorted(bytype.items(), key=lambda x: VT[x[0]]['order']))),
          '| 채널별 | %s |' % ' · '.join('%s %d' % kv for kv in bych.most_common()),
          '| 공식 영상이 있는 곡 | **%d곡** / 없는 곡 %d곡 |' % (len(keep), ntr - len(keep)),
          '| STEP 06A에서 추가 | Spitz - Topic 공식 음원 %d편(모두 MV·라이브가 없는 곡) |' % sum(1 for v in V['videos'] if v.get('origin') == 'step06a-topic'),
          '| 기존 영상 유지 | v5.4의 %d편 그대로(MV·라이브·기타) |' % sum(1 for vs in keep.values() for v in vs if v.get('origin') != 'step06a-topic'),
          '| 확인하지 못한 곡 | %d곡 — 공식 음원 영상 ID를 찾지 못함(§6). ID를 추정·생성하지 않았다 |' % len(unconf), '',
          '## 2. 채널 정책 (STEP 06A)', '',
          '| 채널 | 채널 ID | 종류 | 근거 |', '|---|---|---|---|']
    for c in sp['officialChannels']:
        md.append('| %s | `%s` | %s | %s |' % (c['name'], c['channelId'], c.get('kind'), ' / '.join(c.get('evidence', [])[:2]).replace('|', '/')))
    md += ['',
           '- 허용: 아티스트 공식(spitzclips), 레이블(UNIVERSAL MUSIC JAPAN), **Spitz - Topic**(설명 「Provided to YouTube by Universal Music Group」 — 음반사가 제공한 공식 음원). 채널 판정은 이름이 아니라 **채널 ID**로 한다.',
           '- 계속 제외: 팬·번역·개인 채널 영상, 재업로드, 업로더를 확인할 수 없는 영상, 제3자 파트너(공연 중계 등) 채널.',
           '- Topic 음원 규칙: ① **MV·라이브가 없는 곡에만** 1편(중복·페이지 길이 방지) ② 영상 설명의 앨범명이 해당 **정규 앨범**과 같은 음원만(싱글·베스트(CYCLE HIT 등)·라이브판·리마스터 단독 음원은 쓰지 않음) ③ 정보 줄 표기는 「공식 음원 · 앨범 수록판 · 출처: Spitz - Topic」.',
           '- 표시 순서: 공식 MV → 공식 라이브 → 공식 음원 → Lyric → 기타 영상 → 가사 카드 → 해설 → 제작 비화(`videoTypes.order`, `tools/test_site.py`로 검증). MV와 라이브가 모두 있으면 둘 다 싣는다.', '',
           '## 3. 확인 방법과 기록 항목', '',
           '- 후보 찾기: 웹 검색(youtube.com 한정) — 영상 제목·설명(「Provided to YouTube by Universal Music Group — 곡명 · Spitz — 앨범명 ℗ 연도」)으로 곡·앨범을 대조. 셸에서는 YouTube에 직접 접속할 수 없다.',
           '- 업로더: 모든 ID를 YouTube oEmbed(`www.youtube.com/oembed`)로 조회해 `author_url`의 **채널 ID**가 허용 채널인지 확인(`checks.uploader = confirmed`).',
           '- 임베드: oEmbed 응답이 정상이면 임베드 가능으로 기록(`checks.embed = ok`).',
           '- 재생: 실제 재생은 확인하지 않았다(`checks.playback = not-tested`). 지역 제한·삭제 여부는 배포 전 브라우저에서 확인 필요.',
           '- 앨범판 확인: Topic 음원은 검색 결과에 나온 영상 설명의 앨범명으로 확인(`checks.albumVersion = description`, `albumInDescription`).', '',
           '## 4. 음반별', '', '| # | 음반 | 곡 | 영상 있는 곡 | MV | Live | 음원 | 기타 | 영상 없음 |', '|---|---|---|---|---|---|---|---|---|']
    rows = []
    for n, w in enumerate(studio, 1):
        c = collections.Counter()
        for i, t in enumerate(w['tracks'], 1):
            aid = 'track-%02d' % i
            title = t.get('title') if isinstance(t, dict) else t
            vs = keep.get((w['id'], aid), [])
            c['has'] += bool(vs)
            for v in vs:
                c[v['type']] += 1
            if vs:
                for v in vs:
                    rows.append((n, w['title'], i, title, VT[v['type']]['label'], v['id'], allowed[v['channelId']]['name'],
                                 v.get('checks', {}).get('uploader', '확인'), v.get('checks', {}).get('embed', 'ok'), v.get('checks', {}).get('playback', 'not-tested'),
                                 v.get('versionNote') or (v.get('live') or {}).get('event', '') or ''))
            else:
                u = unconf.get((w['id'], aid))
                rows.append((n, w['title'], i, title, '없음', '—', '—', '—', '—', '—', '미확인: ' + (u['reason'].split(' — ')[0] if u else '')))
        md.append('| %d | %s | %d | %d | %d | %d | %d | %d | %d |' % (n, w['title'], len(w['tracks']), c['has'], c['mv'], c['live'], c['audio'], c['other'], len(w['tracks']) - c['has']))
    md += ['', '## 5. 곡별 표 (%d곡)' % ntr, '', '| 음반 | 트랙 | 곡명 | 유형 | 영상 ID | 채널 | 업로더 | 임베드 | 재생 | 비고 |', '|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        md.append('| %d. %s | %02d | %s | %s | %s | %s | %s | %s | %s | %s |' % (r[0], r[1], r[2], html.escape(r[3], quote=False), r[4], ('`%s`' % r[5]) if r[5] != '—' else '—', *r[6:10], html.escape(r[10], quote=False).replace('|', '/')))
    md += ['', '## 6. 확인하지 못한 곡 (%d곡)' % len(unconf), '',
           '이유(공통): Spitz - Topic 음원을 웹 검색 결과에서 찾지 못했다. 검색 색인에 모든 아트 트랙이 들어 있지 않고, 셸에서 YouTube에 접속할 수 없으며, 앨범 재생목록 페이지는 가져오기 도구에서 목록이 렌더링되지 않았다. **영상 ID를 추정하거나 만들지 않았다.**', '',
           '| 음반 | 트랙 | 곡명 |', '|---|---|---|']
    for u in sorted(unconf.values(), key=lambda u: (u['no'], u['track'])):
        md.append('| %d | %s | %s |' % (u['no'], u['track'][-2:], html.escape(u['song'], quote=False)))
    md += ['', '## 7. 제외한 후보', '', '| ID | 곡 | 제목 | 업로더 | 결과 |', '|---|---|---|---|---|']
    for c in V.get('candidatesRejected05C', []):
        md.append('| `%s` | %s | %s | %s | %s |' % (c['id'], c['song'], html.escape(c['title'], quote=False).replace('|', '/'), c['uploader'], c['result']))
    md += ['', '- STEP 06A 조사 중 본 비공식 영상(가사·번역 영상, 커버, 개인 업로드 MV 모음 등)은 후보로 삼지 않았다.',
           '- 같은 곡의 베스트·싱글 수록 음원(예: CYCLE HIT 수록판)은 앨범판이 아니므로 쓰지 않았다.', '']
    pathlib.Path(out).write_text('\n'.join(md), encoding='utf-8')
    print('작성:', out, dict(bytype), len(keep), len(unconf))


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else str(HERE / 'docs/research/YOUTUBE_VIDEO_AUDIT.md'))
