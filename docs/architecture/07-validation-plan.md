# Pre-freeze validation plan

**Pending implementation authorization. No trial results yet.** The aim is to decide whether to freeze [03](03-contracts.md) and the numeric limits in [04](04-v0.1-plan.md). Keep this a single shared exercise before parallel worktrees. Use one wall and one camera. The full building remains the integration milestone.

## Setup and ownership

Integration records the reviewed base commit, platform, interpreter, lock digest, wheel sources, native libraries, validator and Blender build. Provision CPython 3.12 separately from Blender. Verify imports in that environment, then repeat offline from provisioned dependencies. Use only extras needed by actual queries. Record feature and licensing decisions in 05. Use a reviewed fixture with a separate trial ID and policy. It must never advance the reference release pointer.

WP01 provides expected values independently. WP02 and WP04 construct the wall through the proposed kernel and placement conventions. WP05 measures, exports, validates and reloads it. WP06 imports that exact GLB into Blender. WP07 and integration check artifact handoffs and diagnostics. A trial-only wall may use a minimal semantic tree and manifest. Full perimeter and three-band checks belong to integration.

## Fixed inputs and independent predictions

- Use a south wall spanning x=[0,12], y=[0,0.25], z=[0,3] m. Cut a threshold door centred at x=6, width 1.2, height 2.1 and a window centred at x=2, width and height 1.2, sill 0.9. Gross volume 9 m³, removed volumes 0.63 and 0.36 m³, remaining volume 8.01 m³. Require one connected watertight solid with positive signed volume.
- At z=0.45 the missing x interval is [5.4,6.6]. At z=1.5 also remove [1.4,2.6]. At z=2.55 require a full wall. Measure both faces and depth by triangle sections independent of the builder. Check the threshold at z=0 separately. Repeat rotated 30° around Z and recover the same intervals in local coordinates.
- Start with cutter extension 0.0001 m beyond both faces and below the door. Compare zero, 0.00001 and 0.001 m extensions. Record kernel status, intermediate precision, measured volumes, topology and maximum residual for each. Use the smallest reliable positive margin with headroom across both runs. Reject any setting that removes adjacent material. Treat an empty intersection as a successful measurement only when the kernel reports success.
- Test two unit cubes with gaps of 0.0009 and 0.0011 m. Expect contact only for the first. With a 1 m² shared face, try overlaps of 0, 0.0000005 and 0.000002 m. Only the last exceeds the proposed volume limit. Also measure a nominal shared 12 × 8 m interface at z=8.8 to expose coordinate rounding. Record failures separately from measured zero.
- Bake the prescribed axis transform. Validate the GLB with zero errors, explain warnings, check the sidecar and inverse-transform all triangles. Compare surface deviation ≤1 mm and wall volume within 0.001 m³. Confirm a split seam preserves the surface. Reject a mirrored window, invalid primitive reference or changed interior triangle even with unchanged bounds.
- Render the unrotated wall at (6,−22,1.5) targeting (6,0,1.5), up +Z, horizontal span 20 m, 1024 × 768. Start with Cycles CPU, 32 samples, seed 0, adaptive sampling and denoising disabled, Standard colour transform, exposure 0, gamma 1, opaque neutral world and fixed area light. Record light pose, size, power, world intensity, material and all colour settings before the first comparison. Continuous pixel coordinates from the upper left predict door centre (512,407.04) and window centre (307.2,384). Check detected aperture boundaries against the expected rectangles within 2 px, opaque wall beside each hole and clear background through each centre. A repeat must meet the per-view RGB limit.
- Inject a filled window with unchanged metadata. Require a failed aperture check identifying its ID before export. Also exercise bad archive counts, missing buffers, missing Blender and timeout. Reject oversized declared inputs before allocation. Record actual artifact sizes, exit codes and diagnostics. Confirm no failed trial becomes eligible for publication.

## Decision record to complete after execution

Run twice from clean directories. Retain both input digests, per-case expected and observed values, worst residuals, settings, elapsed time, peak memory, validator output, PNGs and failure reports. Use the following sign-off table in the trial report.

| Owner | Evidence required before freeze |
|---|---|
| WP01 and integration | Reviewed schemas, examples and negative cases agree with real outputs. Imports and offline replay succeed. |
| WP02 and WP04 | Selected margin and numeric representation work across both orientations. Contact and overlap classifications match predictions. |
| WP05 | Independent sections, volumes, corruption detection, size limits and reload checks pass. |
| WP06 and WP07 | Correct asymmetric image, repeatability, digest handoff and structured failures demonstrated. |

Freeze only when all rows pass and the integration owner records exact versions, limits and rationale. If a tolerance fails, identify the failing representation or operation, document the effect on false acceptance and rejection, review any contract change and rerun affected cases before branching. Do not silently relax thresholds or change expected geometry.
