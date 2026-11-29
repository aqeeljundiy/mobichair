# MobiChair

A sit-to-stand wheelchair concept: a saddle rises with the backrest and carries the rider's weight while standing, and a front support leg comes down for stability.

This repository holds two interactive 3D models of it. Both run in a browser with nothing to install.

| Page | What it is |
|---|---|
| `index.html` | The hand-built model: two prototypes and four concept designs (V3 Loop, V4 Monocoque, V5 Arc, V6 Blade), built from simple shapes placed by hand. Good for looking at ideas quickly. |
| `cad.html` | The CAD model: the same designs rebuilt as real solids. Every rigid body is one fused solid, joints are pins through holes, and each build writes an exact clash report. |

## Using the models

- Drag to rotate, scroll to zoom. **W A S D** moves across the floor, **E** and **Q** go up and down, **Shift** is faster.
- Pick a design, then a tier: manual (gas spring), power lift (actuator), or power lift plus drive (hub motors and a joystick).
- **Stand up** plays the lift. The linkage moves by real geometry.
- Add-ons, the swing-away knee support and the flip-up armrests can be switched on and off.

To run locally, serve this folder with any static server, for example:

```
node preview-server.mjs 4475
```

## The CAD source

`cad/` holds the model as code, written with [build123d](https://github.com/gumyr/build123d).

- `common.py`: the linkage numbers, the lanes each moving part runs in, and the helpers.
- `parts.py`: parts shared by every design: links, seat, saddle, lift assembly, armrests, knee gate, wheels, add-ons.
- `designs.py`: the frames, one per design.
- `build.py`: fuses each rigid body into one solid, runs the clash check at sitting, mid-lift and standing, and exports everything.

Rebuild with:

```
uv run --python 3.12 --with build123d python cad/build.py          # all designs
uv run --python 3.12 --with build123d python cad/build.py v3       # one design
```

Output goes to `cadparts/`: the parts each page loads (GLB), a STEP file per design that opens in any CAD program, and `report.json` with the clash results.

## Limits

- Dimensions are a first estimate for an adult about 170 cm tall.
- Strength and safety are not checked. Tube sizes, pivots, the knee-gate catch and the flip-up armrests all need engineering sizing before anything is built.
- The drive tier shows where the parts go. Motor power, range, braking and steering are not worked out.
