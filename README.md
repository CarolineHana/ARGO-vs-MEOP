# ARGO vs MEOP

**Robotic vs. biological ocean sensing in the Gulf of Alaska and northeast Pacific.**

## Research question

We compare robotic and biological sensing, and the different profile dimensions each one samples (vertical and horizontal):

- **Argo floats** drift passively with the currents.
- **Northern elephant seals** carrying CTD tags from the MEOP program follow their own foraging decisions.

The study region is the Gulf of Alaska and the northeast Pacific Ocean, using US floats and US-tagged seals.

How does the sampling differ when the instrument chooses where to go (a seal) versus when the ocean carries it (a float)? We compare how far and how fast each platform moves, how deep and how often it profiles, and what water properties each one records.

![Example tracks: 8 Argo floats vs. 8 elephant seals](docs/images/example_tracks.png)

*Example tracks from the exploratory analysis (`analysis/argo_vs_meop_sampling.py`). The floats (blue) wander slowly inside eddies and gyres. The seals (orange) make long, directed foraging trips out from the California coast and back.*

## Interactive visualisation

**▶ Live page: https://carolinehana.github.io/ARGO-vs-MEOP/**

You can also open **`index.html`** locally. It is a single self-contained file with all the data inlined. An internet connection is only needed for the web font.

The page follows one US core Argo float (**5906239**) and one northern elephant seal (**ct169-593-21**) through 2022. The seal's foraging trip crosses the float's drift area off northern California. Their closest pair of profiles was taken **75 km and 11 hours apart** (8–9 May 2022, about 39°N 127°W), as the seal swam back towards Año Nuevo. The seal also passed within 12 km of a spot the float had profiled earlier in the year.

The page opens on a short, semi-transparent intro (data and method) over the map, with a **Start viewing** button that fades into the visualisation. A **How to use this** panel in the top bar explains Movement, Profiles, Cycle, Closest pair, the T–S diagram and the timelines.

![Intro page](docs/images/ui_intro.png)

### 1 · Movement

![Movement tab](docs/images/ui_movement.png)

- The map starts on 1 January and plays automatically after **Start viewing**. Use the play button or the month timeline to pause or jump to any date. The top bar has a speed control (0.5× to 4×).
- Glowing markers show each platform's position. A solid line marks where it has been and a dotted line shows where it goes next.
- The window icon in the bottom right cycles the views: **Both → Argo → Seal → Side by side**. In the seal view the camera follows the seal.
- Use the +/− buttons to zoom and drag to pan. The basemap shows bathymetry, rivers and borders.

![Side-by-side view](docs/images/ui_movement_split.png)

### 2 · Profiles

![Profiles tab](docs/images/ui_profiles.png)

- Each row shows one platform's sampling cycle, animated:
  - the float sinks to 1000 dbar, drifts for about 9 days, then profiles upward from 2000 dbar;
  - the seal makes several foraging dives, and its tag records on the ascent of a selected dive.
- As the sensor rises, the newest column of the **temperature** and **salinity** section charts fills in, and the profile is drawn onto the **T–S diagram**. Earlier profiles in the T–S diagram are coloured by date.
- Play, pause and restart, plus a **cycle scrub bar**, let you step through the profiling at your own pace.
- The **date timeline** at the bottom picks which profile is shown. White ticks mark Argo profiles and orange ticks mark seal profiles. **Closest pair** jumps to the matched profiles.

## What the comparison shows (2022)

| | Argo float 5906239 | Elephant seal ct169-593-21 |
|---|---|---|
| Profiles in 2022 | 36 (one every 10 days) | 313 (about 3 per day, 16 Feb – 15 May) |
| Distance travelled | ≈ 1,340 km in a year | ≈ 5,740 km in 3 months |
| Profile depth | 0–2000 dbar | 0–≈880 dbar |
| Levels per profile | ≈ 500 (2–4 dbar spacing) | 8–16 (compressed for satellite transfer) |
| Path | passive drift in eddies off northern California (39–41.5°N) | directed foraging trip from Año Nuevo out to 143°W, 47°N and back |

The float gives deep, high-resolution but sparse profiles that stay in one area. The seal gives shallow, coarse but dense profiles spread over a large area, including the coastal upwelling region and the frontal zones.

**Notes on platform selection.** The pair was chosen with `scripts/find_overlap.py` and a wider ranking of every US float against every 2022 seal track (closest profile pair, scored as km + 20 km per day).
- Of the five US-tagged seals with 2022 profiles, three have calibrated (adjusted) temperature *and* salinity in the MEOP-CTD release: ct169-593-21, ct169-595-21 and ct169-594-21 (which never comes within about 270 km of the float). ct169-597-21 has no adjusted values and ct169-598-21 has no salinity.
- Several floats pass closer to ct169-593-21 (for example 5904490, 14 km and 3 hours apart, and 4902314), but their 2022 salinity is flagged bad (QC 4), so they cannot be shown in the salinity section or T–S diagram.
- BGC floats 4903026 and 5906507 sit off Monterey Bay, where the seals pass when they leave Año Nuevo. That overlap only covers the seals' departure, and the early profiles are shallow test profiles.
- 5906239 is a US core float (deployed 2020) with good salinity all year. Seal ct169-595-21 comes closer to it (31 km, 1 day apart), but ct169-593-21 was chosen because its longer trip reaches far into the open North Pacific (143°W, 47°N).

## Repository layout

```
index.html                     interactive visualisation (built)
analysis/
  argo_vs_meop_sampling.py     exploratory notebook (Colab export): movement, coverage,
                               depth and T-S comparison of many floats and seals
scripts/
  config.py                    shared settings (year, float WMO, seal tag, paths)
  fetch_argo.py                1. download the Argo GDAC index and the float's profiles for the chosen year
  find_overlap.py              2. (optional) rank US floats by overlap with the seal track
  prepare_profiles.py          3. grid the float and seal profiles  -> data/viz_data.json
  make_basemap.py              4. Natural Earth bathymetry/rivers/borders -> data/basemap.json
  build_html.py                5. inline the data into web/template.html -> index.html
  export_animations.py         6. (optional) render the float-cycle and seal-dive animations as .mov
web/template.html              page template (HTML/CSS/JS, no build tools)
data/                          processed data used by the page
docs/images/                   README figures
```

## Reproduce

```bash
pip install -r requirements.txt
export MEOP_DIR=/path/to/MEOP-CTD/USA      # unzipped MEOP-CTD USA folder (contains DATA/)
cd scripts
python fetch_argo.py
python find_overlap.py        # optional
python prepare_profiles.py
python make_basemap.py
python build_html.py
python export_animations.py   # optional: exports/float_cycle.mov, exports/seal_dive_cycle.mov
```

`export_animations.py` needs `pip install playwright` (it drives the installed Google Chrome) and `ffmpeg`. It renders each motion panel at 1920×1080 on a black background, one full cycle in 18 s plus a 1.5 s hold, as H.264 QuickTime `.mov`. Add `--prores` for Apple ProRes 422 HQ.

Downloads are cached in `raw/`, which is git-ignored. The raw MEOP-CTD data (about 8 GB) is not stored in this repository. Download it from MEOP (see below) and point `MEOP_DIR` at the `USA` folder.

The exploratory notebook `analysis/argo_vs_meop_sampling.py` was written for Google Colab. It uses `argopy` and `cartopy`, and expects the MEOP-CTD release on Google Drive.

## Data and credits

- **Argo**: Argo float data and metadata from the Global Data Assembly Center (Argo GDAC), SEANOE, https://doi.org/10.17882/42182. Adjusted values with QC flags 1–2 are used.
- **MEOP-CTD**: Marine Mammals Exploring the Oceans Pole to pole, https://www.meop.net, SEANOE, https://doi.org/10.17882/45461. Adjusted values with QC flags 1 or 8 are used.
- **Basemap**: Natural Earth (public domain), plus world-atlas for the 50m coastline.
- The visual style is inspired by [shipmap.org](https://www.shipmap.org/).
