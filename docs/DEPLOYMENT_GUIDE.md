# DEPLOYMENT GUIDE — SPHILATZ v5.5 공개 배포 안내

> SPHILATZ MUSIC ARCHIVE · STEP 06A에서 작성 · 대상: `SPHILATZ_v5.5_public.zip` → GitHub `sphilatz/sphilatz.github.io`(GitHub Pages)
> 이 문서의 명령은 **운영자가 직접 실행**한다. STEP 06A에서는 기존 저장소와 Git 이력을 수정하지 않았고, 아래 §4 절차는 저장소의 임시 복사본으로만 미리 실행해 확인했다(§9).

## 0. 먼저 알아 둘 것

| 항목 | 내용 |
|---|---|
| 올리는 것 | **공개용 패키지만**(`SPHILATZ_v5.5_public.zip`을 푼 내용). 가사 카드·가사 데이터 0, 공개 검사 0건 |
| 절대 올리지 않는 것 | 연구용 패키지(`SPHILATZ_v5.5_research.zip`) 전체, 그 안의 `data/lyrics/`, `_private/`, `docs/`, 연구 도구. 비공개 저장소나 로컬에만 둔다 |
| 보호 수단이 아닌 것 | CSS 숨김, URL 파라미터, `.gitignore`. 공개 저장소에 올린 파일은 모두 공개된다고 본다 |
| 가사 | 공개 권한을 확인한 곡만 `data/lyrics-public.json`에 올려 공개 빌드로 만든다(§7). 현재 0곡 |
| 기존 이력 | 현재 저장소의 커밋 19개 중 18개에 가사 블록·"개인 열람용" 배너·내부 작업 문구가 있다. 새 파일로 바꿔도 **과거 커밋에는 남는다** — §2에서 처리 방식을 정한다 |
| URL | 메인·디스코그래피·정규 앨범 18장 주소와 앵커(`#track-NN` 등)는 기존과 같다. 새 경로(`assets/v5/`, `assets/data/`, `assets/covers/spitz/`, `data/`, `design/`, `tools/`, `404.html`)만 추가된다 |

필요한 것: Git, Python 3(검사 도구 — 표준 라이브러리만 사용). 화면 시험(`test_site.py`)까지 하려면 `pip install playwright` 후 `python -m playwright install chromium`(선택).

## 1. 백업 (모든 방식 공통, 필수)

```bash
# ① 전체 이력 미러 백업 — 비공개 위치에 보관(공개 저장소로 push하지 않는다)
git clone --mirror https://github.com/sphilatz/sphilatz.github.io.git sphilatz-backup-YYYYMMDD.git

# ② 작업 사본 + 배포 전 상태 표시용 태그
git clone https://github.com/sphilatz/sphilatz.github.io.git sphilatz-work
cd sphilatz-work
git log --oneline | head -1          # 1760364 Update Album 03 - Hoshi no Kakera (STEP 06A 기준)
git tag pre-v5.5                      # 방식 A에서는 git push origin pre-v5.5 로 원격에도 남긴다
```

- HEAD가 `1760364`가 아니면(그 뒤 커밋이 있으면) 멈추고 바뀐 내용을 먼저 확인한다. v5.5는 `1760364`의 내용을 기준으로 만들었다.
- 백업은 ZIP 두 개(공개·연구)와 함께 보관한다.

## 2. 이력 처리 방식 선택 (운영자 결정)

| | A. 새 커밋으로 교체 | B. 새 저장소(새 이력) | C. 이력 재작성 |
|---|---|---|---|
| 방법 | 지금 저장소에 v5.5 파일을 덮어쓰고 커밋 1개 추가 | 기존 저장소 이름을 바꿔 비공개로 돌리고, 같은 이름(`sphilatz.github.io`)으로 새 저장소를 만들어 v5.5만 커밋 | `git filter-repo`로 과거 커밋에서 해당 내용을 지우고 강제 push |
| 새 사이트 화면 | 가사·배너 없음 | 가사·배너 없음 | 가사·배너 없음 |
| 과거 커밋 | **남음**(저장소 기록에서 누구나 볼 수 있음) | 새 저장소에는 없음(옛 저장소를 비공개로 두면 외부에서 안 보임) | 지워진 이력으로 바뀜. 다만 이미 받은 복제본·포크, GitHub의 SHA 캐시 화면에는 남을 수 있다 |
| 난이도·위험 | 가장 쉬움·안전. 되돌리기 쉬움 | 중간. 저장소 설정(Pages·설명 등)을 다시 해야 함 | 가장 어려움. 모든 커밋 SHA가 바뀜. 되돌리려면 미러 백업 필요 |
| 권장 상황 | 과거 이력 공개를 받아들이는 경우 | 과거 이력을 공개 범위에서 확실히 빼고 싶은 경우(**권장**) | 같은 저장소를 유지하면서 이력을 정리해야 하는 경우 |

참고: GitHub 문서 「Removing sensitive data from a repository」(https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) — 재작성 뒤에도 다른 사람의 복제본·포크, SHA로 직접 여는 캐시 화면에는 데이터가 남을 수 있다고 안내한다. 이미 공개되었던 내용(현재 사이트는 가사 전문을 게시 중)은 어떤 방식으로도 외부 사본까지 지울 수는 없다.

## 3. 공개 패키지 준비와 검사 (배포 전, 압축 푼 폴더에서)

```bash
unzip SPHILATZ_v5.5_public.zip -d v55-public
cd v55-public
python3 tools/verify_public.py .                              # ① 공개 검사 — "[현재 파일] 문제 0건"이어야 한다
python3 tools/check_site.py ../sphilatz-work                  # ② 기존 콘텐츠 보존 — 링크·이미지·앵커 오류 0, 18장 누락 조각 0
python3 tools/test_site.py                                    # ③ (선택) 화면·기능 시험 — 실패 0 (Playwright 필요)
```

- ②의 인자는 **v5.5 파일을 덮어쓰기 전**의 기존 저장소(백업 작업 사본 또는 미러에서 체크아웃한 폴더)다.
- ZIP을 쓰지 않고 연구용 패키지(원본)에서 다시 만들 때: `python3 tools/release.py --legacy <기존 저장소> --target public --legacy-base '' --out dist/public` — 끝에 공개 검사가 자동 실행되고 1건이라도 있으면 종료 코드 1. (`--legacy-base`는 아직 옮기지 않은 페이지가 있을 때만 쓰인다. 현재는 정규 앨범 18장이 모두 새 페이지라 값과 무관하다.)
- 도구를 실행하면 `tools/__pycache__/`가 생긴다. v5.5의 `.gitignore`가 이를 제외하지만, 복사할 때도 빼는 것이 안전하다(§4).

## 4. 배포 절차

### 방식 A — 같은 저장소에 새 커밋
```bash
cd sphilatz-work                       # §1의 작업 사본(main, 변경 없음)
rsync -a --exclude '.git' --exclude '__pycache__' ../v55-public/ ./
#   Windows: 탐색기로 v55-public 안의 내용을 모두 복사해 sphilatz-work에 덮어쓰기(__pycache__ 폴더는 빼기)
git status                             # 수정 21개(README.md · index.html · spitz/index.html · 정규 앨범 18개) + 새 항목
python3 tools/verify_public.py . --git # [현재 파일] 0건 · [Git 추적 파일] 0건이어야 커밋한다
git add -A
git commit -m "SPHILATZ v5.5 — 디자인 시스템·정규 앨범 18장 표준 페이지"
git push origin main
git push origin pre-v5.5
```
- `[Git 이력]`에는 과거 커밋의 흔적(배너·가사 블록·내부 작업 문구, 커밋 20개 중 18개)이 그대로 보고된다 — 방식 A에서는 정상이다.
- 기존 `assets/site.css`, `assets/site.js`, `assets/covers/01~18.jpg`는 새 페이지가 쓰지 않지만 남는다(공개 검사 문제 없음). 지울지는 운영자가 정한다 — 지우지 않아도 사이트에는 영향이 없다.
- 기존 `README.md`는 새 README로 바뀐다(옛 내용은 이력·백업에 있다).

### 방식 B — 새 저장소
1. GitHub에서 기존 저장소 `sphilatz.github.io`의 이름을 바꾸고(예: `sphilatz-archive-legacy`) **Private**로 전환한다. 이 시점부터 옛 사이트는 내려간다.
2. 같은 계정에 새 공개 저장소 `sphilatz.github.io`를 만든다(README 등 자동 생성 파일 없이).
3. ```bash
   mkdir sphilatz-new && cd sphilatz-new
   rsync -a --exclude '__pycache__' ../v55-public/ ./
   git init -b main
   python3 tools/verify_public.py . ; git add -A ; git commit -m "SPHILATZ v5.5"
   python3 tools/verify_public.py . --git      # 현재 0 · 추적 0 · 이력 커밋 1개 흔적 0
   git remote add origin https://github.com/sphilatz/sphilatz.github.io.git
   git push -u origin main
   ```
4. §5의 Pages 설정을 한다.

### 방식 C — 이력 재작성
- 운영자가 결정한 경우에만, §1의 **미러 백업이 있는 상태에서** 진행한다. 방식 A의 커밋을 먼저 만든 뒤, `git filter-repo`로 과거 커밋의 해당 파일 내용(가사 블록·배너·내부 작업 문구가 있는 `index.html`·`spitz/albums/*/index.html` 등)을 지우거나 v5.5 내용으로 바꾸는 방식이다. 정확한 명령은 지울 범위에 따라 달라지므로 이 안내서는 고정 명령을 주지 않는다.
- 재작성 뒤 `git push --force --all` · `git push --force --tags`, 그리고 `python3 tools/verify_public.py . --git`으로 `[Git 이력]` 흔적 0건을 확인한다. `pre-v5.5` 태그는 옛 커밋을 가리키므로 원격에 올리지 않는다.
- 다른 곳에 있는 복제본(다른 PC 등)은 모두 지우고 새로 받는다 — 옛 복제본에서 push하면 지운 이력이 되살아난다.

## 5. GitHub Pages 설정

- 저장소 **Settings → Pages → Build and deployment → Source: Deploy from a branch**, Branch **main** / **(root)**. 사용자 사이트(`<계정>.github.io`)는 보통 이미 이렇게 되어 있다(방식 A에서는 확인만).
- push 뒤 **Actions** 탭의 `pages build and deployment`가 끝나면(보통 수 분) 반영된다.
- 이 패키지는 정적 파일·상대 경로만 쓰고 빌드 단계가 없다. 밑줄(`_`)로 시작하는 폴더가 없고 HTML에 Jekyll front matter가 없어 기본 설정 그대로 게시된다. Jekyll 처리를 아예 끄려면 빈 `.nojekyll` 파일을 저장소 맨 위에 추가할 수 있다(선택 — 시험하지 않음).
- `404.html`은 저장소 맨 위에 있어야 GitHub Pages가 없는 주소에 이 페이지를 보여 준다(패키지 구성 그대로).

## 6. 배포 후 확인

브라우저 캐시 때문에 옛 화면이 보이면 강력 새로고침(Ctrl+Shift+R / ⌘+Shift+R)한다.

| 확인 | 방법 | 기준 |
|---|---|---|
| 주소 | `/`, `/spitz/`, `/spitz/albums/<18개>/`, 없는 주소(→ 404) | 모두 열림, 옛 주소와 같음 |
| 앵커 | 앨범 페이지 목차 링크, 수록곡 목록 → 곡(`#track-NN`), 참고문헌 번호 | 해당 위치로 이동 |
| 테마·화면 | 라이트·다크 전환, 휴대폰 세로(360px 안팎)·태블릿·PC | 가로 스크롤 없음, 글자 대비 정상 |
| **글꼴** | Windows(맑은 고딕·Meiryo·Verdana), iOS·Android(대체 고딕) | 한·일·영 글꼴이 의도대로. STEP 06A까지 실제 기기 미확인 |
| **영상 재생** | 앨범마다 영상 몇 편을 눌러 재생 — 유형별(MV·라이브·음원) 최소 1편, 전체 목록은 연구용 `YOUTUBE_VIDEO_AUDIT.md` §5 | 재생됨. 161편 실제 재생은 STEP 06A에서 확인하지 못함 |
| 재생 안 되는 영상 | 지역 제한·삭제·임베드 차단 | 연구용 원본 `data/videos/spitz.json`에서 그 항목의 `action`을 제외로 바꾸고 이유를 적은 뒤 §3부터 다시 만든다 |
| 가사 | 앨범 페이지에 가사 카드가 없어야 함(공개 권한 확인 곡 0) | 카드 0 |
| 공개 검사 | 배포 저장소에서 `python3 tools/verify_public.py . --git` | 현재 0 · 추적 0 |

## 7. 이후 갱신

- **콘텐츠·데이터 수정:** 연구용 패키지(원본)에서 `data/` 수정 → `python3 tools/build.py` → `release.py --target public` → §3 검사 → §4 복사·커밋.
- **가사 공개:** 곡별로 공개 권한과 근거를 확인한 뒤 연구용 패키지의 `data/lyrics-public.json`에 `{ "artist": "spitz", "slug": "<앨범>", "track": "track-NN", "rightsBasis": "<권한 확인 근거>", "confirmedOn": "YYYY-MM-DD" }`를 추가하고 공개 빌드를 다시 만든다. 공개 빌드에는 그 곡의 카드만 생기고, `verify_public.py`는 목록에 없는 카드를 계속 문제로 잡는다. 근거 없이 목록에 올리지 않는다.
- **표시 판본 변경:** 연구용 패키지에서 `python3 tools/lyrics_import.py <기존 저장소> --prefer site|txt|final` → 다시 빌드(현재 기본 final).

## 8. 되돌리기

| 방식 | 되돌리는 법 | 주의 |
|---|---|---|
| A | `git revert <v5.5 커밋>` → `git push` (새 커밋으로 옛 파일 복원) 또는 `git reset --hard pre-v5.5` → `git push --force-with-lease origin main` | 어느 쪽이든 **옛 페이지(가사 전문·배너 포함)가 다시 공개된다** |
| B | 새 저장소 이름을 바꾸거나 지우고, 옛 저장소를 다시 `sphilatz.github.io`·Public으로 | 옛 이력이 다시 공개된다 |
| C | 미러 백업에서 `git push --mirror` | 지웠던 이력이 다시 공개된다 |

v5.5 파일은 새 경로(`assets/v5/` 등)를 쓰므로 옛 `assets/site.css`·`site.js`와 충돌하지 않는다.

## 9. STEP 06A에서 미리 확인한 것 (저장소 복사본으로만)

기존 저장소를 `/tmp`에 복사해 §4 방식 A·B를 그대로 실행해 봤다(원래 저장소는 HEAD `1760364`·커밋 19개·작업 트리 변경 0 그대로).

| 시험 | 결과 |
|---|---|
| A: 복사본에 공개 패키지 덮어쓰기 | 수정 21개 + 새 항목 8개(`.gitignore`, `404.html`, `assets/covers/spitz/`, `assets/data/`, `assets/v5/`, `data/`, `design/`, `tools/`) |
| A: `verify_public.py --git` (커밋 후) | 현재 파일 0건 · 추적 파일 0건 · 이력: 커밋 20개 중 18개에 기존 흔적 3종(예상대로) |
| A: `check_site.py` (덮어쓴 복사본의 도구로 원래 저장소와 대조) | 18장 누락 조각 0 |
| B: 새 저장소(커밋 1개) | 현재 0 · 추적 0 · 이력 흔적 0 · 추적 파일 113개 · 약 4.6MB |
| 발견·수정 | ① 도구 실행으로 생긴 `tools/__pycache__/*.pyc`가 커밋되면 검사기가 '추적 중 내용'으로 잡음 → `.gitignore`에 `__pycache__/`·`*.pyc` 추가, 검사기가 도구 자신의 캐시는 제외 ② 이력 검사가 새 커밋의 검사 도구 파일(검사 규칙 문자열)을 흔적으로 세던 문제 → 도구 자신은 이력 검사에서도 제외 |

실제 GitHub push·Pages 게시는 하지 않았다(운영자 몫).
