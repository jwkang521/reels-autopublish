# 카드 52! v1 재현
`python3 physics.py` → data.json → `python3 audio.py` → `node cap.mjs video scene.html data.json noaudio.mp4 30 0 25 4` → `bash finish.sh noaudio.mp4 audio.wav out.mp4 5` (common.js·cap.mjs·audio_lib.py·finish.sh는 tools/production 또는 이 폴더)
검증: 52! 정수곱 = math.factorial(52), lgamma 교차, 68자리. 인류 1,170억 명(PRB 2022) × 4.3508e17초(137.87억 년) = 5.09e28회. 본 비율 ≤ 6.3e-40 (6.3e-38%). 두 번 겹칠 확률 1−exp(−k²/2N) = 1.6e-11 = 1/622억.
