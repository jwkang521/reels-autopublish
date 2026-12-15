# 루로 삼각형 드릴 v1 재현
1. `python3 physics.py` → data.json (정폭·4면 접촉·중심 궤적 3루프·쓸린 넓이 0.98770 검증 출력)
2. `node cap.mjs video scene.html data.json raw.mp4 30 0 24 4` (약 2분)
3. `python3 audio.py` → audio.wav
4. `bash ../../reels-toolkit/production/finish.sh raw.mp4 audio.wav reuleaux_drill_v1.mp4 5`
