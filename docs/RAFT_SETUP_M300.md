# Raft that separates from the printed part — Zortrax M300 Classic

This guide applies to the **single-extruder M300 Classic** with a perforated
360 × 360 mm physical platform, **300 × 305 mm printable area**, and OrcaSlicer
2.5 process presets. A raft can adhere firmly to the perforated plate while
its **upper face** still separates from the printed model. Those are two
different interfaces; tune them separately.

## Existing values (0.4 mm nozzle, 0.20mm Standard process)

| OrcaSlicer setting | Current stored value | Action |
|---|---:|---|
| Process → Support → Raft → Layers (`raft_layers`) | **2** | Keep |
| Process → Support → Raft → Contact Z distance (`raft_contact_distance`) | **0.15 mm** | Adjust for detachability |
| Raft expansion (`raft_expansion`) | **1.5 mm** | Keep |
| Raft first layer density (`raft_first_layer_density`) | **60%** | Keep until bed adhesion is verified |
| Raft first layer expansion (`raft_first_layer_expansion`) | **4 mm** | Keep |
| Support top Z distance (`support_top_z_distance`) | **0.20 mm** | **Do not change to 0**: zero can suppress the gap |
| Independent support layer height (`independent_support_layer_height`) | **0** | Keep for the initial trial |

Other nozzle/layer process presets have different starting raft-contact
distances (0.06, 0.08, 0.10, 0.12 and 0.15 mm). **Do not copy a 0.4 mm / 0.20 mm
layer test value blindly to thinner processes.**

## Suggested tuning on 0.20mm Standard with a 0.4 mm nozzle

1. Choose **Generic PLA**, **0.20mm Standard**, and enable **Advanced** settings.
2. In **Process → Support → Raft**, keep **2 layers**. Use **Save As** to create a
   local user process, for example `0.20mm Standard - raft detachable`. The
   shipped standard process should remain available for comparison.
3. Change **Contact Z distance** from **0.15 mm** to **0.20 mm** for the first test.
   Slice the same small model and inspect the sliced Preview. This conservative
   increment may be rounded to the same actual gap because Orca can snap
   raft-contact distances to layer-height multiples.
4. If the raft is still fused to the model after cooling, test a somewhat
   larger gap (for example **0.30 mm**) in another user copy, **but first inspect
   the preview**: at 0.20 mm layer height, snapping can make the effective gap
   larger than the typed value. A larger gap can make the bottom surface rough
   or leave it insufficiently supported. Reverse the change if it does.
5. Let the plate and part **cool fully**, then gently flex/peel the raft from
   the model. Do not use the printer's hot perforated surface as a lever.

If the raft does not adhere to the **build plate**, that is a different fault:
review bed cleanliness, actual nozzle Z-offset, first-layer speed and
raft-first-layer settings. **Do not shrink the model-to-raft gap merely to
improve raft-to-metal adhesion.**

## Generic PLA temperatures from R7.11

The first deposited raft layer now requests **220°C nozzle / 65°C bed** for
all four Generic PLA filament variants. Subsequent layers still request
**210°C / 60°C**. A raft means the slicer's *first deposited layer* is the
raft's first layer, **not the first layer of the printed model**. Verify the
resulting sliced G-code and behavior when the model begins.

No default Process/raft values were changed by R7.11. The recommended
detachment gap is a **physical test starting point**, not a Zortrax OEM value.

Sources:
- [OrcaSlicer GitHub Wiki — raft layers and contact Z distance](https://github.com/OrcaSlicer/OrcaSlicer/wiki/support_settings_raft)
- [Current native process presets](../profiles/Zortrax/process/)
- [Project temperature and profile changes](../CHANGELOG.md)
