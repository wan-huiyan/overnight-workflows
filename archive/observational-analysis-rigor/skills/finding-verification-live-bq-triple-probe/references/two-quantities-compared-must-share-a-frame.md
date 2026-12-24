# Two numbers you compare must be in the same frame — a correction applies to sizes, not just positions

**Read this when** a finding says one quantity is bigger than another and the two were computed by different code.

## Problem

An upstream correction rescales coordinates: `u' = 0.5 + (u − 0.5) / f`, or a
projection, or a unit conversion, or a normalisation. You apply it where the code
obviously needs it — the positions — and then compute something else from the RAW
values without thinking of it as a coordinate at all:

```python
ecc   = abs(centre(box) - 0.5)
shift = abs(ecc / lo - ecc / hi)     # corrected: a fraction of the PICTURE
width = box.x1 - box.x0              # NOT corrected: a fraction of the WRAPPER
print(f"{shift * PX:.1f} px", f"{width * PX:.1f} px")   # same label, two frames
```

Both print as "px". The comparison `shift > width` then means nothing, and it will
be **most wrong exactly where the correction matters most**, because that is where
the two frames diverge furthest.

A size is a coordinate difference. **Anything derived from corrected coordinates
inherits the correction — extents, widths, radii, standard errors, distances,
durations, and every margin computed from them.**

## Trigger conditions

- A correction/transform helper takes *points* or *coordinates* and there is a
  second quantity (a width, an extent, an error bar, a tolerance) computed
  straight from the raw source.
- A headline reads "X is bigger than Y" where X and Y come from different code
  paths, and the margin is thin.
- A test guards the claim and passes by a hair — the margin *is* the mismatch.
- Two things are printed with the same unit suffix but assembled in different
  functions.
- The transform is a division/multiplication by a factor: whichever quantity is
  missing the factor is off by exactly that factor, which is often close enough to
  1 to look plausible and far enough to flip a comparison.

## Solution

1. **Convert at the boundary, once.** Put every quantity into the frame you will
   report in as it enters the analysis, not at the print statement. If a raw and a
   corrected version both exist, name them so (`width_raw`, `width_px`) and never
   let the bare name be ambiguous.
2. **Publish the RATIO, not the two absolutes.** `shift / width` cannot hide a
   frame: if one side is missing the factor, the ratio is wrong by that factor and
   its interpretation ("70% of its own width") makes the error visible in a way
   that two near-equal absolutes do not. A ratio also survives a later change to the unit.
3. **State the frame in the output.** One line above the table — "widths are in the
   picture frame, quoted at f = 0.69" — costs nothing and is where a reader catches
   it.
4. **Distrust a thin margin.** A conclusion that turns on two near-equal numbers should
   be re-derived from first principles before it is published, precisely because a
   frame error of a few percent produces exactly that.
5. **Keep the qualitative finding, which usually survives and is usually bigger.**
   The frame error normally distorts a comparison the two arms share, so the
   *contrast between arms* often stands after the fix — and is the stronger claim
   anyway.

## Verification

- Recompute the comparison with BOTH quantities in each candidate frame. If the
  verdict changes between frames, you had a frame bug, not a finding.
- Assert the invariant rather than the value: a guard that says
  `shift_over_width_armA > 4 * shift_over_width_armB` cannot be satisfied by a
  units slip the way `shift_px > width_px` can.
- Grep for every use of the raw source alongside the corrected one; the transform
  is usually applied in one function and skipped in a sibling.

## Notes

- The same shape appears without any geometry: a spend figure converted to one
  currency compared against a threshold in another; a p50 latency in ms against a
  budget in s; an effect in log-space against a tolerance in raw units; a duration
  in business days against a window in calendar days.
- **A test can institutionalise the bug.** If the guard is written against the same
  two mismatched expressions, it will pass forever and read as protection. Assert
  the ratio or the between-arm contrast instead.
- See also: [filtering to stable units](../../observational-analysis-rigor/references/stability-across-a-nuisance-sweep-selects-on-the-outcome.md)
  and [value is not meaning](../../numeric-rederive-confirms-value-not-label-or-cohort/SKILL.md).
