# Install and connect the Zortrax M300 Classic profiles in OrcaSlicer 2.5 (macOS)

## Before you begin

This installer modifies only the **Zortrax native system profile files** in the local OrcaSlicer configuration. It does not install Klipper, MCU firmware or Orange Pi software, does not change `OrcaSlicer.conf`, and does not disable Creality K2 Plus or Inventure.

Use a local Mac Terminal. Do **not** use SSH to the Orange Pi for Orca profile installation. **Save your projects and quit OrcaSlicer completely with Cmd+Q.** Keep a backup of personally tuned Orca profiles.

## 1. Get the repository

For an existing checkout at the expected path:

```bash
git -C "$HOME/Zortrax-m300-Orca-Slicer" pull --ff-only origin main
```

If the repository is not yet present, clone it once:

```bash
git clone https://github.com/MarcinKowalik-AGH/Zortrax-m300-Orca-Slicer.git "$HOME/Zortrax-m300-Orca-Slicer"
```

A failed pull because of local modifications is a conflict to review, **not** a reason to run `git reset --hard`. The host-side `Zortrax-m300-Klipper` repository is completely separate.

## 2. Install the native R7 profiles

```bash
python3 "$HOME/Zortrax-m300-Orca-Slicer/install.py" --apply
```

The installer validates the target environment and creates a reversible backup. It does **not** rewrite `OrcaSlicer.conf` or activate printer subscriptions behind the user's back. The optional `--archive-offline --apply` mode must not be used until the new profiles have been tested in Orca.

## R7.11 Generic PLA and raft

This release changes **Generic PLA first-layer targets to 220°C nozzle / 65°C bed** for all four nozzle variants. Normal-layer targets remain 210°C / 60°C. Use the exact **system** filament profile after updating and restart OrcaSlicer to discard cached preset data.

The existing 2-layer raft is intentionally preserved. To reduce bonding between the raft and the model, open **Process → Support → Raft → Contact Z distance**, save a **user copy** of the process, and follow the [raft guide](RAFT_SETUP_M300.md). The stock 0.4mm Standard process has a 0.15mm stored gap; this is not a guarantee of easy detachment.

## Automatic Zortrax M300 bed appearance

**R7.9 fixes the exterior Allen bolts** (16 around the full 360 mm sheet, at approximately 6 mm from each edge, with recessed hex sockets) and an installer issue: repeating `install.py --apply` on identical files now leaves the generated `system/Zortrax.opc` cache intact instead of creating a pointless backup. Expect a `Profile revision: R7.11` line and positive `Files to write` counts on the first update; a second identical run should report **0 files to write and 0 items to archive**.

**Important:** the requested **15% darker exclusion region** appears in the full-size SVG *reference diagram only*. The standard Orca 2.5 renderer gives external STL surfaces a hardcoded dark gray color, which the profile cannot override. The 300 × 305 mm safe printing polygon is left untouched. A true per-printer tint would require modifying OrcaSlicer's source application, not simply the preset.

**R7.8 visual update**: the locally generated STL now depicts a **3 mm-thick plate**, with full central backing and a rear socket approximately 148 mm from the left edge (about 8.5 mm plastic width; 12 mm including metal attachment tabs). Five contact ribs, a small latch and approximately 1.6 mm projection behind the 360 mm rear edge reflect the new ruler photographs. Connector dimensions are **approximate**, not measured with callipers; its height is provisional. The functional printable area remains **X 0–300, Y 0–305 mm**.

**R7.7 measured physical bed**: 360 × 360 mm. The perforated field is 332 × 329 mm, inset 14 mm at each X edge, 15 mm at the front and 16 mm at the rear. The four corner pads are 60 × 60 mm and the central gold pad is 50 × 50 mm. Gold pad *locations*, distinct from their measured sizes, are estimated from the screenshot. The source for the real-scale diagram is [here](../docs/Zortrax_M300_360mm_plate_layout.svg); the complete coordinate derivation is [here](M300_BED_GEOMETRY.md).

**Two independent visual assets**, both assigned automatically by `python3 install.py --apply`:
- `bed_custom_texture`: an opaque, perforated **SVG cropped precisely to the 300 × 305 mm print region**. It shows five perforated gold pads and two centre Allen screws with hole-free collars.
- `bed_custom_model`: a generated binary **STL showing the complete physical 360 mm bed at 3 mm sheet thickness**, with perforations on the exposed surround, 16 outer Allen bolts, central backing behind the cropped SVG and the rear connector. The installer uses only Python's standard library via `tools/bed_geometry.py`, writes the STL to `$HOME/Library/Application Support/OrcaSlicer/vendor/Zortrax/model/`, then sets its absolute Mac pathname in all four installed M300 printer variants. No Node.js, CAD software or manual STL loading is needed on the Mac.

**Effective print area** remains X=0…300 mm; the previously too-small Orca Y upper boundary is corrected to **Y=305 mm**. The actual physical metal lies X=−30…330 mm, Y=−30…330 mm; this does **not** authorize nozzle movement beyond the host's known safe limits. Y=315 remains service-only and not a slicer permission. `bed_mesh_max`, Klipper settings, nozzle temperatures, motion constraints, G-code, start/end macros and unrelated machine profiles are untouched.

After `git pull` and the macOS installer, fully close and reopen OrcaSlicer. Select a **system** `Zortrax M300 Classic <diameter> nozzle` variant and inspect **Printer settings → Printable area → Set… → Bed Shape**. The Texture should point at the SVG and Model at the generated STL. The printed part must still be constrained to 300 × 305 mm, while the surrounding non-printable plate is visible outside it. A saved user-cloned printer can override the system preset; check the actual selected profile.

## 3. Enable and select the model

Restart OrcaSlicer 2.5 and open **Printer → Select/Remove printers (system presets)**. Find **Zortrax → Zortrax M300 Classic**, select the nozzle variant matching the physical machine (0.2, 0.3, 0.4 or 0.6 mm), and **leave other manufacturers selected**.

On the Prepare page, verify all three selectors:

| Selector | Example for a stock nozzle |
|---|---|
| Printer | `Zortrax M300 Classic` → `0.4 nozzle` |
| Filament | `Z-PLA @Zortrax M300 0.4` or another compatible 0.4 entry |
| Process | `0.20mm Standard @Zortrax M300 Classic 0.4 nozzle` |

Check your **Build plate** material and exact bed-temperature value in Filament. In the R7.1 native presets, **Z-PLA with a 0.4 mm nozzle requests a 50°C bed** on every listed plate type, based on the user's first-print start (the original R6/R7 source was 30°C). All other Z-PLA nozzle variants retain the original 30°C. This was the **R7.1** behavior, not an OEM-prescribed temperature. **R7.2 now requests 230°C nozzle and 70°C bed for the first layer of Z-PLA, Z-PLA Pro and Generic PLA for every nozzle variant**, while keeping all subsequent-layer settings unchanged. For example, the regular Z-PLA 0.4 mm temperatures remain 210°C/50°C and Generic PLA remains 210°C/60°C. The slicer only requests a target; it does not change host heater limits.

After installing, select the correct filament and **Slice plate** again. Upload the newly generated G-code: updating a preset cannot alter an already-uploaded file. On the first supervised test, verify the start targets and the drop to subsequent-layer temperatures in Fluidd. Do not manually override a host-owned heater while the protected start procedure runs.

### R7.3 increase-only bed temperature adjustment

For Z-SEMIFLEX, Z-GLASS and Z-PETG, the first-layer bed target is now 40°C and later layers 35°C, across all nozzle variants. Higher temperatures for Z-PHA, Generic TPU, Z-FLEX, Z-ASA Pro and Z-ULTRAT Plus have **not** been lowered. No nozzle temperature was changed. Verify the selected filament and re-slice after installation; this is an operator-requested trial, not an OEM setting.

## 4. Add Moonraker / Fluidd as the printer host

From the printer connection icon in Orca, select **Host type: Moonraker**. For an Orange Pi configured with the project's normal ports use:

```text
Host URL: http://<Orange-Pi-LAN-IP>:7125
Device UI: http://<Orange-Pi-LAN-IP>:4480
```

Use your actual LAN address and configured Moonraker/Fluidd ports. Only leave the API key blank on a local setup that does not require one. Test the connection and save the physical printer.

Slice a small object and choose **Send/Upload to printer**, storage **`gcodes`** (never `config`). For the first test choose **Upload**, confirm the file is visible in Fluidd, and **start printing only under supervision**.

## 5. Start/mesh/PA behavior

The native profile delegates startup to the Klipper host:

```gcode
START_PRINT EXTRUDER_TEMP={first_layer_temperature[0]} BED_TEMP=[bed_temperature_initial_layer_single] MESH=AUTO
```

The host performs heating, homing, `m300_pads` mesh loading, purge, and heater ownership. `MESH=AUTO` uses a *previously saved mesh* if available; it does **not** command a new 25-point probing cycle. Relative extrusion `M83` is already enabled, and the machine profile ends with `END_PRINT`.

**Do not put these host-only values into Orca**: `position_min`, `safe_z`, `approach_distance`, `z_contact_clearance`, sensor shutdown limits, UART speed, OLED settings or heater configuration. A previous M300 print-start failure at purge Z=-0.089 was resolved in the *Klipper config of that machine*, not by moving purge or disabling mesh.

## 6. Archive old M300 offline bundles (optional, only after success)

Quit OrcaSlicer again:

```bash
python3 "$HOME/Zortrax-m300-Orca-Slicer/install.py" --archive-offline --apply
```

The installer recognizes the old `offline_M300_Classic_0.3_v1`, `0.4_v1`, `0.6_v1` and `0.8_v1` bundles and archives only those that match its safety rules. Mixed or changed bundles are left alone. It preserves other vendors and independently saved presets, and it can restore from its recorded backup.

**Never run** the historical `repair_macos_r6.py --apply` against this R7 installation: the R6 helper had a different configuration scope and could alter unrelated printer visibility.

## Validation limits

R7 was validated by 138 slicer cases, 14 installer cases and the Orca 2.5 Linux/Xvfb native GUI loader. These software checks do not guarantee physical flow, adhesion, Z clearance, or finished print results. High-temperature entries that exceed host target limits are not usable merely because the slicer can generate G-code.

Consult the [profile guide](PROFILES.md), [full migration crosswalk](ZSUITE_TO_ORCA.md), and [separate host project](https://github.com/MarcinKowalik-AGH/Zortrax-m300-Klipper).

## Current tree and rollback

Use the single root `install.py`; versioned installers and old ZIPs have been retired from this tree. The receipt format is preserved. With Orca closed, run `python3 install.py --restore /full/path/to/backup` to restore a recorded backup; the installer refuses to overwrite later edits. See [current validation](VALIDATION.md).
