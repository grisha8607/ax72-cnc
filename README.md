# AX72 • Parallel-shaft reducer | Design review R1

[Drawings • PDF](AX72-Review.pdf) · [Assembly • STEP](cad/AX72.step) · [Video • MP4](AX72.mp4) · [Download offline 3D viewer](https://github.com/grisha8607/ax72-cnc/raw/refs/heads/main/AX72.html)

A 2:1 spur gear assembly built around a machining study of a two-piece enclosure. The design question is how to fit two bearing pairs, a continuous seal groove and lateral access into a 208 × 156 × 66 mm enclosure while preserving the bearing floors. The critical section is below the Ø42 lower seat, where only 4 mm of material remains. Inspect this area for distortion after unclamping before committing to the design.

![Internal arrangement](inside.png)

### Review sequence

1. Play AX72.mp4 or download AX72.html and open locally in a WebGL2 browser. Drag to orbit, zoom, separate the parts and inspect individual components. The motion illustrates the speed ratio.
2. Open AX72-Review.pdf (Russian, 10 A3 sheets). Print at actual size for views marked 1:1. Use annotated dimensions and CAD for geometry.
3. Inspect cad/AX72.step and the two separate enclosure STEP files. DXF filenames indicate horizontal section elevations in assembly coordinates. These are sections, not machining paths. Mesh files retain assembly coordinates. AX72.blend contains the presentation scene, frames 1–90.
4. Compare data/features.csv with the model. Dimensions in mm. XY origin at enclosure centre, Z0 underside, joint Z48, top Z66. Shaft centres (-48,0) and (24,0). See route.csv and inspection.csv for proposed setup and inspection plans.

### Evidence and limits

- STEP round trip preserved 10 solids. See data/intersections.csv for 45 pair checks and data/audit.json for 52 cylindrical feature matches and DXF entity counts.
- Module 2, 20° nominal pressure angle, 24/48 teeth. Sampled involutes with simplified roots. The 121 positions in data/roll.csv span one input tooth pitch. Zero sampled overlap does not demonstrate contact under load, backlash compliance or fatigue life.
- data/XY-study.dxf and coverage.json study a single pocket layer with a Ø12 flat cutter footprint. No approach, retract, holder, clamps, cutting parameters or machine travel are simulated.
- Concept only. Bearing envelopes, shafts and pins illustrate packaging. Threads, plugs, fasteners, seal and axial retention are incomplete or omitted. Validate loads, lubrication, fits, surface finish, tolerances, material and workholding separately. No machine program or manufacturing release.

### Rebuild on Linux

Use a fresh copy. The scripts overwrite generated files. Python with DejaVu Sans installed, Blender 4.3 and Node.js for viewer changes. Dimensions and annotations are specific to R1. Recheck them when modifying geometry.

```sh
python -m pip install -r requirements.txt
python build.py
python cam.py
python audit.py
blender -b -t 6 -Y -P render.py
python drawings.py
npm install --no-save three@0.177.0 esbuild@0.28.2
npx esbuild view.js --bundle --minify --outfile=compiled.js
python makeview.py
```

See THREE-LICENSE.txt for the bundled viewer dependency.

---

**Grigor Apinyan** · Available for remote work and freelance projects  
[apinyangrigor@gmail.com](mailto:apinyangrigor@gmail.com) · [LinkedIn](https://www.linkedin.com/in/grigor-apinyan-967949444/)
