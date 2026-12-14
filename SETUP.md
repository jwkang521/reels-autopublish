# 자동 업로드 설정 안내 (모두 무료)

전체 흐름: **Claude가 영상 제작 → 저장소 `queue/<이름>/`에 영상+meta.json(approved:false) → 사용자가 보고 approved:true로 변경 → GitHub Actions 탭에서 `publish-reel` 실행, confirm 칸에 PUBLISH 입력 → 유튜브(기본 비공개)·인스타(기본 체험용 릴스) 게시.**
confirm 칸을 비우면 드라이런(무엇을 올릴지만 표시)입니다.

필요한 비밀값 5개를 GitHub 저장소 Settings → Secrets and variables → Actions 에 넣습니다.
`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `IG_USER_ID`, `IG_ACCESS_TOKEN` (+ 인스타 URL 방식이면 `MEDIA_TOKEN` 비밀값과 `MEDIA_REPO` 변수)

## A. 유튜브 (약 15분)
1. https://console.cloud.google.com 에서 새 프로젝트 생성 → "API 및 서비스 → 라이브러리"에서 **YouTube Data API v3** 사용 설정.
2. "Google 인증 플랫폼(OAuth 동의 화면)": 사용자 유형 **외부**, 앱 이름 아무거나, 본인 이메일 입력.
   - 게시 상태를 **프로덕션으로 게시**로 바꿉니다. "테스트" 상태로 두면 refresh token이 **7일 후 만료**됩니다(Google 공식 정책). 검증 안 된 앱 경고 화면이 뜨지만 본인만 쓰면 문제없습니다.
3. "클라이언트 만들기": 유형 **웹 애플리케이션**, 승인된 리디렉션 URI에 `https://developers.google.com/oauthplayground` 추가 → 클라이언트 ID/보안 비밀 복사.
4. https://developers.google.com/oauthplayground 접속 → 오른쪽 위 톱니바퀴 → "Use your own OAuth credentials" 체크 후 3번 값 입력.
5. 왼쪽 입력칸에 `https://www.googleapis.com/auth/youtube.upload` 입력 → Authorize APIs → **영상을 올릴 채널의 구글 계정**으로 로그인·허용 → "Exchange authorization code for tokens" → **Refresh token** 복사.
6. 세 값을 `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` 비밀값으로 저장.

참고(공식 문서 확인, 2026-12-13): 기본 할당량은 하루 `videos.insert` 100회, 검수 안 된 프로젝트도 공개/일부공개 업로드 가능. 세로·3분 이하 영상은 자동으로 Shorts로 분류됩니다.

## B. 인스타그램 (약 20분, 페이스북 페이지 불필요)
1. 인스타 앱 → 설정 → 계정 유형 → **프로페셔널(크리에이터)** 계정으로 전환(무료).
2. https://developers.facebook.com → 내 앱 → 앱 만들기 → 사용 사례 **"Instagram에서 메시지 및 콘텐츠 관리"** 선택.
3. 앱 대시보드 → Instagram → **"Instagram 로그인을 통한 API 설정"** → "계정 추가"로 본인 인스타 계정 연결.
   - 앱 역할에서 인스타 계정을 **Instagram 테스터**로 추가했다면, 인스타 앱(웹) 설정 → 앱 및 웹사이트 → 테스터 초대에서 수락.
4. 같은 화면에서 **"토큰 생성"** → 표시되는 액세스 토큰(약 60일 유효)과 인스타 사용자 ID를 `IG_ACCESS_TOKEN`, `IG_USER_ID`로 저장.
   - 권한: `instagram_business_basic`, `instagram_business_content_publish`.
   - 본인 계정만 쓰는 개발 모드에서는 앱 검수 없이 동작하는 것으로 알고 있으나(추론), 첫 드라이런 뒤 비공개 테스트로 확인합니다.
5. 토큰은 60일마다 만료되므로 50일 전후에 `python3 publish.py ig-refresh`(또는 Claude에게 요청)로 갱신해 비밀값 교체.
6. **공개 URL 문제**: 페이스북 페이지 없이 쓰는 Instagram 로그인 방식은 영상을 파일로 직접 올릴 수 없고 공개 URL로만 받습니다(공식 문서). 그래서:
   - GitHub에 **공개 저장소 하나(예: reels-media)**를 만들고, 그 저장소에만 Contents 쓰기 권한이 있는 fine-grained 토큰을 만들어 `MEDIA_TOKEN` 비밀값, 저장소 이름(예: 아이디/reels-media)을 `MEDIA_REPO` 변수로 저장.
   - 워크플로가 게시 직전에 영상을 그곳에 임시로 올리고, 게시 직후 바로 삭제합니다.
   - 대안: 인스타를 페이스북 페이지에 연결하고 "Facebook 로그인" 방식으로 앱을 만들면 파일 직접 업로드 가능(변수 `IG_MODE=resumable`). 설정이 더 복잡해 기본안에서 제외.

## C. 체험용 릴스(Trial Reels)
공식 API의 `trial_params.graduation_strategy` 로 지원됩니다(확인 2026-12-13). meta.json `instagram.trial`:
- `"MANUAL"`(기본): 팔로워가 아닌 사람에게만 먼저 노출, 성과를 보고 앱에서 직접 전체 공개
- `"SS_PERFORMANCE"`: 성과가 좋으면 자동으로 팔로워에게도 공개
- `null`: 일반 릴스로 바로 게시

## D. 한도
- 인스타: 24시간 동안 API 게시 최대 100건(`python3 publish.py ig-limit`로 확인).
- 유튜브: 하루 100회 업로드 호출.
