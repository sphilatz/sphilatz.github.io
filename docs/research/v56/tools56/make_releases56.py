"""data/releases/spitz/<id>.json — 비정규 발매물 13종의 수록 구성·에디션·정보 표. 근거: _work56/research (공식 사이트·매체·jawiki)."""
import json, pathlib
V = pathlib.Path('/home/claude/v56')
OUT = V / 'data/releases/spitz'
def T(no, title, song=None, version=None, origin=None, note=None, cover=None):
    d = {'no': no, 'title': title, 'song': song or title}
    for k, v in (('version', version), ('origin', origin), ('note', note), ('cover', cover)):
        if v: d[k] = v
    return d
S = lambda n: '%d번째 싱글' % n
R = {}
R['kachofugetsu'] = dict(label='ポリドール', catalog='POCH-1776', format='CD', sources=['off_kachofugetsu', 'jawiki_kacho'],
  info=[('발매일', '1999.03.25'), ('형태', 'CD 1장 · 13곡'), ('품번', 'POCH-1776'), ('레이블', 'ポリドール'), ('분류', 'Special Album (싱글 커플링·앨범 미수록곡 모음)'), ('최고 순위', '오리콘 주간 3위'), ('인증', '일본레코드협회 더블 플래티넘'), ('상태', '2021년 『花鳥風月+』 발매에 따라 출하 종료')],
  discs=[{'tracks': [T(1, '流れ星', origin='20th 싱글 표제곡 (1999.04.28, 앨범보다 뒤에 싱글 발매)'), T(2, '愛のしるし', origin='PUFFY에게 제공한 곡의 셀프 커버', note='20th 싱글 「流れ星」에 LIVE\'98 version 수록'),
    T(3, 'スピカ', origin='19th 싱글 「楓／スピカ」(양A면)'), T(4, '旅人', origin='14th 싱글 「渚」 커플링'), T(5, '俺のすべて', origin='11th 싱글 「ロビンソン」 커플링'),
    T(6, '猫になりたい', origin='9th 싱글 「青い車」 커플링'), T(7, '心の底から', origin='6th 싱글 「裸のままで」 커플링'), T(8, 'マーメイド', origin='4th 싱글 「惑星のかけら」 커플링'),
    T(9, 'コスモス', origin='5th 싱글 「日なたの窓に憧れて」 커플링'), T(10, '野生のチューリップ', origin='최초 발매 확인 못함'), T(11, '鳥になって', origin='3rd 싱글 「魔女旅に出る」 커플링'),
    T(12, 'おっぱい', origin='인디 미니 앨범 『ヒバリのこころ』(1990)', note='본작에서는 인트로 일부를 잘라 수록 — 오리지널은 『花鳥風月+』'), T(13, 'トゲトゲの木', origin='인디 미니 앨범 『ヒバリのこころ』(1990)')]}],
  editions=[{'label': '초회반', 'date': '1999-03-25', 'catalog': 'POCH-1776', 'note': '북 사양 + 해설서 「特別対談」 (jawiki)'}])
R['kachofugetsu-plus'] = dict(label='Polydor Records / ユニバーサル ミュージック', catalog='UPCH-2224', format='CD · 2LP', sources=['off_kachofugetsu_plus', 'bbj_kacho_plus', 'pia_182993', 'pia_202028', 'bbj_fukayomi_2021'],
  info=[('발매일', '2021.09.15'), ('형태', 'CD 1장 · 17곡 / 2LP(180g, 완전 수주 한정 생산)'), ('품번', 'CD UPCH-2224'), ('가격', 'CD 3,300엔 · 2LP 4,950엔(세금 포함)'), ('마스터링', 'CD 전곡 Stephen Marcussen 리마스터 / LP 커팅 小鐡徹'), ('분류', 'Special Album — 『花鳥風月』(1999) 확장판'), ('최고 순위', 'Billboard JAPAN Top Albums Sales 2위 (19,353장, 2021.09.13~19 집계)')],
  discs=[{'tracks': [T(i + 1, t, origin='『花鳥風月』 수록') for i, t in enumerate(['流れ星', '愛のしるし', 'スピカ', '旅人', '俺のすべて', '猫になりたい', '心の底から', 'マーメイド', 'コスモス', '野生のチューリップ', '鳥になって'])] + [
    T(12, 'ヒバリのこころ', version='인디즈판', origin='인디 미니 앨범 『ヒバリのこころ』 수록'), T(13, 'トゲトゲの木', origin='『花鳥風月』 · 인디 미니 앨범 『ヒバリのこころ』 수록'), T(14, '353号線のうた', origin='인디 미니 앨범 『ヒバリのこころ』 수록'),
    T(15, '恋のうた', version='인디즈판', origin='인디 미니 앨범 『ヒバリのこころ』 수록'), T(16, 'おっぱい', origin='『花鳥風月』 · 인디 미니 앨범 『ヒバリのこころ』 수록', note='『花鳥風月』판은 인트로 일부 컷 — 본작은 오리지널(jawiki)'), T(17, '死にもの狂いのカゲロウを見ていた', origin='인디 미니 앨범 『ヒバリのこころ』 수록')]}],
  editions=[{'label': 'CD', 'date': '2021-09-15', 'catalog': 'UPCH-2224', 'note': '17곡'}, {'label': '2LP', 'date': '2021-09-15', 'catalog': None, 'note': '180g 중량반 · 완전 수주 한정 생산 · A 1~5 / B 6~9 / C 野生のチューリップ·鳥になって·ヒバリのこころ·トゲトゲの木 / D 353号線のうた·恋のうた·おっぱい·死にもの狂いのカゲロウを見ていた'}])
R['iroirogoromo'] = dict(label='ユニバーサルJ', catalog='UPCH-1335', format='CD', sources=['off_iroirogoromo', 'jawiki_iroiro'],
  info=[('발매일', '2004.03.17'), ('읽기', 'いろいろごろも'), ('형태', 'CD 1장 · 14곡'), ('품번', 'UPCH-1335'), ('레이블', 'ユニバーサルJ'), ('마스터링', 'Stephen Marcussen'), ('분류', 'Special Album'), ('최고 순위', '오리콘 주간 1위 · 2004년 연간 60위'), ('인증', '일본레코드협회 플래티넘'), ('아날로그', '2021.09.15 2LP(커팅 小鐡徹)')],
  discs=[{'tracks': [T(1, 'スターゲイザー', origin='28th 싱글 표제곡 · 앨범 첫 수록'), T(2, 'ハイファイ・ローファイ(NEW MIX)', song='ハイファイ・ローファイ', version='NEW MIX', origin='『99ep』(1999) 수록곡의 새 믹스'),
    T(3, '稲穂(NEW MIX)', song='稲穂', version='NEW MIX', origin='25th 싱글 「さわって・変わって」 커플링의 새 믹스'), T(4, '魚', origin='『99ep』(1999) 수록'), T(5, 'ムーンライト', origin='21st 싱글 「ホタル」 커플링'),
    T(6, 'メモリーズ', origin='22nd 싱글 「メモリーズ／放浪カモメはどこまでも」 · 오리지널판 앨범 첫 수록'), T(7, '青春生き残りゲーム(NEW MIX)', song='青春生き残りゲーム', version='NEW MIX', origin='『99ep』(1999) 수록곡의 새 믹스'),
    T(8, 'SUGINAMI MELODY', origin='26th 싱글 「ハネモノ」 커플링'), T(9, '船乗り', origin='23rd 싱글 「遥か」 커플링'), T(10, '春夏ロケット', origin='21st 싱글 「ホタル」 커플링'),
    T(11, '孫悟空', origin='27th 싱글 「水色の街」 커플링'), T(12, '大宮サンセット', origin='24th 싱글 「夢追い虫」 커플링'), T(13, '夢追い虫', origin='24th 싱글 표제곡 · 앨범 첫 수록'), T(14, '僕はジェット', version='Previously Unreleased Track', origin='아마추어 시절 녹음 미발표 음원')]}],
  editions=[{'label': '초회반', 'date': '2004-03-17', 'catalog': 'UPCH-1335', 'note': '3면 디지팩 + 멤버 전곡 해설 「『色色衣』リリース記念特別座談会」 (jawiki)'}, {'label': '2LP', 'date': '2021-09-15', 'catalog': None, 'note': '180g 중량반 · 완전 수주 한정 생산(ぴあ)'}])
R['orutana'] = dict(label='ユニバーサルJ', catalog='UPCH-1863', format='CD', sources=['off_orutana', 'jawiki_orutana', 'bookoff_orutana'],
  info=[('발매일', '2012.02.01'), ('형태', 'CD 1장 · 14곡'), ('품번', 'UPCH-1863'), ('레이블', 'ユニバーサルJ'), ('분류', 'Special Album (커플링·트리뷰트 참가곡·커버)'), ('최고 순위', '오리콘 주간 3위 · Billboard JAPAN Top Albums Sales 3위'), ('인증', '일본레코드협회 골드'), ('아날로그', '2021.09.15 2LP')],
  discs=[{'tracks': [T(1, 'リコリス', origin='29th 싱글 「正夢」 커플링'), T(2, 'さすらい', origin='2007 트리뷰트 『奥田民生・カバーズ』 참가곡', cover='奥田民生'),
    T(3, 'ラクガキ王国', origin='32nd 싱글 「ルキンフォー」 커플링'), T(4, '14番目の月(おるたな Mix)', song='14番目の月', version='おるたな Mix', origin='2002 유밍 트리뷰트 『Queen\'s Fellows』 참가곡 · 高山徹 리믹스', cover='荒井由実'),
    T(5, '三日月ロック その3', origin='28th 싱글 「スターゲイザー」 커플링'), T(6, 'タイム・トラベル', origin='2011 드라마 『僕とスターの99日』 주제가로 커버 · 본작에서 첫 음반화(뉴 레코딩)', cover='原田真二'),
    T(7, '夕焼け', origin='33rd 싱글 「群青」 커플링'), T(8, 'まもるさん', origin='34th 싱글 「若葉」 커플링'), T(9, '初恋に捧ぐ', origin='본작을 위한 커버(뉴 레코딩)', cover='初恋の嵐'),
    T(10, 'テクテク', origin='30th 싱글 「春の歌／テクテク」(양A면)'), T(11, 'シャララ', origin='31st 싱글 「魔法のコトバ」 커플링'), T(12, '12月の雨の日', origin='2002 트리뷰트 『HAPPY END PARADE』 참가곡', cover='はっぴいえんど'),
    T(13, 'さよなら大好きな人', origin='본작을 위한 커버(뉴 레코딩)', cover='花＊花'), T(14, 'オケラ', origin='35th 싱글 「君は太陽」 커플링')]}],
  editions=[{'label': 'CD', 'date': '2012-02-01', 'catalog': 'UPCH-1863'}, {'label': '2LP', 'date': '2021-09-15', 'catalog': None, 'note': '첫 아날로그화(ぴあ)'}])
R['aurora'] = dict(label='ポリドール', catalog='UPCH-1183', format='CD', sources=['off_aurora', 'jawiki_aurora'],
  info=[('발매일', '1992.04.25'), ('형태', 'CD 1장 · 5곡'), ('품번', 'UPCH-1183 (공식 사이트 현행 표기 · 최초 품번 미확인)'), ('레이블', 'ポリドール'), ('편곡', '長谷川智樹 with スピッツ · 스트링스 加藤JOE STRINGS GROUP'), ('분류', 'Mini Album (콘셉트 미니 앨범)'), ('재발매', '2002.10.16 리마스터(Stephen Marcussen) · 오리지널반 생산 종료')],
  discs=[{'tracks': [T(1, '魔法'), T(2, '田舎の生活'), T(3, 'ナイフ'), T(4, '海ねこ'), T(5, '涙')]}], editions=[])
R['99ep'] = dict(label='ポリドール', catalog='POCH-1750', format='CD', sources=['off_99ep', 'jawiki_99ep'],
  info=[('발매일', '1999.01.01'), ('형태', '12cm CD · 3곡 EP'), ('품번', 'POCH-1750'), ('레이블', 'ポリドール'), ('제작', '전곡 셀프 프로듀스'), ('최고 순위', '오리콘 주간 8위(멤버 의향으로 앨범 취급)'), ('상태', '『色色衣』(2004) 발매에 따라 생산 종료')],
  discs=[{'tracks': [T(1, 'ハイファイ・ローファイ', version='99ep판'), T(2, '魚'), T(3, '青春生き残りゲーム', version='99ep판')]}],
  editions=[{'label': '초회반', 'date': '1999-01-01', 'catalog': 'POCH-1750', 'note': '3면 디지팩 · おみくじ·특제 스티커 동봉 (jawiki)'}])
R['hibari-no-kokoro-indies'] = dict(label='ミストラル (Mistral)', catalog=None, format='CD', sources=['bbj_kacho_plus', 'pia_202028', 'jawiki_hibari'],
  info=[('발매', '1990년 3월 (일본어 위키백과는 1990.03.21)'), ('형태', 'CD · 6곡 미니 앨범'), ('레이블', 'ミストラル (인디)'), ('유통', '초회 생산분만 유통'), ('품번', '확인하지 못함'), ('재수록', '『花鳥風月』(1999) 2곡 · 『花鳥風月+』(2021) 6곡 전곡')],
  discs=[{'title': '수록곡 (곡순 미확인 — 『花鳥風月+』 표기 순)', 'tracks': [T(1, 'ヒバリのこころ', version='인디즈판'), T(2, 'トゲトゲの木'), T(3, '353号線のうた'), T(4, '恋のうた', version='인디즈판'), T(5, 'おっぱい'), T(6, '死にもの狂いのカゲロウを見ていた')]}], editions=[])
R['recycle-greatest-hits'] = dict(label='ポリドール', catalog='POCH-1900', format='CD', sources=['jawiki_recycle', 'bbj_goods_recycle'],
  info=[('발매일', '1999.12.15'), ('형태', 'CD 1장 · 13곡'), ('품번', 'POCH-1900'), ('레이블', 'ポリドール'), ('표기', '재킷의 SPITZ는 거울 문자 (상품 페이지에 ZTIPS 표기 사례)'), ('최고 순위', '오리콘 주간 1위 · 2000년 연간 6위'), ('누계', '약 220만 장 (日刊スポーツ 2006.01.09 등, 일본어 위키백과 경유)'), ('상태', '2006년 1월 말 제조 중지 (같은 기사)'), ('공식 디스코그래피', '미게재')],
  discs=[{'tracks': [T(i + 1, t) for i, t in enumerate(['君が思い出になる前に', '空も飛べるはず', '青い車', 'スパイダー', 'ロビンソン', '涙がキラリ☆', 'チェリー', '渚', 'スカーレット', '夢じゃない', '運命の人', '冷たい頬', '楓'])]}],
  editions=[{'label': '초회반', 'date': '1999-12-15', 'catalog': 'POCH-1900', 'note': '종이 재킷 (MdN 2018, 일본어 위키백과 경유)'}])
CH1 = ['ヒバリのこころ', '夏の魔物', '魔女旅に出る', '惑星のかけら', '日なたの窓に憧れて', '裸のままで', '君が思い出になる前に', '空も飛べるはず', '青い車', 'スパイダー', 'ロビンソン', '涙がキラリ☆', 'チェリー', '渚', 'スカーレット']
CH2 = ['夢じゃない', '運命の人', '冷たい頬', '楓', '流れ星', 'ホタル', 'メモリーズ', '遥か', '夢追い虫', 'さわって・変わって', 'ハネモノ', '水色の街', 'スターゲイザー', '正夢', '春の歌']
CH3 = ['魔法のコトバ', 'ルキンフォー', '群青', '若葉', '君は太陽', 'つぐみ', 'シロクマ', 'タイム・トラベル', 'さらさら', '愛のことば -2014mix-', '雪風', 'みなと', 'ヘビーメロウ', '歌ウサギ', '1987→']
def chT(lst):
    out = []
    for i, t in enumerate(lst):
        kw = {}
        if t == '愛のことば -2014mix-': kw = dict(song='愛のことば', version='-2014mix-', origin='39th 싱글(배신 한정) · 스핏츠 앨범 첫 수록')
        elif t == 'タイム・トラベル': kw = dict(origin='『おるたな』 수록 커버 · 2011.10.30 착우타 배신곡(싱글 아님)', cover='原田真二')
        elif t == 'ヘビーメロウ': kw = dict(origin='신곡 · フジテレビ 『めざましテレビ』 2017년 테마송')
        elif t == '歌ウサギ': kw = dict(origin='신곡 · 영화 『先生！、、、好きになってもいいですか？』 주제가')
        elif t == '1987→': kw = dict(origin='신곡')
        elif t == '雪風': kw = dict(origin='40th 싱글(배신 한정) · 싱글 버전 첫 CD화')
        elif t in ('ヒバリのこころ', '日なたの窓に憧れて', '遥か'): kw = dict(version='Single Version', origin='싱글 버전 앨범 첫 수록')
        out.append(T(i + 1, t, **kw))
    return out
R['cyclehit-1991-1997'] = dict(label='ユニバーサルJ', catalog='UPCH-1481', format='CD', sources=['off_ch9197_2006', 'off_ch9197_2017', 'jawiki_cyclehit', 'utaten_10231'],
  info=[('발매일', '2006.03.25 (2017.07.05 리마스터 재발매)'), ('형태', 'CD 1장 · 15곡 / 초회반 + 보너스 CD'), ('품번', '초회반 UPCH-9231 · 통상반 UPCH-1481 · 2017년판 UPCH-2129'), ('레이블', 'ユニバーサルJ'), ('분류', '싱글 컬렉션 — 공식 명칭상 베스트 앨범이 아님'), ('수록 범위', '1st 「ヒバリのこころ」 ~ 15th 「スカーレット」 표제곡')],
  discs=[{'tracks': chT(CH1)}],
  editions=[{'label': '초회 한정반', 'date': '2006-03-25', 'catalog': 'UPCH-9231', 'kind': 'tracks', 'note': '슬리브 케이스 · 보너스 CD', 'bonus': [T(1, 'めざめ', song='めざめ', origin='「空も飛べるはず」의 데모 음원')]},
            {'label': '통상반', 'date': '2006-03-25', 'catalog': 'UPCH-1481', 'kind': 'base'},
            {'label': '2017 리마스터', 'date': '2017-07-05', 'catalog': 'UPCH-2129', 'kind': 'remaster', 'note': 'Marcussen Mastering 리마스터 · 보너스 CD 없음'}])
R['cyclehit-1997-2005'] = dict(label='ユニバーサルJ', catalog='UPCH-1482', format='CD', sources=['off_ch9705_2006', 'off_ch9705_2017', 'jawiki_cyclehit', 'utaten_10231'],
  info=[('발매일', '2006.03.25 (2017.07.05 리마스터 재발매)'), ('형태', 'CD 1장 · 15곡 / 초회반 + 보너스 CD'), ('품번', '초회반 UPCH-9232 · 통상반 UPCH-1482 · 2017년판 UPCH-2130'), ('레이블', 'ユニバーサルJ'), ('분류', '싱글 컬렉션'), ('수록 범위', '16th 「夢じゃない」 ~ 30th 「春の歌」 표제곡(양A면은 첫 곡)'), ('최고 순위', '오리콘 주간 3위 · 2006년 연간 19위 (일본어 위키백과 — 오리콘 기사 제목과 상충, 보류)')],
  discs=[{'tracks': chT(CH2)}],
  editions=[{'label': '초회 한정반', 'date': '2006-03-25', 'catalog': 'UPCH-9232', 'kind': 'tracks', 'note': '슬리브 케이스 · 보너스 CD', 'bonus': [T(1, '夢追い虫 (early version)', song='夢追い虫', version='early version', origin='초기 버전 · 코러스 真城めぐみ(ヒックスヴィル)')]},
            {'label': '통상반', 'date': '2006-03-25', 'catalog': 'UPCH-1482', 'kind': 'base'},
            {'label': '2017 리마스터', 'date': '2017-07-05', 'catalog': 'UPCH-2130', 'kind': 'remaster', 'note': 'Marcussen Mastering 리마스터 · 보너스 CD 없음'}])
R['cyclehit-2006-2017'] = dict(label='ユニバーサルJ', catalog='UPCH-2131', format='CD', sources=['off_ch0617', 'jawiki_cyclehit', 'utaten_10231'],
  info=[('발매일', '2017.07.05'), ('형태', 'CD 1장 · 15곡'), ('품번', 'UPCH-2131'), ('레이블', 'ユニバーサルJ'), ('분류', '싱글 컬렉션 · 결성 30주년'), ('수록 범위', '31st 「魔法のコトバ」 ~ 41st 「みなと」 + 배신 싱글 2곡 + 「タイム・トラベル」 + 신곡 3곡')],
  discs=[{'tracks': chT(CH3)}], editions=[{'label': 'CD', 'date': '2017-07-05', 'catalog': 'UPCH-2131'}])
R['cyclehit-box-1991-2017'] = dict(label='ユニバーサルJ', catalog='UPCH-7329/31', format='3CD', sources=['off_box', 'utaten_10231', 'jawiki_cyclehit'],
  info=[('발매일', '2017.07.05'), ('형태', 'CD 3장 · 45곡'), ('품번', 'UPCH-7329/31 (DISC1 7329 · DISC2 7330 · DISC3 7331)'), ('가격', '3,900엔(세금 별도)'), ('한정', '2017년 내 한정 출하'), ('분류', '결성 30주년 기념 BOX'), ('아날로그', '2017.12.27 동명 중량반 LP 6장 세트 한정 발매 (일본어 위키백과)')],
  discs=[{'title': 'DISC 1 — CYCLE HIT 1991-1997', 'link': 'cyclehit-1991-1997', 'tracks': chT(CH1)}, {'title': 'DISC 2 — CYCLE HIT 1997-2005', 'link': 'cyclehit-1997-2005', 'tracks': chT(CH2)}, {'title': 'DISC 3 — CYCLE HIT 2006-2017', 'link': 'cyclehit-2006-2017', 'tracks': chT(CH3)}],
  editions=[{'label': 'BOX (2017년 내 한정 출하)', 'date': '2017-07-05', 'catalog': 'UPCH-7329/31'}])
PL = ['灯を護る', '美しい鰭', '大好物', '紫の夜を越えて', '猫ちぐら', '優しいあの子', '1987→', '歌ウサギ', 'ヘビーメロウ', 'みなと', '雪風', '愛のことば -2014mix-', 'さらさら', 'タイム・トラベル', 'シロクマ', 'つぐみ', '君は太陽', '若葉', '群青', 'ルキンフォー', '魔法のコトバ', '春の歌', '正夢', 'スターゲイザー', '水色の街', 'ハネモノ', 'さわって・変わって', '夢追い虫', '遥か', 'メモリーズ', 'ホタル', '流れ星', '楓', '冷たい頬', '運命の人', '夢じゃない', 'スカーレット', '渚', 'チェリー', '涙がキラリ☆', 'ロビンソン', 'スパイダー', '青い車', '空も飛べるはず', '君が思い出になる前に', '裸のままで', '日なたの窓に憧れて', '惑星のかけら', '魔女旅に出る', '夏の魔物', 'ヒバリのこころ']
R['cyclehit-playlist-2025-1991'] = dict(label='Polydor Records / ユニバーサル ミュージック', catalog=None, format='디지털 플레이리스트(기간 한정 배신)', sources=['off_playlist', 'realsound_2344478', 'prtimes_playlist', 'oricon_2444375'],
  info=[('배신 기간', '2026.03.25 0시 ~ 2027.03.24'), ('형태', '디지털 배신 플레이리스트 · 51곡 (실물 음반 아님)'), ('기획', '메이저 데뷔 35주년 (데뷔 기념일 3월 25일)'), ('곡순', '최신 싱글 「灯を護る」(2025)에서 데뷔 싱글 「ヒバリのこころ」(1991)까지 거슬러 올라가는 순서'), ('연계', 'CD 숍 구매 특전 재킷 그림 스티커(선착순)')],
  discs=[{'tracks': [T(i + 1, t, **(dict(song='愛のことば', version='-2014mix-') if t == '愛のことば -2014mix-' else {})) for i, t in enumerate(PL)]}], editions=[])
for k, r in R.items():
    r['id'] = k
    json.dump(r, open(OUT / (k + '.json'), 'w'), ensure_ascii=False, indent=1)
print(len(R), {k: sum(len(d['tracks']) for d in r['discs']) for k, r in R.items()})
