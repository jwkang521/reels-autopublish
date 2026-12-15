# 랭턴의 개미 v1 재현
python3 physics.py   # 정확 시뮬레이션 15,000스텝, 고속도로 시작 스텝(9977)·주기 104·이동 (-2,2) 검출 → data.json
python3 plan.py      # 프레임별 스텝·카메라(균일 확대+회전) → data.json 갱신
node /mnt/project-files/reels-toolkit/production/cap.mjs video scene.html data.json out/noaudio.mp4 30 0 24 4
python3 audio.py     # 소리: 매 스텝 틱, 음높이=최근 3번 회전(R/L) → 고속도로부터 104스텝 주기 멜로디
bash /mnt/project-files/reels-toolkit/production/finish.sh out/noaudio.mp4 out/audio.wav langtons_ant_highway_v1.mp4 4
