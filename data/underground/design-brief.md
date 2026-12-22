# Physical product brief: exercise access in a hilly neighbourhood

## Design decision

Develop a physical product for older adults who generally walk independently, may use a cane, and have difficulty progressing uphill. Use the GIS to identify candidate slope and access conditions around Western District Elderly Community Centre that could affect a journey to outdoor exercise. The GIS is supporting evidence for the physical product brief.

Working design question: **How could a physical product help older adults stay active when reaching outdoor exercise involves difficult sloped journeys?**

The product mechanism remains open. Compare two physical-product directions: a journey-support product with a walking or pause/rest function, and a compact exercise product usable at or near the centre. Neither is established as the solution by the map or informal observation. The evidence does not yet show whether members avoid exercise, prefer travel support or prefer a nearby activity option.

The author has since begun exploring cushions and mattresses for older adults using an upcycled material. The site study informed the users and context for this studio work. It does not establish that those products improve route access, or that the material provides suitable comfort, durability or hygiene. The current reflection records that distinction in `reflection-note.md`.

## Intended users

- Older adults who generally walk without an escort, sometimes using a cane.
- People with reduced tolerance for ascending slopes, for whom an incline may interrupt progress or prompt assistance.
- Primary scope: ambulatory users. The current brief is not a wheelchair-accessibility claim.

No diagnosis, measured strength, balance ability, visual impairment or membership of a particular centre is inferred from this description.

## What the author has observed

The author reports informal observations of older pedestrians on Hong Kong Island struggling to ascend slopes, sometimes needing assistance and taking much longer than expected to progress over a short section.

This is firsthand, qualitative problem identification. The report does not contain stopwatch measurements, a participant sample, dates, a precise observed street or verified links to the GIS candidate routes. The description of “minutes” versus “seconds” is a recollection, not a measured delay ratio or walking-speed dataset. No systematic field survey covering the candidate destinations is documented.

## What the GIS contributes

The current model identifies a 596.03 m contact with the Western Wholesale Food Market promenade at an exploratory 12° local / 30° net-route cap. The selected outward path has 2.30 m cumulative walking ascent and 5.83 m cumulative descent in the source heights. A separately computed return route has 5.83 m ascent and 2.30 m descent. Neither route uses coded stairs, unpaid passages or lifts in this scenario.

Both directions were routed independently with the same original engine; the return was not assumed to be the reversal of a valid outward route. The model still assumes unverified entrance connectors. Cumulative climb is an environmental indicator derived from variable source samples, not a physiological-effort estimate or surveyed elevation accuracy.

The outward journey generally descends. A product brief about climbing therefore needs to consider the return toward the centre, alongside the outward trip and other candidate uphill routes. The modest cumulative climb and two short steep samples on this selected path do not establish the severity of difficulty experienced by the target group.

The 9.93-minute figure assumes 1 m/s with no pauses. Following the same fixed path at hypothetical speeds of 0.7 and 0.5 m/s gives about 14.19 and 19.87 minutes before pauses. These are illustrations, not measured elder walking speeds, newly optimised routes or new reachable-area calculations. No speed or safe slope is calibrated from the author's informal observation.

## Product questions to evaluate

| Question | Evidence needed before a product claim |
| --- | --- |
| Can it support progress with less intermittent physical assistance? | A documented baseline and a comparison using a prototype; no benefit is currently measured. |
| Can it help someone pause and resume a sloped journey? | Observe where and why pauses occur, then compare an appropriate physical concept. |
| Can it be carried and handled alongside a cane? | Handling, carrying and deployment observations with the intended users. |
| Does it suit the actual walking environment? | Confirm route width, surface, thresholds, crossings and places where the product would be used. |
| Does the proposed mechanism address the observed difficulty? | Distinguish difficulty sustaining uphill walking from steps, closures, uncertain entrances or other barriers. |
| Would a locally usable exercise product better meet members' goals? | Establish desired activities, reasons for travelling, available space and whether members want this alternative. |

Time is one descriptive measure. Independent progress, unwanted assistance, perceived effort, rest behaviour and manageable handling also belong in the evaluation. No load capacity, anti-slip performance, stability, fall reduction or clinical benefit has been tested.

## Decision rule

- If observed difficulty is mainly interrupted uphill progress on an otherwise usable path, compare physical concepts that support walking or pausing there.
- If difficult journeys prevent an activity members want and they would prefer a nearby option, compare compact physical exercise products usable at or near the centre.
- If the limiting condition is a staircase, closed entrance or missing public connection, record that access barrier explicitly. A walking-support product cannot be assumed to resolve it.
- If a conclusion depends on a short uncertain height sample, verify that condition before using it to select the product mechanism or claim an environmental need at that location.

The project author currently owns the design proposal. A centre staff reviewer or member representative has not been confirmed. No endorsement or centre sign-off is claimed.

## Object Card wording ready for the slides

**Intended users:** Older adults who walk independently, sometimes with a cane, but struggle on slopes.

**Physical product brief:** Compare journey-support and locally usable exercise products in response to difficult access to outdoor exercise.

**Evidence:** The author has informally observed older pedestrians needing assistance on Hong Kong Island slopes. GIS identifies candidate route conditions; neither route difficulty for these users nor product effectiveness has been measured.

**Next design action:** Check the actual approach and return journey, then establish whether members want journey support or a nearby exercise option before selecting a product mechanism.

## Open work

The computational follow-ups now locate the eight-link outgoing frontier of the strict, stair-excluded origin component, test source-height changes, test subdivision in the current engine, inventory coded stairs by route, and overlay the six saved provider routes. The strict zero is fragile: a coherent height adjustment of at most 0.004884 m per vertex on one fixed Rest Garden path changes zero to one at 1:12. This is a reproducible sensitivity witness, not an estimate of source accuracy or a safe slope. The Rest Garden first appears at approximately 5.31° in the unperturbed stair-excluded graph.

The current branch-length calculation also merges overlapping origin-edge intervals. This repairs duplicate counting while leaving the selected 596 m promenade route unchanged. Denser linear subdivisions preserve the repaired path totals and route times without adding observed heights.

Entrance, lift, equipment and route-condition verification, participant walking times and physical product evaluation remain undocumented. See `technical-checks.md` for completed computational tests and exact remaining field questions. The author’s Reflection Note is now included separately from these technical results.

Evidence source: the author's clarification in this conversation; model script `data/underground/product_context.mjs`; outputs `output/a4/underground-rerun/product-context.json`. Product concepts and evaluation questions are proposed design hypotheses.
