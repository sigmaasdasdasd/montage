# Montage Motion v2 · reference-style lyric edit

The final 12.46-second edit follows the user's uploaded visual reference: black halftone grid, electric-blue fields, torn white paper strips, red accents, condensed typography, chrome details and photographic cutouts.

**No full-frame AI-generated backgrounds are used.** The collage textures and paper plates are sampled from the original reference video. Objects and photo cards are separate animated layers.

## Final render

- 960×540, 24 fps
- H.264 video + AAC original audio
- Duration: 12.46 seconds
- Final video and complete portable source bundle are supplied separately in the project ZIP.

## Run the portable project

Unpack the complete project bundle so that its `assets/` directory sits beside `render.py`. Then run:

```bash
python -m pip install -r requirements.txt
python render.py
```

FFmpeg must be installed and available on PATH. The render is written to `output/reference_style_motion_v2.mp4`.

## Timeline

| Time | Lyric | Motion |
|---|---|---|
| 00:00–00:01.93 | Случайно наступил на шприц (fuck) | Syringe cutout, moving sneaker photo card, impact flash, fractured parts and red impact rings |
| 00:01.93–00:04.02 | Это было недолго (это не долго) | Rotating clock/photo card, concentric red rings and kinetic paper typography |
| 00:04.02–00:06.05 | И мой звучок ебашит по колонкам | Speaker cutout, audio-reactive pulse, bass rings and frequency bars |
| 00:06.05–00:08.42 | Скажи, насколько сильно ты меня любишь (насколько) | Couple photo card, rotating chrome ring and animated heart |
| 00:08.42–00:10.36 | Настолько, что хочешь ребёнка (ребёнка) | Ultrasound photo card, scanning beam and red annotation rings |
| 00:10.36–00:12.49 | Блять, да я сам ещё ребёнок (а) | Baby photo card, target rings, bouncing crown and final kinetic type |

Word-hit timings are hand-placed from the supplied lyric order and checked against the full audio. They are editorial estimates, not phoneme-level alignment.
