#!/usr/bin/env bash
# 최종 인코딩: 무음 영상 + 오디오 → 업로드용 MP4 (1080x1920, H.264 high, AAC, faststart)
# 사용: bash finish.sh video_noaudio.mp4 audio.wav final.mp4 [grain=5]
set -euo pipefail
V=$1; A=$2; O=$3; G=${4:-5}
VF="noise=alls=${G}:allf=t"; [ "$G" = "0" ] && VF="null"
ffmpeg -y -loglevel error -i "$V" -i "$A" -vf "$VF" -c:v libx264 -profile:v high -b:v 12M -maxrate 16M -bufsize 24M -tune grain \
  -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$O"
# 검사: 해상도·길이·용량. 릴스/쇼츠 기준 9:16, 15~30초 권장(쇼츠는 3분 이하), 파일 300MB 이하 권장
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=nw=1 "$O"
# 루프 이음매 확인용: 첫 프레임과 마지막 프레임을 나란히
ffmpeg -y -loglevel error -i "$O" -vf "select='eq(n\,0)',scale=540:-1" -frames:v 1 ${O%.mp4}_first.png
ffmpeg -y -loglevel error -sseof -0.05 -i "$O" -vf "scale=540:-1" -frames:v 1 ${O%.mp4}_last.png
ffmpeg -y -loglevel error -i ${O%.mp4}_first.png -i ${O%.mp4}_last.png -filter_complex hstack "${O%.mp4}_loopcheck.png"
echo "OK → $O (loop check: ${O%.mp4}_loopcheck.png)"
