# Dragon curve (paper strip folding) v1 — reproduce
1. `python3 physics.py` → verify.json (physical fold sim n=1..12 equals the on-screen curve; 15 folds = 32,768 segments, 0 repeated edges)
2. `node events.mjs` → events.json (timeline for sound)
3. `python3 -I audio.py` → audio.wav (uses /mnt/project-files/reels-toolkit/production/audio_lib.py)
4. `node cap.mjs video scene.html - noaudio.mp4 30 0 25.5 4` (≈90 s)
5. `bash /mnt/project-files/reels-toolkit/production/finish.sh noaudio.mp4 audio.wav dragon_curve_v1.mp4 4`
Loop: rewind ends 25.05 s, fold 1 restarts at 25.25 s → seamless.
