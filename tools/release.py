#!/usr/bin/env python3
"""공개용 / 연구용 패키지 생성

  python3 tools/release.py --legacy <기존 저장소> --target public   --out dist/public
  python3 tools/release.py --legacy <기존 저장소> --target research --out dist/research

public   : GitHub Pages에 올릴 수 있는 파일만. 연구 초안·비공개 자료·문서 제외. 생성 후 verify_public.py 자동 실행.
research : 공개 저장소 밖(비공개 저장소·로컬)에서 관리할 개발·연구용. 제작 노트 초안 표시, 문서·연구 데이터 포함.
           가사 카드(원문·발음·번역)가 모든 곡 페이지에 바로 들어간다 — 별도 추출·주소 뒤 ?private 필요 없음 (v5.4).
가사 데이터(data/lyrics/)와 사용자 제공 가사 원본(_private/lyrics_sources/)은 연구용에만 복사한다.
공개용은 data/lyrics-public.json 에 올라 있는(공개 권한이 확인된) 곡만 페이지에 카드를 넣는다.
"""
import argparse, json, pathlib, re, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
import migrate_album as M
import render_shell as RS
import release_render as RR

PUBLIC_TOOLS = ['build.py', 'migrate_album.py', 'render_shell.py', 'check_site.py', 'verify_public.py', 'legacy_cleanup.py', 'release.py', 'test_site.py', 'content_render.py', 'lyrics_render.py',
                'credits_build.py', 'release_render.py', 'songs_build.py', 'covers_build.py', 'live_render.py']
RESEARCH_ONLY_TOOLS = ['extract_private.py', 'cover_report.py', 'lyrics_import.py', 'lyrics_report.py', 'lyrics_review.py', 'lyrics_ref.py', 'video_report.py',
                       'lyrics_import56.py']


def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def strip_holds(o):
    if isinstance(o, dict):
        return {k: strip_holds(v) for k, v in o.items()
                if k != 'holds' and not (isinstance(v, dict) and v.get('hold'))}
    if isinstance(o, list):
        return [strip_holds(x) for x in o if not (isinstance(x, dict) and x.get('hold'))]
    return o


def find_figures(o):
    if isinstance(o, dict):
        if isinstance(o.get('figure'), dict) and o['figure'].get('src'):
            yield o['figure']['src']
        for v in o.values():
            yield from find_figures(v)
    elif isinstance(o, list):
        for x in o:
            yield from find_figures(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--legacy', required=True, help='기존(v4) 저장소 경로 — 음반 페이지 변환 원본')
    ap.add_argument('--target', choices=['public', 'research'], required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--legacy-base', default='https://sphilatz.github.io/', help="아직 옮기지 않은 페이지 주소. 저장소 통합 배포 시 ''")
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve()
    if out.exists():
        shutil.rmtree(out)
    research = a.target == 'research'
    data = json.loads((HERE / 'data/spitz-discography.json').read_text(encoding='utf-8'))

    for rel in ['assets/v5/sphilatz.css', 'assets/v5/themes.css', 'assets/v5/sphilatz.js', 'assets/v5/favicon.svg',
                'assets/data/artists.js', 'assets/data/spitz-discography.js', 'data/spitz-discography.json', 'data/ja-terms.json',
                'data/artists.json', 'data/legacy-text-rules.json', 'data/lyrics-public.json', 'data/credits/spitz.json', 'data/credits/spitz-sources.json',
                '.gitignore', 'README.md', '404.html',
                # v5.6: 싱글·비정규 음반·공통 곡 데이터·재킷 원본 관리 목록
                'data/singles/spitz.json', 'data/songs/spitz.json', 'data/songs/spitz-overrides.json', 'data/covers/spitz-covers.json']:
        copy(HERE / rel, out / rel)
    for f in sorted((HERE / 'data/releases/spitz').glob('*.json')):
        copy(f, out / 'data/releases/spitz' / f.name)
    singles = json.loads((HERE / 'data/singles/spitz.json').read_text(encoding='utf-8'))['singles']
    live = json.loads((HERE / 'data/live/spitz.json').read_text(encoding='utf-8'))
    # v6.0: 라이브·영상 데이터 — 공개본에는 연구 보류(holds)를 뺀 사본, 연구본에는 전체
    (out / 'data/live').mkdir(parents=True, exist_ok=True)
    (out / 'data/live/spitz.json').write_text(json.dumps(live if research else strip_holds(live), ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    covers = {v[k] for v in live['videos'] for k in ('cover', 'coverLarge') if v.get(k)} | {w['cover'] for w in data['works'] if w.get('cover')} | {w['coverLarge'] for w in data['works'] if w.get('coverLarge')} | \
             {e['cover'] for w in data['works'] for e in w.get('editions', [])} | {e['coverLarge'] for w in data['works'] for e in w.get('editions', []) if e.get('coverLarge')} | \
             {s['cover'] for s in singles} | {s['coverLarge'] for s in singles if s.get('coverLarge')}
    for c in sorted(covers):
        copy(HERE / 'assets/covers/spitz' / c, out / 'assets/covers/spitz' / c)
    for t in PUBLIC_TOOLS + (RESEARCH_ONLY_TOOLS if research else []):
        copy(HERE / 'tools' / t, out / 'tools' / t)
    (out / 'assets/data/site-config.js').write_text(
        '/* SPHILATZ 사이트 설정 — release.py가 생성 (%s) */\nwindow.SPHILATZ_CONFIG = {\n  legacyBase: %s,\n  themeKey: \'sphilatz-theme\',\n  allowPrivate: %s\n};\n'
        % (a.target, json.dumps(a.legacy_base), 'true' if research else 'false'), encoding='utf-8')
    for rel, fn in (('index.html', RS.home), ('spitz/index.html', RS.discography), ('design/components.html', RS.components)):
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_text(fn(), encoding='utf-8')
    for w in data['works']:
        if w.get('pageStatus') == 'v5' and w['category'] == 'studio':
            M.migrate(a.legacy, w['id'], out, with_notes=research)
    # v5.6: 기존 HTML이 없는 비정규 음반 13종·싱글 48장은 데이터에서 만든다(정규 앨범과 같은 마크업) · v6.0: 영상 작품 21종(spitz/videos/)도 함께
    RR.main(out, research)
    # 영상 검수 결과(v5.3): 공개본에는 페이지에 실제로 쓰는 공식 영상 항목만(유형·버전 표기에 필요한 필드), 연구본에는 전체 검수 기록
    vid = json.loads((HERE / 'data/videos/spitz.json').read_text(encoding='utf-8'))
    if not research:
        vid = {'about': '스핏츠 공식 영상 목록(페이지 생성용) — 아티스트 공식 채널·공식 레이블 채널·음반사 제공 공식 음원(Spitz - Topic). 전체 검수 기록은 연구용 패키지에 있다.', 'checked': vid['checked'],
               'videos': [{k: v[k] for k in ('slug', 'track', 'id', 'channelId', 'channelName', 'channelKind', 'official', 'type', 'order', 'live', 'action', 'versionNote', 'replacement') if k in v}
                          for v in vid['videos'] if v['action'] in ('keep', 'replace')]}
    (out / 'data/videos').mkdir(parents=True, exist_ok=True)
    (out / 'data/videos/spitz.json').write_text(json.dumps(vid, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    # v5.2 해설 콘텐츠·연결 시리즈. 공개본에서는 보류 항목(holds·hold:true)을 제거한 사본만 싣는다.
    for d in ('data/content', 'data/series'):
        for f in sorted((HERE / d).glob('*.json')):
            obj = json.loads(f.read_text(encoding='utf-8'))
            if not research:
                obj = strip_holds(obj)
            (out / d).mkdir(parents=True, exist_ok=True)
            (out / d / f.name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            for fig in find_figures(obj):
                copy(HERE / 'assets/covers/spitz' / fig, out / 'assets/covers/spitz' / fig)
    if research:
        for rel in ['data/notes', 'docs', 'data/lyrics', '_private/lyrics_sources', '_private/cover_originals', '_private/research_inputs']:
            shutil.copytree(HERE / rel, out / rel)
        copy(HERE / '_private/README.md', out / '_private/README.md')
        (out / 'RESEARCH_README.md').write_text(
            '# SPHILATZ — 연구·개발용 패키지\n\n이 패키지는 **공개 저장소에 올리지 않는다.** 비공개 저장소나 로컬 폴더에서 관리한다.\n\n'
            '- 공개 사이트에 올릴 파일은 `python3 tools/release.py --target public` 으로 따로 만든다.\n'
            '- `data/content/` : 음반 해설 원본(11~18집 + v5.6 비정규 음반 13종) — 보류 항목 `holds` 포함. 공개본에는 제거된 사본이 실린다\n'
            '- `data/releases/spitz/` · `data/singles/spitz.json` · `data/songs/spitz.json` : 비정규 음반 13종·싱글 48장·공통 곡 데이터(v5.6). 곡 ID 하나에 수록 위치·싱글·버전·가사 판본이 모인다\n'
            '- `data/covers/spitz-covers.json` · `_private/cover_originals/` : 고해상도 재킷 82장(v6.0 영상 재킷 21장 포함) 관리 목록(원본 해시·출처·권리 확인 상태)과 원본 파일. `tools/covers_build.py`가 원본 바이트를 그대로 `assets/covers/spitz/hd/`에 두고 목록용 WEBP를 만든다\n'
            '- `data/series/` : 음반 사이 연결(프로듀서 계보·재킷 먼저)\n'
            '- `data/videos/spitz.json` : 공식 영상 검수 전체 기록(유지·제거·확인 불가). 공개본에는 유지 항목만 실린다\n'
            '- `data/artists.json` : 아티스트별 한국어 표기·공식 채널 ID(확인 근거 포함)\n'
            '- `data/legacy-text-rules.json` : 기존 페이지 문구를 공개용으로 정리하는 규칙\n'
            '- `data/notes/` : v5.1 제작 노트 초안 (보관용. v5.2부터 페이지 생성에 쓰지 않음)\n- `docs/` : 디자인·구조·상태·시험·편집 지침 문서\n'
            '- `docs/research/` : 16·17·18집 MASTER, 비교 분석, 출처 색인, 검증 체크리스트, 콘텐츠 통합 보고서, 영상 검수표, 문구 정리 내역, 작업 노트\n'
            '- 페이지의 「공개 보류 항목」 상자와 맨 아래 「공개 보류 목록」은 이 연구본에만 생성된다\n'
            '- **가사 카드**: 정규 앨범 18장의 가사가 있는 221곡 모두에 **최종 통합판**(일본어 원문·한글 발음·한국어 번역)이 바로 표시된다. 압축을 풀고 `index.html`을 열면 된다(별도 추출·주소 뒤 `?private` 불필요)\n'
            '- v5.6: 비정규 음반(스페셜 앨범·미니 앨범·CYCLE HIT 신곡·보너스)에 가사 카드가 추가됐다. 원문만 있는 곡은 원문만 표시하고 카드 머리에 「발음·번역 자료 없는 줄」 수를 적는다\n'
            '- `data/lyrics/spitz/` : 가사 카드 데이터 — `stanzas`(최종 통합판, 표시), `alt.site`(기존 홈페이지 판본 원본), `alt.txt`(첨부 TXT 판본 원본), `review`(줄별 검토 출처·유형). `tools/lyrics_import.py`로 생성\n'
            '- `data/lyrics/review/spitz/` : 줄 단위 교차 검토 결정 파일(앨범별). 형식은 `tools/lyrics_review.py` 머리말\n'
            '- `_private/lyrics_sources/spitz/` : 사용자가 제공한 앨범별 가사 파일 원본(수정하지 않음)\n'
            '- `docs/research/v56/` : v5.6 비정규 음반 MASTER 9개(`masters/`), 통합·출처·가사·싱글·곡 관계·판·버전·영상 보고서, 조사 노트(`working/`), 작업 스크립트(`tools56/`), 시험 결과(`test_results/`)\n'
            '- `data/lyrics-public.json` : 공개 권한이 확인된 곡 목록(현재 비어 있음). 여기에 올린 곡만 공개용 빌드에 가사 카드가 들어간다\n'
            '- v6.0 `data/live/spitz.json` : 라이브·영상 작품 21종(판 45종)·공연 35건·공연 녹음 기록 — 공연·녹음·영상 작품·디스크·수록 항목을 나눠 기록. 연구 보류(holds)는 연구본에만. 영상 상세 페이지 `spitz/videos/<slug>/`, 생성 `tools/live_render.py`\n'
            '- v6.0.2 LIVE CD : 동봉 작품 8종·고유 CD 15장을 실물 디스크 단위로(`videos[].cds` — 디스크마다 01부터, 확정 못 한 번호는 null), 판별 물리 디스크 순서는 `editions[].discs`. 영상과 같은 녹음은 같은 공연 녹음 기록을 가리킨다\n'
            '- v6.0.3 LIVE CD : 운영자 직접 검증 1차 자료(소장 정식 발매 CD 원본 추출·공식 부클릿)로 185트랙 번호·재생 시간 확정. 입력 원본(스크린샷·JSON·CSV)은 `_private/research_inputs/v603/`\n'
            '- v6.0.4 재킷 : 신규 2장(인디 ヒバリのこころ·RECYCLE)·교체 4장(CYCLE HIT 2작품 2006·2017판), 자산 86장. 원본은 `_private/cover_originals/v604/`\n'
            '- v6.0 `docs/research/v60/` : 라이브·영상 MASTER·출처 색인·세트리스트 감사·판 감사·가사 완성·번역 검토 보고서, 조사 노트, 작업 스크립트\n'
            '- v6.0 `_private/research_inputs/v60/` : STEP 07 입력 자료(공식 디스코그래피·개인 목록 스크린샷 — 공개 사이트 이미지로 쓰지 않음)\n', encoding='utf-8')
    print('생성:', out)
    if not research:
        r = subprocess.run([sys.executable, '-I', str(HERE / 'tools/verify_public.py'), str(out)])
        sys.exit(r.returncode)


if __name__ == '__main__':
    main()
