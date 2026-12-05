# COVER_ASSET_MAPPING — 고해상도 재킷 61장 매핑 (v5.6)

> 원본 관리 목록 `data/covers/spitz-covers.json`(공개·연구 공통) · 생성·재생성 `python3 tools/covers_build.py` · 원본 보관 `_private/cover_originals/v56/`(연구용 패키지).

## 1. 원칙
- 제공 원본 **60장(SPITZ_COVER_ASSETS_v5.6.zip) + 1장(추가 첨부 BOX 재킷) = 61장**. 파일명·비율·색을 바꾸지 않는다 — 자르기·확대·재압축 없음.
- 상세 페이지 상단(`hd/`) = **원본 바이트 그대로**(SHA-256 기록, 시험에서 해시 대조). 목록·카드(`list/`) = 긴 변 480px WEBP(품질 84) 변환본, 지연 로딩.
- 데이터(`cover`·`coverLarge`)가 `list/`·`hd/`를 가리키므로 다시 빌드해도 저해상도로 돌아가지 않는다. `covers_build.py`는 원본에서 매번 같은 결과를 만든다.
- 추가 BOX 재킷은 이름이 `.webp`였지만 실제 형식은 **JPEG(800×895)** 이라 원본 바이트 그대로 `hd/cyclehit-box-1991-2017.jpg`로 둔다(형식 변환 없음). 보관 이름은 받은 이름의 확장자만 실제 형식에 맞춘 「CYCLE HIT 1991-2017 Spitz Complete Single Collection.jpg」.
- 판본: 『CYCLE HIT 1991-1997』·『1997-2005』 고해상도 이미지는 **2006년판** 재킷과 같다(기존 저해상도와 평균제곱오차 대조). 2017 리마스터판 재킷은 고해상도가 없어 저해상도 그대로 두고 캡션에 표시.
- 권리: 61장 모두 **미확인**(아카이브 표시용 · 권리는 권리자에게 있음). 이용 허락을 임의로 기록하지 않는다.
- 싱글 01~20 재킷은 여러 판이 합쳐진 이미지가 있어 정사각형으로 자르지 않고 `contain`으로 보인다.

## 2. 집계
| 항목 | 값 |
|---|---|
| 재킷 | **61장** — 음반 11 · 30주년 기념반 2 · 싱글 48 |
| `hd/` 합계 | 3.5 MB(원본 그대로) |
| 제공되지 않은 재킷 | cyclehit-1991-1997-2017 (2017 리마스터판 재킷) · cyclehit-1997-2005-2017 (2017 리마스터판 재킷) · shm-cd-collection · hibari-no-kokoro-indies (인디 미니 앨범) · recycle-greatest-hits · 정규 앨범 1~18집 (기존 자산 유지) |

## 3. 매핑

| 키 | 대상 | 작품 | 원본 파일(보관 경로 v56/ 아래) | 형식 | 크기 | SHA-256 | 표시 파일(hd · list) | 이전 해상도 |
|---|---|---|---|---|---|---|---|---|
| `sora-no-tobikata-30th` | edition | 『空の飛び方』 30th Anniversary Edition | `albums/spz_soratobi_Hcase_cover.webp` | WEBP | 800×806 | 8a7a47aa137815e9… | `hd/sora-no-tobikata-30th.webp` · `list/sora-no-tobikata-30th.webp` | 232×233 |
| `hachimitsu-30th` | edition | 『ハチミツ』 30th Anniversary Edition | `albums/spz_hachimitsu_CD_cover_A.webp` | WEBP | 800×806 | 2a44082548aa65e8… | `hd/hachimitsu-30th.webp` · `list/hachimitsu-30th.webp` | 229×231 |
| `kachofugetsu` | work | 『花鳥風月』 | `albums/花鳥風月.webp` | WEBP | 600×539 | 8d42b7b6b1780c8a… | `hd/kachofugetsu.webp` · `list/kachofugetsu.webp` | 232×208 |
| `iroirogoromo` | work | 『色色衣』 | `albums/色色衣.webp` | WEBP | 600×550 | 61ea21cf91f73d85… | `hd/iroirogoromo.webp` · `list/iroirogoromo.webp` | 229×210 |
| `orutana` | work | 『おるたな』 | `albums/おるたな.webp` | WEBP | 600×600 | 1e55bb1a55dd5a18… | `hd/orutana.webp` · `list/orutana.webp` | 229×229 |
| `kachofugetsu-plus` | work | 『花鳥風月+』 | `albums/花鳥風月+.webp` | WEBP | 800×800 | fbeffd2ffeec712d… | `hd/kachofugetsu-plus.webp` · `list/kachofugetsu-plus.webp` | 229×231 |
| `cyclehit-1991-1997` | work | 『CYCLE HIT 1991-1997』 | `albums/CYCLE HIT 1991-1997 Spitz Complete Single Collection.webp` | WEBP | 600×592 | 69d1f9ed838ea75c… | `hd/cyclehit-1991-1997.webp` · `list/cyclehit-1991-1997.webp` | 229×226 |
| `cyclehit-1997-2005` | work | 『CYCLE HIT 1997-2005』 | `albums/CYCLE HIT 1997-2005 Spitz Complete Single Collection.webp` | WEBP | 600×591 | 959116368d18d9a1… | `hd/cyclehit-1997-2005.webp` · `list/cyclehit-1997-2005.webp` | 229×226 |
| `cyclehit-2006-2017` | work | 『CYCLE HIT 2006-2017』 | `albums/CYCLE HIT 2006-2017 Spitz Complete Single Collection.webp` | WEBP | 800×790 | 7b0a2361a0fcfd9c… | `hd/cyclehit-2006-2017.webp` · `list/cyclehit-2006-2017.webp` | 229×227 |
| `cyclehit-playlist-2025-1991` | work | 『CYCLE HIT PLAYLIST 2025→1991』 | `albums/CYCLE HIT PLAYLIST 2025→1991 Spitz Debut 35th Limited-time Edition.jpg` | JPEG | 1440×1440 | 376f96f7699715c2… | `hd/cyclehit-playlist-2025-1991.jpg` · `list/cyclehit-playlist-2025-1991.webp` | 229×229 |
| `aurora` | work | 『オーロラになれなかった人のために』 | `albums/オーロラになれなかった人のために.webp` | WEBP | 600×595 | 5e7addc576c75220… | `hd/aurora.webp` · `list/aurora.webp` | 231×227 |
| `99ep` | work | 『99ep』 | `albums/99ep.webp` | WEBP | 600×538 | 7663a920f58f405c… | `hd/99ep.webp` · `list/99ep.webp` | 229×206 |
| `single-01` | single | 1 Single 「ヒバリのこころ」 | `singles/01. ヒバリのこころ.webp` | WEBP | 600×600 | 802bbf67a0b31495… | `hd/single-01.webp` · `list/single-01.webp` | 신규 |
| `single-02` | single | 2 Single 「夏の魔物」 | `singles/02. 夏の魔物.webp` | WEBP | 600×600 | 78585168ed0cbd60… | `hd/single-02.webp` · `list/single-02.webp` | 신규 |
| `single-03` | single | 3 Single 「魔女旅に出る」 | `singles/03. 魔女旅に出る.webp` | WEBP | 600×600 | a7735a5fc6cbdb26… | `hd/single-03.webp` · `list/single-03.webp` | 신규 |
| `single-04` | single | 4 Single 「惑星のかけら」 | `singles/04. 惑星のかけら.webp` | WEBP | 600×600 | 591cc31cb409e170… | `hd/single-04.webp` · `list/single-04.webp` | 신규 |
| `single-05` | single | 5 Single 「日なたの窓に憧れて」 | `singles/05. 日なたの窓に憧れて.webp` | WEBP | 600×600 | cbb5e2f40cb4b21e… | `hd/single-05.webp` · `list/single-05.webp` | 신규 |
| `single-06` | single | 6 Single 「裸のままで」 | `singles/06. 裸のままで.webp` | WEBP | 600×600 | f0c5844dbb1f4b87… | `hd/single-06.webp` · `list/single-06.webp` | 신규 |
| `single-07` | single | 7 Single 「君が思い出になる前に」 | `singles/07. 君が思い出になる前に.webp` | WEBP | 600×600 | 3ff22bebfa830b81… | `hd/single-07.webp` · `list/single-07.webp` | 신규 |
| `single-08` | single | 8 Single 「空も飛べるはず」 | `singles/08. 空も飛べるはず.webp` | WEBP | 600×600 | 08b3b3861389426a… | `hd/single-08.webp` · `list/single-08.webp` | 신규 |
| `single-09` | single | 9 Single 「青い車」 | `singles/09. 青い車.webp` | WEBP | 600×600 | 29588f201094cc24… | `hd/single-09.webp` · `list/single-09.webp` | 신규 |
| `single-10` | single | 10 Single 「スパイダー」 | `singles/10. スパイダー.webp` | WEBP | 600×600 | ce820a1b88283f2e… | `hd/single-10.webp` · `list/single-10.webp` | 신규 |
| `single-11` | single | 11 Single 「ロビンソン」 | `singles/11. ロビンソン.webp` | WEBP | 600×600 | 781573b9b901389b… | `hd/single-11.webp` · `list/single-11.webp` | 신규 |
| `single-12` | single | 12 Single 「涙がキラリ☆」 | `singles/12. 涙がキラリ☆.webp` | WEBP | 600×600 | 2b2e12f98059abfe… | `hd/single-12.webp` · `list/single-12.webp` | 신규 |
| `single-13` | single | 13 Single 「チェリー」 | `singles/13. チェリー.webp` | WEBP | 600×600 | 7ed27ab94c03c7c3… | `hd/single-13.webp` · `list/single-13.webp` | 신규 |
| `single-14` | single | 14 Single 「渚」 | `singles/14. 渚.webp` | WEBP | 600×600 | 1e43ea1cc86ad52a… | `hd/single-14.webp` · `list/single-14.webp` | 신규 |
| `single-15` | single | 15 Single 「スカーレット」 | `singles/15. スカーレット.webp` | WEBP | 600×600 | 91302116df6a7933… | `hd/single-15.webp` · `list/single-15.webp` | 신규 |
| `single-16` | single | 16 Single 「夢じゃない」 | `singles/16. 夢じゃない.webp` | WEBP | 600×600 | ba40d3e07d965ffd… | `hd/single-16.webp` · `list/single-16.webp` | 신규 |
| `single-17` | single | 17 Single 「運命の人」 | `singles/17. 運命の人.webp` | WEBP | 600×600 | c8deeae9d6ee528b… | `hd/single-17.webp` · `list/single-17.webp` | 신규 |
| `single-18` | single | 18 Single 「冷たい頬／謝々！」 | `singles/18. 冷たい頬.webp` | WEBP | 600×600 | fc95e9f775f7aee2… | `hd/single-18.webp` · `list/single-18.webp` | 신규 |
| `single-19` | single | 19 Single 「楓／スピカ」 | `singles/19. 楓 - スピカ.webp` | WEBP | 786×786 | 8f6e5b25394855ae… | `hd/single-19.webp` · `list/single-19.webp` | 신규 |
| `single-20` | single | 20 Single 「流れ星」 | `singles/20. 流れ星.webp` | WEBP | 600×600 | 08e9f5553c76d96f… | `hd/single-20.webp` · `list/single-20.webp` | 신규 |
| `single-21` | single | 21 Single 「ホタル」 | `singles/21. ホタル.webp` | WEBP | 685×685 | 92f3b506d7e8125f… | `hd/single-21.webp` · `list/single-21.webp` | 신규 |
| `single-22` | single | 22 Single 「メモリーズ／放浪カモメはどこまでも」 | `singles/22. メモリーズ - 放浪カモメはどこまでも.webp` | WEBP | 600×521 | 24b50d7b675f2ae1… | `hd/single-22.webp` · `list/single-22.webp` | 신규 |
| `single-23` | single | 23 Single 「遥か」 | `singles/23. 遥か.webp` | WEBP | 680×680 | fabc82b3a9241c2c… | `hd/single-23.webp` · `list/single-23.webp` | 신규 |
| `single-24` | single | 24 Single 「夢追い虫」 | `singles/24. 夢追い虫.webp` | WEBP | 600×526 | 6fd475f73bb8e486… | `hd/single-24.webp` · `list/single-24.webp` | 신규 |
| `single-25` | single | 25 Single 「さわって・変わって」 | `singles/25. さわって・変わって.webp` | WEBP | 600×599 | 8e06f1533266e57e… | `hd/single-25.webp` · `list/single-25.webp` | 신규 |
| `single-26` | single | 26 Single 「ハネモノ」 | `singles/26. ハネモノ.webp` | WEBP | 600×525 | 259d30b11c73716e… | `hd/single-26.webp` · `list/single-26.webp` | 신규 |
| `single-27` | single | 27 Single 「水色の街」 | `singles/27. 水色の街.webp` | WEBP | 600×527 | cb835ac4a0a7b8a1… | `hd/single-27.webp` · `list/single-27.webp` | 신규 |
| `single-28` | single | 28 Single 「スターゲイザー」 | `singles/28. スターゲイザー.webp` | WEBP | 600×529 | 57a3fc5b41d34aac… | `hd/single-28.webp` · `list/single-28.webp` | 신규 |
| `single-29` | single | 29 Single 「正夢」 | `singles/29. 正夢.webp` | WEBP | 600×537 | f04880af23c8f349… | `hd/single-29.webp` · `list/single-29.webp` | 신규 |
| `single-30` | single | 30 Single 「春の歌／テクテク」 | `singles/30. 春の歌／テクテク.webp` | WEBP | 600×534 | 1cd644eaa33bd8b1… | `hd/single-30.webp` · `list/single-30.webp` | 신규 |
| `single-31` | single | 31 Single 「魔法のコトバ」 | `singles/31. 魔法のコトバ.webp` | WEBP | 600×536 | 5d25524d7e61b9ce… | `hd/single-31.webp` · `list/single-31.webp` | 신규 |
| `single-32` | single | 32 Single 「ルキンフォー」 | `singles/32. ルキンフォー.webp` | WEBP | 600×595 | c03914a42f31d277… | `hd/single-32.webp` · `list/single-32.webp` | 신규 |
| `single-33` | single | 33 Single 「群青」 | `singles/33. 群青.webp` | WEBP | 600×527 | 338224e8a555aa5b… | `hd/single-33.webp` · `list/single-33.webp` | 신규 |
| `single-34` | single | 34 Single 「若葉」 | `singles/34. 若葉.webp` | WEBP | 600×527 | 33b7cfc869caad34… | `hd/single-34.webp` · `list/single-34.webp` | 신규 |
| `single-35` | single | 35 Single 「君は太陽」 | `singles/35. 君は太陽.webp` | WEBP | 600×541 | eb313d943be24639… | `hd/single-35.webp` · `list/single-35.webp` | 신규 |
| `single-36` | single | 36 Single 「つぐみ」 | `singles/36. つぐみ.webp` | WEBP | 600×593 | 77c569e75c165435… | `hd/single-36.webp` · `list/single-36.webp` | 신규 |
| `single-37` | single | 37 Single 「シロクマ／ビギナー」 | `singles/37. シロクマ - ビギナー.webp` | WEBP | 600×585 | 99c49792ab6b3d2f… | `hd/single-37.webp` · `list/single-37.webp` | 신규 |
| `single-38` | single | 38 Single 「さらさら／僕はきっと旅に出る」 | `singles/38. さらさら - 僕はきっと旅に出る.webp` | WEBP | 600×595 | 2bb387589bd0a6fb… | `hd/single-38.webp` · `list/single-38.webp` | 신규 |
| `single-39` | single | 39 Single 「愛のことば -2014mix-」 | `singles/39. 愛のことば -2014mix-.webp` | WEBP | 600×600 | bfb6d5f8a4659d80… | `hd/single-39.webp` · `list/single-39.webp` | 신규 |
| `single-40` | single | 40 Single 「雪風」 | `singles/40. 雪風.webp` | WEBP | 600×600 | 8676b4870f09b4d9… | `hd/single-40.webp` · `list/single-40.webp` | 신규 |
| `single-41` | single | 41 Single 「みなと」 | `singles/41. みなと.webp` | WEBP | 600×595 | e6399d00920722e0… | `hd/single-41.webp` · `list/single-41.webp` | 신규 |
| `single-42` | single | 42 Single 「優しいあの子」 | `singles/42. 優しいあの子.webp` | WEBP | 600×592 | 02b8a1f1c3e519f1… | `hd/single-42.webp` · `list/single-42.webp` | 신규 |
| `single-43` | single | 43 Single 「猫ちぐら」 | `singles/43. 猫ちぐら.webp` | WEBP | 1053×1053 | ad01f3074a2c2533… | `hd/single-43.webp` · `list/single-43.webp` | 신규 |
| `single-44` | single | 44 Single 「紫の夜を越えて」 | `singles/44. 紫の夜を越えて.webp` | WEBP | 800×800 | 38ec9a923c16f90b… | `hd/single-44.webp` · `list/single-44.webp` | 신규 |
| `single-45` | single | 45 Single 「大好物」 | `singles/45. 大好物.webp` | WEBP | 800×800 | 6a288c8cec0fe997… | `hd/single-45.webp` · `list/single-45.webp` | 신규 |
| `single-46` | single | 46 Single 「美しい鰭」 | `singles/46. 美しい鰭.webp` | WEBP | 800×790 | 91be7c85be2295f3… | `hd/single-46.webp` · `list/single-46.webp` | 신규 |
| `single-47` | single | 47 Single 「灯を護る」 | `singles/47. 灯を護る.webp` | WEBP | 800×800 | 0a3010b0a272e1fb… | `hd/single-47.webp` · `list/single-47.webp` | 신규 |
| `single-48` | single | 48 Single 「見知らぬ糸」 | `singles/48. 見知らぬ糸.webp` | WEBP | 1170×1170 | 151ce2643168d6e6… | `hd/single-48.webp` · `list/single-48.webp` | 신규 |
| `cyclehit-box-1991-2017` | work | 『CYCLE HIT 1991-2017』 | `albums/CYCLE HIT 1991-2017 Spitz Complete Single Collection.jpg` | JPEG | 800×895 | 64da03867091ecec… | `hd/cyclehit-box-1991-2017.jpg` · `list/cyclehit-box-1991-2017.webp` | 232×259 |

<!-- v6.0.4 --> start
## v6.0.4 — 신규 2장 · 교체 4장 (STEP 07.4, 2026-12-05)

- 자산 **86장**(v6.0의 82장 + 신규 4키: 인디 ヒバリのこころ · RECYCLE · CYCLE HIT 2작품의 2017 리마스터판). 2006 초회판 2장은 같은 키로 원본만 교체 — 이전 v5.6 원본·해시는 `replaced`에 보존.
- 판본 연결은 첨부 파일 이름 기준(`…_Remastered_2017.jpg` = 2017 리마스터, 나머지 = 2006 초회판). 기존 이미지와 평균제곱오차로 다시 확인: 2006 첨부 ↔ 이전 2006 자산 1.3(같은 이미지), 2017 첨부 ↔ 이전 2017 저해상도 12~20, 2006 ↔ 2017 사이 790~1,600(다른 이미지).
- hd = 첨부 원본 바이트 그대로(JPEG). list = 긴 변 480px 이하 WEBP(품질 84, 확대 없음) — 원본이 바뀌면 `display.listFrom`이 달라져 `covers_build.py`가 다시 만든다. 자산 목록에 없는 hd·list 파일(이전 WEBP 원본)은 빌드가 지운다.
- 인디 ヒバリのこころ는 저해상도 원본(298×300)뿐 — `quality: low`, list도 298×300 그대로(확대 없음), 상세 상단에 「저해상도 원본 재킷」 설명. 1991년 메이저 싱글 「ヒバリのこころ」(single-01) 재킷과는 다른 이미지(시험에서 대조).
- 예전 저해상도 파일 4개(`cyclehit-1991-1997.jpg`·`-2017.jpg`·`cyclehit-1997-2005.jpg`·`-2017.jpg`, 229px)는 작업 폴더에서 뺐다(어떤 데이터도 가리키지 않음).

| 키 | 구분 | 대상 | 원본(보관 `_private/cover_originals/` 아래) | 형식·크기 | SHA-256 | 표시 파일(hd · list) | 품질 |
|---|---|---|---|---|---|---|---|
| `hibari-no-kokoro-indies` | 신규 | work hibari-no-kokoro-indies | `v604/hibari-no-kokoro-indies.jpg` (첨부 이름 `_______.jpg`) | JPEG 298×300 | 5f2054884f80a823… | `hd/hibari-no-kokoro-indies.jpg` · `list/hibari-no-kokoro-indies.webp` (298×300) | low |
| `recycle-greatest-hits` | 신규 | work recycle-greatest-hits | `v604/RECYCLE_Greatest_Hits_of_SPITZ.jpg` (첨부 이름 `RECYCLE_Greatest_Hits_of_SPITZ.jpg`) | JPEG 979×1000 | 8c235644833eab2f… | `hd/recycle-greatest-hits.jpg` · `list/recycle-greatest-hits.webp` (470×480) | high |
| `cyclehit-1991-1997` | 교체(2006 초회판) | work cyclehit-1991-1997 | `v604/CYCLE_HIT_1991-1997_Spitz_Complete_Single_Collection_2006.jpg` (첨부 이름 `CYCLE_HIT_1991-1997_Spitz_Complete_Single_Collection_____.jpg`) | JPEG 600×592 | 834145c9326b8597… | `hd/cyclehit-1991-1997.jpg` · `list/cyclehit-1991-1997.webp` (480×474) | high |
| `cyclehit-1997-2005` | 교체(2006 초회판) | work cyclehit-1997-2005 | `v604/CYCLE_HIT_1997-2005_Spitz_Complete_Single_Collection_2006.jpg` (첨부 이름 `CYCLE_HIT_1997-2005_Spitz_Complete_Single_Collection_____.jpg`) | JPEG 600×591 | 8f6358f8c306d43a… | `hd/cyclehit-1997-2005.jpg` · `list/cyclehit-1997-2005.webp` (480×473) | high |
| `cyclehit-1991-1997-2017` | 교체(2017 리마스터 — 저해상도 229×232 → 고해상도) | edition cyclehit-1991-1997 / cyclehit-1991-1997-2017 | `v604/CYCLE_HIT_1991-1997_Spitz_Complete_Single_Collection_Remastered_2017.jpg` (첨부 이름 `CYCLE_HIT_1991-1997_Spitz_Complete_Single_Collection_Remastered_2017.jpg`) | JPEG 800×810 | 606a9d2be8a72d66… | `hd/cyclehit-1991-1997-2017.jpg` · `list/cyclehit-1991-1997-2017.webp` (474×480) | high |
| `cyclehit-1997-2005-2017` | 교체(2017 리마스터 — 저해상도 229×232 → 고해상도) | edition cyclehit-1997-2005 / cyclehit-1997-2005-2017 | `v604/CYCLE_HIT_1997-2005_Spitz_Complete_Single_Collection_Remastered_2017.jpg` (첨부 이름 `CYCLE_HIT_1997-2005_Spitz_Complete_Single_Collection_Remastered_2017.jpg`) | JPEG 800×810 | 01fa6cda1ebef942… | `hd/cyclehit-1997-2005-2017.jpg` · `list/cyclehit-1997-2005-2017.webp` (474×480) | high |
<!-- v6.0.4 --> end
