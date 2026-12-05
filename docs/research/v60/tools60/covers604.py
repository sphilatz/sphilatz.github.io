#!/usr/bin/env python3
"""STEP 07.4 (v6.0.4) 재킷 보완 — 신규 2장(ヒバリのこころ 인디 미니 앨범 · RECYCLE) + 교체 4장(CYCLE HIT 1991-1997·1997-2005의 2006 초회판·2017 리마스터판)

자산 목록(data/covers/spitz-covers.json)과 작품 데이터(테마·RECYCLE 표기 해설)를 고친다. 여러 번 실행해도 같은 결과.
판본 연결은 첨부 파일 이름 기준이며, 기존 저해상도 이미지와의 평균제곱오차로 다시 확인했다(2006 ↔ 기존 2006 자산 1.3, 2017 ↔ 기존 2017 저해상도 12~20)."""
import hashlib, json, pathlib
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parents[2]
ORIG = HERE / '_private/cover_originals'
R = '미확인 (아카이브 표시용 · 권리자에게 있음)'
ARC = 'STEP 07.4 첨부 재킷 6장(2026-12-05)'
NEW = [
    dict(key='hibari-no-kokoro-indies', target={'type': 'work', 'id': 'hibari-no-kokoro-indies'}, title='ヒバリのこころ (1990 인디 미니 앨범)',
         original='v604/hibari-no-kokoro-indies.jpg', upload='_______.jpg', quality='low', oldResolution='없음(재킷 이미지 없음 대체 타일)',
         editionNote='1990년 인디 미니 앨범 재킷 — 1991년 메이저 싱글 「ヒバリのこころ」(single-01) 재킷과 다른 이미지(대조 확인). 저해상도 원본(298×300)이라 고해상도로 취급하지 않음 — 확대본을 만들지 않는다',
         verify='새 등록 — 동명 싱글 재킷과 평균제곱오차 대조(다른 이미지)'),
    dict(key='recycle-greatest-hits', target={'type': 'work', 'id': 'recycle-greatest-hits'}, title='RECYCLE Greatest Hits of SPITZ',
         original='v604/RECYCLE_Greatest_Hits_of_SPITZ.jpg', upload='RECYCLE_Greatest_Hits_of_SPITZ.jpg', oldResolution='없음(재킷 이미지 없음 대체 타일)',
         editionNote='1999년 발매(POCH-1900) 재킷. 윗줄 「SPITZ RECYCLE Greatest Hits of」 다음의 마지막 단어가 SPITZ를 좌우로 뒤집은 거울 문자(글자 순서·모양 모두 반전)', verify='새 등록'),
    dict(key='cyclehit-1991-1997-2017', target={'type': 'edition', 'id': 'cyclehit-1991-1997', 'edition': 'cyclehit-1991-1997-2017'}, title='CYCLE HIT 1991-1997 (2017 리마스터)',
         original='v604/CYCLE_HIT_1991-1997_Spitz_Complete_Single_Collection_Remastered_2017.jpg', upload='CYCLE_HIT_1991-1997_Spitz_Complete_Single_Collection_Remastered_2017.jpg',
         oldResolution='229×232 (cyclehit-1991-1997-2017.jpg)', editionNote='2017 리마스터판 재킷 — 첨부 파일 이름(Remastered_2017) 기준, 기존 2017 저해상도와 대조(평균제곱오차 19.9). 2006판과 구도는 비슷하지만 다른 이미지',
         verify='이미지 대조(기존 2017 저해상도와 평균제곱오차)'),
    dict(key='cyclehit-1997-2005-2017', target={'type': 'edition', 'id': 'cyclehit-1997-2005', 'edition': 'cyclehit-1997-2005-2017'}, title='CYCLE HIT 1997-2005 (2017 리마스터)',
         original='v604/CYCLE_HIT_1997-2005_Spitz_Complete_Single_Collection_Remastered_2017.jpg', upload='CYCLE_HIT_1997-2005_Spitz_Complete_Single_Collection_Remastered_2017.jpg',
         oldResolution='229×232 (cyclehit-1997-2005-2017.jpg)', editionNote='2017 리마스터판 재킷 — 첨부 파일 이름(Remastered_2017) 기준, 기존 2017 저해상도와 대조(평균제곱오차 11.7). 2006판과 구도는 비슷하지만 다른 이미지',
         verify='이미지 대조(기존 2017 저해상도와 평균제곱오차)'),
]
REPL = {  # 기존 자산 교체(키 유지) — 2006 초회판
    'cyclehit-1991-1997': dict(original='v604/CYCLE_HIT_1991-1997_Spitz_Complete_Single_Collection_2006.jpg', upload='CYCLE_HIT_1991-1997_Spitz_Complete_Single_Collection_____.jpg',
                               editionNote='2006년 초회판(오리지널) 재킷 — v6.0.4에서 첨부 JPEG 원본으로 교체(이전 v5.6 WEBP와 같은 이미지, 평균제곱오차 1.3 — 재압축을 한 번 덜 거친 원본). 2017 리마스터판은 별도 자산 cyclehit-1991-1997-2017',
                               verify='이미지 대조(이전 자산과 평균제곱오차)'),
    'cyclehit-1997-2005': dict(original='v604/CYCLE_HIT_1997-2005_Spitz_Complete_Single_Collection_2006.jpg', upload='CYCLE_HIT_1997-2005_Spitz_Complete_Single_Collection_____.jpg',
                               editionNote='2006년 초회판(오리지널) 재킷 — v6.0.4에서 첨부 JPEG 원본으로 교체(이전 v5.6 WEBP와 같은 이미지, 평균제곱오차 1.3 — 재압축을 한 번 덜 거친 원본). 2017 리마스터판은 별도 자산 cyclehit-1997-2005-2017',
                               verify='이미지 대조(이전 자산과 평균제곱오차)'),
}


def info(rel):
    p = ORIG / rel
    b = p.read_bytes()
    im = Image.open(p)
    return {'ext': {'JPEG': 'jpg', 'WEBP': 'webp', 'PNG': 'png'}[im.format], 'format': im.format, 'size': list(im.size), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def main():
    rp = HERE / 'data/covers/spitz-covers.json'
    reg = json.loads(rp.read_text(encoding='utf-8'))
    A = {a['key']: a for a in reg['assets']}
    for k, x in REPL.items():
        a = A[k]
        if a['original'] != x['original']:   # 처음 교체할 때만 이력을 남긴다
            a.setdefault('replaced', []).append({'version': 'v6.0.4', 'original': a['original'], 'sha256': a['sha256'], 'size': a['size'], 'format': a['format'],
                                                'display': dict(a.get('display', {}))})
            a.pop('display', None)
        a.update({'original': x['original'], 'uploadName': x['upload'], 'archive': ARC, 'editionNote': x['editionNote'], 'verify': x['verify'], 'edition': '2006 초회판'}, **info(x['original']))
    for x in NEW:
        a = A.get(x['key'])
        if a is None:
            a = {'key': x['key']}
            reg['assets'].append(a)
            A[x['key']] = a
        a.update({'target': x['target'], 'title': x['title'], 'original': x['original'], 'uploadName': x['upload'], 'archive': ARC, 'oldResolution': x['oldResolution'],
                  'rights': R, 'editionNote': x['editionNote'], 'verify': x['verify'], **info(x['original'])})
        if x.get('quality'):
            a['quality'] = x['quality']
        if 'cyclehit' in x['key']:
            a['edition'] = '2017 리마스터'
    reg['total'] = len(reg['assets'])
    reg['about'] = ('재킷 이미지 자산 목록(v5.6 · v6.0 영상 재킷 21장 · v6.0.4 신규 4장·교체 2장). tools/covers_build.py가 hd(원본 그대로)·list(긴 변 480px 이하 WEBP, 확대 없음)를 만들고 '
                    '데이터 경로를 맞춘다. 원본이 바뀌면 list를 다시 만든다(display.listFrom). 권리는 모두 미확인.')
    reg['notProvided'] = ['shm-cd-collection', '정규 앨범 1~18집 (기존 자산 유지)']
    rp.write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding='utf-8')
    # 작품 데이터: 테마(재킷 색감 — 수동 보정) · RECYCLE 거울 문자 해설
    dp = HERE / 'data/spitz-discography.json'
    D = json.loads(dp.read_text(encoding='utf-8'))
    W = {w['id']: w for w in D['works']}
    W['hibari-no-kokoro-indies'].update(theme={'accent': '#3B5A96', 'soft': '#E9E3D6', 'on': '#FFFFFF'}, themeSource='manual',
                                         themeNote='v6.0.4 재킷 색감(제목 글자의 청색 · 왼쪽 아이보리 띠)에서 고른 뒤 대비 보정')
    W['recycle-greatest-hits'].update(theme={'accent': '#C23B2A', 'soft': '#FBE3D6', 'on': '#FFFFFF'}, themeSource='manual',
                                       themeNote='v6.0.4 재킷 색감(적색·주황 타일)에서 고른 뒤 대비 보정')
    W['recycle-greatest-hits']['note'] = ('싱글 13곡을 모은 베스트 앨범. CYCLE HIT 시리즈와는 별개의 작품. 재킷 윗줄 「SPITZ RECYCLE Greatest Hits of …」의 '
                                          '마지막 단어는 SPITZ를 좌우로 뒤집은 거울 문자다(재킷 이미지 확인). Billboard JAPAN 상품 페이지의 \'RECYCLE Greatest Hits of ZTIPS\'는 이 거울 문자를 일반 글자로 옮긴 표기로 보인다')
    dp.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding='utf-8')
    rr = HERE / 'data/releases/spitz/recycle-greatest-hits.json'
    rel = json.loads(rr.read_text(encoding='utf-8'))
    for row in rel['info']:
        if row[0] == '표기':
            row[1] = '재킷 윗줄 「SPITZ RECYCLE Greatest Hits of …」 — 마지막 단어가 SPITZ를 좌우로 뒤집은 거울 문자 (상품 페이지의 ZTIPS는 이를 일반 글자로 옮긴 표기)'
    rr.write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding='utf-8')
    cp = HERE / 'data/content/recycle-greatest-hits.json'
    c = json.loads(cp.read_text(encoding='utf-8'))
    for ch in c['story']['chapters']:
        if ch['id'] == 'ch-why':
            ch['body'][1] = ('같은 책에 따르면 제목은 멤버들이 정했고, 재킷과 마스터링 작업에도 멤버 전원이 입회했다(이 대목은 원문을 직접 보지 못하고 위키백과의 인용으로만 확인했다). '
                             '재킷 윗줄에는 분홍 글자 「SPITZ」 뒤에 제목 「RECYCLE Greatest Hits of」가 이어지고, 마지막 단어는 「SPITZ」를 좌우로 뒤집은 거울 문자(글자 순서와 모양이 모두 반전)로 쓰여 있다 — 재킷 이미지로 확인. '
                             '일부 상품 페이지가 제목을 「RECYCLE Greatest Hits of ZTIPS」로 적는 것은 이 거울 문자를 일반 글자로 옮긴 결과로 보인다.')
    cp.write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding='utf-8')
    print('assets', reg['total'])


if __name__ == '__main__':
    main()
