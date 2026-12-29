# Research traceability
Reviewed against Li et al., [Building New York City with Agents](../research/2612.07444v1.pdf), especially §§3–4, 6 and appendices A–E. This is an independent design, not the authors' implementation.

| Section | Explicit in paper | CityForge design required |
|---|---|---|
| A.1 | OSM, Mapillary; best panorama per 45-degree sector within distance band; upright crops, aerial scale/direction, web facts, vetting, approximate poses, sampled material colours | UK providers, licences, distance thresholds, camera calibration, LiDAR (our addition), caching and provenance |
| A.2 | Deterministic draft from mapped parts, fill uncovered/raised zones, infer heights from levels; agent revision preserves certain mapped zones and improves consistency | Exact consistency scoring, conflict policy, immutable footprint hashes, vertical datum |
| A.3 | Six levels; Python entry points build_building and run_tests; import, execute, validate, connectivity, tests, export; quality warnings and matched renders; lightweight geometry libraries | Public API signatures, security isolation, tolerances, GLB instead of URDF/OBJ, static openings instead of joints |
| A.4 | Plan before code, declare facts, compile/probe, record errors, bounded turns (100 in API experiments), retain last clean program | CLI stage limits, independent fact authority, atomic snapshots, budgets and retry policy |
| A.5 | Frozen defect list and reference crops, persistent coder, fresh judge each round; reusable repair functions and smoke tests | Independent processes, non-regression policy, explicit verdict schema and rollback |
| A.6 | Python orchestrator; CLI agent owns inner loop, file contracts gate stages; read-only SDK/skills; API alternative with restricted tools | Codex adapter, sandbox implementation, file layout, process lifecycle, usage accounting |
| A.7 | Strong/base paired runs, candidate extraction, parameterised L4/L5 skills, function/form/replay gates, candidate ledger | Promotion review, versioning, held-out UK benchmark; no automatic SDK/verifier edits (stricter than paper) |
| A.8 | Deterministic road widths from tags/lanes/class, merged junctions, offset kerbs, markings; furniture from map and imagery detections, category generators instanced at mapped locations | UK road profiles, terrain grades, bridges, datum, tile boundaries, collisions |
| E | L3 rhythm, L4 family/placement with shape factories, L5 solids; plan includes observations, families, shapes, appearance, skills, unknowns; critic/coder/judge prompts and examples | Versioned prompts, schemas, approved SDK surface; no articulation or interiors in MVP |

Important distinction: the paper allows evidence-backed massing amendments in builder code. CityForge instead requires a separate grounding revision and reapproval; builder cannot mutate L0–L2. Paper's illustrative skill has defaults despite its promotion rules; enforce explicit dimensional parameters at promotion. The paper's NYC aerial sources do not establish UK coverage or permission. Exact original source code, sandbox configuration and full SDK are not supplied by the paper.

## Limits on transfer

- A.2 accepts revisions resolving more issues than remain. Mapped certainty applies to particular evidence. CityForge needs field-level locks for known outlines with uncertain heights.
- A.3 requires zero-argument entries, a module binding and passing authored tests. CityForge injects a spec, accepts advisory tests and independently measures geometry. Physical contact checks cannot establish working joints. C.2's floor slabs and operable parts are outside v0.1.
- A.4–6 distinguish API turns from CLI task checks. File presence alone cannot prove ordering. Gate future write access on an approved plan. E compares repairs with frozen references. CityForge additionally compares with the last accepted attempt.
- Equation 4 and A.7 require a disposition for every candidate, including helpers and repairs. Check body fallbacks as well as signature defaults. Map-only furniture placement is a narrower choice than A.8. Section 6 leaves shared walls unresolved.
- B.1–2 and D.2 use coarse ground truth, a 0.5 m roof-height grid and common completions. Report coverage and failures across all attempts, evaluate facade fidelity separately and keep UK evaluation sites disjoint from skill development. Count all stages or disclose unknown spend. Main-thread costs in the paper cannot set total operating budgets.
