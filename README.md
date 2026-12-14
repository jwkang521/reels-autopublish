# reels-autopublish
검수 후에만 게시하는 유튜브 쇼츠·인스타 릴스 업로더. 설정은 SETUP.md.
1. queue/<이름>/ 에 video.mp4 + meta.json (approved:false)
2. 영상 확인 후 meta.json 을 approved:true 로 수정
3. Actions → publish-reel → Run workflow (confirm 칸에 PUBLISH, 비우면 드라이런)
