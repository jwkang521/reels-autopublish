# 소수 나선 v1 재현
1. `python3 physics.py` → data.json (10^6까지 소수, 검증값 출력: π(10^6)=78498, 44/2π=7.0028, 710/2π=113.00001, φ(44)=20, φ(710)=280)
2. `python3 audio.py` → audio.wav (audio_lib.py 필요)
3. `node cap.mjs video scene.html data.json noaudio.mp4 30 0 26 4` (약 95초)
4. `bash ../../reels-toolkit/production/finish.sh noaudio.mp4 audio.wav prime_spiral_v1.mp4 5`
좌표: 소수 p → (p·cos p, p·sin p). 카메라는 균일 확대 + 아주 느린 회전만.
