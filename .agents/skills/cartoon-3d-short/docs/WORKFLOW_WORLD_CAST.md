# Stage 5 Workflow: 3D World, Props & 2D Cartoon Characters

Load this guide when building `lights.ts`, `shade.ts`, `build.ts`, `paint.ts`, `world.ts`, `toon.ts`, `cast.ts`, and `cardshade.ts` for a new story.

---

## 1. Story-Specific Adaptation Principles
- **Do not reuse the bridge story's layout** for unrelated topics: design new terrain, buildings, props, vehicles, lab apparatus, or landscape features fitting the story's era and geography in `build.ts` and `world.ts`.
- **Keep the rendering architecture intact:** reuse `Batch`, `Strand`, `lam()`, `twoTone()`, `untone()`, `ctex()`, `Pen`, `Pool`, `Actor`, `Fx`, `cardShade()`, and `blobMaterial()`.

## 2. World Construction (`lights.ts`, `shade.ts`, `build.ts`, `paint.ts`, `world.ts`)
- **Lighting (`lights.ts`):**
  - Keep `LIGHTS.day` and `LIGHTS.golden` (or derive story-appropriate time-of-day variants using the same `LightPreset` / `WorldLook` schema).
  - Sun is **camera-relative and frozen per shot** (`shotSun()` in `world.ts`), so every shot has clean key-side modelling without light swimming during camera moves.
  - Use `untone()` (`shade.ts`) on self-lit targets (sky stops, fog color, water palette) so `ToneMappingMode.NEUTRAL` lands on exact sRGB colors.
- **Materials & Shading (`shade.ts`, `build.ts`):**
  - Wrap world `MeshLambertMaterial` / `MeshPhongMaterial` with `twoTone(mat, liftK)`.
  - Avoid near-neutral greys/whites on shadowed architectural faces (violet-blue shade turns neutral greys lilac); warm cream/ochre/sandstone/muted-brick albedos (`STYLES` in `build.ts`) stay clean in shade.
  - Keep painted seams dark and crisp (~4–5% of pitch so mipmaps preserve them).
  - Use unlit `MeshBasicMaterial` on painted signs (`world.ts`) so text/pictograms stay readable under side light.
- **Geometry & Sight-Lines (`build.ts`, `world.ts`):**
  - Merge static scenery by material using `Batch`.
  - Use `sightLines()` -> `inTheWay()` to automatically cull buildings/trees/props that intersect any camera sight-line.
  - Replace faceted low-poly vegetation (`VEG` in `build.ts`) with smooth-normal clustered spheres (`lobeGeo`, `hedgeGeo`) so `InkPass` draws clean silhouettes instead of facet creases.
  - Optional CC0 `.glb` props go in `assets/` / `public/<project>/kenney/` and load via `loadKit()` (gracefully skipping absent files).

## 3. Character Construction (`toon.ts`, `cast.ts`, `cardshade.ts`)
- **Canvas2D API (`toon.ts`):**
  - `600x1000` design canvas, soles anchored at `y = 975`.
  - Bean head via `headBlob()` + `blobPts()`: `H/W ~0.94`, `nTop 1.75`, `nBot 2.3`, `egg -0.12`, subtle side asymmetry and seeded tilt.
  - Plum ink `#241726` (`INK`), variable-width `inkRing()` weighted away from the light (`thickAngle(light)`).
  - Faces: 14 expressions (`FACE`), deadpan lidded/dot/happy/shock/spiral eyes, **no blush, no eye catchlights**.
  - Bodies: `adult` (`3.5` head heights, legs `1.4 HH`), `stout`, `kid` (`BUILD`), single-stroke limbs (`5.2-5.8 u`) with ink-dot hands, `bodyFront()` and `bodySide()` (2-bone IK + cycloid swing foot).
  - Add new story-specific `Outfit` definitions, hats, held `Prop`s, and `fx*` 2D effect cards (`fxBurst`, `fxNote`, `fxStars`, `fxCreak`, `fxSplash`, `fxRing`, `fxPuff`) inside `toon.ts`.
- **Billboard Pool & Shading (`cast.ts`, `cardshade.ts`):**
  - `Pool` caches canvases keyed by quantized drawing options and distance `tier(d)` (`1800x3000`, `1080x1800`, `480x800`, `240x400`).
  - `Actor` uses `cardShade()` (no emissive map; `CHAR` uniforms tint to scene light, keep `charShade` floor in cast shadows, add directional side gradient, and render golden inner rim on skin/torso only).
  - All `Actor`, `Fx`, sky, clouds, and smoke must remain on layer `NOINK` (`noInkFallback(world.root)` enforces this every frame).
  - Place `blob()` contact shadows (`fxContact` + day `fxShadow` tail) under every standing/walking character so nobody floats.
  - Hide expression swaps inside 4-frame blinks (`LID = [0.5, 1, 1, 0.5]`) timed `LEAD = 2 / FPS` before the spoken word.

## 4. Detailed Quantitative References
When tuning a specific subsystem, read only the relevant report in `references/reports/`:
- Characters & poses: `references/reports/characters.md`
- Lighting & two-tone shadows: `references/reports/lighting.md`
- Painted textures & texel density: `references/reports/textures.md`
- Ink outlines: `references/reports/outlines.md`
- Depth of field, fog & bloom: `references/reports/depth.md`
- Color grade: `references/reports/grade.md`
- Camera motion & walk cycles: `references/reports/motion.md`

