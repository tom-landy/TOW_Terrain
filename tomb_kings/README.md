# Tomb Kings sand unit

30 separate 25 mm bases (6 wide, 5 deep) that rank up into rolling dunes, and a
75 x 50 mm unit filler that drops into the same dunes in place of 6 models.

![bases](preview/bases.jpg)
![with filler](preview/bases_with_filler.jpg)

## Files

- `stl/filler_75x50_fallen_king.stl`: the filler. Goes in ranks 2-3, files 2-4.
- `stl/plate_24_bases_around_filler.stl`: every base the filler does not cover.
- `stl/plate_6_bases_under_filler.stl`: the other 6, for running the unit without it.
- `stl/bases/`: the same 30 bases one by one.

File 1 is on the left when you look at the unit's front. Each underside is
engraved rank-file (`2-5`) with an arrow to the front, and has a recess for a
5 x 2 mm magnet.

## Printing (0.4 mm nozzle, no supports)

- Bases: print standing on edge, as exported. Laid flat, shallow dunes come out
  as contour-map steps. Use 0.16 mm layers and a 4 mm brim.
- Filler: print upright, 0.12 mm layers or adaptive layer height.
- Print two neighbours first and check the fit. If they bind, raise `GAP` in
  `make_bases.py`.

## Changing it

`pip install numpy scipy trimesh manifold3d scikit-image networkx`, edit the
constants at the top of `sand.py` (dune height, ripple depth, tilt) or
`make_bases.py` (clearance, magnet size), then:

    python3 make_bases.py && python3 make_filler.py && python3 check.py

The dunes wrap at 6 x 5, so a second set continues the first on any side.
