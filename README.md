# Montage / Motion Design

A 12.49-second, 16:9 kinetic lyric-video project for the supplied audio fragment. The render is built frame-by-frame with Python, Pillow and OpenCV, then encoded with FFmpeg. Motion includes a floor-level syringe shot, sneaker impact and shatter fragments, rotating clock/timer, bass-reactive speaker rings, pulsing heart, ultrasound sweep, baby/pacifier cut-ins, kinetic lyric typography, camera push/pull and impact shake.

## Run locally

Requirements: Python 3.10+ and FFmpeg on PATH.

```bash
python -m pip install -r requirements.txt
python render.py
```

The MP4 is written to `output/motion_clip_syringe_lyrics.mp4`.

## Media assets

The self-contained project ZIP includes the original audio and generated image assets under `assets/`. The GitHub repository keeps the renderer and editable timeline lightweight; unpack the ZIP over the repository to add the media assets.

## Timeline

| Time | Lyric | Main motion |
|---|---|---|
| 00:00–00:01.93 | Случайно наступил на шприц (fuck) | Syringe on floor, sneaker entry, pressure hit, crack and flying fragments |
| 00:01.93–00:04.02 | Это было недолго (это не долго) | Broken-syringe plate, spinning clock and timer ticks |
| 00:04.02–00:06.05 | И мой звучок ебашит по колонкам | Speaker close-up, bass-reactive concentric rings and moving bars |
| 00:06.05–00:08.42 | Скажи, насколько сильно ты меня любишь (насколько) | Couple collage, expanding heart, message bubble and rotating arcs |
| 00:08.42–00:10.36 | Настолько, что хочешь ребёнка (ребёнка) | Ultrasound scan, pulse marker, baby/pacifier cut-in |
| 00:10.36–00:12.49 | Блять, да я сам ещё ребёнок (а) | Youth portrait, baby inset, bouncing crown and punchline typography |

Word-hit timestamps in `render.py` are editable estimates based on the provided lyric order and audio envelope.
