# 매일 자동 게시 + 비축 보충 운영 절차 (Quiet Proof)

매일 한 번(10:17 KST, 예약 작업) Claude가 이 절차를 그대로 따른다. 사용자 승인(2026-12-15, Jiwon):
"매일 유튜브·인스타 자동 게시, 게시 대기 5편 이하이면 최근 100만 조회 이상 검증 주제로 새 영상 제작, 모두 자동화 후 게시 알림".
이 승인으로 게시 워크플로를 실행하고 운영 설정을 `main` 에 반영해도 된다. 새 영상은 PR로 올려 사용자가 검수·병합한다(2026-12-15). 그 밖의 공개 범위·비용 변경은 사용자에게 먼저 묻는다.

## 이미 자동으로 돌아가는 것 (사람·Claude 불필요)
- 유튜브: 업로드 때 `publishAt`(예약일 00:00Z = 09:00 KST)을 걸어 두면 유튜브가 그 시각 공개.
- 인스타(2026-12-15 사용자 결정: 하루 2편): `instagram-daily` 가 매일 08:00 KST·21:00 KST(지연 감안해 cron 22:45·11:45 UTC)에 인스타 대기열
  (approved + youtube.publishAt 있음 + 인스타 미게시, publishAt 순)의 다음 편을 일반 릴스로 게시하고 첫 댓글을 단 뒤 `published.json` 에 기록.
- 크리스마스 특별 일정(2026-12-16 사용자 결정): 12/24·25만 인스타 하루 3편(08:00 기존, 15:00 기존[cron 05:45 UTC], 21:00 크리스마스 편 고정 = meta.json instagram.pinAt). 유튜브 12/24·25 09:00은 크리스마스 편(secret-santa, santa-speed), 기존 편(prime-spiral, deck-52-factorial)은 18:00 KST로 이동. pinAt 항목은 그 시각 30분 전부터 ig-next 맨 앞. 이 두 날은 '하루 2편 초과 금지'의 예외(3편).
  유튜브는 하루 1편 유지라 인스타가 앞서 나간다. 예약 실행은 최근 5시간 안 게시가 있으면 건너뛴다(중복 방지). GitHub 예약 실행은 빠질 수 있다(12/15 실제로 안 돎).

## Claude가 매일 하는 일
0. 준비: `git clone https://github.com/jwkang521/reels-autopublish && cd reels-autopublish` (이미 있으면 `git pull`).
   게시·조회 API 호출은 `gh api` 로만 한다(컨테이너는 youtube.com·graph.facebook.com 접속 불가, Actions가 대신 실행).
1. 현황: `python3 publish.py stock` → `ig_stock`(인스타 미게시 편수), `ig_low_stock_in_days`, `stock_after_today`(유튜브 예약), `next_free_date`, `needs_youtube_upload`, `needs_production`(ig_stock ≤ 5).
2. 오늘 게시 확인:
   - 인스타: 오늘 08:00 KST 슬롯 게시 여부를 `published.json` 의 `instagram.at`(전날 22:00Z 이후)로 확인. 없으면
     `gh api repos/jwkang521/reels-autopublish/actions/workflows/instagram-daily.yml/runs?per_page=3` 로 실행 결과·로그 확인.
     실행이 없거나 실패했으면 원인을 적고 한 번만 보충: `gh api -X POST .../actions/workflows/instagram-daily.yml/dispatches -f ref=main -f inputs[confirm]=PUBLISH`
     (item 비우면 대기열 다음 편). 어제 21:00 슬롯이 빠졌으면 같은 방법으로 한 편 더(하루 2편 초과 금지).
     첫 댓글 실패(로그 ⚠)면 `publish.yml` 을 `inputs[platform]=comment` 로 보충.
   - 유튜브: `published.json` 의 `youtube.id` 로 링크 `https://youtube.com/shorts/<id>` 를 보고서에 적는다(예약 공개는 유튜브가 처리).
3. 유튜브 미업로드 항목(`needs_youtube_upload`)이 있으면 하나씩:
   `gh api -X POST .../actions/workflows/publish.yml/dispatches -f ref=main -f inputs[item]=<폴더> -f inputs[platform]=youtube -f inputs[confirm]=PUBLISH`
   끝날 때까지 기다린 뒤(runs 조회) `git pull`. `uploadLimitExceeded` 면 다음 날 다시(채널 하루 업로드 한도). 중복 업로드는 publish.py 가 막는다.
4. 새 영상 10편 묶음(2026-12-15 사용자 결정):
   - `low_stock_alert`(인스타 미게시 ≤ 5편)면 보고 맨 앞에 사용자에게 알린다.
   - `needs_production`(2026-12-19부터, 인스타 미게시 ≤ 10편 = 약 5일분)이고 진행 중인 묶음 PR(`claude/autopilot-batch-*`)이 없으면 새 묶음 10편을 시작한다.
     진행 중인 묶음이 있으면 그것을 이어서 채운다(한 번 실행에 가능한 만큼, 남은 편수 보고). 모든 편에 전 구간 영어 자막과 첫 1초 질문 훅 필수.
     구성 필수(2026-12-27 사용자 결정, 이전 규칙 대체): ① 첫 3초는 인지충돌·비주얼훅·호기심갭 중 하나 ② 예상 보기(움직임 위에 한 줄, 화면을 멈추지 않음) ③ 모든 문제가 풀린 것 같은 지점 바로 뒤에 반전 하나(계산으로 검증) ④ 결말은 카타르시스·클리프행어·미러링 중 하나 ⑤ 친구에게 공유하거나 저장할 이유. 하나라도 없으면 PR에 올리지 않는다.
     0초부터 화면 속 사물이 움직이고, 길이는 15~17초. 이전 게시물(계정에 사용자가 직접 올린 글 포함)과 주제가 겹치지 않아야 한다. PR에 올리기 전에 유입·첫 3초·팔로우 기여를 점검해 보고에 적는다(2026-12-26). 사례: `tools/examples/phantom-traffic/`.
   a. 조사: `topic-research` 워크플로 실행(`inputs[queries]` 는 `|` 로 구분, 비우면 기본 목록) → 끝나면 `git pull` 후 `research/latest.json`.
      기준: 최근 12개월 안 게시, 조회수 1,000,000 이상(쇼츠·일반 영상 모두 주제 수요 근거로 인정), 수학·물리·과학 관련, 아동용·게임·음악 영상 제외. 10편을 못 채우면 `inputs[min_views]=500000` 으로 다시(사용자 결정).
      숫자는 이 파일(유튜브가 준 값)만 근거로 쓴다. 우선순위: ① 우리 계정에서 반응이 좋았던 영상(instagram-daily 로그의 "반응 ♥ 💬" 상위, 확인만 하려면 confirm 비우고 실행)과 관련된 주제
      ② 조회수 높은 근거 ③ 검색 수요(같은 주제 근거 영상이 여러 개).
      맞는 주제가 없으면 검색어를 바꿔 최대 2번 더. 그래도 없으면 제작하지 말고 보고서에 "근거 있는 주제 없음"으로 적는다(추측 금지).
   b. 주제 선정: `topics.json` 의 `used` 와 겹치지 않고, 코드로 정확히 계산·검증 가능한 것(시뮬레이션·기하·확률·지수 등).
      시리즈 방향: TRUST YOUR EYES(착시·직관 배신), SCALE SHOCK(기하급수 스케일), IMPOSSIBLE MACHINES(불가능해 보이는 장치).
      남의 영상을 베끼지 않는다: 같은 현상을 우리 방식(계산된 시네마틱 장면)으로 새로 만든다. 근거 영상은 "수요 증거"로만 쓴다.
   c. 제작(`tools/production/`, 사례는 `tools/examples/<주제>/`): numpy로 값 계산 → data.json → `scene_template.html` 기반 Canvas(필요하면 Three.js)
      → `node tools/production/cap.mjs video ...` → `audio_lib.py` 효과음 → `bash tools/production/finish.sh`.
      규격 1080×1920, 30fps, H.264, 15~17초, 첫 1초에 질문(훅), 전 구간 영어 자막, 인스타 UI에 가리지 않게 핵심 글자는 y≈300~1500.
      정확성: 핵심 수치는 독립된 두 번째 계산으로 교차 검증하고 `source/README.md` 에 검증값을 적는다. 카메라는 균일 확대·회전만.
      스틸 3장 이상 뽑아 직접 눈으로 확인(글자 잘림·겹침·오타). 생성형 AI 영상은 쓰지 않는다.
   d. 대기열: `queue/<slug>/video.mp4` + `meta.json`
      (`approved: true`, youtube `privacy: private`, `publishAt: <next_free_date>T00:00:00Z`, `categoryId: 28`, `lang: en`,
      instagram `trial: null`(일반 릴스, 2026-12-15 사용자 결정), 캡션은 "영어 문구 → 빈 줄 → 한글 한 줄 → 빈 줄 → Send this to a friend who'd get it wrong 👀 → 빈 줄 → 영어 해시태그 5개 이하" 형식(2026-12-15 사용자 결정, 유튜브 설명 끝에도 같은 한글 한 줄), `first_comment` 주제별 소통 질문, `research` 에 근거 영상 url·views·published 기록).
      소스는 `tools/examples/<slug>/`, `topics.json` 의 `used` 에 추가. `python3 publish.py check queue/<slug>` 경고 없으면
      브랜치 `claude/autopilot-batch-<날짜>` 에 커밋·푸시하고 PR을 연다(사용자가 검수 후 병합). 병합 전에는 게시하지 않는다.
      PR 본문: 편마다 주제, 근거 영상·조회수, 검증 수치, 스틸 3장 경로, 예약일. PR 은 Claude가 병합하지 않는다.
      열린 묶음 PR 의 예약일은 사용 중으로 보고 다음 날짜를 쓴다. 열린 PR 의 영상은 비축 편수에 넣지 않는다.
      병합되면 다음 실행에서 3번 방식으로 유튜브 예약 업로드(인스타는 대기열에 자동 합류).
5. 병합 대기 PR 이 있으면 보고 맨 앞에 "병합해 주세요"(예약일 3일 전까지 미병합이면 강조).
   보고(한국어, 결론 먼저, 80단어 안팎): 오늘 게시 링크(유튜브 1·인스타 최대 2), 실패와 원인, 인스타 기준 남은 비축 편수(≤5면 맨 앞에 알림), 새로 만든 영상(주제·근거 조회수·예약일·PR).
   이 보고가 사용자 알림이다. 문제가 없어도 보낸다.

## 주의
- 인스타 토큰은 시스템 사용자 토큰(만료 없음). 401/190 오류면 사용자에게 재발급 요청.
- 인스타 게시 직후 첫 댓글 자동(instagram_manage_comments 권한 필요). 2026-12-21 사용자 결정: 고정 문구 대신 편마다 `meta.json` instagram.first_comment 에 주제와 관련된 소통·댓글 유도 질문(답하기 쉬운 선택·예상·경험 질문, 영어 한 줄 + 한글 한 줄, 이모지 1개)을 넣는다. 없으면 예비 문구 "Who got it right? 🙋 정답 맞힌 사람? 🐥". 실패해도 게시는 유지되고 로그에 ⚠. 빠진 항목은 publish.yml platform=comment 로 보충.
- 유튜브 refresh token 이 `invalid_grant` 면 사용자에게 재발급 요청(SETUP.md).
- 영상 파일은 저장소에 쌓인다. 게시가 끝난 지 7일 지난 항목의 `video.mp4` 는 지워도 된다(`published.json`·`meta.json` 은 유지).
