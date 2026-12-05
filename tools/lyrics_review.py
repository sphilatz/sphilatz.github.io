#!/usr/bin/env python3
"""가사 교차 검토 결정 적용 (연구용 도구, v5.5)

data/lyrics/review/<artist>/<slug>.txt (사람이 줄 단위로 검토한 결정)를 읽어
기존 홈페이지 판본(site)·첨부 TXT 판본(txt)에서 최종 통합 판본(final)을 만든다. 두 원본 판본은 바꾸지 않는다.

결정 파일 형식 — 한 줄에 한 트랙:
  NN 그룹 항목 | 항목 ; 그룹 항목 ...      (NN = 트랙 번호, '-' 만 있으면 검토했고 바꿀 것 없음)
  그룹  pT 발음 TXT 채택(번호[=유형])   pE 발음 교정(번호=유형=표기)   pA 원음 확인 필요(번호=메모)   pH 보류(번호=메모)
        kT 번역 TXT 채택(번호=유형)      kE 번역 교정(번호=유형=문장)   kH 보류(번호=메모)
  적지 않은 줄은 기존 홈페이지 판본을 유지한다.
  같은 트랙 안에서 원문·두 판본이 모두 같은 줄(반복 구절)에는 같은 결정이 적용된다.
결정 파일에 없는 트랙은 '미검토'로 남고, 보고서에서 검토 완료로 세지 않는다.

자동 표기 통일(발음): TXT 발음을 채택할 때 '-' 장음 기호는 앞 모음을 겹쳐 쓰는 사이트 관례로 펼친다. ちゃ·ちゅ·ちょ·じゃ·じゅ·じょ를 차·추·초·자·주·조로 쓴다(쟈·쥬·죠·챠·츄·쵸 → 자·주·조·차·추·초).
"""
import json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lyrics_ref import expand_dash

HERE = pathlib.Path(__file__).resolve().parent.parent
KO_TYPES = {'acc': '의미 정확성', 'nat': '자연스러운 표현', 'ctx': '문맥·연결', 'amb': '중의성·여지 보존', 'add': '원문에 없는 의미 제거',
            'rep': '반복 구절 일관성', 'sty': '문체·종결 일관성', 'typo': '오탈자'}
P_TYPES = {'read': '한자 읽기', 'ctx': '문맥에 따른 읽기', 'long': '장음', 'sok': '촉음', 'yoon': '요음', 'part': '조사 발음', 'space': '띄어쓰기',
           'eng': '영문 가사 처리', 'loan': '외래어 표기', 'typo': '오탈자', 'con': '표기 일관성'}
YOON = str.maketrans({'쟈': '자', '쥬': '주', '죠': '조', '챠': '차', '츄': '추', '쵸': '초', '쨔': '짜', '쮸': '쭈', '쬬': '쪼'})


def parse(path):
    out = {}
    if not path.exists():
        return out
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        no, _, rest = line.partition(' ')
        tid = 'track-%02d' % int(no)
        rec = out.setdefault(tid, {'pT': {}, 'pE': {}, 'pA': {}, 'pH': {}, 'kT': {}, 'kE': {}, 'kH': {}})
        rest = rest.strip()
        if rest in ('', '-'):
            continue
        for grp in rest.split(' ; '):
            grp = grp.strip()
            g, _, items = grp.partition(' ')
            if g not in rec:
                raise ValueError('%s: 알 수 없는 그룹 %r' % (path.name, g))
            for it in items.split(' | '):
                it = it.strip()
                if not it:
                    continue
                parts = it.split('=', 2)
                idx = int(parts[0])
                if g in ('pE', 'kE'):
                    if len(parts) < 3:
                        raise ValueError('%s %s: 교정은 번호=유형=문장 형식 — %r' % (path.name, tid, it))
                    rec[g][idx] = (parts[1], parts[2])
                elif g in ('pT', 'kT'):
                    rec[g][idx] = parts[1] if len(parts) > 1 else ''
                else:
                    rec[g][idx] = '='.join(parts[1:])
    return out


def apply(site_lines, txt_lines, dec):
    """site_lines/txt_lines: [[원문, 발음, 번역], ...]. txt_lines가 없으면(kettle) 사이트판만 검토.
    반환: final_lines, prov(줄마다 {'p': 출처, 'k': 출처, ...}), stats"""
    n = len(site_lines)
    txt = txt_lines if txt_lines and len(txt_lines) == n else None
    # 반복 구절 전파: (원문, 사이트 발음·번역, TXT 발음·번역)이 같은 줄끼리 묶는다
    sig = lambda i: (site_lines[i][0], site_lines[i][1], site_lines[i][2], txt[i][1] if txt else '', txt[i][2] if txt else '')
    groups = {}
    for i in range(n):
        groups.setdefault(sig(i), []).append(i)
    expand = {}
    for g in ('pT', 'pE', 'pA', 'pH', 'kT', 'kE', 'kH'):
        m = {}
        for idx, v in (dec or {}).get(g, {}).items():
            if idx >= n:
                raise ValueError('줄 번호 %d가 곡 길이 %d를 넘음' % (idx, n))
            for j in groups[sig(idx)]:
                m.setdefault(j, v)
        expand[g] = m
    final, prov = [], []
    for i in range(n):
        ja, sp, sk = site_lines[i]
        tp, tk = (txt[i][1], txt[i][2]) if txt else ('', '')
        p, pk, pt = sp, 'S', ''
        if i in expand['pE']:
            pt, p = expand['pE'][i]; pk = 'E'
        elif i in expand['pT']:
            p, pk, pt = expand_dash(tp), 'T', expand['pT'][i]   # TXT의 '-' 장음은 사이트 관례(모음 반복)로 펼친다
        styled = p.translate(YOON)
        if styled != p:
            p = styled
            pk = pk + '+yoon'
        k, kk, kt = sk, 'S', ''
        if i in expand['kE']:
            kt, k = expand['kE'][i]; kk = 'E'
        elif i in expand['kT']:
            k, kk, kt = tk, 'T', expand['kT'][i]
        final.append([ja, p, k])
        pr = {'p': pk, 'k': kk}
        if pt:
            pr['pt'] = pt
        if kt:
            pr['kt'] = kt
        if i in expand['pA']:
            pr['audio'] = expand['pA'][i]
        if i in expand['pH']:
            pr['pHold'] = expand['pH'][i]
        if i in expand['kH']:
            pr['kHold'] = expand['kH'][i]
        if txt:
            pr['pSame'] = (sp == tp)
            pr['kSame'] = (sk == tk)
        prov.append(pr)
    return final, prov


def stats(prov):
    c = {'lines': len(prov), 'p': {'S': 0, 'T': 0, 'E': 0, 'style': 0}, 'k': {'S': 0, 'T': 0, 'E': 0},
         'pTypes': {}, 'kTypes': {}, 'audio': 0, 'hold': 0}
    for pr in prov:
        base = pr['p'].split('+')[0]
        c['p'][base] += 1
        if '+yoon' in pr['p']:
            c['p']['style'] += 1
            c['pTypes']['yoon'] = c['pTypes'].get('yoon', 0) + 1
        if pr.get('pt'):
            c['pTypes'][pr['pt']] = c['pTypes'].get(pr['pt'], 0) + 1
        c['k'][pr['k']] += 1
        if pr.get('kt'):
            c['kTypes'][pr['kt']] = c['kTypes'].get(pr['kt'], 0) + 1
        c['audio'] += 'audio' in pr
        c['hold'] += ('pHold' in pr) + ('kHold' in pr)
    return c
