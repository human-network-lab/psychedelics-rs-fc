# 013 — Cortical seeds and 7-network labels: operationalisation of §4.2

**Date:** implemented 2026-10-29, before the H2 and H3 group results;
recorded here 2026-10-30.

## Current implementation

The preregistration names the regions; the parcels are chosen in code
(`src/psychedelics_rs_fc/seeds.py`, `network.py`):

| Region | Preregistration (§4.2) | Schaefer 200 (17-network) parcels | n |
|---|---|---|---|
| mPFC | DN_A parcels in the region | `DefaultA_PFCm` | 6 |
| PCC | DN_A parcels in the region | `DefaultA_pCunPCC` | 4 |
| dACC | Schaefer salience/ventral attention parcels | `SalVentAttnA_FrMed` | 4 |
| DLPFC | Schaefer CON parcels | `ContA_PFCl`, `ContB_PFCl`, `ContB_PFCld` | 9 |

dACC and DLPFC are the parcels of the named network that lie in the named
anatomical region. The preregistration wording does not mention the region
restriction and also admits other readings (e.g. all SalVentAttnA parcels,
or all control-network parcels in prefrontal cortex).

**7-network labels for H2.** The amendment says "Yeo 7-network Schaefer
labels" (H2) and "7-network labels derived by collapsing" (§4.2). The two
readings assign 31 of 200 parcels to different networks (DMN/CON/SN 46/30/22
vs 43/37/26). Primary: label of the same parcel in the Schaefer 200
7-network atlas; sensitivity: collapsed 17-network names, its own FDR
family. Same conclusions at N=62 and N=67.

## Status: operationalisation not covered by the preregistration — open

Both choices are recorded here as implemented; whether they stay as they
are (and which H2 labeling is called primary) is a PI decision. Either
way, Methods states the parcels and the sensitivity labeling.
