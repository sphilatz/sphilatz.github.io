#!/usr/bin/env python3
"""STEP 07.4 (v6.0.4) 문서 — 재킷 신규 2장·교체 4장. cover_report.py로 점검표를 다시 만든 뒤 실행한다(표식 절만 바꿔 씀)."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parents[2]
D = HERE / 'docs'
REG = json.loads((HERE / 'data/covers/spitz-covers.json').read_text(encoding='utf-8'))
A = {a['key']: a for a in REG['assets']}
KEYS = ['hibari-no-kokoro-indies', 'recycle-greatest-hits', 'cyclehit-1991-1997', 'cyclehit-1997-2005', 'cyclehit-1991-1997-2017', 'cyclehit-1997-2005-2017']
KIND = {'hibari-no-kokoro-indies': '신규', 'recycle-greatest-hits': '신규', 'cyclehit-1991-1997': '교체(2006 초회판)', 'cyclehit-1997-2005': '교체(2006 초회판)',
        'cyclehit-1991-1997-2017': '교체(2017 리마스터 — 저해상도 229×232 → 고해상도)', 'cyclehit-1997-2005-2017': '교체(2017 리마스터 — 저해상도 229×232 → 고해상도)'}


def section(path, body, marker='v6.0.4'):
    s = path.read_text(encoding='utf-8')
    a, b = '<!-- %s --> start' % marker, '<!-- %s --> end' % marker
    blk = '%s\n%s\n%s' % (a, body.strip(), b)
    s = (s[:s.index(a)] + blk + s[s.index(b) + len(b):]) if a in s else (s.rstrip() + '\n\n' + blk + '\n')
    path.write_text(s.rstrip() + '\n', encoding='utf-8')


def row(k):
    a = A[k]
    t = a['target']
    tgt = '%s %s%s' % (t['type'], t['id'], (' / ' + t['edition']) if t.get('edition') else '')
    return '| `%s` | %s | %s | `%s` (첨부 이름 `%s`) | %s %d×%d | %s… | `%s` · `%s` (%d×%d) | %s |' % (
        k, KIND[k], tgt, a['original'], a.get('uploadName', ''), a['format'], a['size'][0], a['size'][1], a['sha256'][:16], a['display']['hd'], a['display']['list'],
        a['display']['listSize'][0], a['display']['listSize'][1], a.get('quality', 'high'))


rows = ['| 키 | 구분 | 대상 | 원본(보관 `_private/cover_originals/` 아래) | 형식·크기 | SHA-256 | 표시 파일(hd · list) | 품질 |', '|---|---|---|---|---|---|---|---|'] + [row(k) for k in KEYS]
section(D / 'COVER_ASSET_MAPPING.md', '\n'.join([
    '## v6.0.4 — 신규 2장 · 교체 4장 (STEP 07.4, 2026-12-05)', '',
    '- 자산 **%d장**(v6.0의 82장 + 신규 4키: 인디 ヒバリのこころ · RECYCLE · CYCLE HIT 2작품의 2017 리마스터판). 2006 초회판 2장은 같은 키로 원본만 교체 — 이전 v5.6 원본·해시는 `replaced`에 보존.' % REG['total'],
    '- 판본 연결은 첨부 파일 이름 기준(`…_Remastered_2017.jpg` = 2017 리마스터, 나머지 = 2006 초회판). 기존 이미지와 평균제곱오차로 다시 확인: 2006 첨부 ↔ 이전 2006 자산 1.3(같은 이미지), 2017 첨부 ↔ 이전 2017 저해상도 12~20, 2006 ↔ 2017 사이 790~1,600(다른 이미지).',
    '- hd = 첨부 원본 바이트 그대로(JPEG). list = 긴 변 480px 이하 WEBP(품질 84, 확대 없음) — 원본이 바뀌면 `display.listFrom`이 달라져 `covers_build.py`가 다시 만든다. 자산 목록에 없는 hd·list 파일(이전 WEBP 원본)은 빌드가 지운다.',
    '- 인디 ヒバリのこころ는 저해상도 원본(298×300)뿐 — `quality: low`, list도 298×300 그대로(확대 없음), 상세 상단에 「저해상도 원본 재킷」 설명. 1991년 메이저 싱글 「ヒバリのこころ」(single-01) 재킷과는 다른 이미지(시험에서 대조).',
    '- 예전 저해상도 파일 4개(`cyclehit-1991-1997.jpg`·`-2017.jpg`·`cyclehit-1997-2005.jpg`·`-2017.jpg`, 229px)는 작업 폴더에서 뺐다(어떤 데이터도 가리키지 않음).', ''] + rows))
section(D / 'COVER_ASSET_CHECKLIST.md', '\n'.join([
    '## v6.0.4 갱신 (STEP 07.4)', '',
    '- 재킷 없던 2작품(인디 미니 앨범 ヒバリのこころ · RECYCLE Greatest Hits of SPITZ)에 실제 재킷 — 디스코그래피 전체에서 「재킷 이미지 없음」 대체 타일 0.',
    '- CYCLE HIT 1991-1997·1997-2005: 2006 초회판 원본을 첨부 JPEG로 교체, 2017 리마스터판은 229px 화면 캡처를 800×810 원본으로 교체(재킷 전환 「오리지널 2006 / 2017 리마스터」 유지).',
    '- 교체·추가 필요: 22 → 20(이미지 없음 2 → 0). 인디 ヒバリのこころ는 저해상도 원본뿐이라 「더 큰 원본 확보 시 교체」로 남김.',
    '- 카드 썸네일: 2006 초회판은 원본 해상도가 같아(600px) 첨부 원본에서 다시 만든 목록 이미지의 차이는 작다(재압축을 한 번 덜 거쳐 원본과의 평균 오차 약 20% 감소). 2017 리마스터판은 화면 캡처(229px) → 원본(800px)이라 재킷 전환 화면이 크게 선명해졌다.']))
section(D / 'PROJECT_STATE.md', '\n'.join([
    '## v6.0.4 요약 (STEP 07.4, 2026-12-05) — 재킷 보완·교체',
    '- 신규 2장(인디 미니 앨범 ヒバリのこころ — 저해상도 298×300 · RECYCLE 979×1000) + 교체 4장(CYCLE HIT 1991-1997·1997-2005의 2006 초회판·2017 리마스터판). 재킷 자산 %d장, 재킷 없는 작품 0.' % REG['total'],
    '- 테마: 인디 ヒバリのこころ 청색(#3B5A96)·아이보리, RECYCLE 적색(#C23B2A)·옅은 주황 — 라이트/다크 대비 4.5 이상. CYCLE HIT 2작품은 같은 이미지라 기존 자동 테마 유지.',
    '- RECYCLE: 재킷 윗줄 마지막 단어가 SPITZ를 좌우로 뒤집은 거울 문자라는 해설을 기본 정보·제작 이야기·작품 메모에 반영(상품 페이지 ZTIPS 표기의 이유).',
    '- 빌드: `covers_build.py`가 원본이 바뀌면 list를 다시 만들고(`listFrom`), 자산 목록에 없는 hd·list 파일을 지우며, `quality`를 데이터 `coverQuality`로 옮긴다. 원본은 연구본 `_private/cover_originals/v604/`.',
    '- 재생성: `tools60/covers604.py`(자산 목록·테마·RECYCLE 해설) → `tools/covers_build.py` → `tools/build.py` → `tools/release.py`. 문서: `cover_report.py --legacy …` → `docs604.py`.',
    '- 변경 없음: 페이지 100개·URL·앵커·가사·영상·LIVE CD 185트랙·공연 정보·운영자 검증 정보·디자인 구조.']))
ch = ['# CHANGELOG v6.0.4 — STEP 07.4 (2026-12-05)', '',
      '재킷 자산 보완·교체. 페이지 구조·본문 데이터·가사·영상·LIVE CD는 바꾸지 않았다(RECYCLE 재킷 표기 해설만 보강).', '',
      '## 재킷', '',
      '- 신규: 인디 미니 앨범 『ヒバリのこころ』(1990, 298×300 저해상도 원본 — 확대 없음, `quality: low`) · 『RECYCLE Greatest Hits of SPITZ』(979×1000).',
      '- 교체: 『CYCLE HIT 1991-1997』·『CYCLE HIT 1997-2005』 2006 초회판(같은 키, 첨부 JPEG 원본) · 2017 리마스터판(229px 화면 캡처 → 800×810 원본, 에디션 자산 새로 등록).',
      '- 재킷 자산 82 → %d장, 디스코그래피 재킷 없는 작품 2 → 0. 원본 바이트 그대로 hd, 목록용 WEBP는 새 원본에서 다시 생성(비율 유지·확대·크롭·샤프닝 없음).' % REG['total'],
      '- 예전 저해상도·이전 형식 파일 정리: hd의 이전 WEBP 2개는 빌드가 지우고, 229px JPEG 4개는 작업 폴더에서 뺐다.', '',
      '## 데이터·화면', '',
      '- 테마: 인디 ヒバリのこころ 청색·아이보리, RECYCLE 적색·옅은 주황(회색 자리표시 색 대체).',
      '- RECYCLE 기본 정보 「표기」·제작 이야기·작품 메모: 재킷 윗줄 마지막 단어 = SPITZ 거울 문자, 상품 페이지 ZTIPS 표기의 이유.',
      '- 저해상도 재킷 상단 설명(「저해상도 원본 재킷」) — 재킷 전환이 없는 작품에만.', '',
      '## 코드', '',
      '- `tools/covers_build.py`(list 재생성 조건 `listFrom`, 고아 파일 정리, `quality`), `tools/release_render.py`(저해상도 설명), `tools/cover_report.py`(저해상도·확대 없음 표기), `tools/test_site.py`(v604 시험·재킷 수 86·대체 타일 0), 연구용 `tools60/covers604.py`·`docs604.py`.', '',
      '기존 GitHub 저장소와 Git 이력은 수정하지 않았다.']
(D / 'CHANGELOG_v6.0.4.md').write_text('\n'.join(ch) + '\n', encoding='utf-8')
print('docs604 ok', REG['total'])
