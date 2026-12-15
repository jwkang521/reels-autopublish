# 네모 바퀴 자동차 파일럿 재현 방법
1. `python3 physics.py` → data.json (수식 검증값 출력: 혹 구간 차축 높이 편차, 혹 호 길이=2)
2. `npm i three@0.170.0` 후 이 폴더에서 `python3 -m http.server 8765`
3. `node cap.mjs stills 0 9.5 16.9` 또는 `node cap.mjs video out/video_noaudio.mp4 30 0 26.0613`
   (Playwright + google-chrome, `--use-angle=swiftshader`로 GPU 없이 WebGL 렌더)
4. `python3 audio.py` → out/audio.wav, FFmpeg로 합치기(그레인 포함):
   ffmpeg -i out/video_noaudio.mp4 -i out/audio.wav -vf noise=alls=5:allf=t -c:v libx264 -b:v 12M -maxrate 16M -bufsize 24M -tune grain -pix_fmt yuv420p -c:a aac -b:a 192k -shortest out.mp4
Meshy 차체 교체: GLB를 이 폴더에 두고 `GLB=car.glb node cap.mjs ...` (scene.html?glb=car.glb). 길이 5.2 단위로 자동 맞춤, 기존 차체 숨김. 바퀴·도로는 수식 그대로 유지.
