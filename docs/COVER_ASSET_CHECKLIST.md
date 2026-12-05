# COVER_ASSET_CHECKLIST — 재킷 이미지 점검표

> `tools/cover_report.py`가 데이터와 실제 이미지 크기로 생성한 표입니다. 숫자는 손으로 고치지 말고 다시 생성하세요.

## 기준

| 항목 | 값 | 근거 |
|---|---|---|
| 권장 원본 해상도 | **1200×1200px 이상, 정사각형(1:1)**, sRGB JPEG 품질 85 전후 | 상세 상단 약 460 CSS px × 2배 화면 + 여유 |
| 카드 최소 | 480px | 카드 약 240 CSS px × 2배 화면 |
| 상세 페이지 상단 최소 | 960px | v5로 옮긴 상세 페이지만 해당 |
| 정사각형이 아닌 실물(BOX 등) | `coverFit: "contain"`으로 여백을 두고 표시 | 잘라내지 않음 |

권리 상태는 이 도구가 판단할 수 없습니다. 모든 행이 **미확인**이며, 공식 이미지 사용 범위(인용·소개 목적, 출처 표기)는 운영자가 확인해야 합니다.

## 점검표

| 작품 | 카테고리 | 구분 | 파일명 | 현재 해상도 | 가로/세로 | 교체 필요 | 우선순위 | 출처 | 권리 |
|---|---|---|---|---|---|---|---|---|---|
| スピッツ | Studio Albums | 기본 | studio-01.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/01.jpg (600×597)를 정사각형으로 잘라 축소 | 미확인 |
| スピッツ | Studio Albums | 상세 고해상도 | studio-01@597.jpg | 597×597 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 597px) | 보통 | 기존 저장소 assets/covers/01.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| 名前をつけてやる | Studio Albums | 기본 | studio-02.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/02.jpg (600×599)를 정사각형으로 잘라 축소 | 미확인 |
| 名前をつけてやる | Studio Albums | 상세 고해상도 | studio-02@599.jpg | 599×599 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 599px) | 보통 | 기존 저장소 assets/covers/02.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| 惑星のかけら | Studio Albums | 기본 | studio-03.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/03.jpg (600×591)를 정사각형으로 잘라 축소 | 미확인 |
| 惑星のかけら | Studio Albums | 상세 고해상도 | studio-03@591.jpg | 591×591 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 591px) | 보통 | 기존 저장소 assets/covers/03.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| Crispy! | Studio Albums | 기본 | studio-04.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/04.jpg (600×593)를 정사각형으로 잘라 축소 | 미확인 |
| Crispy! | Studio Albums | 상세 고해상도 | studio-04@593.jpg | 593×593 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 593px) | 보통 | 기존 저장소 assets/covers/04.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| 空の飛び方 | Studio Albums | 기본 | studio-05.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/05.jpg (600×598)를 정사각형으로 잘라 축소 | 미확인 |
| 空の飛び方 | Studio Albums | 상세 고해상도 | studio-05@598.jpg | 598×598 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 598px) | 보통 | 기존 저장소 assets/covers/05.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| 空の飛び方 | Studio Albums | 에디션: 30th Anniversary Edition | list/sora-no-tobikata-30th.webp | 476×480 | 0.992 | 불필요(목록·카드용) | — | 사용자 제공 원본 「spz_soratobi_Hcase_cover.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×806, SHA-256 8a7a47aa1378…) — 목록용 480px WEBP 변환 | 미확인 |
| ハチミツ | Studio Albums | 기본 | studio-06.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/06.jpg (600×598)를 정사각형으로 잘라 축소 | 미확인 |
| ハチミツ | Studio Albums | 상세 고해상도 | studio-06@598.jpg | 598×598 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 598px) | 보통 | 기존 저장소 assets/covers/06.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| ハチミツ | Studio Albums | 에디션: 30th Anniversary Edition | list/hachimitsu-30th.webp | 476×480 | 0.992 | 불필요(목록·카드용) | — | 사용자 제공 원본 「spz_hachimitsu_CD_cover_A.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×806, SHA-256 2a44082548aa…) — 목록용 480px WEBP 변환 | 미확인 |
| インディゴ地平線 | Studio Albums | 기본 | studio-07.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/07.jpg (600×598)를 정사각형으로 잘라 축소 | 미확인 |
| インディゴ地平線 | Studio Albums | 상세 고해상도 | studio-07@598.jpg | 598×598 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 598px) | 보통 | 기존 저장소 assets/covers/07.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| フェイクファー | Studio Albums | 기본 | studio-08.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/08.jpg (600×596)를 정사각형으로 잘라 축소 | 미확인 |
| フェイクファー | Studio Albums | 상세 고해상도 | studio-08@596.jpg | 596×596 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 596px) | 보통 | 기존 저장소 assets/covers/08.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| ハヤブサ | Studio Albums | 기본 | studio-09.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/09.jpg (600×599)를 정사각형으로 잘라 축소 | 미확인 |
| ハヤブサ | Studio Albums | 상세 고해상도 | studio-09@599.jpg | 599×599 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 599px) | 보통 | 기존 저장소 assets/covers/09.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| 三日月ロック | Studio Albums | 기본 | studio-10.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/10.jpg (600×594)를 정사각형으로 잘라 축소 | 미확인 |
| 三日月ロック | Studio Albums | 상세 고해상도 | studio-10@594.jpg | 594×594 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 594px) | 보통 | 기존 저장소 assets/covers/10.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| スーベニア | Studio Albums | 기본 | studio-11.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/11.jpg (600×593)를 정사각형으로 잘라 축소 | 미확인 |
| スーベニア | Studio Albums | 상세 고해상도 | studio-11@593.jpg | 593×593 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 593px) | 보통 | 기존 저장소 assets/covers/11.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| さざなみCD | Studio Albums | 기본 | studio-12.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/12.jpg (600×592)를 정사각형으로 잘라 축소 | 미확인 |
| さざなみCD | Studio Albums | 상세 고해상도 | studio-12@592.jpg | 592×592 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 592px) | 보통 | 기존 저장소 assets/covers/12.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| とげまる | Studio Albums | 기본 | studio-13.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/13.jpg (600×595)를 정사각형으로 잘라 축소 | 미확인 |
| とげまる | Studio Albums | 상세 고해상도 | studio-13@595.jpg | 595×595 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 595px) | 보통 | 기존 저장소 assets/covers/13.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| 小さな生き物 | Studio Albums | 기본 | studio-14.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/14.jpg (600×594)를 정사각형으로 잘라 축소 | 미확인 |
| 小さな生き物 | Studio Albums | 상세 고해상도 | studio-14@594.jpg | 594×594 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 594px) | 보통 | 기존 저장소 assets/covers/14.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| 醒めない | Studio Albums | 기본 | studio-15.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/15.jpg (600×596)를 정사각형으로 잘라 축소 | 미확인 |
| 醒めない | Studio Albums | 상세 고해상도 | studio-15@596.jpg | 596×596 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 596px) | 보통 | 기존 저장소 assets/covers/15.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| 見っけ | Studio Albums | 기본 | studio-16.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/16.jpg (800×790)를 정사각형으로 잘라 축소 | 미확인 |
| 見っけ | Studio Albums | 상세 고해상도 | studio-16@790.jpg | 790×790 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 790px) | 보통 | 기존 저장소 assets/covers/16.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| ひみつスタジオ | Studio Albums | 기본 | studio-17.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/17.jpg (800×790)를 정사각형으로 잘라 축소 | 미확인 |
| ひみつスタジオ | Studio Albums | 상세 고해상도 | studio-17@790.jpg | 790×790 | 1.000 | 필요 — 상세 상단용 고해상도(현재 기존 원본 최대 790px) | 보통 | 기존 저장소 assets/covers/17.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| kettle | Studio Albums | 기본 | studio-18.jpg | 480×480 | 1.000 | 불필요 | — | 기존 저장소 assets/covers/18.jpg (800×814)를 정사각형으로 잘라 축소 | 미확인 |
| kettle | Studio Albums | 상세 고해상도 | studio-18@800.jpg | 800×800 | 1.000 | 불필요(현재 800px — 1200px 확보 시 교체 권장) | 낮음 | 기존 저장소 assets/covers/18.jpg 원본을 축소 없이 정사각형으로 잘라 생성 | 미확인 |
| 花鳥風月 | Special Albums | 기본 | list/kachofugetsu.webp | 480×431 | 1.114 | 불필요(목록·카드용) | — | 사용자 제공 원본 「花鳥風月.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×539, SHA-256 8d42b7b6b178…) — 목록용 480px WEBP 변환 | 미확인 |
| 花鳥風月 | Special Albums | 상세 고해상도 | hd/kachofugetsu.webp | 600×539 | 1.113 | 불필요(목록·카드용) | — | 사용자 제공 원본 「花鳥風月.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×539, SHA-256 8d42b7b6b178…) — 원본 바이트 그대로 | 미확인 |
| 色色衣 | Special Albums | 기본 | list/iroirogoromo.webp | 480×440 | 1.091 | 불필요(목록·카드용) | — | 사용자 제공 원본 「色色衣.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×550, SHA-256 61ea21cf91f7…) — 목록용 480px WEBP 변환 | 미확인 |
| 色色衣 | Special Albums | 상세 고해상도 | hd/iroirogoromo.webp | 600×550 | 1.091 | 불필요(목록·카드용) | — | 사용자 제공 원본 「色色衣.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×550, SHA-256 61ea21cf91f7…) — 원본 바이트 그대로 | 미확인 |
| おるたな | Special Albums | 기본 | list/orutana.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「おるたな.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 1e55bb1a55dd…) — 목록용 480px WEBP 변환 | 미확인 |
| おるたな | Special Albums | 상세 고해상도 | hd/orutana.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「おるたな.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 1e55bb1a55dd…) — 원본 바이트 그대로 | 미확인 |
| 花鳥風月+ | Special Albums | 기본 | list/kachofugetsu-plus.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「花鳥風月+.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×800, SHA-256 fbeffd2ffeec…) — 목록용 480px WEBP 변환 | 미확인 |
| 花鳥風月+ | Special Albums | 상세 고해상도 | hd/kachofugetsu-plus.webp | 800×800 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「花鳥風月+.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×800, SHA-256 fbeffd2ffeec…) — 원본 바이트 그대로 | 미확인 |
| CYCLE HIT 1991-1997 | CYCLE HIT | 기본 | list/cyclehit-1991-1997.webp | 480×474 | 1.013 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE_HIT_1991-1997_Spitz_Complete_Single_Collection_2006.jpg」(STEP 07.4 첨부 재킷 6장(2026-12-05), JPEG 600×592, SHA-256 834145c9326b…) — 목록용 480px WEBP 변환 | 미확인 |
| CYCLE HIT 1991-1997 | CYCLE HIT | 상세 고해상도 | hd/cyclehit-1991-1997.jpg | 600×592 | 1.014 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE_HIT_1991-1997_Spitz_Complete_Single_Collection_2006.jpg」(STEP 07.4 첨부 재킷 6장(2026-12-05), JPEG 600×592, SHA-256 834145c9326b…) — 원본 바이트 그대로 | 미확인 |
| CYCLE HIT 1991-1997 | CYCLE HIT | 에디션: 2017 리마스터 | list/cyclehit-1991-1997-2017.webp | 474×480 | 0.988 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE_HIT_1991-1997_Spitz_Complete_Single_Collection_Remastered_2017.jpg」(STEP 07.4 첨부 재킷 6장(2026-12-05), JPEG 800×810, SHA-256 606a9d2be8a7…) — 목록용 480px WEBP 변환 | 미확인 |
| CYCLE HIT 1997-2005 | CYCLE HIT | 기본 | list/cyclehit-1997-2005.webp | 480×473 | 1.015 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE_HIT_1997-2005_Spitz_Complete_Single_Collection_2006.jpg」(STEP 07.4 첨부 재킷 6장(2026-12-05), JPEG 600×591, SHA-256 8f6358f8c306…) — 목록용 480px WEBP 변환 | 미확인 |
| CYCLE HIT 1997-2005 | CYCLE HIT | 상세 고해상도 | hd/cyclehit-1997-2005.jpg | 600×591 | 1.015 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE_HIT_1997-2005_Spitz_Complete_Single_Collection_2006.jpg」(STEP 07.4 첨부 재킷 6장(2026-12-05), JPEG 600×591, SHA-256 8f6358f8c306…) — 원본 바이트 그대로 | 미확인 |
| CYCLE HIT 1997-2005 | CYCLE HIT | 에디션: 2017 리마스터 | list/cyclehit-1997-2005-2017.webp | 474×480 | 0.988 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE_HIT_1997-2005_Spitz_Complete_Single_Collection_Remastered_2017.jpg」(STEP 07.4 첨부 재킷 6장(2026-12-05), JPEG 800×810, SHA-256 01fa6cda1ebe…) — 목록용 480px WEBP 변환 | 미확인 |
| CYCLE HIT 2006-2017 | CYCLE HIT | 기본 | list/cyclehit-2006-2017.webp | 480×474 | 1.013 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE HIT 2006-2017 Spitz Complete Single Collection.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×790, SHA-256 7b0a2361a0fc…) — 목록용 480px WEBP 변환 | 미확인 |
| CYCLE HIT 2006-2017 | CYCLE HIT | 상세 고해상도 | hd/cyclehit-2006-2017.webp | 800×790 | 1.013 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE HIT 2006-2017 Spitz Complete Single Collection.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×790, SHA-256 7b0a2361a0fc…) — 원본 바이트 그대로 | 미확인 |
| CYCLE HIT 1991-2017 | CYCLE HIT | 기본 | list/cyclehit-box-1991-2017.webp | 429×480 | 0.894 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE HIT 1991-2017 Spitz Complete Single Collection.jpg」(추가 첨부 1장 (사용자 메시지, 2026-12-05), JPEG 800×895, SHA-256 64da03867091…) — 목록용 480px WEBP 변환 | 미확인 |
| CYCLE HIT 1991-2017 | CYCLE HIT | 상세 고해상도 | hd/cyclehit-box-1991-2017.jpg | 800×895 | 0.894 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE HIT 1991-2017 Spitz Complete Single Collection.jpg」(추가 첨부 1장 (사용자 메시지, 2026-12-05), JPEG 800×895, SHA-256 64da03867091…) — 원본 바이트 그대로 | 미확인 |
| CYCLE HIT PLAYLIST 2025→1991 | CYCLE HIT | 기본 | list/cyclehit-playlist-2025-1991.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE HIT PLAYLIST 2025→1991 Spitz Debut 35th Limited-time Edition.jpg」(SPITZ_COVER_ASSETS_v5.6.zip, JPEG 1440×1440, SHA-256 376f96f76997…) — 목록용 480px WEBP 변환 | 미확인 |
| CYCLE HIT PLAYLIST 2025→1991 | CYCLE HIT | 상세 고해상도 | hd/cyclehit-playlist-2025-1991.jpg | 1440×1440 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「CYCLE HIT PLAYLIST 2025→1991 Spitz Debut 35th Limited-time Edition.jpg」(SPITZ_COVER_ASSETS_v5.6.zip, JPEG 1440×1440, SHA-256 376f96f76997…) — 원본 바이트 그대로 | 미확인 |
| ヒバリのこころ | EPs & Mini Albums | 기본 | list/hibari-no-kokoro-indies.webp | 298×300 | 0.993 | 필요 — 저해상도 원본뿐(298×300) · 더 큰 원본 확보 시 교체 | 보통 | 사용자 제공 원본 「hibari-no-kokoro-indies.jpg」(STEP 07.4 첨부 재킷 6장(2026-12-05), JPEG 298×300, SHA-256 5f2054884f80…) — 목록용 WEBP 변환(원본 크기 그대로 · 확대 없음) | 미확인 |
| ヒバリのこころ | EPs & Mini Albums | 상세 고해상도 | hd/hibari-no-kokoro-indies.jpg | 298×300 | 0.993 | 필요 — 저해상도 원본뿐(298×300) · 더 큰 원본 확보 시 교체 | 보통 | 사용자 제공 원본 「hibari-no-kokoro-indies.jpg」(STEP 07.4 첨부 재킷 6장(2026-12-05), JPEG 298×300, SHA-256 5f2054884f80…) — 원본 바이트 그대로 | 미확인 |
| オーロラになれなかった人のために | EPs & Mini Albums | 기본 | list/aurora.webp | 480×476 | 1.008 | 불필요(목록·카드용) | — | 사용자 제공 원본 「オーロラになれなかった人のために.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×595, SHA-256 5e7addc576c7…) — 목록용 480px WEBP 변환 | 미확인 |
| オーロラになれなかった人のために | EPs & Mini Albums | 상세 고해상도 | hd/aurora.webp | 600×595 | 1.008 | 불필요(목록·카드용) | — | 사용자 제공 원본 「オーロラになれなかった人のために.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×595, SHA-256 5e7addc576c7…) — 원본 바이트 그대로 | 미확인 |
| 99ep | EPs & Mini Albums | 기본 | list/99ep.webp | 480×430 | 1.116 | 불필요(목록·카드용) | — | 사용자 제공 원본 「99ep.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×538, SHA-256 7663a920f58f…) — 목록용 480px WEBP 변환 | 미확인 |
| 99ep | EPs & Mini Albums | 상세 고해상도 | hd/99ep.webp | 600×538 | 1.115 | 불필요(목록·카드용) | — | 사용자 제공 원본 「99ep.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×538, SHA-256 7663a920f58f…) — 원본 바이트 그대로 | 미확인 |
| RECYCLE Greatest Hits of SPITZ | Other Releases | 기본 | list/recycle-greatest-hits.webp | 470×480 | 0.979 | 불필요(목록·카드용) | — | 사용자 제공 원본 「RECYCLE_Greatest_Hits_of_SPITZ.jpg」(STEP 07.4 첨부 재킷 6장(2026-12-05), JPEG 979×1000, SHA-256 8c235644833e…) — 목록용 480px WEBP 변환 | 미확인 |
| RECYCLE Greatest Hits of SPITZ | Other Releases | 상세 고해상도 | hd/recycle-greatest-hits.jpg | 979×1000 | 0.979 | 불필요(목록·카드용) | — | 사용자 제공 원본 「RECYCLE_Greatest_Hits_of_SPITZ.jpg」(STEP 07.4 첨부 재킷 6장(2026-12-05), JPEG 979×1000, SHA-256 8c235644833e…) — 원본 바이트 그대로 | 미확인 |
| ヒバリのこころ | Singles | 기본 | list/single-01.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「01. ヒバリのこころ.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 802bbf67a0b3…) — 목록용 480px WEBP 변환 | 미확인 |
| ヒバリのこころ | Singles | 상세 고해상도 | hd/single-01.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「01. ヒバリのこころ.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 802bbf67a0b3…) — 원본 바이트 그대로 | 미확인 |
| 夏の魔物 | Singles | 기본 | list/single-02.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「02. 夏の魔物.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 78585168ed0c…) — 목록용 480px WEBP 변환 | 미확인 |
| 夏の魔物 | Singles | 상세 고해상도 | hd/single-02.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「02. 夏の魔物.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 78585168ed0c…) — 원본 바이트 그대로 | 미확인 |
| 魔女旅に出る | Singles | 기본 | list/single-03.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「03. 魔女旅に出る.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 a7735a5fc6cb…) — 목록용 480px WEBP 변환 | 미확인 |
| 魔女旅に出る | Singles | 상세 고해상도 | hd/single-03.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「03. 魔女旅に出る.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 a7735a5fc6cb…) — 원본 바이트 그대로 | 미확인 |
| 惑星のかけら | Singles | 기본 | list/single-04.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「04. 惑星のかけら.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 591cc31cb409…) — 목록용 480px WEBP 변환 | 미확인 |
| 惑星のかけら | Singles | 상세 고해상도 | hd/single-04.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「04. 惑星のかけら.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 591cc31cb409…) — 원본 바이트 그대로 | 미확인 |
| 日なたの窓に憧れて | Singles | 기본 | list/single-05.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「05. 日なたの窓に憧れて.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 cbb5e2f40cb4…) — 목록용 480px WEBP 변환 | 미확인 |
| 日なたの窓に憧れて | Singles | 상세 고해상도 | hd/single-05.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「05. 日なたの窓に憧れて.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 cbb5e2f40cb4…) — 원본 바이트 그대로 | 미확인 |
| 裸のままで | Singles | 기본 | list/single-06.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「06. 裸のままで.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 f0c5844dbb1f…) — 목록용 480px WEBP 변환 | 미확인 |
| 裸のままで | Singles | 상세 고해상도 | hd/single-06.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「06. 裸のままで.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 f0c5844dbb1f…) — 원본 바이트 그대로 | 미확인 |
| 君が思い出になる前に | Singles | 기본 | list/single-07.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「07. 君が思い出になる前に.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 3ff22bebfa83…) — 목록용 480px WEBP 변환 | 미확인 |
| 君が思い出になる前に | Singles | 상세 고해상도 | hd/single-07.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「07. 君が思い出になる前に.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 3ff22bebfa83…) — 원본 바이트 그대로 | 미확인 |
| 空も飛べるはず | Singles | 기본 | list/single-08.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「08. 空も飛べるはず.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 08b3b3861389…) — 목록용 480px WEBP 변환 | 미확인 |
| 空も飛べるはず | Singles | 상세 고해상도 | hd/single-08.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「08. 空も飛べるはず.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 08b3b3861389…) — 원본 바이트 그대로 | 미확인 |
| 青い車 | Singles | 기본 | list/single-09.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「09. 青い車.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 29588f201094…) — 목록용 480px WEBP 변환 | 미확인 |
| 青い車 | Singles | 상세 고해상도 | hd/single-09.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「09. 青い車.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 29588f201094…) — 원본 바이트 그대로 | 미확인 |
| スパイダー | Singles | 기본 | list/single-10.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「10. スパイダー.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 ce820a1b8828…) — 목록용 480px WEBP 변환 | 미확인 |
| スパイダー | Singles | 상세 고해상도 | hd/single-10.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「10. スパイダー.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 ce820a1b8828…) — 원본 바이트 그대로 | 미확인 |
| ロビンソン | Singles | 기본 | list/single-11.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「11. ロビンソン.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 781573b9b901…) — 목록용 480px WEBP 변환 | 미확인 |
| ロビンソン | Singles | 상세 고해상도 | hd/single-11.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「11. ロビンソン.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 781573b9b901…) — 원본 바이트 그대로 | 미확인 |
| 涙がキラリ☆ | Singles | 기본 | list/single-12.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「12. 涙がキラリ☆.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 2b2e12f98059…) — 목록용 480px WEBP 변환 | 미확인 |
| 涙がキラリ☆ | Singles | 상세 고해상도 | hd/single-12.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「12. 涙がキラリ☆.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 2b2e12f98059…) — 원본 바이트 그대로 | 미확인 |
| チェリー | Singles | 기본 | list/single-13.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「13. チェリー.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 7ed27ab94c03…) — 목록용 480px WEBP 변환 | 미확인 |
| チェリー | Singles | 상세 고해상도 | hd/single-13.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「13. チェリー.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 7ed27ab94c03…) — 원본 바이트 그대로 | 미확인 |
| 渚 | Singles | 기본 | list/single-14.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「14. 渚.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 1e43ea1cc86a…) — 목록용 480px WEBP 변환 | 미확인 |
| 渚 | Singles | 상세 고해상도 | hd/single-14.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「14. 渚.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 1e43ea1cc86a…) — 원본 바이트 그대로 | 미확인 |
| スカーレット | Singles | 기본 | list/single-15.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「15. スカーレット.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 91302116df6a…) — 목록용 480px WEBP 변환 | 미확인 |
| スカーレット | Singles | 상세 고해상도 | hd/single-15.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「15. スカーレット.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 91302116df6a…) — 원본 바이트 그대로 | 미확인 |
| 夢じゃない | Singles | 기본 | list/single-16.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「16. 夢じゃない.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 ba40d3e07d96…) — 목록용 480px WEBP 변환 | 미확인 |
| 夢じゃない | Singles | 상세 고해상도 | hd/single-16.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「16. 夢じゃない.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 ba40d3e07d96…) — 원본 바이트 그대로 | 미확인 |
| 運命の人 | Singles | 기본 | list/single-17.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「17. 運命の人.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 c8deeae9d6ee…) — 목록용 480px WEBP 변환 | 미확인 |
| 運命の人 | Singles | 상세 고해상도 | hd/single-17.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「17. 運命の人.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 c8deeae9d6ee…) — 원본 바이트 그대로 | 미확인 |
| 冷たい頬／謝々！ | Singles | 기본 | list/single-18.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「18. 冷たい頬.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 fc95e9f775f7…) — 목록용 480px WEBP 변환 | 미확인 |
| 冷たい頬／謝々！ | Singles | 상세 고해상도 | hd/single-18.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「18. 冷たい頬.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 fc95e9f775f7…) — 원본 바이트 그대로 | 미확인 |
| 楓／スピカ | Singles | 기본 | list/single-19.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「19. 楓 - スピカ.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 786×786, SHA-256 8f6e5b253948…) — 목록용 480px WEBP 변환 | 미확인 |
| 楓／スピカ | Singles | 상세 고해상도 | hd/single-19.webp | 786×786 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「19. 楓 - スピカ.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 786×786, SHA-256 8f6e5b253948…) — 원본 바이트 그대로 | 미확인 |
| 流れ星 | Singles | 기본 | list/single-20.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「20. 流れ星.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 08e9f5553c76…) — 목록용 480px WEBP 변환 | 미확인 |
| 流れ星 | Singles | 상세 고해상도 | hd/single-20.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「20. 流れ星.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 08e9f5553c76…) — 원본 바이트 그대로 | 미확인 |
| ホタル | Singles | 기본 | list/single-21.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「21. ホタル.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 685×685, SHA-256 92f3b506d7e8…) — 목록용 480px WEBP 변환 | 미확인 |
| ホタル | Singles | 상세 고해상도 | hd/single-21.webp | 685×685 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「21. ホタル.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 685×685, SHA-256 92f3b506d7e8…) — 원본 바이트 그대로 | 미확인 |
| メモリーズ／放浪カモメはどこまでも | Singles | 기본 | list/single-22.webp | 480×417 | 1.151 | 불필요(목록·카드용) | — | 사용자 제공 원본 「22. メモリーズ - 放浪カモメはどこまでも.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×521, SHA-256 24b50d7b675f…) — 목록용 480px WEBP 변환 | 미확인 |
| メモリーズ／放浪カモメはどこまでも | Singles | 상세 고해상도 | hd/single-22.webp | 600×521 | 1.152 | 불필요(목록·카드용) | — | 사용자 제공 원본 「22. メモリーズ - 放浪カモメはどこまでも.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×521, SHA-256 24b50d7b675f…) — 원본 바이트 그대로 | 미확인 |
| 遥か | Singles | 기본 | list/single-23.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「23. 遥か.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 680×680, SHA-256 fabc82b3a924…) — 목록용 480px WEBP 변환 | 미확인 |
| 遥か | Singles | 상세 고해상도 | hd/single-23.webp | 680×680 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「23. 遥か.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 680×680, SHA-256 fabc82b3a924…) — 원본 바이트 그대로 | 미확인 |
| 夢追い虫 | Singles | 기본 | list/single-24.webp | 480×421 | 1.140 | 불필요(목록·카드용) | — | 사용자 제공 원본 「24. 夢追い虫.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×526, SHA-256 6fd475f73bb8…) — 목록용 480px WEBP 변환 | 미확인 |
| 夢追い虫 | Singles | 상세 고해상도 | hd/single-24.webp | 600×526 | 1.141 | 불필요(목록·카드용) | — | 사용자 제공 원본 「24. 夢追い虫.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×526, SHA-256 6fd475f73bb8…) — 원본 바이트 그대로 | 미확인 |
| さわって・変わって | Singles | 기본 | list/single-25.webp | 480×479 | 1.002 | 불필요(목록·카드용) | — | 사용자 제공 원본 「25. さわって・変わって.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×599, SHA-256 8e06f1533266…) — 목록용 480px WEBP 변환 | 미확인 |
| さわって・変わって | Singles | 상세 고해상도 | hd/single-25.webp | 600×599 | 1.002 | 불필요(목록·카드용) | — | 사용자 제공 원본 「25. さわって・変わって.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×599, SHA-256 8e06f1533266…) — 원본 바이트 그대로 | 미확인 |
| ハネモノ | Singles | 기본 | list/single-26.webp | 480×420 | 1.143 | 불필요(목록·카드용) | — | 사용자 제공 원본 「26. ハネモノ.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×525, SHA-256 259d30b11c73…) — 목록용 480px WEBP 변환 | 미확인 |
| ハネモノ | Singles | 상세 고해상도 | hd/single-26.webp | 600×525 | 1.143 | 불필요(목록·카드용) | — | 사용자 제공 원본 「26. ハネモノ.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×525, SHA-256 259d30b11c73…) — 원본 바이트 그대로 | 미확인 |
| 水色の街 | Singles | 기본 | list/single-27.webp | 480×422 | 1.137 | 불필요(목록·카드용) | — | 사용자 제공 원본 「27. 水色の街.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×527, SHA-256 cb835ac4a0a7…) — 목록용 480px WEBP 변환 | 미확인 |
| 水色の街 | Singles | 상세 고해상도 | hd/single-27.webp | 600×527 | 1.139 | 불필요(목록·카드용) | — | 사용자 제공 원본 「27. 水色の街.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×527, SHA-256 cb835ac4a0a7…) — 원본 바이트 그대로 | 미확인 |
| スターゲイザー | Singles | 기본 | list/single-28.webp | 480×423 | 1.135 | 불필요(목록·카드용) | — | 사용자 제공 원본 「28. スターゲイザー.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×529, SHA-256 57a3fc5b41d3…) — 목록용 480px WEBP 변환 | 미확인 |
| スターゲイザー | Singles | 상세 고해상도 | hd/single-28.webp | 600×529 | 1.134 | 불필요(목록·카드용) | — | 사용자 제공 원본 「28. スターゲイザー.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×529, SHA-256 57a3fc5b41d3…) — 원본 바이트 그대로 | 미확인 |
| 正夢 | Singles | 기본 | list/single-29.webp | 480×430 | 1.116 | 불필요(목록·카드용) | — | 사용자 제공 원본 「29. 正夢.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×537, SHA-256 f04880af23c8…) — 목록용 480px WEBP 변환 | 미확인 |
| 正夢 | Singles | 상세 고해상도 | hd/single-29.webp | 600×537 | 1.117 | 불필요(목록·카드용) | — | 사용자 제공 원본 「29. 正夢.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×537, SHA-256 f04880af23c8…) — 원본 바이트 그대로 | 미확인 |
| 春の歌／テクテク | Singles | 기본 | list/single-30.webp | 480×427 | 1.124 | 불필요(목록·카드용) | — | 사용자 제공 원본 「30. 春の歌／テクテク.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×534, SHA-256 1cd644eaa33b…) — 목록용 480px WEBP 변환 | 미확인 |
| 春の歌／テクテク | Singles | 상세 고해상도 | hd/single-30.webp | 600×534 | 1.124 | 불필요(목록·카드용) | — | 사용자 제공 원본 「30. 春の歌／テクテク.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×534, SHA-256 1cd644eaa33b…) — 원본 바이트 그대로 | 미확인 |
| 魔法のコトバ | Singles | 기본 | list/single-31.webp | 480×429 | 1.119 | 불필요(목록·카드용) | — | 사용자 제공 원본 「31. 魔法のコトバ.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×536, SHA-256 5d25524d7e61…) — 목록용 480px WEBP 변환 | 미확인 |
| 魔法のコトバ | Singles | 상세 고해상도 | hd/single-31.webp | 600×536 | 1.119 | 불필요(목록·카드용) | — | 사용자 제공 원본 「31. 魔法のコトバ.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×536, SHA-256 5d25524d7e61…) — 원본 바이트 그대로 | 미확인 |
| ルキンフォー | Singles | 기본 | list/single-32.webp | 480×476 | 1.008 | 불필요(목록·카드용) | — | 사용자 제공 원본 「32. ルキンフォー.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×595, SHA-256 c03914a42f31…) — 목록용 480px WEBP 변환 | 미확인 |
| ルキンフォー | Singles | 상세 고해상도 | hd/single-32.webp | 600×595 | 1.008 | 불필요(목록·카드용) | — | 사용자 제공 원본 「32. ルキンフォー.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×595, SHA-256 c03914a42f31…) — 원본 바이트 그대로 | 미확인 |
| 群青 | Singles | 기본 | list/single-33.webp | 480×422 | 1.137 | 불필요(목록·카드용) | — | 사용자 제공 원본 「33. 群青.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×527, SHA-256 338224e8a555…) — 목록용 480px WEBP 변환 | 미확인 |
| 群青 | Singles | 상세 고해상도 | hd/single-33.webp | 600×527 | 1.139 | 불필요(목록·카드용) | — | 사용자 제공 원본 「33. 群青.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×527, SHA-256 338224e8a555…) — 원본 바이트 그대로 | 미확인 |
| 若葉 | Singles | 기본 | list/single-34.webp | 480×422 | 1.137 | 불필요(목록·카드용) | — | 사용자 제공 원본 「34. 若葉.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×527, SHA-256 33b7cfc869ca…) — 목록용 480px WEBP 변환 | 미확인 |
| 若葉 | Singles | 상세 고해상도 | hd/single-34.webp | 600×527 | 1.139 | 불필요(목록·카드용) | — | 사용자 제공 원본 「34. 若葉.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×527, SHA-256 33b7cfc869ca…) — 원본 바이트 그대로 | 미확인 |
| 君は太陽 | Singles | 기본 | list/single-35.webp | 480×433 | 1.109 | 불필요(목록·카드용) | — | 사용자 제공 원본 「35. 君は太陽.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×541, SHA-256 eb313d943be2…) — 목록용 480px WEBP 변환 | 미확인 |
| 君は太陽 | Singles | 상세 고해상도 | hd/single-35.webp | 600×541 | 1.109 | 불필요(목록·카드용) | — | 사용자 제공 원본 「35. 君は太陽.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×541, SHA-256 eb313d943be2…) — 원본 바이트 그대로 | 미확인 |
| つぐみ | Singles | 기본 | list/single-36.webp | 480×474 | 1.013 | 불필요(목록·카드용) | — | 사용자 제공 원본 「36. つぐみ.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×593, SHA-256 77c569e75c16…) — 목록용 480px WEBP 변환 | 미확인 |
| つぐみ | Singles | 상세 고해상도 | hd/single-36.webp | 600×593 | 1.012 | 불필요(목록·카드용) | — | 사용자 제공 원본 「36. つぐみ.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×593, SHA-256 77c569e75c16…) — 원본 바이트 그대로 | 미확인 |
| シロクマ／ビギナー | Singles | 기본 | list/single-37.webp | 480×468 | 1.026 | 불필요(목록·카드용) | — | 사용자 제공 원본 「37. シロクマ - ビギナー.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×585, SHA-256 99c49792ab6b…) — 목록용 480px WEBP 변환 | 미확인 |
| シロクマ／ビギナー | Singles | 상세 고해상도 | hd/single-37.webp | 600×585 | 1.026 | 불필요(목록·카드용) | — | 사용자 제공 원본 「37. シロクマ - ビギナー.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×585, SHA-256 99c49792ab6b…) — 원본 바이트 그대로 | 미확인 |
| さらさら／僕はきっと旅に出る | Singles | 기본 | list/single-38.webp | 480×476 | 1.008 | 불필요(목록·카드용) | — | 사용자 제공 원본 「38. さらさら - 僕はきっと旅に出る.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×595, SHA-256 2bb387589bd0…) — 목록용 480px WEBP 변환 | 미확인 |
| さらさら／僕はきっと旅に出る | Singles | 상세 고해상도 | hd/single-38.webp | 600×595 | 1.008 | 불필요(목록·카드용) | — | 사용자 제공 원본 「38. さらさら - 僕はきっと旅に出る.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×595, SHA-256 2bb387589bd0…) — 원본 바이트 그대로 | 미확인 |
| 愛のことば -2014mix- | Singles | 기본 | list/single-39.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「39. 愛のことば -2014mix-.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 bfb6d5f8a465…) — 목록용 480px WEBP 변환 | 미확인 |
| 愛のことば -2014mix- | Singles | 상세 고해상도 | hd/single-39.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「39. 愛のことば -2014mix-.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 bfb6d5f8a465…) — 원본 바이트 그대로 | 미확인 |
| 雪風 | Singles | 기본 | list/single-40.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「40. 雪風.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 8676b4870f09…) — 목록용 480px WEBP 변환 | 미확인 |
| 雪風 | Singles | 상세 고해상도 | hd/single-40.webp | 600×600 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「40. 雪風.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×600, SHA-256 8676b4870f09…) — 원본 바이트 그대로 | 미확인 |
| みなと | Singles | 기본 | list/single-41.webp | 480×476 | 1.008 | 불필요(목록·카드용) | — | 사용자 제공 원본 「41. みなと.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×595, SHA-256 e6399d009207…) — 목록용 480px WEBP 변환 | 미확인 |
| みなと | Singles | 상세 고해상도 | hd/single-41.webp | 600×595 | 1.008 | 불필요(목록·카드용) | — | 사용자 제공 원본 「41. みなと.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×595, SHA-256 e6399d009207…) — 원본 바이트 그대로 | 미확인 |
| 優しいあの子 | Singles | 기본 | list/single-42.webp | 480×474 | 1.013 | 불필요(목록·카드용) | — | 사용자 제공 원본 「42. 優しいあの子.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×592, SHA-256 02b8a1f1c3e5…) — 목록용 480px WEBP 변환 | 미확인 |
| 優しいあの子 | Singles | 상세 고해상도 | hd/single-42.webp | 600×592 | 1.014 | 불필요(목록·카드용) | — | 사용자 제공 원본 「42. 優しいあの子.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 600×592, SHA-256 02b8a1f1c3e5…) — 원본 바이트 그대로 | 미확인 |
| 猫ちぐら | Singles | 기본 | list/single-43.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「43. 猫ちぐら.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 1053×1053, SHA-256 ad01f3074a2c…) — 목록용 480px WEBP 변환 | 미확인 |
| 猫ちぐら | Singles | 상세 고해상도 | hd/single-43.webp | 1053×1053 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「43. 猫ちぐら.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 1053×1053, SHA-256 ad01f3074a2c…) — 원본 바이트 그대로 | 미확인 |
| 紫の夜を越えて | Singles | 기본 | list/single-44.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「44. 紫の夜を越えて.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×800, SHA-256 38ec9a923c16…) — 목록용 480px WEBP 변환 | 미확인 |
| 紫の夜を越えて | Singles | 상세 고해상도 | hd/single-44.webp | 800×800 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「44. 紫の夜を越えて.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×800, SHA-256 38ec9a923c16…) — 원본 바이트 그대로 | 미확인 |
| 大好物 | Singles | 기본 | list/single-45.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「45. 大好物.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×800, SHA-256 6a288c8cec0f…) — 목록용 480px WEBP 변환 | 미확인 |
| 大好物 | Singles | 상세 고해상도 | hd/single-45.webp | 800×800 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「45. 大好物.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×800, SHA-256 6a288c8cec0f…) — 원본 바이트 그대로 | 미확인 |
| 美しい鰭 | Singles | 기본 | list/single-46.webp | 480×474 | 1.013 | 불필요(목록·카드용) | — | 사용자 제공 원본 「46. 美しい鰭.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×790, SHA-256 91be7c85be22…) — 목록용 480px WEBP 변환 | 미확인 |
| 美しい鰭 | Singles | 상세 고해상도 | hd/single-46.webp | 800×790 | 1.013 | 불필요(목록·카드용) | — | 사용자 제공 원본 「46. 美しい鰭.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×790, SHA-256 91be7c85be22…) — 원본 바이트 그대로 | 미확인 |
| 灯を護る | Singles | 기본 | list/single-47.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「47. 灯を護る.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×800, SHA-256 0a3010b0a272…) — 목록용 480px WEBP 변환 | 미확인 |
| 灯を護る | Singles | 상세 고해상도 | hd/single-47.webp | 800×800 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「47. 灯を護る.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 800×800, SHA-256 0a3010b0a272…) — 원본 바이트 그대로 | 미확인 |
| 見知らぬ糸 | Singles | 기본 | list/single-48.webp | 480×480 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「48. 見知らぬ糸.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 1170×1170, SHA-256 151ce2643168…) — 목록용 480px WEBP 변환 | 미확인 |
| 見知らぬ糸 | Singles | 상세 고해상도 | hd/single-48.webp | 1170×1170 | 1.000 | 불필요(목록·카드용) | — | 사용자 제공 원본 「48. 見知らぬ糸.webp」(SPITZ_COVER_ASSETS_v5.6.zip, WEBP 1170×1170, SHA-256 151ce2643168…) — 원본 바이트 그대로 | 미확인 |
| スピッツ/SHM-CDコレクション | Reissues & Collections (숨김) | 기본 | shm-cd-collection.jpg | 232×231 | 1.004 | 필요 — 카드 표시에도 해상도 부족 | 높음 | v5 작업 중 공식 사이트 화면에서 잘라낸 저해상도 이미지 (원본 파일 아님 · 출처 재확인 필요) | 미확인 |

## 요약

- 점검 항목 163개 (작품 78개, 에디션·상세용 포함)
- 교체·추가 필요 20개 · 이미지 없음 0개
- 정규 앨범 기본 파일(480px)은 카드·목록용이고, 상세 페이지 상단은 「상세 고해상도」 파일(기존 저장소 원본을 축소 없이 정사각형으로 자른 590~800px)을 쓴다(v5.3). 원본이 정사각형에 가까워(예: 600×597) 잘려 나가는 부분은 가장자리 몇 px뿐이다.
- 이미지는 모두 `loading`·`decoding` 속성으로 지연 로딩하며(상세 상단 재킷만 우선 로딩), 비율은 원본 그대로이고 왜곡하지 않는다.
- 「kettle」 세로형 아트워크(studio-18-portrait.jpg, 800×1081)는 사용자 제공 이미지로, 제작 이야기 본문 그림에만 쓴다. 어느 판본의 이미지인지 미확인.
- 공식 화면 캡처에서 잘라낸 이미지(약 230px)는 임시 자료입니다. 상세 페이지를 만들기 전에 원본 이미지로 바꾸는 것이 좋습니다.
- v5.6: 사용자 제공 고해상도 재킷 61장(음반 11 · 30주년 기념반 2 · 싱글 48)은 `data/covers/spitz-covers.json`에 원본 파일명·해시·출처를 기록하고, `tools/covers_build.py`가 원본 바이트를 그대로 `hd/`에 두고 목록용 480px WEBP를 `list/`에 만든다. 원본은 `_private/cover_originals/v56/`(연구용). 재빌드해도 저해상도로 돌아가지 않는다(데이터의 cover·coverLarge가 hd·list를 가리킴). 매핑 전체는 `COVER_ASSET_MAPPING.md`.

## 교체 절차

1. 원본 이미지를 `assets/covers/<아티스트>/<파일명>`에 같은 이름으로 덮어쓴다 (이름을 바꾸면 데이터의 `cover`도 수정).
2. 정사각형이 아닌 실물이면 `coverFit: "contain"`을 지정한다.
3. 새 이미지에서 색을 다시 뽑으려면 해당 작품의 `themeSource`를 `auto`로 두고 테마를 갱신한 뒤 `python3 tools/build.py`로 대비를 확인한다 (`manual`이면 유지).
4. `python3 tools/cover_report.py --legacy <기존 저장소>`로 이 표를 다시 만든다.

<!-- v6.0.4 --> start
## v6.0.4 갱신 (STEP 07.4)

- 재킷 없던 2작품(인디 미니 앨범 ヒバリのこころ · RECYCLE Greatest Hits of SPITZ)에 실제 재킷 — 디스코그래피 전체에서 「재킷 이미지 없음」 대체 타일 0.
- CYCLE HIT 1991-1997·1997-2005: 2006 초회판 원본을 첨부 JPEG로 교체, 2017 리마스터판은 229px 화면 캡처를 800×810 원본으로 교체(재킷 전환 「오리지널 2006 / 2017 리마스터」 유지).
- 교체·추가 필요: 22 → 20(이미지 없음 2 → 0). 인디 ヒバリのこころ는 저해상도 원본뿐이라 「더 큰 원본 확보 시 교체」로 남김.
- 카드 썸네일: 2006 초회판은 원본 해상도가 같아(600px) 첨부 원본에서 다시 만든 목록 이미지의 차이는 작다(재압축을 한 번 덜 거쳐 원본과의 평균 오차 약 20% 감소). 2017 리마스터판은 화면 캡처(229px) → 원본(800px)이라 재킷 전환 화면이 크게 선명해졌다.
<!-- v6.0.4 --> end
