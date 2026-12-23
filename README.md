# Clint montage (v2)
36.3 s MLBB montage, 60 fps, cut to a 90 BPM track (beat = 2/3 s, drop at beat 16 = 10.67 s).

`bash _work/render_all.sh` renders both formats into `final/` (1440x2560 and 2560x1440). It is resumable.

- `_work/render_cloud.py`: the edit. `S` lists every segment (clip, start beat, length, kill time, camera points, transition, text). `python3 render_cloud.py v|h stills OUT.jpg BEAT...` makes preview stills (run it inside `_work`).
- `_work/clips/`: ungraded 60 fps highlight clips cut from the recording. `_work/text/`: pre-drawn text (font is Windows-only; new text needs a new image).
- `_work/mix2.wav`: finished audio mix. `mix2.py` made it and needs the full recording, which is not in this repo.
