# 매일 자동 게시 + 비축 보충 운영 절차 (Quiet Proof)

매일 한 번(10:17 KST, 예약 작업) Claude가 이 절차를 그대로 따른다. 사용자 승인(2026-12-15, Jiwon):
"매일 유튜브·인스타 자동 게시, 게시 대기 5편 이하이면 최근 100만 조회 이상 검증 주제로 새 영상 제작, 모두 자동화 후 게시 알림".
이 승인으로 이미 `main` 에 있는 항목의 게시 워크플로(publish-reel, instagram-daily, topic-research)는 실행해도 된다.
새 영상은 `main` 에 직접 넣지 않는다: `claude/autopilot-<slug>` 브랜치 + PR 로 올리고, 사용자가 병합(=영상 검수)한다.
그 밖의 공개 범위·비용 변경은 사용자에게 먼저 묻는다.

## 이미 자동으로 돌아가는 것 (사람·Claude 불필요)
- 유튜브: 업로드 때 `publishAt`(예약일 00:00Z = 09:00 KST)을 걸어 두면 유튜브가 그 시각 공개.
- 인스타: `instagram-daily` 워크플로가 매일 00:00 UTC에 그날 `publishAt` 항목을 릴스로 게시하고 `published.json` 에 기록.

## Claude가 매일 하는 일
0. 준비: `git clone https://github.com/jwkang521/reels-autopublish && cd reels-autopublish` (이미 있으면 `git pull`).
   게시·조회 API 호출은 `gh api` 로만 한다(컨테이너는 youtube.com·graph.facebook.com 접속 불가, Actions가 대신 실행).
1. 현황: `python3 publish.py stock` → 오늘 항목, `stock_after_today`, `next_free_date`, `needs_youtube_upload`, `needs_production`.
2. 오늘 게시 확인:
   - 인스타: 오늘 항목 `published.json` 에 `instagram.permalink` 가 있으면 성공. 없으면
     `gh api repos/jwkang521/reels-autopublish/actions/workflows/instagram-daily.yml/runs?per_page=3` 로 오늘 실행 결과·로그 확인.
     실패했으면 원인을 적고 한 번만 재실행: `gh api -X POST .../actions/workflows/instagram-daily.yml/dispatches -f ref=main -f inputs[date]=<오늘> -f inputs[confirm]=PUBLISH`.
   - 유튜브: `published.json` 의 `youtube.id` 로 링크 `https://youtube.com/shorts/<id>` 를 보고서에 적는다(예약 공개는 유튜브가 처리).
3. 유튜브 미업로드 항목(`needs_youtube_upload`)이 있으면 하나씩:
   `gh api -X POST .../actions/workflows/publish.yml/dispatches -f ref=main -f inputs[item]=<폴더> -f inputs[platform]=youtube -f inputs[confirm]=PUBLISH`
   끝날 때까지 기다린 뒤(runs 조회) `git pull`. `uploadLimitExceeded` 면 다음 날 다시(채널 하루 업로드 한도). 중복 업로드는 publish.py 가 막는다.
4. `needs_production` 이 true(오늘 이후 남은 편수 ≤ 5)면 남은 편수가 6이 될 때까지 새 영상을 만든다(한 번에 최대 2편).
   a. 조사: `topic-research` 워크플로 실행(`inputs[queries]` 는 `|` 로 구분, 비우면 기본 목록) → 끝나면 `git pull` 후 `research/latest.json`.
      기준: 최근 12개월 안 게시, 조회수 1,000,000 이상(쇼츠·일반 영상 모두 주제 수요 근거로 인정), 수학·물리·과학 관련. 아동용·게임·음악 영상은 제외. 숫자는 이 파일(유튜브가 준 값)만 근거로 쓴다.
      맞는 주제가 없으면 검색어를 바꿔 최대 2번 더. 그래도 없으면 제작하지 말고 보고서에 "근거 있는 주제 없음"으로 적는다(추측 금지).
   b. 주제 선정: `topics.json` 의 `used` 와 겹치지 않고, 코드로 정확히 계산·검증 가능한 것(시뮬레이션·기하·확률·지수 등).
      시리즈 방향: TRUST YOUR EYES(착시·직관 배신), SCALE SHOCK(기하급수 스케일), IMPOSSIBLE MACHINES(불가능해 보이는 장치).
      남의 영상을 베끼지 않는다: 같은 현상을 우리 방식(계산된 시네마틱 장면)으로 새로 만든다. 근거 영상은 "수요 증거"로만 쓴다.
   c. 제작(`tools/production/`, 사례는 `tools/examples/<주제>/`): numpy로 값 계산 → data.json → `scene_template.html` 기반 Canvas(필요하면 Three.js)
      → `node tools/production/cap.mjs video ...` → `audio_lib.py` 효과음 → `bash tools/production/finish.sh`.
      규격 1080×1920, 30fps, H.264, 20~30초, 첫 1초에 질문(훅), 자막은 영어, 인스타 UI에 가리지 않게 핵심 글자는 y≈300~1500.
      정확성: 핵심 수치는 독립된 두 번째 계산으로 교차 검증하고 `source/README.md` 에 검증값을 적는다. 카메라는 균일 확대·회전만.
      스틸 3장 이상 뽑아 직접 눈으로 확인(글자 잘림·겹침·오타). 생성형 AI 영상은 쓰지 않는다.
   d. 대기열: `queue/<slug>/video.mp4` + `meta.json`
      (`approved: true`, youtube `privacy: private`, `publishAt: <next_free_date>T00:00:00Z`, `categoryId: 28`, `lang: en`,
      instagram `trial: MANUAL`, 캡션·해시태그 5개 이하, `research` 에 근거 영상 url·views·published 기록).
      소스는 `tools/examples/<slug>/`, `topics.json` 의 `used` 에 추가. `python3 publish.py check queue/<slug>` 경고 없으면
      `claude/autopilot-<slug>` 브랜치에 커밋·푸시하고 PR 생성(본문: 주제, 근거 영상·조회수, 검증 수치, 스틸 3장 경로, 예약일).
      PR 은 병합하지 않는다. 사용자가 병합하면 다음 날 실행의 3번에서 유튜브 예약 업로드가 된다.
      이미 열린 autopilot PR 이 있으면 그 예약일은 사용 중으로 보고 다음 날짜를 쓴다. 열린 PR 의 영상도 비축 편수에 넣지 않는다.
5. 보고(한국어, 결론 먼저, 80단어 안팎): 오늘 게시 링크(유튜브·인스타), 실패와 원인, 남은 비축 편수, 새로 만든 영상(주제·근거 조회수·예약일·PR 링크),
   병합 대기 중인 PR 이 있으면 "병합해 주세요"를 맨 앞에. 예약일 3일 전까지 병합이 안 되면 그 사실을 강조.
   이 보고가 사용자 알림이다. 문제가 없어도 보낸다.

## 주의
- 인스타 토큰은 시스템 사용자 토큰(만료 없음). 401/190 오류면 사용자에게 재발급 요청.
- 유튜브 refresh token 이 `invalid_grant` 면 사용자에게 재발급 요청(SETUP.md).
- 영상 파일은 저장소에 쌓인다. 게시가 끝난 지 7일 지난 항목의 `video.mp4` 는 지워도 된다(`published.json`·`meta.json` 은 유지).
