# Data dictionary and parameter definitions

## Coordinate reference systems

- Raw official network geometry: EPSG:2326, Hong Kong 1980 Grid, horizontal x/y in metres and z elevation in metres.
- CSDI points and exported web GeoJSON: EPSG:4326, longitude/latitude in degrees.
- Distance calculations project points to EPSG:2326. The 4 km seed circle only selects possible destination records. It does not define walking reach.

## Official network fields used

| Field | Meaning and handling |
| --- | --- |
| `geometry.paths` | XYZ line vertices. Nodes round x/y to 0.01 m and z to 0.1 m. Separate heights remain separate graph nodes. |
| `Enabled` | Keep code 1. Code 2 means disabled. |
| `Location` | Keep code 1, outdoor. Exclude indoor code 2 and paid code 3. |
| `Direction` | 0 both ways, 1 forward, -1 reverse. Preserve published path direction. |
| `FeatureType` | Mechanical transport excluded: 8, 9, 10, 13, 16, 17, 18, 21. Stairs: 12 and 20. |
| `WheelchairBarrier`, `WheelchairAccess` | Present in the schema but not applied as filters. A qualifying route does not certify wheelchair access. |
| `Gradient` | Available source field, but the model calculates grade from the published XYZ vertices rather than assuming this field's units or precision. |

`data/frozen/network-schema.json` preserves the complete coded domains. The model uses coincident rounded XYZ vertices and does not apply the paper's separate 0.5 m topology repair.

## Facility records

| Field | Meaning |
| --- | --- |
| `geometry.coordinates` | Frozen WGS84 point location, not a park parcel or verified public entrance. |
| `name` | English name. Raw source fields are `NAME_EN` for open space and `Name_en` for fitness equipment. |
| `kind` | `green` for public open space, `gym` for outdoor fitness. |
| `source`, `source_url` | Publisher and CSDI endpoint provenance where provided. |

The frozen web layer contains 64 point records: 24 public-space points and 40 outdoor-fitness points. A record count is not a count of unique verified entrances. A source layer can contain multiple nearby facility records.

## Controlled A4 parameters

| Parameter | Definition / value |
| --- | --- |
| Origin | 114.1347709 E, 22.2855625 N, Hill Court pin. Entrance unverified. |
| Connection | Snap to the nearest enabled outdoor non-mechanical link before applying slope caps. Hold this connection fixed across A4 scenarios. Charge its 7.03 m distance to the budget. |
| Destination connection | Fixed nearest physical eligible link. Estimated connection must be within 40 m and consumes the distance budget. |
| Local grade | `degrees(atan(abs(delta_z) / horizontal_segment_length))`. This samples network vertices, not actual walking strides. |
| Overall net route grade | `degrees(atan(abs(z_destination - z_origin) / cumulative_horizontal_route_length))`. It does not measure accumulated ascent or effort. |
| Overall cap | 30° held constant. All local caps are <=30°, so this ceiling does not drive these controlled differences. |
| Local caps | `atan(0.08)` = 4.57392°, `atan(1/12)` = 4.76364°, then 8°, 15°, 30°. The exploratory 8° is different from the paper's 8% threshold. |
| Budgets | 300 and 600 m per journey, equivalent to 5 and 10 minutes under an assumed constant 1 m/s. |
| Hard-cap route cost | Horizontal segment length in metres. Remove links above the local cap. |
| Least-distance diagnostic | Minimise 3D Euclidean route length. |
| Least-effort diagnostic | Cost is 3D length times 10,000 if the segment is a staircase or has slope >8%, otherwise 3D length. Keep difficult segments available. |

The adapted LE diagnostic omits the paper's 1 m subdivision, topology correction, population apportionment and AAI. It illustrates distance versus difficult-path exposure for the three selected destinations.

## Output fields

| Field | Meaning |
| --- | --- |
| `candidate_count` | Number of facility points meeting the stated model distance, local-grade, net-grade and connection rules. |
| `reachable_network_m` | Total length of reachable branches, not the longest journey distance. |
| `model_minutes_at_1m_s` | Estimated charged route distance / 60. Not field timing. |
| `difficult_3d_m` | 3D length traversed on >8% segments or stairs in the LD/LE diagnostic. |
| `network_inside_percent` | Share of reachable path length enclosed by a candidate buffer area. |
| `unreached_paths_inside_m` | Mapped outdoor non-mechanical path length enclosed by the area but over budget, disconnected or excluded by grade. |
| `cut_buildings` | Building-way footprint cuts above the 0.1 m² accounting threshold. OSM building relations are not covered. |
| `water_m2` | Overlap outside the supplied coastline-derived land mask, which does not model inland water. |

The browser's concaveman envelope and eligible-link snaps differ from the controlled offline calculations. Screenshot parameters are 800 m equivalent, 80° overall and 8° local. Its 717 m displayed path total is preserved as a screenshot observation and is not relabelled as an A4 controlled-run result.

## v2 GIS outputs

`outputs/a4/reachability.geojson` has one screened-network feature per scenario plus accepted destination-route features. `scenario` identifies local cap and budget; `layer` identifies reached network or candidate route. Geometry is WGS84; distance attributes are horizontal EPSG:2326 metres. Route geometry includes straight centre/destination connectors. `outputs/a4/map-scenarios.json` groups these features with the table metrics.

`outputs/maps/prototype-*.geojson` comes from the frozen public browser engine at 800 m / 80° / 8°. Building `reachable` is a display-envelope selection, not verified entrance access. `render_height` is metres from OSM tags or estimates; the visual base is flat. The map carries both models separately.

Grade sampling uses variable source vertices, rounded X/Y 0.01 m and Z 0.1 m. Prototype envelope densification at ≤5 m is drawing only. Additional subdivisions at 2.5 m and 1.25 m interpolate existing heights without re-rounding. See the explicit machine-readable parameter dictionary.
