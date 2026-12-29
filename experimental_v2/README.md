# Experimental v2 procedural renderer

This is an alternate procedural interpretation, kept separate from the repository's existing renderer and timeline.

- Reference language: photocopy grain, halftone fields, torn paper, electric blue/red/black, handwritten marker cues and oversized kinetic Russian type.
- Scenes: continuous syringe-to-fracture sneaker impact; spinning clock; pulsing speakers; filling heart meter; mock child-planning form and rattle; crossed-out adult stamp and child cutout.
- Output target: 1920×1080, 30 fps, H.264 + AAC, approximately 12.49 s.

## Run

Install the dependencies and provide the original MP3 as an argument:

```bash
python -m pip install -r requirements.txt
python render.py --audio /path/to/original-track.mp3
```

Requires Python 3, FFmpeg with libx264, Pillow, NumPy and SoundFile. The original audio is not stored in this source folder.
