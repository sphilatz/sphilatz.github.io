#!/usr/bin/env python3
"""STEP 07 (v6.0) — 라이브·영상 데이터 생성 → data/live/spitz.json

입력(사람이 정리한 조사 결과): _work60/research/official_videos.md · personal_setlists.md · sources60.jsonl
이 스크립트 안의 표는 위 조사 노트를 옮긴 것이다(추정 값 없음). 확인되지 않은 값은 None과 상태 표기로 남긴다.
곡 연결: tools/songs_build.key + data/songs/spitz-overrides.json aliases. 레지스트리에 없는 제목은 song=None, unmatched 목록에 기록.
"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE / 'tools'))
from songs_build import key as skey

SONGS = {s['id']: s for s in json.loads((HERE / 'data/songs/spitz.json').read_text(encoding='utf-8'))['songs']}
ALIAS = json.loads((HERE / 'data/songs/spitz-overrides.json').read_text(encoding='utf-8'))['aliases']
SRC = {json.loads(l)['id']: json.loads(l) for l in (HERE / '_work60/research/sources60.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
UNMATCHED = {}

# ---------------------------------------------------------------- 공연(Concert)
# basis: official = 공식 영상 페이지의 녹음 표기 / user = 사용자 제공 개인 목록(공식 페이지 미표기) / external = 판매처·언론 등
C = {}


def concert(cid, date, venue, event=None, tour=None, kind='concert', basis='official', sources=(), note=None, setlist=None, evidence=None, **extra):
    # v6.0.1: 근거를 속성별로 나눈다 — evidence ⊂ {official 공식 자료, operator 운영자 직접 검증, external 외부 자료}. basis는 대표 근거(표시 순서용)
    ev = list(evidence or [basis])
    C[cid] = dict({'id': cid, 'date': date, 'venue': venue, 'event': event, 'tour': tour, 'kind': kind, 'basis': basis, 'evidence': ev,
                   'officialAnnounced': 'official' in ev, 'operatorVerified': 'operator' in ev,
                   'sources': list(sources), 'note': note, 'setlist': setlist or {'status': 'video-contents', 'note': '영상·음원에 수록된 곡만 확인. 전체 세트리스트는 확인하지 못함'}}, **extra)


U = ('user_setlists',)
UN = '곡별 공연일·회장은 아카이브 운영자가 직접 검증한 정보(공식 영상 페이지에는 곡별 녹음 정보가 없다 — 공식 발표 정보로 표시하지 않음)'
concert('c1991-06-15-theatre-sunmall', '1991-06-15', 'シアターサンモール', basis='operator', sources=U, note=UN)
concert('c1992-04-25-yomiuri-hall', '1992-04-25', 'よみうりホール', basis='operator', sources=U, note=UN)
concert('c1993-11-27-kosei-nenkin', '1993-11-27', '東京厚生年金会館', basis='operator', sources=U, note=UN)
concert('c1994-11-28-shibuya-kokaido', '1994-11-28', '渋谷公会堂', basis='operator', sources=U, note=UN)
concert('c1996-02-17-nhk-hall', '1996-02-17', 'NHKホール', basis='operator', sources=U, note=UN)
concert('c1996-05-26-nagoya-century', '1996-05-26', '名古屋センチュリーホール', basis='operator', sources=U, note=UN)
concert('c1996-08-31-teatron', '1996-08-31', '志度町野外音楽広場テアトロン', basis='operator', sources=U, note=UN)
concert('c1997-03-23-nhk-hall', '1997-03-23', 'NHKホール', basis='operator', sources=U, note=UN)
concert('c1997-08-24-koiwai', '1997-08-24', '小岩井農場特設会場', basis='operator', sources=U, note=UN)
concert('c1998-10-28-hiroshima-yuchokin', '1998-10-28', '広島郵便貯金ホール', basis='operator', sources=U, note=UN)
concert('c1998-11-16-akasaka-blitz', '1998-11-16', '赤坂BLITZ', basis='operator', sources=U, note=UN)
concert('c2000-09-23-akasaka-blitz', '2000-09-23', '赤坂BLITZ', tour='SPITZ JAMBOREE TOUR "放浪2000"', sources=('off_video_08', 'off_video_13', 'user_setlists'), evidence=['official', 'operator'],
        note='『放浪隼純情双六』 공식 표기. 『ジャンボリー・デラックス』 29~31의 같은 날짜·회장은 운영자 검증 자료 — 같은 공연 기록을 함께 쓴다')
concert('c2001-05-17-shibuya-kokaido', '2001-05-17', '渋谷公会堂', tour='SPITZ JAMBOREE TOUR "隼2001"', sources=('off_video_08', 'off_video_13', 'user_setlists'), evidence=['official', 'operator'])
concert('c2001-11-28-shibuya-kokaido', '2001-11-28', '渋谷公会堂', tour='SPITZ HAYABUSA JAMBOREE TOUR "純情2001"', sources=('off_video_08', 'off_video_13', 'user_setlists'), evidence=['official', 'operator'])
concert('c2003-01-23-nhk-hall', '2003-01-23', 'NHKホール', tour='SPITZ JAMBORE TOUR "双六2002-2003"', sources=('off_video_08', 'off_video_13', 'user_setlists'), evidence=['official', 'operator'],
        note='투어명 JAMBORE는 공식 페이지 표기 그대로')
concert('c2003-05-06-kawaguchi-lilia', '2003-05-06', '川口リリア・メインホール', tour='SPITZ JAMBORE TOUR "双六2002-2003"', sources=('off_video_08', 'off_video_13', 'user_setlists'), evidence=['official', 'operator'],
        note='투어명 JAMBORE는 공식 페이지 표기 그대로')
concert('c2005-11-27-zepp-tokyo', '2005-11-27', 'ZEPP TOKYO', tour='SPITZ JAMBOREE TOUR "あまったれ2005"', sources=('off_video_12',))
concert('c2008-03-12-kanagawa-kenmin', '2008-03-12', '神奈川県民ホール', tour='SPITZ JAMBOREE TOUR 2007-2008 "さざなみOTR"', sources=('off_video_10',))
concert('c2008-12-02-koriyama', '2008-12-02', '郡山市民文化センター 大ホール', tour='SPITZ JAMBOREE TOUR 2007-2008 "さざなみOTR"', sources=('off_video_10',))
concert('c2009-01-18-saitama-super-arena', '2009-01-18', 'さいたまスーパーアリーナ', tour='SPITZ JAMBOREE TOUR 2009 "さざなみOTR カスタム"', sources=('off_video_10',))
concert('c2010-06-23-kanagawa-kenmin', '2010-06-23', '神奈川県民ホール', tour='SPITZ JAMBOREE TOUR 2010', sources=('off_video_12',))
concert('c2011-07-03-saitama-super-arena', '2011-07-03', 'さいたまスーパーアリーナ', tour='SPITZ JAMBOREE TOUR 2011 "とげまリーナ"', sources=('off_video_12',))
concert('c2013-09-14-yokohama-akarenga', '2013-09-14', '横浜赤レンガ倉庫 赤レンガパーク 野外特設ステージ', event='スピッツ 横浜サンセット2013', kind='concert',
        basis='operator', evidence=['operator', 'external'], sources=('operator_v601', 'user_setlists', 'jorudan_82951', 'utaten_327', 'rockinon_193998', 'livefans_96335'),
        note='공연일·회장은 운영자 직접 검증(극장판 안내·공연 데이터베이스와도 일치). 16년 만의 단독 야외 공연, 관객 약 15,000명(2015년 극장판 안내 기사)',
        setlist={'status': 'full-confirmed', 'count': 23, 'videoOrder': 'operator',
                 'note': '영상 수록 순서 23곡은 운영자 검증. 극장판 안내로 오프닝~앙코르 23곡·MC 무삭제 확인. 실제 현장 공연 순서는 영상 수록 순서와 따로 다루며 이번 자료로 확정하지 않음'})
concert('c2014-02-18-omiya-sonic-city', '2014-02-18', '大宮ソニックシティ 大ホール', tour='SPITZ JAMBOREE TOUR 2013-2014 "小さな生き物"', basis='operator', evidence=['operator', 'external'],
        sources=('operator_v601', 'user_setlists', 'joshin_upxh1020'), note='공식 영상 페이지에는 공연일·회장 표기가 없다. 운영자 직접 검증 정보이며, 판매처 상품 설명·공식 레이블 채널 영상 설명(2014年2月18日 大宮ソニックシティ公演を収録)과도 일치',
        setlist={'status': 'video-contents', 'count': 22, 'note': '본편 21곡+앙코르 1곡을 한 공연으로 구성(판매처 설명). 이 공연의 전체 세트리스트와 같은지는 확인하지 못함'})
concert('c2014-07-10-budokan', '2014-07-10', '日本武道館', event='THE GREAT JAMBOREE 2014 "FESTIVARENA"', sources=('off_video_15', 'operator_v601'), evidence=['official', 'operator'],
        note='같은 공연 이름의 전날(7.9) 무도관 공연 리포트가 있으나 영상 수록일은 7.10 — 서로 다른 날로 구분')
concert('c2014-07-09-budokan', '2014-07-09', '日本武道館', event='THE GREAT JAMBOREE 2014 "FESTIVARENA"', basis='operator', evidence=['operator', 'external'],
        sources=('operator_v601', 'off_video_15', 'utanet_1172'),
        note='デラックスエディション LIVE CD 특전 2곡의 녹음 공연. 공식 페이지는 「別日収録」만 표기 — 날짜·회장은 운영자 직접 검증(같은 날 무도관 공연 리포트가 있음). 본편(7.10)과 다른 날',
        setlist={'status': 'bonus-audio', 'count': 2, 'note': '특전 LIVE CD 음원 2곡만 수록. 이 공연의 세트리스트는 다루지 않음'})
concert('c2016-09-13-chiba-bunka', '2016-09-13', '千葉県文化会館', tour='SPITZ JAMBOREE TOUR 2016 "醒 め な い"', sources=('off_video_16', 'operator_v601'), evidence=['official', 'operator'])
concert('c2017-08-23-yokohama-arena', '2017-08-23', '横浜アリーナ', tour='SPITZ 30th ANNIVERSARY TOUR "THIRTY30FIFTY50"', sources=('off_video_17', 'operator_v601'), evidence=['official', 'operator'],
        setlist={'status': 'bonus-audio', 'count': 2, 'note': 'Deluxe Edition LIVE CD 특전 음원 2곡만 수록'})
concert('c2017-08-24-yokohama-arena', '2017-08-24', '横浜アリーナ', tour='SPITZ 30th ANNIVERSARY TOUR "THIRTY30FIFTY50"', sources=('off_video_17', 'operator_v601'), evidence=['official', 'operator'])
concert('c2020-11-26-tokyo-garden-theater', '2020-11-26', '東京ガーデンシアター', event='スピッツ コンサート 2020 "猫ちぐらの夕べ"', sources=('off_video_18', 'operator_v601', 'pia_138889', 'pia_243333'), evidence=['official', 'operator', 'external'],
        note='한 번뿐인 콘서트. 입장 인원 제한·전석 착석 조건', setlist={'status': 'video-contents', 'count': 20, 'note': '본편 17곡+앙코르 3곡. 공연 전체와 같은지는 확인하지 못함'})
concert('c2021-06-19-pia-arena-mm', '2021-06-19', 'ぴあアリーナMM', tour='SPITZ JAMBOREE TOUR 2021 "NEW MIKKE"', sources=('off_video_19', 'operator_v601', 'pia_237876'), evidence=['official', 'operator', 'external'])
concert('c-mikke-genepro-kodaira', None, '小平市民文化会館', tour='SPITZ JAMBOREE TOUR 2019-2020 "MIKKE"', kind='rehearsal', sources=('off_video_19', 'operator_v601', 'ototoy_107723'),
        evidence=['official', 'operator'], recordingType='ホール公演ゲネプロ音源',
        note='홀 공연을 위한 ゲネプロ(최종 리허설) 음원 — 관객 공연이 아니다. 녹음일은 공식·운영자 자료 모두 표기 없음(만들지 않음)',
        setlist={'status': 'rehearsal-audio', 'count': 2, 'note': '초회 한정판 LIVE CD 특전 음원 2곡'})
concert('c2022-11-13-pia-arena-mm', '2022-11-13', 'ぴあアリーナMM', tour='Spitzbergen 30th Anniversary Tour "GO!GO!スカンジナビア vol.8"', kind='fanclub', basis='operator', evidence=['operator', 'external'],
        sources=('operator_v601', 'user_library', 'off_video_20', 'livefans_group_198873'),
        note='수록 공연일·회장은 운영자 직접 검증(공식 페이지 미표기). 투어 5공연(ぴあアリーナMM 3회·ワールド記念ホール 2회) 중 같은 날 공연 기록이 공연 데이터베이스에도 있음')
concert('c2021-10-26-obihiro', '2021-10-26', '旧双葉幼稚園園舎', event='優しいスピッツ a secret session in Obihiro', kind='session', basis='operator', evidence=['operator', 'external'],
        sources=('operator_v601', 'eiga_98948', 'bbj_107984'), place='北海道 帯広',
        note='관객 없는 촬영용 라이브 세션. 녹화일은 운영자 직접 검증(언론 자료는 「2021년 10월」까지 표기 — 서로 맞음)',
        setlist={'status': 'program', 'count': 15, 'note': '방송·극장판 수록 15곡(CD 15곡과 같은 목록)'})
concert('c-unknown', None, None, kind='unknown', basis='official', note='공연일·회장 표기가 없는 수록')

# ---------------------------------------------------------------- 곡 연결


def link(title):
    t = title
    if t in ALIAS:
        a = ALIAS[t]
        return skey(a['song']), a.get('version')
    k = skey(t)
    if k in SONGS:
        return k, None
    return None, None


def item(no, title, kind='song', concert=None, encore=False, label=None, note=None, show=None, discTrack=None, bonus=False, titleNote=None):
    sid, ver = link(title) if kind in ('song', 'spot', 'mv') else (None, None)
    if kind in ('song', 'mv') and sid is None:
        UNMATCHED.setdefault(title, []).append(no)
    it = {'no': no, 'label': label or ('%02d' % no if isinstance(no, int) else str(no)), 'title': title, 'kind': kind, 'song': sid}
    if ver:
        it['version'] = ver
    if concert:
        it['concert'] = concert
    if encore:
        it['encore'] = True
    if note:
        it['note'] = note
    if titleNote:
        it['titleNote'] = titleNote
    if discTrack is not None:   # v6.0.1: 실제 CD 트랙 번호(디스크 안 번호) — no는 기존 내부 번호(앵커 유지), seq는 전체 연속 번호
        it['discTrack'], it['seq'], it['label'] = discTrack, no, '%02d' % discTrack
    if bonus:
        it['bonus'] = True
    return it


def seq(titles, concert=None, kind='song', start=1):
    return [item(i + start, t, kind=kind, concert=concert) for i, t in enumerate(titles)]


def split(s):
    return [x.strip() for x in s.split('/')]


def encores(titles, concert, start_no):
    return [item(start_no + i, t, concert=concert, encore=True, label='EN%d' % (i + 1)) for i, t in enumerate(titles)]


# ---------------------------------------------------------------- 영상 작품(Video Release)
V = []


def video(**k):
    k.setdefault('screenings', [])
    k.setdefault('holds', [])
    k.setdefault('media', [])
    k.setdefault('related', [])
    V.append(k)


OFF = lambda n: 'off_video_%02d' % n
FMT_NOTE = '공식 페이지에 형태 표기 없음'

# 1. ソラトビデオ
video(slug='soratovideo', officialNo=[1], title='ソラトビデオ', fullTitle='1st VIDEO CLIPS ソラトビデオ', subtype='mv', date='1995-04-26',
      editions=[{'id': 'vhs', 'label': 'VIDEO', 'date': '1995-04-26', 'formats': ['VHS'], 'catalog': 'POVH-1046', 'note': '공식 페이지 표기 (Video)'}],
      discs=[{'id': 'v1', 'label': 'VIDEO', 'kind': 'video', 'items': seq(['スパイダー', '青い車', '空も飛べるはず', '君が思い出になる前に', '裸のままで', 'ロビンソン'], kind='mv') +
              [item(7, 'ドルフィン・ラブ', concert='c-unknown', label='07', note='공식 표기 「ドルフィン・ラブ(LIVE)」 — 라이브 영상. 공연일·회장 표기 없음',
                    titleNote='영상 표기 「ドルフィン・ラブ」 = 『Crispy!』 수록 「ドルフィン・ラヴ」(같은 곡 — 표기 차이)')]}],
      overview=[['스핏츠의 첫 뮤직비디오 모음. 「スパイダー」부터 「ロビンソン」까지 6편의 뮤직비디오 뒤에 라이브 영상 「ドルフィン・ラブ」가 붙어 있다.', [OFF(1)]],
                ['「ドルフィン・ラブ」는 앨범 『Crispy!』의 「ドルフィン・ラヴ」와 같은 곡이다(영상 쪽 표기 「ラブ」를 그대로 두고 같은 곡으로 연결). 녹음 공연 정보는 공식 페이지에 없어 비워 둔다.', [OFF(1)]]],
      sources=[OFF(1), 'off_video_list'])
# 2. JAMBOREE 1
video(slug='jamboree-1', officialNo=[2], title='JAMBOREE 1', fullTitle='1st LIVE VIDEO JAMBOREE 1', subtype='live', date='1996-10-10',
      editions=[{'id': 'vhs', 'label': 'VIDEO', 'date': '1996-10-10', 'formats': [], 'catalog': 'POVH-1052', 'note': FMT_NOTE}],
      discs=[{'id': 'v1', 'label': 'VIDEO', 'kind': 'video', 'items': seq(split('恋は夕暮れ / 魔女旅に出る / 惑星のかけら / 名前をつけてやる / スパイダー / ベビーフェイス / 迷子の兵隊 / うめぼし / ラズベリー / チェリー / ヒバリのこころ / 不死身のビーナス'), concert='c-unknown')}],
      overview=[['첫 라이브 비디오. 공식 페이지에는 12곡의 곡순만 있고 녹음 공연일·회장 표기가 없다.', [OFF(2)]],
                ['1~11곡은 2001년 『ジャンボリー・デラックス』 1~11곡과 곡순이 같다. 다만 같은 녹음(같은 공연·같은 테이크)인지는 확인하지 못해 공연 정보를 옮겨 적지 않았다.', [OFF(2), OFF(7)]]],
      holds=['JAMBOREE 1 ↔ ジャンボリー・デラックス 1~11 동일 녹음 여부 미확인 — 디스크 실물·크레디트 확인 필요'],
      sources=[OFF(2), OFF(7), 'off_video_list'])
# 3. ソラトビデオ2
video(slug='soratovideo-2', officialNo=[3], title='ソラトビデオ2', fullTitle='2nd VIDEO CLIPS ソラトビデオ2', subtype='mv', date='1997-07-07',
      editions=[{'id': 'vhs', 'label': 'VIDEO', 'date': '1997-07-07', 'formats': [], 'catalog': 'POVH-1057', 'note': FMT_NOTE}],
      discs=[{'id': 'v1', 'label': 'VIDEO', 'kind': 'video', 'items': [item(1, '涙がキラリ☆', 'mv'), item(2, 'ハチミツ', 'mv'), item(3, 'あじさい通り', 'spot', note='공식 표기 「あじさい通り(15\" TV SPOT)」 — 15초 TV 광고'),
                                                                  item(4, '愛のことば', 'mv'), item(5, '渚', 'mv'), item(6, 'スカーレット', 'mv'), item(7, 'インディゴ地平線', 'mv'), item(8, '夢じゃない', 'mv'),
                                                                  item(9, 'チェリー', 'spot', note='공식 표기 「チェリー(15\" TV SPOT)」 — 15초 TV 광고'), item(10, 'チェリー', 'mv')]}],
      overview=[['두 번째 뮤직비디오 모음. 뮤직비디오 8편 사이에 15초 TV 광고 2편(「あじさい通り」 「チェリー」)이 들어 있다.', [OFF(3)]]],
      sources=[OFF(3), 'off_video_list'])
# 4. JAMBOREE 2
video(slug='jamboree-2', officialNo=[4], title='JAMBOREE 2', fullTitle='2nd LIVE VIDEO JAMBOREE 2', subtype='live', date='1999-04-07',
      editions=[{'id': 'vhs', 'label': 'VIDEO', 'date': '1999-04-07', 'formats': [], 'catalog': 'POVH-1076', 'note': FMT_NOTE}],
      discs=[{'id': 'v1', 'label': 'VIDEO', 'kind': 'video', 'items': seq(split('花泥棒 / ナナへの気持ち / 渚 / ハヤテ / ほうき星 / 恋のうた / 猫になりたい / センチメンタル / スーパーノヴァ / トンガリ\'95 / ハイファイ・ローファイ / バニーガール / クリスピー'), concert='c-unknown') +
              [item(14, 'アナキスト', concert='c-unknown', label='Bonus', note='공식 표기 「Bonus track アナキスト」')]}],
      overview=[['두 번째 라이브 비디오. 13곡과 보너스 트랙 「アナキスト」. 공식 페이지에는 녹음 공연일·회장 표기가 없다.', [OFF(4)]],
                ['13곡은 『ジャンボリー・デラックス』 16~28곡과 곡순이 같지만, 같은 녹음인지는 확인하지 못했다. 「アナキスト」는 이 아카이브의 음반 곡 목록에 없는 제목이다.', [OFF(4), OFF(7)]]],
      holds=['JAMBOREE 2 ↔ ジャンボリー・デラックス 16~28 동일 녹음 여부 미확인', 'アナキスト: 원곡·녹음 정보 미확인'],
      sources=[OFF(4), OFF(7), 'off_video_list'])
# 5. ソラトビデオ3
video(slug='soratovideo-3', officialNo=[5], title='ソラトビデオ3', fullTitle='3rd VIDEO CLIPS ソラトビデオ3', subtype='mv', date='2000-09-06',
      editions=[{'id': 'vhs', 'label': 'VIDEO', 'date': '2000-09-06', 'formats': ['VHS'], 'catalog': 'UPVH-1001', 'note': '공식 표기 VIDEO'},
                {'id': 'dvd', 'label': 'DVD', 'date': '2000-09-06', 'formats': ['DVD'], 'catalog': 'UPBH-1009'}],
      discs=[{'id': 'v1', 'label': 'VIDEO / DVD', 'kind': 'video', 'items': seq(split('メモリーズ / 放浪カモメはどこまでも / ホタル / 流れ星 / 愛のしるし / スピカ / 楓 / 冷たい頬 / 運命の人'), kind='mv')}],
      overview=[['세 번째 뮤직비디오 모음. VIDEO와 DVD가 같은 날 나왔다(수록 내용은 공식 페이지에서 하나로 표기).', [OFF(5)]]],
      sources=[OFF(5), 'off_video_list'])
# 6. ソラトビデオ・カスタム
video(slug='soratovideo-custom', officialNo=[6], title='ソラトビデオ・カスタム', fullTitle='Video Clips Chronicle 1991-2001 ソラトビデオ・カスタム', subtype='mv', date='2001-06-06',
      editions=[{'id': 'dvd', 'label': '단일 판', 'date': '2001-06-06', 'formats': [], 'catalog': 'UPBH-1025', 'note': FMT_NOTE + '. UPBH는 같은 시기 『ソラトビデオ3』 DVD 품번과 같은 계열'}],
      discs=[{'id': 'v1', 'label': 'DISC', 'kind': 'video', 'items': seq(split('ヒバリのこころ / 裸のままで / 君が思い出になる前に / 空も飛べるはず / 青い車 / スパイダー / ロビンソン / 涙がキラリ☆ / チェリー / 渚'), kind='mv') +
              [item(11, 'TV SPOT CUSTOM 1', 'spot')] + seq(split('スカーレット / 夢じゃない / 運命の人 / 冷たい頬 / 楓 / ホタル / メモリーズ'), kind='mv', start=12) +
              [item(19, 'TV SPOT CUSTOM 2', 'spot'), item(20, '遥か', 'mv')]}],
      overview=[['1991~2001년 뮤직비디오 연대기. 『ジャンボリー・デラックス』와 같은 날 발매됐다. 뮤직비디오 18편과 TV 광고 모음 2편(TV SPOT CUSTOM 1·2)으로 구성된다.', [OFF(6)]]],
      related=[('jamboree-deluxe', '같은 날 발매된 라이브 연대기')], sources=[OFF(6), 'off_video_list'])
# 7. ジャンボリー・デラックス
DLX = [('恋は夕暮れ', 'c1996-05-26-nagoya-century'), ('魔女旅に出る', 'c1996-05-26-nagoya-century'), ('惑星のかけら', 'c1996-02-17-nhk-hall'), ('名前をつけてやる', 'c1996-02-17-nhk-hall'),
       ('スパイダー', 'c1996-02-17-nhk-hall'), ('ベビーフェイス', 'c1996-05-26-nagoya-century'), ('迷子の兵隊', 'c1996-05-26-nagoya-century'), ('うめぼし', 'c1996-05-26-nagoya-century'),
       ('ラズベリー', 'c1996-05-26-nagoya-century'), ('チェリー', 'c1996-05-26-nagoya-century'), ('ヒバリのこころ', 'c1996-02-17-nhk-hall'), ('田舎の生活', 'c1994-11-28-shibuya-kokaido'),
       ('日なたの窓に憧れて', 'c1993-11-27-kosei-nenkin'), ('ナイフ', 'c1992-04-25-yomiuri-hall'), ('死にもの狂いのカゲロウを見ていた', 'c1991-06-15-theatre-sunmall'),
       ('花泥棒', 'c1997-03-23-nhk-hall'), ('ナナへの気持ち', 'c1997-03-23-nhk-hall'), ('渚', 'c1997-03-23-nhk-hall'), ('ハヤテ', 'c1997-03-23-nhk-hall'), ('ほうき星', 'c1997-03-23-nhk-hall'),
       ('恋のうた', 'c1996-08-31-teatron'), ('猫になりたい', 'c1997-08-24-koiwai'), ('センチメンタル', 'c1998-11-16-akasaka-blitz'), ('スーパーノヴァ', 'c1998-11-16-akasaka-blitz'),
       ('トンガリ\'95', 'c1998-11-16-akasaka-blitz'), ('ハイファイ・ローファイ', 'c1998-11-16-akasaka-blitz'), ('バニーガール', 'c1998-11-16-akasaka-blitz'), ('クリスピー', 'c1998-10-28-hiroshima-yuchokin'),
       ('ロビンソン', 'c2000-09-23-akasaka-blitz'), ('ジュテーム？', 'c2000-09-23-akasaka-blitz'), ('夢追い虫', 'c2000-09-23-akasaka-blitz')]
video(slug='jamboree-deluxe', officialNo=[7], title='ジャンボリー・デラックス', fullTitle='Live Chronicle 1991-2000 ジャンボリー・デラックス', subtype='live-comp', date='2001-06-06',
      editions=[{'id': 'dvd', 'label': '단일 판', 'date': '2001-06-06', 'formats': [], 'catalog': 'UPBH-1026', 'note': FMT_NOTE}],
      discs=[{'id': 'v1', 'label': 'DISC', 'kind': 'video', 'perTrackBasis': 'user',
              'items': [item(i + 1, t, concert=c, label=('Bonus' if i == 30 else None), note=('공식 표기 「夢追い虫 (bonus track)」' if i == 30 else None)) for i, (t, c) in enumerate(DLX)]}],
      overview=[['1991~2000년 라이브 연대기. 31곡(마지막 「夢追い虫」는 보너스 트랙)이 실렸고, 『ソラトビデオ・カスタム』과 같은 날 나왔다.', [OFF(7)]],
                ['공식 페이지에는 곡별 공연일·회장이 없다. 이 페이지의 곡별 공연 정보는 아카이브 운영자가 직접 검증한 자료로, 곡순·곡명은 공식 목록과 31곡 모두 일치한다. 공식 발표 정보와 구분해 「운영자 검증」으로 표시한다.', [OFF(7), 'operator_v601', 'user_setlists']],
                ['29~31곡(2000.09.23 赤坂BLITZ)은 『放浪隼純情双六』의 放浪2000 수록(같은 날짜·회장)과 같은 공연으로 이어 둔다.', ['user_setlists', OFF(8)]]],
      related=[('soratovideo-custom', '같은 날 발매된 뮤직비디오 연대기'), ('hourou-hayabusa', '같은 공연(2000.09.23 赤坂BLITZ) 수록')], sources=[OFF(7), 'operator_v601', 'user_setlists', 'off_video_list'])
# 8/13. 放浪隼純情双六
HAY1 = [('ローテク・ロマンティカ', 'N'), ('今', 'N'), ('エスカルゴ', 'N'), ('青い車', 'K'), ('8823', 'K'), ('海を見に行こう', 'K'), ('冷たい頬', 'K'), ('ハネモノ', 'K'), ('僕の天使マリ', 'N'),
        ('ヒバリのこころ', 'N'), ('メモリーズ・カスタム', 'N'), ('ガーベラ', 'K'), ('ミカンズのテーマ', 'K'), ('俺のすべて', 'K'), ('けもの道', 'K'), ('遥か', 'K'), ('夜を駆ける', 'N')]
HC = {'N': 'c2003-01-23-nhk-hall', 'K': 'c2003-05-06-kawaguchi-lilia'}
HAY2 = [('オフショット①', None), ('放浪カモメはどこまでも', 'c2001-05-17-shibuya-kokaido'), ('オフショット②', None), ('ウサギのバイク', 'c2001-05-17-shibuya-kokaido'), ('オフショット③', None),
        ('海とピンク', 'c2000-09-23-akasaka-blitz'), ('ホタル', 'c2001-05-17-shibuya-kokaido'), ('オフショット④', None), ('スカーレット', 'c2001-05-17-shibuya-kokaido'),
        ('いろは', 'c2001-11-28-shibuya-kokaido'), ('オフショット⑤', None), ('俺のすべて', 'c2001-05-17-shibuya-kokaido'), ('オフショット⑥', None), ('空も飛べるはず', 'c2000-09-23-akasaka-blitz')]
video(slug='hourou-hayabusa', officialNo=[8, 13], title='放浪隼純情双六 Live 2000-2003', fullTitle='放浪隼純情双六 Live 2000-2003', subtype='live-comp', date='2003-12-17',
      editions=[{'id': 'box-2003', 'label': '限定DVD BOX', 'date': '2003-12-17', 'formats': ['DVD'], 'catalog': 'UPBH-9135/6', 'official': 'video-08', 'note': '공식 목록 video-08. 2편 구성'},
                {'id': 'dvd-2013', 'label': 'LIVE DVD', 'date': '2013-12-18', 'formats': ['DVD'], 'catalog': 'UPBH-1356', 'official': 'video-13', 'note': '공식 목록 video-13. 수록 내용 표기는 2003년 BOX와 같다'}],
      discs=[{'id': 'sugoroku', 'label': '双六篇', 'kind': 'video', 'items': [item(i + 1, t, concert=HC[c]) for i, (t, c) in enumerate(HAY1)]},
             {'id': 'hourou', 'label': '放浪隼純情篇', 'kind': 'video', 'items': [item(i + 1, t, concert=c) if c else item(i + 1, t, 'offshot') for i, (t, c) in enumerate(HAY2)]}],
      overview=[['2000~2003년 투어 네 개(放浪2000·隼2001·純情2001·双六2002-2003)의 라이브를 「双六篇」 17곡과 「放浪隼純情篇」 8곡·오프샷 6편으로 엮은 작품. 곡마다 녹음 공연일·회장이 공식 페이지에 적혀 있다.', [OFF(8), OFF(13)]],
                ['공식 디스코그래피에는 2003년 한정 DVD BOX(video-08)와 2013년 LIVE DVD(video-13)가 따로 올라 있지만 수록 내용 표기가 같아, 이 아카이브에서는 한 작품의 두 판으로 센다. 2013년판이 BOX의 재발매인지, 패키지 구성이 어떻게 다른지는 공식 페이지에 설명이 없어 확인하지 못했다.', [OFF(8), OFF(13)]]],
      holds=['2003 BOX(UPBH-9135/6, 2장 구성으로 보이는 품번) ↔ 2013 LIVE DVD(UPBH-1356, 1장 품번) 관계·디스크 구성 차이 미확인'],
      related=[('jamboree-deluxe', '같은 공연(2000.09.23 赤坂BLITZ) 수록')], sources=[OFF(8), OFF(13), 'user_setlists', 'off_video_list'])
# 9. ソラトビデオ4
video(slug='soratovideo-4', officialNo=[9], title='ソラトビデオ4', fullTitle='4th VIDEO CLIPS ソラトビデオ4', subtype='mv', date='2005-08-03',
      editions=[{'id': 'dvd', 'label': '단일 판', 'date': '2005-08-03', 'formats': [], 'catalog': 'UPBH-1170', 'note': FMT_NOTE}],
      discs=[{'id': 'v1', 'label': 'DISC', 'kind': 'video', 'items': seq(split('テクテク / スターゲイザー / ハネモノ / 水色の街 / 遥か / さわって・変わって / 正夢 / 春の歌'), kind='mv')}],
      overview=[['네 번째 뮤직비디오 모음. 8편.', [OFF(9)]]], sources=[OFF(9), 'off_video_list'])
# 10. JAMBOREE TOUR 2009
SA = 'c2009-01-18-saitama-super-arena'
B10 = [('たまご', 'Y', 'song'), ('MC-1', 'Y', 'mc'), ('みそか', 'Y', 'song'), ('MC-2', 'Y', 'mc'), ('君が思い出になる前に', 'Y', 'song'), ('若葉', 'Y', 'song'), ('MC-3', 'Y', 'mc'), ('スピカ', 'Y', 'song'),
       ('MC-4', 'K', 'mc'), ('トビウオ', 'K', 'song'), ('MC-5', 'K', 'mc'), ('群青', 'K', 'song'), ('MC-6', 'K', 'mc'), ('魔法のコトバ', 'K', 'song'), ('MC-7', 'K', 'mc'), ('ハチミツ', 'K', 'song'), ('春の歌', 'K', 'song')]
B10C = {'Y': 'c2008-12-02-koriyama', 'K': 'c2008-03-12-kanagawa-kenmin'}
T09 = split('ルキンフォー / Na・de・Na・deボーイ / けもの道 / 桃 / スパイダー / 不思議 / 点と点 / チェリー / 砂漠の花 / ハニーハニー / メモリーズ・カスタム / 恋のうた / Ｐ / 楓 / ロビンソン / ネズミの進化 / 夜を駆ける / 僕のギター / 渚 / トンガリ\'95 / 8823 / 俺のすべて / 漣')
video(slug='jamboree-2009', officialNo=[10], title='JAMBOREE TOUR 2009 〜さざなみOTRカスタム at さいたまスーパーアリーナ〜', fullTitle='JAMBOREE TOUR 2009 〜さざなみOTRカスタム at さいたまスーパーアリーナ〜',
      subtype='live', date='2009-11-04',
      editions=[{'id': 'first', 'label': '初回限定盤', 'date': '2009-11-04', 'formats': ['DVD', 'CD'], 'catalog': 'UPBH-9442', 'content': '2DVD+2CD+약 30쪽 사진집'},
                {'id': 'normal', 'label': '通常盤', 'date': '2009-11-04', 'formats': ['DVD'], 'catalog': 'UPBH-1239', 'content': '구성 표기는 공식 페이지 요약에 없음'}],
      discs=[{'id': 'd1', 'label': '본편', 'kind': 'video', 'items': seq(T09, concert=SA)},
             {'id': 'd2', 'label': '보너스 영상', 'kind': 'bonus-video', 'editions': ['first'], 'note': 'SPITZ JAMBOREE TOUR 2007-2008 "さざなみOTR" 2공연에서. 공식 표기는 10곡+MC 7',
              'items': [item(i + 1, t, k, concert=B10C[c]) for i, (t, c, k) in enumerate(B10)]}],
      overview=[['『さざなみCD』 투어(2007-2008 "さざなみOTR")를 마무리한 2009.01.18 さいたまスーパーアリーナ 공연 23곡을 실은 라이브 DVD. 초회판에는 같은 23곡의 CD 2장과, 2008년 郡山·神奈川 공연에서 고른 보너스 영상(MC 포함)이 붙는다.', [OFF(10)]],
                ['공식 페이지는 23곡을 한 줄로 적고 앙코르 구분을 하지 않는다. 이 페이지도 앙코르를 표시하지 않았다.', [OFF(10)]]],
      holds=['通常盤(UPBH-1239) 디스크 장수: 운영자 자료(본편 23곡만 수록) 기준 — 공식 상품 페이지 직접 확인 전', 'LIVE CD 실물 TOC·프레임 단위 재생 시간(소장 파일 표시 시간은 초 단위)'],
      related=[('sazanami-cd', '투어 이름이 된 앨범')], sources=[OFF(10), 'umj_upbh9442', 'user_cd602', 'off_video_list'])
# 11. ソラトビデオCOMPLETE
D11a = split('ヒバリのこころ / 裸のままで / 君が思い出になる前に / 空も飛べるはず / 青い車 / スパイダー / ロビンソン / 涙がキラリ☆ / ハチミツ / 愛のことば / チェリー / 渚 / インディゴ地平線 / スカーレット / 夢じゃない / 運命の人 / 冷たい頬 / 楓 / スピカ / 愛のしるし / 流れ星')
D11b = split('ホタル / メモリーズ / 放浪カモメはどこまでも / 遥か / 夢追い虫 / さわって・変わって / ハネモノ / 水色の街 / スターゲイザー / 正夢 / 春の歌 / テクテク / 魔法のコトバ / ルキンフォー / 群青 / 若葉 / 君は太陽 / つぐみ / シロクマ')
video(slug='soratovideo-complete', officialNo=[11], title='ソラトビデオCOMPLETE 1991-2011', fullTitle='ソラトビデオCOMPLETE 1991-2011', subtype='mv', date='2011-04-06',
      editions=[{'id': 'first', 'label': '初回限定盤', 'date': '2011-04-06', 'formats': ['DVD'], 'catalog': 'UPBH-9468〜70', 'content': '2DVD+Bonus DVD'},
                {'id': 'normal', 'label': '通常盤', 'date': '2011-04-06', 'formats': ['DVD'], 'catalog': 'UBH-1278〜79', 'content': '2DVD',
                 'note': '품번은 공식 페이지 표기 그대로(UPBH의 오기일 가능성 — 확인하지 못함)'}],
      discs=[{'id': 'd1', 'label': 'DISC 1', 'kind': 'video', 'items': seq(D11a, kind='mv')},
             {'id': 'd2', 'label': 'DISC 2', 'kind': 'video', 'items': seq(D11b, kind='mv') + [item(20, '新月', 'mv', note='새로 촬영(撮り下ろし)'), item(21, 'どんどどん', 'mv', note='새로 촬영(撮り下ろし)')]},
             {'id': 'b', 'label': 'Bonus DVD', 'kind': 'bonus-video', 'editions': ['first'],
              'items': [item(1, '新撮クリップ「新月」&「どんどどん」メイキング', 'making'), item(2, '2006年スペイン・2010年イタリアロケ オフショット', 'offshot'), item(3, 'CMスポット集 1991-2010', 'spot')]}],
      overview=[['1991~2011년 뮤직비디오를 두 장에 모은 작품. DISC 2의 「新月」 「どんどどん」은 이 작품을 위해 새로 촬영됐다. 초회판 보너스 DVD에는 두 곡의 메이킹, 스페인(2006)·이탈리아(2010) 로케 오프샷, 1991~2010년 CM 스폿 모음이 실렸다.', [OFF(11)]]],
      holds=['통상반 품번 UBH-1278〜79 표기 확인 필요(공식 페이지 그대로 기록)'], sources=[OFF(11), 'off_video_list'])
# 12. とげまる 20102011
TG = [('聞かせてよ', 'S'), ('TRABANT', 'S'), ('幻のドラゴン', 'S'), ('ビギナー', 'K'), ('つぐみ', 'K'), ('新月', 'S'), ('日なたの窓に憧れて', 'K'), ('スターゲイザー', 'K'), ('鳥になって', 'S'),
      ('冷たい頬', 'S'), ('海とピンク', 'K'), ('探検隊', 'S'), ('初恋クレイジー', 'K'), ('シロクマ', 'S'), ('恋する凡人', 'K'), ('チェリー', 'K'), ('どんどどん', 'S'), ('放浪カモメはどこまでも', 'K'), ('君は太陽', 'S')]
TGC = {'K': 'c2010-06-23-kanagawa-kenmin', 'S': 'c2011-07-03-saitama-super-arena'}
video(slug='togemaru-20102011', officialNo=[12], title='SPITZ とげまる 20102011', fullTitle='SPITZ とげまる 20102011', subtype='live', date='2011-12-21',
      editions=[{'id': 'first-dvd', 'label': '初回限定盤 DVD', 'date': '2011-12-21', 'formats': ['DVD', 'CD'], 'catalog': 'UPBH-9484', 'content': '2DVD+2CD+28쪽 사진집 부클릿'},
                {'id': 'first-bd', 'label': '初回限定盤 Blu-ray', 'date': '2011-12-21', 'formats': ['Blu-ray', 'CD'], 'catalog': 'UPXH-9001', 'content': '2Blu-ray+2CD+28쪽 사진집 부클릿'},
                {'id': 'normal-dvd', 'label': '通常盤 DVD', 'date': '2011-12-21', 'formats': ['DVD'], 'catalog': 'UPBH-1299'},
                {'id': 'normal-bd', 'label': '通常盤 Blu-ray', 'date': '2011-12-21', 'formats': ['Blu-ray'], 'catalog': 'UPXH-1003'}],
      discs=[{'id': 'd1', 'label': '본편', 'kind': 'video', 'runtime': '83:34', 'items': [item(i + 1, t, concert=TGC[c]) for i, (t, c) in enumerate(TG)]},
             {'id': 'b', 'label': '보너스 영상', 'kind': 'bonus-video', 'editions': ['first-dvd', 'first-bd'], 'runtime': '45:22', 'note': 'SPITZ JAMBOREE TOUR "あまったれ2005"',
              'items': seq(split('テイタム・オニール / エスカルゴ / 白い炎 / ワタリ / 恋のはじまり / けもの道 / ナンプラー日和 / ミーコとギター'), concert='c2005-11-27-zepp-tokyo')}],
      overview=[['앨범 『とげまる』 투어의 2010.06.23 神奈川県民ホール 공연(★)과 2011.07.03 さいたまスーパーアリーナ "とげまリーナ" 공연(☆)을 한 장에 엮은 라이브 작품. 공식 페이지가 곡마다 어느 공연 녹음인지 표시한다.', [OFF(12)]],
                ['초회판에는 공연별 CD 2장과, 2005.11.27 ZEPP TOKYO "あまったれ2005" 공연 8곡을 담은 보너스 디스크가 붙는다. 이 아카이브에서 Blu-ray(UPXH) 판이 처음 나온 영상 작품이다.', [OFF(12)]],
                ['CD 2장은 공연마다 한 장씩이며, 곡순이 영상 본편과 다르다 — 영상은 두 공연의 곡을 섞어 배치했지만, CD 1(2010 神奈川県民ホール 9곡)은 「初恋クレイジー」로, CD 2(2011 さいたまスーパーアリーナ 10곡)는 「聞かせてよ」로 시작한다.', ['umj_upbh9484', 'natalie_59810', 'bookoff_0016728655']]],
      holds=['외부 재생 시간(40:39·44:26)과 실물 추출 합계(40:31·44:17)의 8~9초 차 — 초 단위 표시 합산 방식 차이로 보임(프레임 단위 TOC 미확인)',
             '초회 Blu-ray(UPXH-9001) 공식 상품 페이지: CD 2010 목록 자리에 2011 곡이 다시 적힌 것으로 보이는 표기(UPBH-9484 페이지·언론 기사와 충돌) — 이 페이지의 CD 목록은 쓰지 않음',
             '초회 Blu-ray 보너스 디스크 매체: 공식 상품 페이지 머리 표기 「DVD」 ↔ 판 구성 표기 2Blu-ray — 실물 확인 필요'],
      related=[('togemaru', '투어 이름이 된 앨범')], sources=[OFF(12), 'umj_upbh9484', 'natalie_59810', 'tower_news_20111118', 'hmv_news_1110200054', 'off_video_list'])
# 13. 横浜サンセット2013 -劇場版-
YK = split('恋のうた / 涙がキラリ☆ / みそか / ハチミツ / 僕はきっと旅に出る / 夏が終わる / 小さな生き物 / さらさら / ルキンフォー / 運命の人 / りありてぃ / ランプ / アパート / 月に帰る / チェリー / 渚 / 恋する凡人 / 8823 / メモリーズ・カスタム / 海を見に行こう / ヒバリのこころ / ベビーフェイス / 夢追い虫')
video(slug='yokohama-sunset-2013', officialNo=[], title='スピッツ 横浜サンセット2013 -劇場版-', fullTitle='スピッツ 横浜サンセット2013 -劇場版-', subtype='film', date='2015-03-21', dateKind='theatrical',
      editions=[], noPackage=True,
      screenings=[{'type': 'theatrical', 'date': '2015-03-21', 'note': '전국 순차 기간 한정 공개(13도시 이상), 130분, 배급 Grasshopper. 회원 한정 프리미엄 선행 상영(横浜赤レンガ倉庫) · 앙코르·추가 상영',
                   'sources': ['jorudan_82951', 'utaten_327', 'utaten_1456']},
                  {'type': 'youtube', 'date': '2020-05-15', 'channel': 'spitzclips', 'note': '공식 YouTube 채널 공개(외출 자숙 기간·MIKKE 투어 연기 상황). 영상 ID·공개 기간·현재 시청 가능 여부는 확인하지 못함 — 재생 미검증',
                   'sources': ['off_news_6107', 'rockinon_193998']}],
      discs=[{'id': 'film', 'label': '본편', 'kind': 'film', 'runtime': '약 130분(극장판 안내)', 'perTrackBasis': 'user', 'items': seq(YK, concert='c2013-09-14-yokohama-akarenga')}],
      overview=[['2013.09.14 横浜赤レンガ倉庫 赤レンガパーク의 야외 특설 무대에서 열린 단독 공연 「スピッツ 横浜サンセット2013」을, 오프닝부터 앙코르까지 곡과 MC를 자르지 않고 담은 약 130분의 극장용 영상. 앨범 『小さな生き物』 발매 직후의 공연이며, 극장판 안내는 16년 만의 단독 야외 공연이자 관객 약 15,000명이라고 소개한다.', ['jorudan_82951', 'utaten_327']],
                ['영상 작품의 날짜는 세 가지로 나눠 적는다 — 공연 2013.09.14, 극장 공개 2015.03.21(전국 순차·기간 한정, 스핏츠 첫 극장 공개 작품), 공식 YouTube 공개 2020.05.15. 2015년 당시 안내는 영화관 전용이며 DVD로 만들 예정이 없다고 밝혔고, 공식 디스코그래피의 영상 목록에도 이 작품은 없다. 그래서 패키지 발매일·품번 칸은 비워 둔다.', ['utaten_327', 'utaten_1456', 'off_news_6107', 'off_video_list']],
                ['영상 수록 순서는 아카이브 운영자가 검증한 23곡 목록을 따른다. 실제 현장 공연 순서는 영상 수록 순서와 따로 다루며, 이번 자료로는 확정하지 않았다.', ['operator_v601', 'user_setlists', 'rockinon_193998']]],
      holds=['현장 공연 순서 검토: 영상 수록 순서(운영자 검증)와 이용자 투고 세트리스트(LiveFans)의 1~9곡 순서가 다름 — 영상 순서는 바꾸지 않음, 현장 순서는 미확정', '2020 YouTube 공개본의 영상 ID·공개 종료 여부 미확인',
             '본편·앙코르 경계(LiveFans는 본편 20+앙코르 3으로 투고) 미확인 — 영상 목록에는 앙코르 표시를 하지 않음'],
      related=[('chiisana-ikimono', '공연 직전에 발매된 앨범')], sources=['operator_v601', 'jorudan_82951', 'utaten_327', 'utaten_1456', 'off_news_6107', 'rockinon_193998', 'livefans_173191', 'livefans_96335', 'user_setlists', 'off_video_list'])
# 14. JAMBOREE 3
J3 = split('小さな生き物 / けもの道 / 三日月ロック その3 / 潮騒ちゃん / 名前をつけてやる / スピカ / オパビニア / ロビンソン / ランプ / さらさら / 恋は夕暮れ / エンドロールには早すぎる / りありてぃ / 君が思い出になる前に / Y / 未来コオロギ / 僕はきっと旅に出る / 野生のポルカ / 8823 / エスカルゴ / 運命の人')
video(slug='jamboree-3', officialNo=[14], title='JAMBOREE 3 "小さな生き物"', fullTitle='JAMBOREE 3 "小さな生き物"', subtype='live', date='2015-07-01',
      editions=[{'id': 'bd', 'label': 'Blu-ray', 'date': '2015-07-01', 'formats': ['Blu-ray'], 'catalog': 'UPXH-1020', 'runtime': '95분(국립국회도서관 서지)'},
                {'id': 'dvd', 'label': 'DVD', 'date': '2015-07-01', 'formats': ['DVD'], 'catalog': 'UPBH-1387'}],
      discs=[{'id': 'v1', 'label': 'DISC', 'kind': 'video', 'items': seq(J3, concert='c2014-02-18-omiya-sonic-city') + [item(22, '大宮サンセット', concert='c2014-02-18-omiya-sonic-city', encore=True, label='EC1')]}],
      overview=[['전국 53공연 홀 투어 SPITZ JAMBOREE TOUR 2013-2014 "小さな生き物" 가운데 2014.02.18 大宮ソニックシティ 공연을 담은 라이브 작품. 판매처 설명에 따르면 홀 공연 한 번으로 구성한 스핏츠 영상 상품은 이것이 처음이다.', ['joshin_upxh1020']],
                ['공식 페이지에는 곡순만 있고 공연일·회장이 없다. 공연일·회장은 운영자 직접 검증 정보이며, 판매처 설명·공식 레이블 채널의 「僕はきっと旅に出る」 영상 설명과도 일치한다. 앙코르 「大宮サンセット」(EC1)은 공식 표기다.', [OFF(14), 'operator_v601', 'joshin_upxh1020']]],
      related=[('chiisana-ikimono', '투어 이름이 된 앨범')], sources=[OFF(14), 'operator_v601', 'joshin_upxh1020', 'ndl_026432060', 'user_setlists', 'off_video_list'])
# 15. FESTIVARENA
BU = 'c2014-07-10-budokan'
F15 = split('夜を駆ける / 海とピンク / けもの道 / 僕の天使マリ / ラズベリー / 恋する凡人 / 空も飛べるはず / プール / フェイクファー / 夏の魔物 / 涙がキラリ☆ / エスカルゴ / ヒバリのこころ / スワン / 楓 / 愛のことば / 正夢 / ハニーハニー / エンドロールには早すぎる / 8823 / 野生のポルカ / トンガリ\'95 / 俺のすべて')
video(slug='festivarena-2014', officialNo=[15], title='THE GREAT JAMBOREE 2014 "FESTIVARENA" 日本武道館', fullTitle='THE GREAT JAMBOREE 2014 "FESTIVARENA" 日本武道館', subtype='live', date='2016-01-01',
      editions=[{'id': 'dx-bd', 'label': 'デラックスエディション Blu-ray', 'date': '2016-01-01', 'formats': ['Blu-ray', 'CD'], 'catalog': 'UPXH-9011', 'content': 'Blu-ray+2CD · 완전 수량 한정'},
                {'id': 'dx-dvd', 'label': 'デラックスエディション DVD', 'date': '2016-01-01', 'formats': ['DVD', 'CD'], 'catalog': 'UPBH-9530', 'content': '2DVD+2CD · 완전 수량 한정'},
                {'id': 'normal-bd', 'label': '通常盤 Blu-ray', 'date': '2016-01-01', 'formats': ['Blu-ray'], 'catalog': 'UPXH-1025', 'content': 'Blu-ray 1장 · 약 2시간 15분(판매처 표기)'},
                {'id': 'normal-dvd', 'label': '通常盤 DVD', 'date': '2016-01-01', 'formats': ['DVD'], 'catalog': 'UPBH-1393/4', 'content': '2DVD · 합계 2:15:00(판매처 표기)'}],
      discs=[{'id': 'v1', 'label': '본편', 'kind': 'video',
              'splits': [{'before': 14, 'label': 'DVD 2', 'editions': ['normal-dvd'], 'evidence': ['cross'], 'sources': ['tower_upbh1393', 'amazon_b0170n5xqk'],
                          'note': 'DVD판 두 번째 디스크는 여기부터(통상반 DVD: 판매처 상품 정보의 Disc 2 곡별 시간 · 이용자 리뷰). Blu-ray는 1장. デラックスエディション DVD의 분할 위치는 따로 확인하지 못함'}],
              'items': seq(F15, concert=BU) + [item(24, '晴れの日はプカプカプー', concert=BU, encore=True, label='EN1', note='음반 미수록 제목 — 인디 시절에 만든, 상품화된 적 없는 곡이라는 언론 보도가 있다(공식 페이지 설명은 아님)'),
                                                                                       item(25, 'バニーガール', concert=BU, encore=True, label='EN2')]},
             {'id': 'dx-video', 'label': 'マル秘定点観測資料映像', 'kind': 'bonus-video', 'editions': ['dx-bd', 'dx-dvd'], 'runtime': '약 10분',
              'note': '전 공연 스태프용 고정 카메라 영상에서 고른 자료 영상(언론 보도). 곡목 표기 없음',
              'items': [item(1, 'マル秘定点観測資料映像', 'footage', note='약 10분 · 디스크 안 위치: Blu-ray판은 영상 디스크가 1장뿐이라 그 디스크에 수록, DVD판은 어느 DVD인지 확인하지 못함')]}],
      overview=[['2014.07.10 日本武道館 공연을 담은 작품. 같은 이름의 무도관 공연 리포트는 이 공연을 앨범 발매와 상관없이 연 「여름 축제」 같은 무대로 소개한다(리포트는 전날 7.09 공연).', [OFF(15), 'utanet_1172']],
                ['デラックスエディション의 LIVE CD 2장에는 본편 25곡에 전날 2014.07.09 같은 日本武道館 공연의 특전 음원 「不思議」 「青い車」가 더해진다(공식 페이지는 「別日収録」, 날짜·회장은 운영자 검증). 팝업 그림책(仕掛け絵本), 약 10분의 「マル秘定点観測資料映像」, A5 부클릿도 붙는다. 앙코르 1곡째 「晴れの日はプカプカプー」는 이 아카이브의 음반 곡 목록에 없는 제목으로, 언론 보도는 인디 시절에 만든, 상품화된 적 없는 곡이라고 소개한다.', [OFF(15), 'umj_upxh9011', 'operator_v601', 'barks_1000120926', 'generasia_harenohi']],
                ['판마다 디스크 구성이 다르다. Blu-ray는 본편이 1장, DVD는 2장(통상반 DVD 기준 DVD 2는 14 「スワン」부터)이고, デラックスエディション은 여기에 LIVE CD 2장이 더해진다. 발매일부터 デラックスエディション LIVE CD에서 MC와 보너스 트랙을 뺀 음원이 배신됐다(언론 보도).', ['umj_upxh9011', 'tower_upbh1393', 'amazon_b0170n5xqk', 'natalie_163718']]],
      holds=['晴れの日はプカプカプー 원표기·성격(인디 시절 곡) 공식 확인 필요',
             'デラックスエディション DVD: 2DVD의 분할 위치와 マル秘定点観測資料映像이 몇 번째 DVD에 있는지 미확인(통상반 DVD 분할만 확인)', 'DVD판 LIVE CD를 실물로 대조하지 않음(실물 확인은 Blu-ray판) — 판 구성 표기로 같은 CD로 봄'],
      sources=[OFF(15), 'umj_upxh9011', 'operator_v601', 'utanet_1172', 'barks_1000120926', 'natalie_163718', 'generasia_harenohi', 'jawiki_festivarena', 'tower_upbh1393', 'amazon_b0170n5xqk', 'off_video_list'])
# 16. 醒めない
CH = 'c2016-09-13-chiba-bunka'
S16 = split('みなと / 恋する凡人 / 日曜日 / 運命の人 / コメット / チェリー / ビギナー / アカネ / グリーン / 子グマ！子グマ！ / バニーガール / ヒビスクス / モニャモニャ / 夢じゃない / 楓 / 醒めない / スパイダー / けもの道 / トンガリ\'95 / 8823 / こんにちは')
video(slug='samenai-2016', officialNo=[16], title='SPITZ JAMBOREE TOUR 2016 "醒 め な い"', fullTitle='SPITZ JAMBOREE TOUR 2016 "醒 め な い"', subtype='live', date='2017-05-03',
      editions=[{'id': 'first-bd', 'label': '初回限定盤 Blu-ray', 'date': '2017-05-03', 'formats': ['Blu-ray', 'CD'], 'catalog': 'UPXH-9020', 'content': 'Blu-ray+2CD · 組み枚数 3(공식 상품 페이지)',
                 'runtime': '영상 111분(초회 — 일본어 위키·중고 판매처)'},
                {'id': 'first-dvd', 'label': '初回限定盤 DVD', 'date': '2017-05-03', 'formats': ['DVD', 'CD'], 'catalog': 'UPBH-9540', 'content': 'DVD+2CD'},
                {'id': 'normal-bd', 'label': '通常盤 Blu-ray', 'date': '2017-05-03', 'formats': ['Blu-ray'], 'catalog': 'UPXH-1049', 'runtime': '영상 107분(통상 — 일본어 위키)'},
                {'id': 'normal-dvd', 'label': '通常盤 DVD', 'date': '2017-05-03', 'formats': ['DVD'], 'catalog': 'UPBH-1431', 'note': '품번은 공식 상품 페이지(초회 Blu-ray 페이지의 관련 상품)로 확인'}],
      discs=[{'id': 'v1', 'label': '본편', 'kind': 'video', 'items': seq(S16, concert=CH) + encores(['魔法のコトバ', 'ナサケモノ', '野生のポルカ'], CH, 22)},
             {'id': 'boot', 'label': '초회 특전 영상', 'kind': 'bonus-video', 'editions': ['first-bd', 'first-dvd'],
              'items': [item(1, 'ハチの針', concert='c-unknown', note='라이브 부트레그 영상 — 이 공연(2016.09.13)에서는 연주하지 않은 곡으로, 여러 공연의 영상을 엮었다(공식 상품 설명). 공연별 날짜·회장 표기 없음. LIVE CD 수록곡이 아님')]}],
      overview=[['앨범 『醒めない』 투어 중 2016.09.13 千葉県文化会館 공연. 본편 21곡과 앙코르 3곡.', [OFF(16)]],
                ['초회판에는 LIVE CD 2장(본편 24곡, CD 1 = 「みなと」~「ヒビスクス」, CD 2 = 「モニャモニャ」~「野生のポルカ」)과 「ハチの針」 라이브 부트레그 영상이 붙는다. 「ハチの針」는 이 공연에서 연주하지 않은 곡을 여러 공연의 영상으로 엮은 특전 영상이라 CD에는 없다.', [OFF(16), 'umj_upxh9020', 'ums_upxh9020', 'jawiki_samenai', 'spitzweb_news_4882']],
                ['CD 1 첫 트랙은 멤버 입장 SE다. 운영자가 소장 정식 발매 CD를 직접 추출한 자료에서 독립 트랙 01(1:38)로 확인돼, CD 1은 13트랙(SE 1 + 12곡)이다. 공식 스토어의 「全24曲」은 연주곡만 센 수다. SE 이름은 일본어 위키 표기 「SUGINAMI MELODY」를 따른다(소장 파일 태그는 「イントロ」).', ['operator_rip_v603', 'jawiki_samenai', 'ums_upxh9020', 'surugaya_438003252']]],
      holds=['입장 SE의 공식 트랙명: 일본어 위키는 「SUGINAMI MELODY」, 소장 파일 태그는 「イントロ」 — 공식 표기 미확인(독립 트랙 01은 실물 확인)', 'DVD판(UPBH-9540) 組み枚数 표기 미확인 · DVD판 LIVE CD 실물 대조 안 함'],
      related=[('samenai', '투어 이름이 된 앨범')], sources=[OFF(16), 'umj_upxh9020', 'ums_upxh9020', 'spitzweb_news_4882', 'jawiki_samenai', 'surugaya_438003252', 'off_video_list'])
# 17. THIRTY30FIFTY50
YA = 'c2017-08-24-yokohama-arena'
T17 = split('醒めない / 8823 / 涙がキラリ☆ / ヒバリのこころ / ヘビーメロウ / スカーレット / 君が思い出になる前に / チェリー / さらさら / 惑星のかけら / メモリーズ・カスタム / 波のり / ロビンソン / 猫になりたい / 楓 / 夜を駆ける / 夢追い虫 / 正夢 / 運命の人 / 恋する凡人 / けもの道 / 俺のすべて / 1987→')
video(slug='thirty30fifty50', officialNo=[17], title='SPITZ 30th ANNIVERSARY TOUR "THIRTY30FIFTY50"', fullTitle='SPITZ 30th ANNIVERSARY TOUR "THIRTY30FIFTY50"', subtype='live', date='2017-12-27',
      editions=[{'id': 'dx-bd', 'label': 'Deluxe Edition Blu-ray', 'date': '2017-12-27', 'formats': ['Blu-ray', 'CD'], 'catalog': 'UPXH-9024', 'content': '2Blu-ray+2CD+α · 완전 수량 한정 · 組み枚数 4 · 116쪽 사진집 · 스티커 복각'},
                {'id': 'dx-dvd', 'label': 'Deluxe Edition DVD', 'date': '2017-12-27', 'formats': ['DVD', 'CD'], 'catalog': 'UPBH-9548', 'content': '2DVD+2CD · 완전 수량 한정 · 組み枚数 4 · 116쪽 사진집 · 스티커 복각'},
                {'id': 'normal-bd', 'label': '通常盤 Blu-ray', 'date': '2017-12-27', 'formats': ['Blu-ray'], 'catalog': 'UPXH-1058'},
                {'id': 'normal-dvd', 'label': '通常盤 DVD', 'date': '2017-12-27', 'formats': ['DVD'], 'catalog': 'UPBH-1448'}],
      discs=[{'id': 'v1', 'label': '본편', 'kind': 'video', 'items': seq(T17, concert=YA) + encores(['歌ウサギ', 'スパイダー'], YA, 24)},
             {'id': 'dx2', 'label': '특전 영상 「THE HISTORY 1987→」', 'kind': 'bonus-video', 'editions': ['dx-bd', 'dx-dvd'],
              'note': 'Deluxe Edition 두 번째 영상 디스크. 매니지먼트·레코딩 디렉터·콘서트 스태프·프로듀서(笹路正徳·亀田誠治)·엔지니어(髙山徹)의 증언과, 1991~2016년 스페이스 샤워 TV 출연 영상으로 결성 30년을 돌아보는 다큐멘터리. 프레젠터 鹿野淳(공식 상품 설명·언론 보도)',
              'items': [item(1, 'THE HISTORY 1987→', 'documentary', note='운영자 자료 표기 「SPITZ INSIDE DOCUMENTARY」. 러닝타임: 판매처가 「116分／60分」을 디스크 구분 없이 적어 확정하지 않음')]}],
      overview=[['결성 30주년 투어 중 2017.08.24 横浜アリーナ 공연. 본편 23곡과 앙코르 2곡으로, 같은 해 7월 『CYCLE HIT 2006-2017』의 신곡 「ヘビーメロウ」 「1987→」 「歌ウサギ」가 모두 들어 있다.', [OFF(17)]],
                ['Deluxe Edition은 영상 2장(본편 + 특전 다큐멘터리 「THE HISTORY 1987→」)과 LIVE CD 2장, 116쪽 사진집으로 된 4장 구성이다. LIVE CD에는 본편 25곡에 전날 같은 회장 공연의 「ハチの針」 「恋のうた」 2곡이 보너스 트랙으로 더해진다(CD 2의 10·11). 다음 라이브 영상 작품(2022년 두 작품)까지는 약 5년이 걸렸다.', [OFF(17), 'umj_upbh9548', 'umj_upxh9024', 'rockinon_169677', 'operator_v601', 'pia_237876']],
                ['CD 1 첫 트랙은 멤버 입장 SE다. 운영자가 소장 정식 발매 CD를 직접 추출한 자료에서 독립 트랙 01(1:27)로 확인돼, CD 1은 17트랙(SE 1 + 16곡)이다. 공식 상품 설명의 「27曲」은 본편 25곡과 보너스 2곡(연주곡)만 센 수다. SE 이름은 일본어 위키 표기 「SUGINAMI MELODY」를 따른다(소장 파일 태그는 「Opening SE」).', ['operator_rip_v603', 'jawiki_thirty', 'umj_upbh9548']]],
      holds=['입장 SE의 공식 트랙명: 일본어 위키는 「SUGINAMI MELODY」, 소장 파일 태그는 「Opening SE」 — 공식 표기 미확인(독립 트랙 01은 실물 확인)', '사진집 쪽수: 상품 페이지 116쪽 ↔ 발매 발표 당시 뉴스 100쪽',
             '특전 다큐멘터리 러닝타임 — 판매처 표기 「116分／60分」의 디스크 대응 미명시'],
      related=[('cyclehit-2006-2017', '신곡 3곡이 실린 싱글 컬렉션')], sources=[OFF(17), 'umj_upbh9548', 'umj_upxh9024', 'ums_upxh9024', 'umj_news_20171002', 'rockinon_169677', 'rakuten_15183185', 'jawiki_thirty', 'operator_v601', 'pia_237876', 'netoff_upxh1058', 'off_video_list'])
# 18. 猫ちぐらの夕べ
GT = 'c2020-11-26-tokyo-garden-theater'
N18 = split('恋のはじまり / ルキンフォー / 空も飛べるはず / あじさい通り / スカーレット / 小さな生き物 / 魚 / ハートが帰らない / 猫になりたい / 君だけを / 僕のギター / 猫ちぐら / フェイクファー / 楓 / みなと / 魔法のコトバ / 正夢')
video(slug='nekochigura-2020', officialNo=[18], title='スピッツ コンサート 2020 "猫ちぐらの夕べ"', fullTitle='スピッツ コンサート 2020 "猫ちぐらの夕べ"', subtype='live', date='2022-10-19',
      editions=[{'id': 'first-bd', 'label': '初回限定盤 Blu-ray', 'date': '2022-10-19', 'formats': ['Blu-ray', 'CD'], 'catalog': 'UPXH-9032', 'content': 'Blu-ray+2CD'},
                {'id': 'first-dvd', 'label': '初回限定盤 DVD', 'date': '2022-10-19', 'formats': ['DVD', 'CD'], 'catalog': 'UPBH-9571', 'content': 'DVD+2CD'},
                {'id': 'normal-bd', 'label': '通常盤 Blu-ray', 'date': '2022-10-19', 'formats': ['Blu-ray'], 'catalog': 'UPXH-1080'},
                {'id': 'normal-dvd', 'label': '通常盤 DVD', 'date': '2022-10-19', 'formats': ['DVD'], 'catalog': 'UPBH-1505'}],
      screenings=[{'type': 'online', 'date': None, 'note': '공연을 영상화해 기간 한정 온라인 상영(21:00 개시). 상영 날짜·기간은 확인하지 못함', 'sources': ['pia_151489', 'ototoy_107723']}],
      discs=[{'id': 'v1', 'label': '본편', 'kind': 'video', 'items': seq(N18, concert=GT) + encores(['初恋クレイジー', 'ウサギのバイク', 'ハネモノ'], GT, 18)},
],
      overview=[['『見っけ』 투어(MIKKE) 홀 공연이 연기되던 가운데 2020.11.26 東京ガーデンシアター에서 한 번만 연 콘서트. 코로나 이후 첫 유관객 공연으로, 입장 인원을 줄이고 전석 착석·소리 내지 않는 조건을 고려해 느긋한 곡 중심의 특별한 곡목을 짰다.', ['pia_138889', 'pia_237876', 'utaten_46813']],
                ['공연 뒤 기간 한정 온라인 상영을 거쳐 2022.10.19 『NEW MIKKE』와 함께 패키지로 나왔다(라이브 영상 작품으로는 약 5년 만). 두 작품의 100초 트레일러가 기간 한정으로 공개됐다.', ['ototoy_107723', 'pia_249222', 'tower_20221018']],
                ['초회판의 LIVE CD 2장은 영상과 같은 20곡을 같은 순서로 나눠 싣는다 — CD 1은 「恋のはじまり」~「僕のギター」 11곡, CD 2는 「猫ちぐら」~「ハネモノ」 9곡(판매처 디스크별 목록).', ['rakuten_17235574']]],
      media=[{'type': 'trailer', 'title': '『猫ちぐらの夕べ』『NEW MIKKE』 트레일러(100초)', 'status': '공개 사실 확인 · 영상 ID 미확인 · 기간 한정 공개 — 페이지에 넣지 않음', 'sources': ['pia_249222', 'tower_20221018']}],
      holds=['판매처 수록 시간(50分21秒／40分30秒)과 실물 추출 합계(50:19／40:25)의 2~5초 차 — 초 단위 표시 합산 방식 차이로 보임(프레임 단위 TOC 미확인)'],
      related=[('single-43', '공연 이름의 곡이 실린 싱글')], sources=[OFF(18), 'pia_138889', 'pia_151489', 'pia_237876', 'pia_243333', 'utaten_46813', 'ototoy_107723', 'pia_249222', 'tower_20221018', 'rakuten_17235574', 'off_video_list'])
# 19. NEW MIKKE
MM = 'c2021-06-19-pia-arena-mm'
M19 = split('見っけ / はぐれ狼 / エスカルゴ / けもの道 / 稲穂 / 遥か / 快速 / 放浪カモメはどこまでも / ワタリ / ラジオデイズ / 優しいあの子 / ヒビスクス / 水色の街 / まがった僕のしっぽ / 青い車 / YM71D / ロビンソン / ありがとさん / 楓 / 渚 / 8823 / 俺のすべて / 紫の夜を越えて')
video(slug='new-mikke-2021', officialNo=[19], title='SPITZ JAMBOREE TOUR 2021 "NEW MIKKE"', fullTitle='SPITZ JAMBOREE TOUR 2021 "NEW MIKKE"', subtype='live', date='2022-10-19',
      editions=[{'id': 'first-bd', 'label': '初回限定盤 Blu-ray', 'date': '2022-10-19', 'formats': ['Blu-ray', 'CD'], 'catalog': 'UPXH-9033', 'content': 'Blu-ray+2CD'},
                {'id': 'first-dvd', 'label': '初回限定盤 DVD', 'date': '2022-10-19', 'formats': ['DVD', 'CD'], 'catalog': 'UPBH-9572', 'content': 'DVD+2CD'},
                {'id': 'normal-bd', 'label': '通常盤 Blu-ray', 'date': '2022-10-19', 'formats': ['Blu-ray'], 'catalog': 'UPXH-1081'},
                {'id': 'normal-dvd', 'label': '通常盤 DVD', 'date': '2022-10-19', 'formats': ['DVD'], 'catalog': 'UPBH-1506'}],
      screenings=[{'type': 'theatrical', 'date': '2021-10-01', 'until': '2021-10-14', 'note': '『SPITZ JAMBOREE TOUR 2021 "NEW MIKKE" THE MOVIE』 — 전국 16관 2주 한정 극장 공개(~2021.10.14)', 'sources': ['bbj_104475']},
                  {'type': 'online', 'date': '2021-10-16', 'until': '2021-11-14', 'note': '같은 영화판의 온라인 상영(2021.10.16 21:00 개시~11.14)', 'sources': ['bbj_104475', 'ototoy_107723']}],
      discs=[{'id': 'v1', 'label': '본편', 'kind': 'video', 'items': seq(M19, concert=MM) + encores(['群青', 'うめぼし', 'ヤマブキ'], MM, 24)},
],
      overview=[['2020년 예정이던 MIKKE 투어 홀 공연 35회가 취소된 뒤 새로 연 6도시 아레나 투어 가운데 2021.06.19 ぴあアリーナMM 공연. 본편 23곡과 앙코르 3곡, 스핏츠 영상 상품 처음으로 5.1ch 서라운드 음성(2ch 스테레오도 수록)이다.', ['pia_237876', 'ototoy_107723', OFF(19)]],
                ['패키지보다 1년 앞서 같은 공연이 「NEW MIKKE THE MOVIE」로 영화화돼 2021.10.01부터 2주 동안 전국 16관에서 상영됐고, 이어 10.16~11.14 온라인 상영이 있었다.', ['bbj_104475']],
                ['초회판 LIVE CD 2장에는 영상과 같은 26곡(CD 1 = 「見っけ」~「YM71D」 16곡, CD 2 = 「ロビンソン」~「ヤマブキ」 10곡)에, 끝내 열리지 못한 홀 공연을 위해 小平市民文化会館에서 한 ゲネプロ(최종 리허설) 음원 「花と虫」 「ブービー」가 CD 2의 11·12번 보너스 트랙으로 더해진다.', [OFF(19), 'ototoy_107723', 'rakuten_17235578', 'operator_v601']]],
      media=[{'type': 'trailer', 'title': '『猫ちぐらの夕べ』『NEW MIKKE』 트레일러(100초)', 'status': '공개 사실 확인 · 영상 ID 미확인 · 기간 한정 공개 — 페이지에 넣지 않음', 'sources': ['pia_249222', 'tower_20221018']}],
      holds=['판매처 수록 시간(66分59秒／53分21秒)과 실물 추출 합계(66:53／53:18)의 3~6초 차 — 초 단위 표시 합산 방식 차이로 보임(프레임 단위 TOC 미확인)', 'ゲネプロ 음원 녹음일 미확인(공식·운영자 자료·부클릿 모두 표기 없음)'],
      related=[('mikke', '투어 이름이 된 앨범')], sources=[OFF(19), 'operator_v601', 'bbj_104475', 'pia_237876', 'pia_243333', 'ototoy_107723', 'pia_249222', 'tower_20221018', 'rakuten_17235578', 'off_video_list'])
# 20. GO!GO!スカンジナビア vol.8
G8C = 'c2022-11-13-pia-arena-mm'
G8 = split('君と暮らせたら / 三日月ロック その3 / 恋する凡人 / ヒバリのこころ / あかりちゃん / 猫になりたい / 桃 / 僕はきっと旅に出る / 砂漠の花 / 紫の夜を越えて / 仲良し / ナンプラー日和 / 謝々！ / エンドロールには早すぎる / 愛のことば / 運命の人 / 8823 / スピカ / 夜を駆ける / 大好物')
video(slug='go-go-scandinavia-8', officialNo=[20], title='Spitzbergen 30th Anniversary Tour "GO!GO!スカンジナビア vol.8"', fullTitle='Spitzbergen 30th Anniversary Tour "GO!GO!スカンジナビア vol.8"', subtype='fc', date='2023-02-22',
      dateBasis='operator',
      editions=[{'id': 'bd', 'label': 'Blu-ray', 'date': '2023-02-22', 'dateBasis': 'operator', 'formats': ['Blu-ray'], 'catalog': 'PROJ-4003', 'fc': True},
                {'id': 'dvd', 'label': 'DVD', 'date': '2023-02-22', 'dateBasis': 'operator', 'formats': ['DVD'], 'catalog': 'PROJ-3018/9', 'fc': True, 'content': '품번으로 보아 2장 구성(표기 확인 필요)'}],
      availability='Spitzbergen(공식 팬클럽) 회원 한정 수주 판매 · 수주 판매 종료',
      discs=[{'id': 'v1', 'label': '본편', 'kind': 'video', 'items': [item(i + 1, t, concert=G8C) for i, t in enumerate(G8)] + encores(['1987→', 'Sandie', '正夢'], G8C, 21)}],
      overview=[['공식 팬클럽 Spitzbergen 30주년 기념 회원 한정 투어 "GO!GO!スカンジナビア vol.8"의 영상. 회원 한정 수주 판매였고 판매는 끝났다.', [OFF(20)]],
                ['발매일 2023.02.22와 수록 공연 2022.11.13 ぴあアリーナMM은 아카이브 운영자가 직접 검증한 정보다(공식 페이지에는 발매일·수록 공연 표기가 없다). 투어는 2022년 11월 ぴあアリーナMM 3회·ワールド記念ホール 2회로 열렸고, 같은 날 공연 기록이 공연 데이터베이스에도 있다.', ['operator_v601', OFF(20), 'livefans_group_198873']],
                ['5곡째 「あかりちゃん」은 이 아카이브의 음반 곡 목록에 없는 제목이다. 가사·원곡 정보는 수집하지 않았다.', [OFF(20)]]],
      holds=['あかりちゃん: 원곡·첫 발표 정보 미확인', 'DVD PROJ-3018/9 디스크 장수 확인'],
      sources=[OFF(20), 'operator_v601', 'livefans_group_198873', 'user_library', 'off_video_list'])
# 21. 劇場版 優しいスピッツ
OB = 'c2021-10-26-obihiro'
O21 = split('つぐみ / 冷たい頬 / ハヤテ / 今 / Holiday / 空も飛べるはず / 漣 / 優しいあの子 / 夕焼け / 雪風 / 大好物 / 未来コオロギ / ガーベラ / 名前をつけてやる / 運命の人')
video(slug='yasashii-spitz-obihiro', officialNo=[21], title='劇場版 優しいスピッツ a secret session in Obihiro', fullTitle='劇場版 優しいスピッツ a secret session in Obihiro', subtype='film', date='2024-06-19',
      editions=[{'id': 'bd', 'label': 'Blu-ray', 'date': '2024-06-19', 'formats': ['Blu-ray', 'CD'], 'catalog': 'PDXJ-1011', 'content': '1BD+1CD+사진집(40쪽 예정)+굿즈 · 삼방배 케이스 · Dolby Atmos(본편)',
                 'note': 'UNIVERSAL MUSIC STORE 한정 수주 생산'},
                {'id': 'dvd', 'label': 'DVD', 'date': '2024-06-19', 'formats': ['DVD', 'CD'], 'catalog': 'PDBJ-1018', 'content': '2DVD+1CD+사진집+굿즈 · 삼방배 케이스', 'note': 'UNIVERSAL MUSIC STORE 한정 수주 생산'}],
      screenings=[{'type': 'broadcast', 'date': '2022-01-29', 'note': 'WOWOWプライム 20:00 방송·WOWOWオンデマンド 배신(프로그램판)', 'sources': ['bbj_107984']},
                  {'type': 'theatrical', 'date': '2023-06-02', 'note': '극장판(애프터토크·메이킹 추가, 100분, 배급 WOWOW). 6.2 TOHOシネマズ新宿 등에서 시작해 HIMITSU STUDIO 투어 회장 근처를 도는 순회 상영',
                   'sources': ['eiga_98948', 'eiga_101560', 'realsound_1621214']}],
      discs=[{'id': 'film', 'label': '劇場版 본편', 'kind': 'film', 'runtime': '100분(극장판)', 'items': seq(O21, concert=OB)},
             {'id': 'record', 'label': '撮影記録', 'kind': 'bonus-video', 'items': [item(1, '優しいスピッツ a secret session in Obihiro 撮影記録', 'making')]}],
      overview=[['결성 30주년을 계기로 북해도 帯広의 旧双葉幼稚園園舎(1922년 건축, 국가 지정 중요문화재)에서 2021.10.26에 녹화한(운영자 검증 — 언론 자료는 2021년 10월까지 표기), 관객 없는 촬영용 라이브 세션. 감독은 松居大悟. 帯広는 「優しいあの子」가 주제가인 드라마의 무대이기도 하다.', ['eiga_98948', 'eiga_101560']],
                ['날짜는 따로 적는다 — 방송 2022.01.29(WOWOW), 극장판 공개 2023.06.02(애프터토크·메이킹 추가, 100분, HIMITSU STUDIO 투어와 나란히 순회 상영), 패키지 2024.06.19(UNIVERSAL MUSIC STORE 한정 수주 생산). Blu-ray 판만 본편 Dolby Atmos 음성을 지원한다.', ['bbj_107984', 'eiga_98948', 'eiga_101560', 'realsound_1621214', OFF(21)]],
                ['두 판 모두 CD 1장(극장판에서 고른 15곡)이 붙는다. CD 곡순은 공식 페이지의 「CD 15曲」 목록을 따른다. 같은 15곡이 음원으로도 배신됐다.', [OFF(21), 'ototoy_351667']]],
      holds=['극장판 본편 곡순 = CD 15곡 순서로 기록(영상 실물 대조 전)', 'DVD판(2DVD+1CD): 극장판 본편·撮影記録이 두 DVD에 어떻게 나뉘는지 미확인'],
      related=[('single-42', '드라마 주제가 「優しいあの子」가 실린 싱글')], sources=[OFF(21), 'operator_v601', 'eiga_98948', 'eiga_101560', 'bbj_107984', 'realsound_1621214', 'pia_353628', 'ototoy_351667', 'off_video_list'])

# ---------------------------------------------------------------- v6.0.2 LIVE CD — 실물 디스크 단위
# 근거 코드(속성별): official 공식 자료 확인 · physical 실물 음반 자료 확인 · operator 운영자 검증 · cross 외부 자료 교차 확인 · single 단일 외부 자료 확인 · none 미확인
# 트랙은 영상 항목을 (디스크 ID, 항목 번호 또는 제목)으로 가리킨다 — 같은 공연 녹음은 영상 항목의 perf를 그대로 쓴다(새 녹음 기록을 만들지 않음).
# 운영자 예비 정보(user_cd602)는 일본어 위키·중고 판매처를 바탕으로 정리된 자료라 독립 근거로 세지 않는다.
EVK = {'physical': '정식 발매 실물 음반 확인', 'rip': '원본 CD 직접 추출 데이터', 'booklet': '공식 부클릿 확인', 'operator': '운영자 직접 검증', 'official': '공식 자료 확인',
       'cross': '외부 자료 교차 확인', 'single': '단일 외부 자료 확인', 'none': '미확인'}
# v6.0.3: 운영자 직접 검증 1차 자료 — 소장 정식 발매 LIVE CD를 ODD로 직접 추출한 트랙 번호·순서·재생 시간(Blu-ray판 기준, 2009는 DVD판) + 공식 부클릿의 공연일·공연장
OPIN = json.loads((HERE / '_private/research_inputs/v603/operator_live_cd_data.json').read_text(encoding='utf-8'))
OPT = {(t['videoSlug'], t['discId'], t['trackNo']): t for d in OPIN['discs'] for t in d['tracks']}
# 스크린샷 대조로 찾은 구조화 데이터 추출 오류 — 스크린샷 값으로 정정(초)
OPERATOR_FIX = {('new-mikke-2021', 'cd2', 12): (172, '스크린샷 길이 00:02:52 — 입력 JSON·CSV의 292초(4:52)는 추출 오류')}
VERIFIED_ED = {'jamboree-2009': 'first', 'togemaru-20102011': 'first-bd', 'festivarena-2014': 'dx-bd', 'samenai-2016': 'first-bd', 'thirty30fifty50': 'dx-bd',
               'nekochigura-2020': 'first-bd', 'new-mikke-2021': 'first-bd', 'yasashii-spitz-obihiro': 'bd'}
PHYS_EV = {'contents': ['physical', 'rip', 'operator'], 'numbers': ['physical', 'rip', 'operator'], 'runtime': ['rip', 'operator']}


def mmss(sec):
    return '%d:%02d' % divmod(sec, 60) if sec is not None else None


def hms(sec):
    h, r = divmod(sec, 3600)
    return ('%d:%02d:%02d' % (h, r // 60, r % 60)) if h else mmss(sec)
SE_NOTE = '멤버 입장 SE — 스핏츠가 이 공연에서 연주한 곡이 아니므로 곡 수·공연 녹음에 넣지 않는다'


def RG(disc, a, b):
    return [(disc, n) for n in range(a, b + 1)]


def BT(title, concert, legacy=None):
    return ('bonus', title, concert, legacy)


TG10 = ['初恋クレイジー', 'ビギナー', 'つぐみ', '日なたの窓に憧れて', 'スターゲイザー', '海とピンク', '放浪カモメはどこまでも', '恋する凡人', 'チェリー']
TG11 = ['聞かせてよ', '幻のドラゴン', 'TRABANT', '冷たい頬', '鳥になって', '新月', 'シロクマ', 'どんどどん', '探検隊', '君は太陽']
CDSPEC = {
    'jamboree-2009': {
        'editions': ['first'], 'editionLabel': '初回限定盤', 'sources': ['umj_upbh9442', 'user_cd602'],
        'note': 'DVD 본편과 같은 공연(2009.01.18 さいたまスーパーアリーナ)의 23곡을 같은 순서로 두 장에 나눠 싣는다(공식 상품 페이지의 디스크별 목록).',
        'cds': [dict(id='cd1', refs=RG('d1', 1, 14), ev={'contents': ['official'], 'numbers': ['official'], 'runtime': ['none']}, sources=['umj_upbh9442']),
                dict(id='cd2', refs=RG('d1', 15, 23), ev={'contents': ['official'], 'numbers': ['official'], 'runtime': ['none']}, sources=['umj_upbh9442'])]},
    'togemaru-20102011': {
        'editions': ['first-dvd', 'first-bd'], 'editionLabel': '初回限定盤', 'sources': ['umj_upbh9484', 'natalie_59810', 'tower_news_20111118', 'hmv_news_1110200054', 'bookoff_0016728655', 'jawiki_togemaru'],
        'note': '공연마다 한 장 — CD 1은 2010.06.23 神奈川県民ホール, CD 2는 2011.07.03 さいたまスーパーアリーナ. 영상 본편은 두 공연의 곡을 섞어 배치했으므로 CD 곡순과 영상 곡순이 다르다.',
        'conflicts': ['초회 Blu-ray(UPXH-9001) 공식 상품 페이지는 2010 CD 자리에 2011 곡을 다시 적은 것으로 보인다 — 초회 DVD(UPBH-9484) 페이지·언론 기사의 목록을 따름'],
        'cds': [dict(id='cd1', refs=[('d1', t) for t in TG10], runtimeExternal='40:39', runtimeExternalSources=['hmv_news_1110200054', 'jawiki_togemaru'], runtimeNote='언론 보도·일본어 위키', note='2010.06.23 神奈川県民ホール 9곡',
                     ev={'contents': ['official', 'cross'], 'numbers': ['official', 'cross'], 'runtime': ['cross']},
                     sources=['umj_upbh9484', 'natalie_59810', 'tower_news_20111118', 'bookoff_0016728655', 'hmv_news_1110200054', 'jawiki_togemaru']),
                dict(id='cd2', refs=[('d1', t) for t in TG11], runtimeExternal='44:26', runtimeExternalSources=['jawiki_togemaru'], note='2011.07.03 さいたまスーパーアリーナ “とげまリーナ” 10곡',
                     runtimeNote='일본어 위키 — 언론 보도의 2CD 합계 85分과 맞음',
                     ev={'contents': ['official', 'cross'], 'numbers': ['official', 'cross'], 'runtime': ['single']},
                     sources=['umj_upbh9484', 'natalie_59810', 'bookoff_0016728655', 'jawiki_togemaru', 'hmv_news_1110200054'])]},
    'festivarena-2014': {
        'editions': ['dx-bd', 'dx-dvd'], 'editionLabel': 'デラックスエディション', 'sources': ['umj_upxh9011', 'jawiki_festivarena', 'operator_v601', 'barks_1000120926', 'natalie_163718', 'user_cd602'],
        'note': '본편 25곡(2014.07.10)을 같은 순서로 나누고, CD 2 끝에 전날 2014.07.09 공연의 보너스 트랙 2곡을 더한 27트랙. 공식 상품 페이지는 27곡을 디스크 구분 없이 적는다.',
        'officialCount': {'songs': 27, 'source': 'umj_upxh9011', 'note': '공식 「27曲」 = 본편 25 + 별일 수록 2(트랙 수와 같음)'},
        'digital': [{'note': '발매일부터 LIVE CD에서 MC와 보너스 트랙을 뺀 음원 배신(언론 보도)', 'sources': ['natalie_163718']}],
        'cds': [dict(id='cd1', refs=RG('v1', 1, 17), ev={'contents': ['single'], 'numbers': ['single'], 'runtime': ['none']}, sources=['jawiki_festivarena', 'user_cd602'],
                     note='「夜を駆ける」~「正夢」 17곡'),
                dict(id='cd2', refs=RG('v1', 18, 25) + [BT('不思議', 'c2014-07-09-budokan', 'cd-26'), BT('青い車', 'c2014-07-09-budokan', 'cd-27')],
                     ev={'contents': ['operator', 'single'], 'numbers': ['operator', 'single'], 'runtime': ['none']}, sources=['jawiki_festivarena', 'operator_v601', 'user_cd602'],
                     note='「ハニーハニー」~「バニーガール」 8곡 + 보너스 트랙 2곡(09·10 = 운영자 검증 번호와 일본어 위키 표기가 맞음)')]},
    'samenai-2016': {
        'editions': ['first-bd', 'first-dvd'], 'editionLabel': '初回限定盤', 'sources': ['umj_upxh9020', 'ums_upxh9020', 'jawiki_samenai', 'surugaya_438003252', 'user_cd602'],
        'note': '본편 24곡을 같은 순서로 두 장에 나눠 싣는다. 보너스 트랙은 없다(「ハチの針」는 영상 특전).',
        'officialCount': {'songs': 24, 'source': 'ums_upxh9020', 'note': '공식 스토어 「全24曲」은 연주곡만 센 수 — 실물 CD는 CD 1에 입장 SE 독립 트랙이 하나 더 있어 25트랙(13 + 12)'},
        'resolved': ['입장 SE: 실물 CD에서 독립 트랙 01로 추출됨(운영자 직접 검증) — 일본어 위키 표기(SE = 1번)와 같다. 중고 판매처 내용 일람은 SE를 적지 않고 「みなと」를 (1)로 적는다'],
        'cds': [dict(id='cd1', se='SUGINAMI MELODY', seFileTitle='イントロ', seConcert='c2016-09-13-chiba-bunka', refs=RG('v1', 1, 12),
                     ev={'contents': ['single'], 'numbers': ['none'], 'runtime': ['none']}, sources=['jawiki_samenai', 'surugaya_438003252', 'user_cd602'],
                     note='입장 SE(01) + 「みなと」~「ヒビスクス」 12곡(02~13)'),
                dict(id='cd2', refs=RG('v1', 13, 24), ev={'contents': ['single'], 'numbers': ['single'], 'runtime': ['none']}, sources=['jawiki_samenai', 'user_cd602'],
                     note='「モニャモニャ」~「野生のポルカ」 12곡(앙코르 3곡 포함)')]},
    'thirty30fifty50': {
        'editions': ['dx-bd', 'dx-dvd'], 'editionLabel': 'Deluxe Edition', 'sources': ['umj_upbh9548', 'umj_upxh9024', 'ums_upxh9024', 'jawiki_thirty', 'operator_v601', 'user_cd602'],
        'note': '본편 25곡(2017.08.24)을 같은 순서로 나누고, CD 2 끝에 전날 2017.08.23 공연의 보너스 트랙 2곡을 더한다.',
        'officialCount': {'songs': 27, 'source': 'umj_upbh9548', 'note': '공식 「27曲」 = 본편 25 + 보너스 2(연주곡) — 실물 CD는 CD 1에 입장 SE 독립 트랙이 하나 더 있어 28트랙(17 + 11)'},
        'resolved': ['입장 SE: 실물 CD에서 독립 트랙 01로 추출됨(운영자 직접 검증) — 일본어 위키 표기(SE = 1번)와 같다. 「醒めない」를 CD 1 첫 곡으로 적은 판매처 자료(운영자 자료가 전한 것)와는 다르다'],
        'cds': [dict(id='cd1', se='SUGINAMI MELODY', seFileTitle='Opening SE', seConcert='c2017-08-24-yokohama-arena', refs=RG('v1', 1, 16),
                     ev={'contents': ['single'], 'numbers': ['none'], 'runtime': ['none']}, sources=['jawiki_thirty', 'user_cd602'],
                     note='입장 SE(01) + 「醒めない」~「夜を駆ける」 16곡(02~17)'),
                dict(id='cd2', refs=RG('v1', 17, 25) + [BT('ハチの針', 'c2017-08-23-yokohama-arena', 'cd-26'), BT('恋のうた', 'c2017-08-23-yokohama-arena', 'cd-27')],
                     ev={'contents': ['operator', 'single'], 'numbers': ['operator', 'single'], 'runtime': ['none']}, sources=['jawiki_thirty', 'operator_v601', 'user_cd602'],
                     note='「夢追い虫」~「スパイダー」 9곡 + 보너스 트랙 2곡(10·11 = 운영자 검증 번호와 일본어 위키 표기가 맞음)')]},
    'nekochigura-2020': {
        'editions': ['first-bd', 'first-dvd'], 'editionLabel': '初回限定盤', 'sources': ['rakuten_17235574', 'off_video_18', 'user_cd602'],
        'note': '영상과 같은 20곡을 같은 순서로 두 장에 나눠 싣는다. 보너스 트랙은 없다.',
        'runtimeExternal': {'text': '114分／50分21秒／40分30秒', 'cds': ['50:21', '40:30'], 'sources': ['rakuten_17235574'],
                            'note': '판매처 수록 시간 표기(디스크 구분 없이 나열 — 순서대로 CD 1·CD 2와 맞춰 보면 실물 추출 합계와 2~5초 차)'},
        'cds': [dict(id='cd1', refs=RG('v1', 1, 11), ev={'contents': ['single'], 'numbers': ['single'], 'runtime': ['none']}, sources=['rakuten_17235574'], note='「恋のはじまり」~「僕のギター」 11곡'),
                dict(id='cd2', refs=RG('v1', 12, 20), ev={'contents': ['single'], 'numbers': ['single'], 'runtime': ['none']}, sources=['rakuten_17235574'], note='「猫ちぐら」~「ハネモノ」 9곡(앙코르 3곡 포함)')]},
    'new-mikke-2021': {
        'editions': ['first-bd', 'first-dvd'], 'editionLabel': '初回限定盤', 'sources': ['rakuten_17235578', 'off_video_19', 'operator_v601', 'user_cd602'],
        'note': '영상과 같은 26곡을 같은 순서로 나누고, CD 2 끝에 MIKKE 홀 공연 ゲネプロ 음원 2곡을 보너스 트랙으로 더한다.',
        'officialCount': {'songs': 28, 'source': 'off_video_19', 'note': '공식 페이지 「上記26曲+ボーナス・トラック2曲」'},
        'runtimeExternal': {'text': '143分／66分59秒／53分21秒', 'cds': ['66:59', '53:21'], 'sources': ['rakuten_17235578'],
                            'note': '판매처 수록 시간 표기(디스크 구분 없이 나열 — 순서대로 CD 1·CD 2와 맞춰 보면 실물 추출 합계와 3~6초 차)'},
        'cds': [dict(id='cd1', refs=RG('v1', 1, 16), ev={'contents': ['single'], 'numbers': ['single'], 'runtime': ['none']}, sources=['rakuten_17235578'], note='「見っけ」~「YM71D」 16곡'),
                dict(id='cd2', refs=RG('v1', 17, 26) + [BT('花と虫', 'c-mikke-genepro-kodaira', 'cd-27'), BT('ブービー', 'c-mikke-genepro-kodaira', 'cd-28')],
                     ev={'contents': ['operator', 'single'], 'numbers': ['operator', 'single'], 'runtime': ['none']}, sources=['rakuten_17235578', 'operator_v601'],
                     note='「ロビンソン」~「ヤマブキ」 10곡 + ゲネプロ 음원 보너스 트랙 2곡(11·12 = 운영자 검증 번호와 판매처 표기가 맞음)')]},
    'yasashii-spitz-obihiro': {
        'editions': ['bd', 'dvd'], 'editionLabel': None, 'label': 'CD', 'sources': [OFF(21), 'ototoy_351667'],
        'note': '극장판에서 고른 15곡. 곡순은 공식 페이지의 「CD 15曲(劇場版より)」 목록 — 극장판 본편의 실제 곡순과 같은지는 영상 실물과 대조하지 않았다.',
        'digital': [{'note': '같은 15곡의 음원 배신(배신 판매 페이지)', 'sources': ['ototoy_351667']}],
        'cds': [dict(id='cd1', refs=RG('film', 1, 15), ev={'contents': ['official'], 'numbers': ['official'], 'runtime': ['none']}, sources=[OFF(21)], note='「つぐみ」~「運命の人」 15곡')]},
}

# 판별 물리 디스크 구성 — (인쇄 표기 또는 None, 매체, 매체별 번호, [수록 내용: 디스크 ID 또는 'v1:01-13'])
# basis: official 공식 페이지 표기 · operator 운영자 자료 표기 · external 언론·판매처 표기 · logical 구성(組み枚数·형태)에서 정한 논리 순서(인쇄 번호 미확인)
PKG = {
    'jamboree-2009': {
        'first': {'basis': 'operator', 'sources': ['user_cd602', 'umj_upbh9442'], 'note': 'disc-1~disc-4 — 공식 상품 페이지의 디스크 순서·組み枚数 4와 같음',
                  'discs': [('DISC 1', 'DVD', 1, ['d1']), ('DISC 2', 'DVD', 2, ['d2']), ('DISC 3', 'CD', 1, ['cd1']), ('DISC 4', 'CD', 2, ['cd2'])]},
        'normal': {'basis': 'operator', 'sources': ['user_cd602'], 'note': '본편 23곡만 수록(보너스 DVD·LIVE CD 없음)', 'discs': [(None, 'DVD', 1, ['d1'])]}},
    'togemaru-20102011': {
        'first-dvd': {'basis': 'external', 'sources': ['tower_news_20111118', 'natalie_59810'], 'note': 'Disc-1~Disc-4',
                      'discs': [('DISC 1', 'DVD', 1, ['d1']), ('DISC 2', 'DVD', 2, ['b']), ('DISC 3', 'CD', 1, ['cd1']), ('DISC 4', 'CD', 2, ['cd2'])]},
        'first-bd': {'basis': 'external', 'sources': ['tower_news_20111118', 'natalie_59810', 'umj_upxh9001'],
                     'note': 'Disc-1~Disc-4. 보너스 디스크 매체는 공식 상품 페이지 머리 표기(DVD)와 판 구성 표기(2Blu-ray)가 달라 확인 필요',
                     'discs': [('DISC 1', 'Blu-ray', 1, ['d1']), ('DISC 2', 'Blu-ray', 2, ['b']), ('DISC 3', 'CD', 1, ['cd1']), ('DISC 4', 'CD', 2, ['cd2'])]},
        'normal-dvd': {'basis': 'external', 'sources': ['natalie_59810'], 'note': 'DISC 1은 초회판·통상판 공통(언론 기사)', 'discs': [('DISC 1', 'DVD', 1, ['d1'])]},
        'normal-bd': {'basis': 'external', 'sources': ['natalie_59810'], 'note': 'DISC 1은 초회판·통상판 공통(언론 기사)', 'discs': [('DISC 1', 'Blu-ray', 1, ['d1'])]}},
    'festivarena-2014': {
        'dx-bd': {'basis': 'logical', 'sources': ['umj_upxh9011'], 'note': '組み枚数 3(Blu-ray+2CD). 영상 디스크가 1장이라 マル秘定点観測資料映像도 그 디스크에 있다',
                  'discs': [(None, 'Blu-ray', 1, ['v1', 'dx-video']), (None, 'CD', 1, ['cd1']), (None, 'CD', 2, ['cd2'])]},
        'dx-dvd': {'basis': 'logical', 'sources': [OFF(15)], 'note': '2DVD+2CD. 두 DVD의 분할 위치와 マル秘定点観測資料映像의 위치는 확인하지 못함',
                   'discs': [(None, 'DVD', 1, ['v1']), (None, 'DVD', 2, ['v1']), (None, 'CD', 1, ['cd1']), (None, 'CD', 2, ['cd2'])]},
        'normal-bd': {'basis': 'external', 'sources': ['amazon_b0170n5xqk'], 'note': '판매처 표기 1장', 'discs': [(None, 'Blu-ray', 1, ['v1'])]},
        'normal-dvd': {'basis': 'external', 'sources': ['tower_upbh1393', 'amazon_b0170n5xqk'], 'note': '판매처 표기 2장 — Disc 2 곡별 시간으로 DVD 2 = 14 「スワン」부터',
                       'discs': [(None, 'DVD', 1, ['v1:01-13']), (None, 'DVD', 2, ['v1:14-25'])]}},
    'samenai-2016': {
        'first-bd': {'basis': 'logical', 'sources': ['umj_upxh9020', 'surugaya_438003252'], 'note': '組み枚数 3(Blu-ray+2CD). 영상 디스크가 1장이라 「ハチの針」 부트레그 영상도 그 디스크에 있다',
                     'discs': [(None, 'Blu-ray', 1, ['v1', 'boot']), (None, 'CD', 1, ['cd1']), (None, 'CD', 2, ['cd2'])]},
        'first-dvd': {'basis': 'logical', 'sources': [OFF(16)], 'note': 'DVD+2CD(공식 표기). 영상 디스크가 1장이라 「ハチの針」 부트레그 영상도 그 디스크에 있다',
                      'discs': [(None, 'DVD', 1, ['v1', 'boot']), (None, 'CD', 1, ['cd1']), (None, 'CD', 2, ['cd2'])]}},
    'thirty30fifty50': {
        'dx-bd': {'basis': 'logical', 'sources': ['umj_upxh9024', 'ums_upxh9024', 'rockinon_169677'], 'note': '組み枚数 4(2Blu-ray+2CD). 두 번째 영상 디스크 = 특전 다큐멘터리',
                  'discs': [(None, 'Blu-ray', 1, ['v1']), (None, 'Blu-ray', 2, ['dx2']), (None, 'CD', 1, ['cd1']), (None, 'CD', 2, ['cd2'])]},
        'dx-dvd': {'basis': 'logical', 'sources': ['umj_upbh9548', 'rockinon_169677'], 'note': '組み枚数 4(2DVD+2CD). 두 번째 영상 디스크 = 특전 다큐멘터리',
                   'discs': [(None, 'DVD', 1, ['v1']), (None, 'DVD', 2, ['dx2']), (None, 'CD', 1, ['cd1']), (None, 'CD', 2, ['cd2'])]}},
    'nekochigura-2020': {
        'first-bd': {'basis': 'external', 'sources': ['rakuten_17235574'], 'note': '판매처의 Disc1~Disc3 표기(Blu-ray 1장 · CD 2장)',
                     'discs': [('Disc1', 'Blu-ray', 1, ['v1']), ('Disc2', 'CD', 1, ['cd1']), ('Disc3', 'CD', 2, ['cd2'])]},
        'first-dvd': {'basis': 'logical', 'sources': [OFF(18)], 'note': 'DVD+2CD(공식 표기)', 'discs': [(None, 'DVD', 1, ['v1']), (None, 'CD', 1, ['cd1']), (None, 'CD', 2, ['cd2'])]}},
    'new-mikke-2021': {
        'first-bd': {'basis': 'external', 'sources': ['rakuten_17235578'], 'note': '판매처의 Disc1~Disc3 표기(Blu-ray 1장 · CD 2장)',
                     'discs': [('Disc1', 'Blu-ray', 1, ['v1']), ('Disc2', 'CD', 1, ['cd1']), ('Disc3', 'CD', 2, ['cd2'])]},
        'first-dvd': {'basis': 'logical', 'sources': [OFF(19)], 'note': 'DVD+2CD(공식 표기)', 'discs': [(None, 'DVD', 1, ['v1']), (None, 'CD', 1, ['cd1']), (None, 'CD', 2, ['cd2'])]}},
    'yasashii-spitz-obihiro': {
        'bd': {'basis': 'logical', 'sources': [OFF(21)], 'note': '1BD+1CD(공식 표기). 영상 디스크가 1장이라 撮影記録도 그 디스크에 있다',
               'discs': [(None, 'Blu-ray', 1, ['film', 'record']), (None, 'CD', 1, ['cd1'])]},
        'dvd': {'basis': 'logical', 'sources': [OFF(21)], 'note': '2DVD+1CD(공식 표기). 극장판 본편·撮影記録이 두 DVD에 어떻게 나뉘는지는 확인하지 못함',
                'discs': [(None, 'DVD', 1, []), (None, 'DVD', 2, []), (None, 'CD', 1, ['cd1'])]}},
}


def build_cds(v, spec, perfs):
    """CDSPEC → v['cds'](디스크별 트랙) · v['cdSet'](묶음 정보). 같은 녹음은 perf 공유, 보너스 트랙만 새 녹음 기록.
    v6.0.3: 트랙 번호·순서·재생 시간은 운영자 직접 검증 1차 자료(소장 정식 발매 CD 원본 추출) — 입장 SE는 독립 트랙 01."""
    discs = {d['id']: d for d in v['discs']}
    cds, seqn = [], 0
    for k, cs in enumerate(spec['cds'], 1):
        tracks, n = [], 0
        if cs.get('se'):
            n += 1
            sid, _ = link(cs['se'])
            tracks.append({'id': '%s-%02d' % (cs['id'], n), 'trackId': '%s/%s/%02d' % (v['slug'], cs['id'], n), 'no': n, 'discTrack': n, 'order': None, 'label': '%02d' % n,
                           'kind': 'se', 'title': cs['se'], 'titleSource': '일본어 위키 표기(공식 트랙명 표기 미확인)', 'fileTitle': cs.get('seFileTitle'), 'song': sid,
                           'concert': cs['seConcert'], 'independentTrack': True, 'note': SE_NOTE,
                           'legacy': ['%s-se' % cs['id']], 'legacyTrackIds': ['%s/%s/se' % (v['slug'], cs['id'])]})
        for order, r in enumerate(cs['refs'], 1):
            n += 1
            seqn += 1
            tr = {'id': '%s-%02d' % (cs['id'], n), 'trackId': '%s/%s/%02d' % (v['slug'], cs['id'], n), 'no': n, 'discTrack': n, 'order': order, 'label': '%02d' % n, 'kind': 'song'}
            if cs.get('se'):    # v6.0.2의 곡순 앵커(cd1-o01 …)·트랙 ID를 새 번호 안에 남긴다
                tr['legacy'] = ['%s-o%02d' % (cs['id'], order)]
                tr['legacyTrackIds'] = ['%s/%s/o%02d' % (v['slug'], cs['id'], order)]
            if r[0] == 'bonus':
                _, title, conc, legacy = r
                it = item(seqn, title, concert=conc)
                pid = '%s--%s' % (conc, it['song'] or title)
                tr.update({'title': title, 'song': it['song'], 'concert': conc, 'perf': pid, 'ref': None, 'seq': seqn, 'bonus': True})
                if it.get('version'):
                    tr['version'] = it['version']
                if legacy:
                    tr['legacy'] = tr.get('legacy', []) + [legacy]
                p = perfs.setdefault(pid, {'id': pid, 'concert': conc, 'song': it['song'], 'title': title, 'appearsIn': []})
                p['appearsIn'].append({'video': v['slug'], 'media': 'CD', 'disc': cs['id'], 'no': n, 'track': tr['trackId']})
            else:
                d = discs[r[0]]
                src = next(x for x in d['items'] if (x['no'] == r[1] if isinstance(r[1], int) else x['title'] == r[1]))
                tr.update({'title': src['title'], 'song': src['song'], 'concert': src.get('concert'), 'perf': src.get('perf'), 'ref': '%s-%02d' % (d['id'], src['no']), 'seq': seqn})
                if src.get('version'):
                    tr['version'] = src['version']
                if src.get('encore'):
                    tr['encore'] = src['label']
                if src.get('perf'):
                    perfs[src['perf']]['appearsIn'].append({'video': v['slug'], 'media': 'CD', 'disc': cs['id'], 'no': n, 'track': tr['trackId'], 'via': d['id'], 'viaNo': src['no']})
            tracks.append(tr)
        # 재생 시간·제목 — 운영자 원본 추출 데이터(스크린샷 대조로 찾은 오류는 OPERATOR_FIX로 정정)
        for t in tracks:
            o = OPT.get((v['slug'], cs['id'], t['no']))
            if not o:
                raise SystemExit('운영자 자료에 없는 트랙: %s %s %d' % (v['slug'], cs['id'], t['no']))
            okey = o['existingTrackId'] in [t['trackId']] + t.get('legacyTrackIds', [])
            if not okey or o['title'] != t['title'] or (o['kind'] == 'se') != (t['kind'] == 'se') or o['concertId'] != t.get('concert'):
                raise SystemExit('운영자 자료와 트랙이 맞지 않음: %s / %s' % (t['trackId'], o['existingTrackId']))
            fx = OPERATOR_FIX.get((v['slug'], cs['id'], t['no']))
            t['duration'] = fx[0] if fx else o['durationSeconds']
            t['durationText'] = mmss(t['duration'])
            if fx:
                t['durationFix'] = {'input': o['durationSeconds'], 'note': fx[1]}
            if o['sourceDisplayTitle'] != t['title'] and t['kind'] != 'se':
                t['fileTitle'] = o['sourceDisplayTitle']
        songs = [t for t in tracks if t['kind'] == 'song']
        nse = len(tracks) - len(songs)
        tot = sum(t['duration'] for t in tracks)
        if len(OPT) and len([1 for key in OPT if key[:2] == (v['slug'], cs['id'])]) != len(tracks):
            raise SystemExit('트랙 수가 운영자 자료와 다름: %s %s' % (v['slug'], cs['id']))
        cd = {'id': cs['id'], 'mediaType': 'CD', 'mediaNo': k, 'label': spec.get('label') or ('LIVE CD %d' % k), 'editions': spec['editions'],
              'verifiedEdition': VERIFIED_ED[v['slug']], 'numbering': 'confirmed', 'trackCount': len(tracks),
              'songCount': len(songs), 'seCount': nse, 'bonusCount': sum(1 for t in songs if t.get('bonus')),
              'durationTotal': tot, 'runtime': mmss(tot), 'runtimeBasis': '트랙별 표시 시간(원본 CD 직접 추출 파일, 초 단위)의 합계',
              'durationMain': sum(t['duration'] for t in songs if not t.get('bonus')), 'durationBonus': sum(t['duration'] for t in songs if t.get('bonus')),
              'durationSE': sum(t['duration'] for t in tracks if t['kind'] == 'se'),
              'runtimeExternal': cs.get('runtimeExternal'), 'runtimeExternalSources': cs.get('runtimeExternalSources', []), 'runtimeNote': cs.get('runtimeNote'),
              'evidence': PHYS_EV, 'externalEvidence': cs['ev'], 'sources': ['operator_rip_v603'] + cs['sources'], 'note': cs.get('note'), 'tracks': tracks}
        ext = spec.get('runtimeExternal')
        if ext and not cd['runtimeExternal']:
            cd['runtimeExternal'] = ext['cds'][k - 1]
            cd['runtimeExternalSources'] = ext['sources']
            cd['runtimeNote'] = '판매처 표기는 디스크 구분 없이 나열(%s) — 표기 순서로 맞춘 값' % ext['text']
        if cd['runtimeExternal']:
            mm, ss_ = (int(x) for x in cd['runtimeExternal'].split(':'))
            cd['runtimeDiff'] = tot - (mm * 60 + ss_)
        cds.append(cd)
    v['cds'] = cds
    tt = sum(c['durationTotal'] for c in cds)
    v['cdSet'] = {'count': len(cds), 'editions': spec['editions'], 'editionLabel': spec.get('editionLabel'), 'verifiedEdition': VERIFIED_ED[v['slug']],
                  'note': spec['note'], 'sources': ['operator_rip_v603'] + spec['sources'],
                  'trackTotal': sum(c['trackCount'] for c in cds), 'songTotal': sum(c['songCount'] for c in cds),
                  'bonusTotal': sum(c['bonusCount'] for c in cds), 'seTotal': sum(c['seCount'] for c in cds),
                  'durationTotal': tt, 'runtime': hms(tt), 'durationMain': sum(c['durationMain'] for c in cds), 'durationBonus': sum(c['durationBonus'] for c in cds),
                  'durationSE': sum(c['durationSE'] for c in cds), 'officialCount': spec.get('officialCount'),
                  'runtimeExternal': spec.get('runtimeExternal'), 'resolved': spec.get('resolved', []), 'conflicts': spec.get('conflicts', []), 'digital': spec.get('digital', [])}


def apply_pkg(v):
    for e in v['editions']:
        pk = PKG.get(v['slug'], {}).get(e['id'])
        if not pk:
            continue
        e['discBasis'], e['discSources'], e['discNote'] = pk['basis'], pk['sources'], pk['note']
        e['discs'] = []
        for pos, (printed, media, mno, content) in enumerate(pk['discs'], 1):
            e['discs'].append({'pos': pos, 'printed': printed, 'media': media, 'mediaNo': mno, 'content': content})


# ---------------------------------------------------------------- 공식 라이브 영상(기존 영상 검수 기록과 연결)
OFFICIAL_LIVE = {('jamboree-3', 'v1', 17): 'A0KrSvfo0q8', ('samenai-2016', 'v1', 16): 'kM2FGM9UXuE', ('nekochigura-2020', 'v1', 17): 'yRuknrnRp-k', ('thirty30fifty50', 'v1', 4): 'OARhH5sFERQ'}

# 페이지·데이터에 싣는 운영자 소장 자료 표기(내부 작업 문구 대신) — 원래 색인 기록은 연구용 sources60.jsonl에 그대로 있다
PUBSRC = {'user_setlists': dict(SRC['user_setlists'], title='운영자 직접 검증 — 소장 정식 발매 영상물의 트랙 목록', pub='SPHILATZ 아카이브 운영자', kind='운영자 직접 검증(공식 발표 정보 아님)',
                                url=None, supports='곡별 공연일·회장(ジャンボリー・デラックス 31곡, 放浪隼純情双六 17+8곡), 横浜サンセット2013 23곡 곡순, JAMBOREE 3 공연일·회장'),
          'user_library': dict(SRC['user_library'], title='운영자 직접 검증 — 소장 정식 발매 영상물 목록', pub='SPHILATZ 아카이브 운영자', kind='운영자 직접 검증(공식 발표 정보 아님)', url=None,
                               supports='작품별 발매일·공연일 관리 표기 — v6.0.1에서 운영자가 검증 완료로 확인'),
          'operator_v601': dict(SRC['operator_v601'], title='운영자 검증 공연·발매 정보'),
          'operator_rip_v603': dict(SRC['operator_rip_v603'], title='정식 발매 실물 음반 확인 — 원본 CD 직접 추출 데이터 · 공식 부클릿 확인(운영자 직접 검증)',
                                    read='운영자 직접 검증 자료(실물 CD·부클릿은 운영자가 확인)'),
          'user_cd602': dict(SRC['user_cd602'], title='운영자 제공 자료 — 라이브 영상·LIVE CD 수록 정리', kind='운영자 제공 자료(공식 발표 정보 아님)',
                             supports='2009 초회판 disc-1~4 구성과 보너스 DVD 곡별 공연·MC 위치, NEW MIKKE·THIRTY·醒めない 수록 표기, LIVE CD 분할 예비 정보(일본어 위키·중고 판매처를 바탕으로 정리한 자료 — 독립 출처로 세지 않음)')}

SUB = [{'id': 'live', 'label': 'Live Videos', 'labelKo': '라이브 영상'}, {'id': 'live-comp', 'label': 'Live Compilations', 'labelKo': '라이브 모음'},
       {'id': 'mv', 'label': 'Music Video Collections', 'labelKo': '뮤직비디오 모음'}, {'id': 'film', 'label': 'Concert Films', 'labelKo': '공연 영화'},
       {'id': 'fc', 'label': 'Fan Club Exclusives', 'labelKo': '팬클럽 한정'}]


def main():
    perfs = {}
    for v in V:
        for d in v['discs']:
            for it in d.get('items', []) + d.get('extra', []):
                if (v['slug'], d['id'], it['no']) in OFFICIAL_LIVE:
                    it['officialVideo'] = OFFICIAL_LIVE[(v['slug'], d['id'], it['no'])]
                if it['kind'] == 'song' and it.get('concert') and it['concert'] != 'c-unknown':
                    pid = '%s--%s' % (it['concert'], it['song'] or it['title'])
                    it['perf'] = pid
                    p = perfs.setdefault(pid, {'id': pid, 'concert': it['concert'], 'song': it['song'], 'title': it['title'], 'appearsIn': []})
                    p['appearsIn'].append({'video': v['slug'], 'disc': d['id'], 'no': it['no']})
        # v6.0.2: LIVE CD는 실물 디스크 단위로 따로 둔다(v['cds']) — 영상과 같은 녹음은 영상 항목의 perf를 가리키고, CD에만 있는 보너스 트랙만 새 녹음 기록
        if v['slug'] in CDSPEC:
            build_cds(v, CDSPEC[v['slug']], perfs)
        else:
            v['cds'] = []
        apply_pkg(v)
    # v6.0.3: LIVE CD 곡의 공연일·공연장 = 운영자가 소장 영상물의 공식 부클릿으로 확인(근거 속성 booklet 추가 — 공식 발표 여부와는 별개)
    for v in V:
        for cd in v['cds']:
            for t in cd['tracks']:
                c = C.get(t.get('concert'))
                if c and 'booklet' not in c['evidence']:
                    c['evidence'].append('booklet')
                    c['bookletVerified'] = True
                    if 'operator_rip_v603' not in c['sources']:
                        c['sources'].append('operator_rip_v603')
    used_src = sorted({s for v in V for s in v['sources']} | {s for c in C.values() for s in c['sources']} |
                      {s for v in V for x in v['screenings'] + v['media'] for s in x.get('sources', [])} | {s for v in V for p in v['overview'] for s in p[1]} |
                      {s for v in V for cd in v['cds'] for s in cd['sources']} | {s for v in V if v.get('cdSet') for s in v['cdSet']['sources']} |
                      {s for v in V if v.get('cdSet') for x in v['cdSet']['digital'] for s in x['sources']} |
                      {v['cdSet']['officialCount']['source'] for v in V if v.get('cdSet') and v['cdSet'].get('officialCount')} |
                      {s for v in V for e in v['editions'] for s in e.get('discSources', [])} | {s for v in V for d in v['discs'] for x in d.get('splits', []) for s in x['sources']})
    missing = [s for s in used_src if s not in SRC]
    if missing:
        raise SystemExit('출처 색인에 없는 ID: %s' % missing)
    out = {'about': '스핏츠 라이브·영상 작품 데이터(v6.0.2). 공연(concerts)·공연 녹음(performances)·영상 작품(videos: 판·영상 디스크·수록 항목·LIVE CD)을 나눠 기록한다. '
                    '같은 공연 녹음이 영상과 LIVE CD 등 여러 판·디스크에 실리면 performances 한 건을 함께 가리킨다(appearsIn의 via = 같은 녹음을 다시 실은 자리). '
                    'LIVE CD는 videos[].cds에 실물 디스크 단위로(트랙 번호는 디스크마다 01부터, 확정되지 않은 번호는 null), 판별 물리 디스크 순서는 editions[].discs에 둔다. '
                    '곡은 data/songs/spitz.json의 곡 ID로 연결한다. 확인되지 않은 값은 null로 두고 note에 상태를 적는다.',
           'evidenceCodes': EVK,
           'artist': 'spitz', 'checked': '2026-12-05', 'subtypes': SUB,
           'formats': ['VHS', 'DVD', 'Blu-ray', 'CD', '극장 공개', '온라인 상영', '공식 YouTube 공개', 'TV 방송', '팬클럽 한정'],
           'concerts': list(C.values()), 'performances': list(perfs.values()), 'videos': V,
           'sources': [PUBSRC.get(s, SRC[s]) for s in used_src], 'unmatched': UNMATCHED}
    p = HERE / 'data/live/spitz.json'
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():   # covers_build.py·테마 계산이 채운 필드는 다시 만들 때도 유지
        old = {v['slug']: v for v in json.loads(p.read_text(encoding='utf-8'))['videos']}
        for v in V:
            for k in ('cover', 'coverLarge', 'coverAsset', 'coverSize', 'coverRights', 'theme', 'themeSource'):
                if k in old.get(v['slug'], {}):
                    v[k] = old[v['slug']][k]
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    n_items = sum(len(d.get('items', [])) for v in V for d in v['discs'])
    cds = [cd for v in V for cd in v['cds']]
    print('videos', len(V), 'editions', sum(len(v['editions']) for v in V), 'concerts', len(C), 'performances', len(perfs), 'items', n_items, 'unmatched', UNMATCHED)
    print('live-cd works', sum(1 for v in V if v['cds']), 'cds', len(cds), 'tracks', sum(len(c['tracks']) for c in cds), 'songs', sum(c['songCount'] for c in cds),
          'bonus', sum(c['bonusCount'] for c in cds), 'se', sum(c['seCount'] for c in cds), 'seconds', sum(c['durationTotal'] for c in cds),
          'per-cd', ' '.join('%s/%s=%s' % (v['slug'][:8], c['id'], c['runtime']) for v in V for c in v['cds']))


if __name__ == '__main__':
    main()
