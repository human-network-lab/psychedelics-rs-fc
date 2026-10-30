# 010 — H3: seed and target regions are made mutually exclusive (seed precedence)

**Date:** 2026-10-29, before any H3 group-level result was computed.

## Decision

For H3, every voxel belongs to at most one region: target voxels that are
also seed voxels are removed from that seed's targets. The seed keeps all of
its voxels. The split is made on the BOLD grid (3 mm, MNI152NLin2009cAsym,
identical for all 67 subjects), after resampling both atlases to it, so no
measured voxel enters two regions.

- **Primary H3:** targets minus the seed's voxels (`target_set` =
  `harvardoxford-exclusive` in `outputs/seed_fc/`).
- **Sensitivity:** targets as defined in the atlas, overlap included
  (`target_set` = `harvardoxford`).
- **Amygdala seed → amygdala target** is not computable (identical regions,
  r = 1). The amygdala seed is tested against the six remaining targets. This
  is a deviation from the preregistration, which lists amygdala both as a
  seed and as a target.

## Overlap on the BOLD grid (seed voxels inside target / target voxels)

| Seed | ACC | FMC | Frontal pole | MFG |
|---|---|---|---|---|
| mPFC (1303 vox) | 120 / 462 | 38 / 160 | 418 / 2954 | — |
| PCC (784) | 15 / 462 | — | — | — |
| dACC (761) | 105 / 462 | — | — | — |
| DLPFC (1954) | — | — | 14 / 2954 | 348 / 443 |

No overlap for amygdala, caudate, putamen or thalamus seeds with any
cortical target; the target regions do not overlap each other.

Note: the DLPFC seed contains 79% of the Harvard–Oxford MFG target, so for
DLPFC the primary H3 target "MFG" is the remaining 95 voxels (MFG outside
the DLPFC parcels).

## Rationale

The preregistration (§3 H3, §4.2) defines seeds from Schaefer parcels and
targets from the Harvard–Oxford atlas without saying how overlap is
handled. Voxels shared by a seed and a target enter both averaged signals,
so part of the seed–target correlation is the signal correlated with itself
rather than connectivity between regions. Making the regions disjoint
removes that component without changing the list of targets, the atlas or
the outcome measure (mean Fisher-z FC to the targets).

Seed precedence keeps each seed identical across hypotheses (mPFC and PCC
are also the H1b seeds). Building targets from Schaefer parcels instead was
checked and rejected: three Harvard–Oxford targets (FMC, fusiform,
parahippocampal) contain no Schaefer parcel by majority overlap.

Spatial proximity is not removed by this rule: adjacent regions (e.g. mPFC
and frontal pole) still share part of their signal through spatial
autocorrelation. This affects all subjects alike and does not bias the
group comparison.

## Reporting

One sentence in Methods (operationalisation not covered by the
preregistration); the overlap-included version reported as a sensitivity
analysis; the dropped amygdala→amygdala pair reported as a deviation.
