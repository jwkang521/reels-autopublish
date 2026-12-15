# Tower of Hanoi v1 재현
python3 physics.py   # 3·5·10개 최적해 생성+합법성 검증, 2^64-1, 연수(365.25일), 우주 나이 13.787e9(Planck 2018) → data.json
node cap.mjs video scene.html data.json noaudio.mp4 30 0 26 4
python3 audio.py
bash ../../reels-toolkit/production/finish.sh noaudio.mp4 audio.wav tower_of_hanoi_v1.mp4 5
