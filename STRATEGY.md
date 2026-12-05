# Strategy — Draw the Cutest Puppy

## Goal

Win the pairwise cuteness vote: the judge weighs, in order, (1) how cute
the puppy is at first glance, (2) craft — composition, colour and detail,
(3) originality, (4) fit to the theme. Only one submission exists so far
and the board is hidden, so the bar is set by craft quality, not by
copying a leaderboard.

## Design

A single golden puppy portrait, centred and filling the frame, built for
an instant "aww":

- **First glance:** oversized glossy eyes with big white highlights,
  pink blush cheeks, tongue peeking out, floppy brown ears, a tuft of
  forehead fur. The face is the hero — nothing competes with it.
- **Craft:** warm cream-to-peach gradient sky, soft sun, clouds, a pink
  rug, green grass, a red ball and paw prints for a sunny-garden scene;
  2× supersampling for smooth edges; a limited warm palette so the
  puppy pops.
- **Originality:** a hand-drawn cartoon style with floating hearts and a
  wagging tail — cheerful, not a generic stock-puppy look.
- **Fit:** one puppy, drawn entirely with code, exactly the brief.

## Implementation

Pure Python standard library only (the grader sandbox has no Pillow and
no system fonts): a hand-rolled RGB buffer, scanline ellipse/polygon
fills, translucent blush blending, a 2×2 box-average downsample, and a
hand-rolled PNG encoder (struct + zlib + CRC32).

`main.py` writes `/output/entry.png` (900×900, ~24 KB, well under the
1 MiB / 1024×1024 gate). Two runs are byte-identical (verified), and it
runs in a clean stdlib-only venv in ~2 seconds.

## Risks

- Flat-colour cartoon could lose to a more detailed entry on craft — the
  layered background, highlights and small props (ball, prints, hearts)
  are the counterweight.
- The judge is pairwise with a 1–5 margin, so a clear first-glance win
  matters more than polish in the corners.
