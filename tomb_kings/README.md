# Tomb Kings desert bases and unit filler

A set of 30 square bases, 25 mm each, for a unit 6 wide and 5 deep. The dunes
carry on from one base to the next. There is also a 75 x 50 mm unit filler that
takes the place of 6 models.

![bases](preview/bases.jpg)
![with filler](preview/bases_with_filler.jpg)

## Files

- `stl/filler_75x50_fallen_king.stl`: the unit filler. It goes in ranks 2-3, files 2-4.
- `stl/plate_24_bases_around_filler.stl`: the bases you need if you use the filler.
- `stl/plate_6_bases_under_filler.stl`: the other 6, if you don't.
- `stl/bases/`: all 30 bases as separate files.

The rank and file numbers are on the bottom of each base (`2-5` is rank 2, file
5), with an arrow pointing to the front of the unit. File 1 is on the left as you
face the unit. The hole is for a 5 x 2 mm magnet.

## Printing (0.4 mm nozzle, no supports)

- Bases: print them on edge, the way they load, at 0.16 mm layers with a 4 mm
  brim. If you print them flat you will see layer lines all over the sand.
- Filler: print it upright at 0.12 mm layers, or use adaptive layers.
- Print two bases that sit next to each other first. If they are too tight, raise
  `GAP` in `make_bases.py`.

## Changing it

`pip install numpy scipy trimesh manifold3d scikit-image networkx`, edit the
constants at the top of `sand.py` (dune height, ripple depth, tilt) or
`make_bases.py` (clearance, magnet size), then:

    python3 make_bases.py && python3 make_filler.py && python3 check.py

The pattern repeats, so you can put a second set next to the first and the dunes
still line up.
