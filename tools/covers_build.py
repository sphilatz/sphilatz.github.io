#!/usr/bin/env python3
"""고해상도 재킷 자산 관리 (v5.6 · v6.0: 영상 작품 재킷 target.type=video · v6.0.4: 원본 교체 시 list 재생성·고아 파일 정리·quality)

data/covers/<artist>-covers.json(자산 목록)을 기준으로
  · assets/covers/<artist>/hd/<key>.<ext>   — 상세 페이지용: 원본 파일을 바이트 그대로 복사(재압축·크롭·확대 없음)
  · assets/covers/<artist>/list/<key>.webp  — 목록용 파생 이미지: 긴 변 480px 이하로 축소(확대 없음, 비율 유지)
를 만들고, 디스코그래피·싱글 데이터의 cover / coverLarge 경로를 자산 목록에 맞춘다(다시 빌드해도 저해상도로 돌아가지 않게).
원본은 연구용 패키지 _private/cover_originals/ 에 원래 파일명 그대로 보관한다(공개용에는 넣지 않는다).
사용: python3 tools/covers_build.py [<artist>]   (인자가 없으면 status: active이면서 data/covers/<artist>-covers.json이 있는 아티스트 모두)
원본 위치(v8.0): 스핏츠 _private/cover_originals/<original> · 새 아티스트 _private/cover_originals/<artist>/<original>"""
import hashlib, json, pathlib, shutil, sys
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
import artist_profile as AP
LIST_MAX = 480


def main(artist='spitz'):
    # v8.0: 원본 폴더는 아티스트 프로필이 정한다 — 스핏츠(호환 모드) _private/cover_originals/, 새 아티스트 _private/cover_originals/<artist>/
    ORIG = AP.get(artist).cover_originals
    reg_p = HERE / 'data/covers' / (artist + '-covers.json')
    reg = json.loads(reg_p.read_text(encoding='utf-8'))
    out_hd, out_list = HERE / 'assets/covers' / artist / 'hd', HERE / 'assets/covers' / artist / 'list'
    out_hd.mkdir(parents=True, exist_ok=True); out_list.mkdir(parents=True, exist_ok=True)
    have_orig = ORIG.exists()
    for a in reg['assets']:
        hd = out_hd / (a['key'] + '.' + a['ext'])
        src = ORIG / a['original']
        if have_orig and src.exists():
            data = src.read_bytes()
            if hashlib.sha256(data).hexdigest() != a['sha256']:
                raise SystemExit('원본 해시 불일치: ' + a['original'])
            if not hd.exists() or hd.read_bytes() != data:
                hd.write_bytes(data)
        elif not hd.exists():
            raise SystemExit('원본도 hd 파일도 없음: ' + a['key'])
        if hashlib.sha256(hd.read_bytes()).hexdigest() != a['sha256']:
            raise SystemExit('hd 파일이 원본과 다름: ' + a['key'])
        li = out_list / (a['key'] + '.webp')
        # v6.0.4: 원본이 바뀌면(교체 이력이 있거나 기록된 listFrom이 다르면) 목록용 파생 이미지를 다시 만든다 — 예전 저화질 파생본이 남지 않게
        prev = (a.get('display') or {}).get('listFrom')
        stale = (prev is not None and prev != a['sha256']) or (prev is None and a.get('replaced') and not (a.get('display') or {}).get('list'))
        if not li.exists() or stale:
            im = Image.open(hd)
            im = im.convert('RGB')
            if max(im.size) > LIST_MAX:
                im.thumbnail((LIST_MAX, LIST_MAX), Image.LANCZOS)
            im.save(li, 'WEBP', quality=84, method=6)
        a['display'] = {'hd': 'hd/%s.%s' % (a['key'], a['ext']), 'list': 'list/%s.webp' % a['key'], 'listSize': list(Image.open(li).size), 'listFrom': a['sha256']}
    # 자산 목록에 없는 hd·list 파일(형식이 바뀐 예전 원본 등)은 지운다
    want = {a['display']['hd'] for a in reg['assets']} | {a['display']['list'] for a in reg['assets']}
    for d_ in (out_hd, out_list):
        for f in sorted(d_.iterdir()):
            if f.is_file() and '%s/%s' % (d_.name, f.name) not in want:
                f.unlink()
                print('삭제(자산 목록에 없음):', '%s/%s' % (d_.name, f.name))
    reg_p.write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    # 데이터 경로 반영
    D_p = HERE / ('data/%s-discography.json' % artist)
    D = json.loads(D_p.read_text(encoding='utf-8'))
    by = {}
    for a in reg['assets']:
        by[(a['target']['type'], a['target']['id'], a['target'].get('edition'))] = a
        for sh in a.get('sharedWith', []):
            by[(sh['type'], sh['id'], sh.get('edition'))] = a
    n = 0
    for w in D['works']:
        a = by.get(('work', w['id'], None))
        if a:
            w['cover'], w['coverLarge'] = a['display']['list'], a['display']['hd']
            w['coverQuality'], w['coverAsset'] = a.get('quality', 'high'), a['key']
            w.pop('coverLarge@low', None)
            n += 1
        for e in w.get('editions', []):
            a = by.get(('edition', w['id'], e['id']))
            if a:
                e['cover'], e['coverLarge'], e['coverQuality'], e['coverAsset'] = a['display']['list'], a['display']['hd'], a.get('quality', 'high'), a['key']
                n += 1
    D_p.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    S_p = HERE / ('data/singles/%s.json' % artist)
    if S_p.exists():
        S = json.loads(S_p.read_text(encoding='utf-8'))
        for s in S['singles']:
            a = by.get(('single', s['id'], None))
            if a:
                s['cover'], s['coverLarge'], s['coverAsset'] = a['display']['list'], a['display']['hd'], a['key']
                n += 1
        S_p.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    # v6.0: 라이브·영상 작품(data/live/<artist>.json)
    L_p = HERE / ('data/live/%s.json' % artist)
    if L_p.exists():
        L = json.loads(L_p.read_text(encoding='utf-8'))
        for v in L['videos']:
            a = by.get(('video', v['slug'], None))
            if a:
                v['cover'], v['coverLarge'], v['coverAsset'], v['coverSize'] = a['display']['list'], a['display']['hd'], a['key'], a['size']
                v['coverRights'] = a['rights']
                n += 1
        L_p.write_text(json.dumps(L, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    return reg, n


if __name__ == '__main__':
    # 사용: covers_build.py [<artist>]  — 인자가 없으면 status: active이면서 자산 목록이 있는 아티스트 모두(v8.0)
    for aid in (sys.argv[1:2] or [a.id for a in AP.active() if a.data('covers').exists()]):
        reg, n = main(aid)
        print(aid, 'assets', len(reg['assets']), 'data paths updated', n)
