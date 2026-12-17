"""Execute A/B/C against identical frozen data; write measured, inspectable results."""
import datetime
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path

import tempfile
os.environ.setdefault('MPLCONFIGDIR', os.path.join(tempfile.gettempdir(), 'a4-buffer-mpl'))
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from pyproj import Transformer
from shapely import concave_hull, make_valid
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box, mapping, shape
from shapely.ops import polygonize, substring, transform, unary_union

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/buffer_comparison'
OUT.mkdir(parents=True, exist_ok=True)
ORIGIN = (114.1347709, 22.2855625)
BUDGETS = (300, 600, 1200)
LOCAL_GRADE, OVERALL_GRADE, PACE = 15, 30, 1
# With all segment grades <=15°, every route's net elevation grade is <=15°.
# Thus the 30° overall limit is satisfied mathematically, not ignored silently.
assert OVERALL_GRADE >= LOCAL_GRADE, 'This experiment requires overall >= local grade.'
project = Transformer.from_crs(4326, 2326, always_xy=True).transform
unproject = Transformer.from_crs(2326, 4326, always_xy=True).transform
origin = Point(project(*ORIGIN))
extent = transform(project, box(114.110, 22.265, 114.160, 22.300))
street_extent = transform(project, box(114.115, 22.270, 114.155, 22.300))


def node(c):
    # Preserve separate elevations at bridges; do not planar-node the walk graph.
    return (round(c[0], 2), round(c[1], 2), round(c[2], 1))


raw = json.loads((ROOT / 'data/frozen/network.json').read_text())['features']
graph = nx.DiGraph()
reference_lines = []
excluded_links = 0
mechanical = {8, 9, 10, 13, 16, 17, 18, 21}
for feature in raw:
    attrs = feature['attributes']
    if attrs.get('Enabled') != 1 or attrs.get('Location') != 1 or attrs.get('FeatureType') in mechanical:
        excluded_links += 1
        continue
    for path in feature['geometry']['paths']:
        for p, q in zip(path, path[1:]):
            u, v = node(p), node(q)
            length = math.dist(u[:2], v[:2])
            if length < .01:
                continue
            reference_lines.append(LineString([u[:2], v[:2]]))
            grade = math.degrees(math.atan2(abs(v[2] - u[2]), length))
            if grade > LOCAL_GRADE:
                continue
            directions = [(u, v)] if attrs.get('Direction') == 1 else [(v, u)] if attrs.get('Direction') == -1 else [(u, v), (v, u)]
            for start, end in directions:
                graph.add_edge(start, end, weight=length, grade=grade,
                               frontage=attrs.get('FeatureType') not in (2, 4))

# Snap once, split the actual source edge, and debit the straight connection distance.
u, v = min(graph.edges, key=lambda edge: LineString([edge[0][:2], edge[1][:2]]).distance(origin))
line = LineString([u[:2], v[:2]])
fraction = line.project(origin) / line.length
start = tuple(u[i] + fraction * (v[i] - u[i]) for i in range(3))
snap = Point(start[:2])
snap_gap = origin.distance(snap)
for a, b in ((u, v), (v, u)):
    if graph.has_edge(a, b):
        props = dict(graph.edges[a, b])
        graph.remove_edge(a, b)
        for x, y in ((a, start), (start, b)):
            if x != y:
                graph.add_edge(x, y, **{**props, 'weight': math.dist(x[:2], y[:2])})
distances, paths = nx.single_source_dijkstra(graph, start, weight='weight')
max_overall = max(math.degrees(math.atan2(abs(n[2] - start[2]), d)) for n, d in distances.items() if d > 0)
assert max_overall <= OVERALL_GRADE + 1e-8
print(f'Graph: {len(graph)} nodes; {len(distances)} connected; snap allowance {snap_gap:.2f} m', flush=True)

osm = json.loads((ROOT / 'data/frozen/osm.json').read_text())['elements']
buildings, streets, coast = [], [], []
road_types = {'residential', 'tertiary', 'secondary', 'primary', 'unclassified', 'living_street',
              'pedestrian', 'service', 'trunk', 'motorway', 'trunk_link', 'primary_link',
              'secondary_link', 'tertiary_link'}
for feature in osm:
    points = [project(c['lon'], c['lat']) for c in feature.get('geometry', [])]
    tags = feature.get('tags', {})
    if len(points) < 2:
        continue
    line = LineString(points)
    if tags.get('natural') == 'coastline':
        coast.append(line.intersection(extent))
    ground_street = tags.get('bridge', 'no') == 'no' and tags.get('tunnel', 'no') == 'no' and tags.get('layer', '0') == '0'
    if tags.get('highway') in road_types and ground_street:
        streets.append(line.intersection(street_extent))
    if 'building' in tags and len(points) >= 4 and points[0] == points[-1]:
        footprint = make_valid(Polygon(points))
        if not footprint.is_empty:
            buildings.append(footprint)
land_parts = list(polygonize(unary_union([extent.boundary, *coast])))
land = unary_union([p for p in land_parts if p.covers(origin)])
if land.is_empty or land.area > extent.area * .98:
    raise RuntimeError('Coastline did not partition land; refusing to substitute a fake mask.')
blocks = [p for p in polygonize(unary_union(streets))
          if p.area > 150 and land.covers(p.representative_point()) and p.distance(street_extent.boundary) > 1]
footprints = gpd.GeoSeries(buildings, crs=2326)
reference_network = unary_union(reference_lines)
print(f'Context: {len(buildings)} footprints; {len(blocks)} enclosed ground-street cells', flush=True)


def include_edge_buildings(area):
    area = make_valid(area).intersection(land)
    included = set()
    for iteration in range(len(buildings) + 1):
        ids = footprints.sindex.query(area, predicate='intersects')
        partial = [int(i) for i in ids if i not in included and
                   buildings[i].intersection(area).area > .05 and buildings[i].difference(area).area > .05]
        if not partial:
            return make_valid(area)
        included.update(partial)
        area = make_valid(unary_union([area, *(buildings[i] for i in partial)]))
    raise RuntimeError('Building union did not converge.')


def reachable_links(budget):
    remaining = max(0, budget - snap_gap)
    reached, frontage, seen = [], [], set()
    for u, v in graph.edges:
        key = tuple(sorted((u, v)))
        if key in seen:
            continue
        seen.add(key)
        line = LineString([u[:2], v[:2]])
        length = line.length
        if not length:
            continue
        a = max(0, min(length, remaining - distances.get(u, math.inf))) if graph.has_edge(u, v) else 0
        b = max(0, min(length, remaining - distances.get(v, math.inf))) if graph.has_edge(v, u) else 0
        segments = [line] if a + b >= length else ([substring(line, 0, a)] if a > 0 else []) + ([substring(line, length - b, length)] if b > 0 else [])
        reached.extend(segments)
        if graph.edges[u, v]['frontage']:
            frontage.extend(segments)
    return reached, unary_union(reached), unary_union(frontage)


results, features = [], []
reachable_geometries = {}
nodes = list(distances)
for budget in BUDGETS:
    reached, network, frontage = reachable_links(budget)
    reachable_geometries[budget] = network
    remaining = budget - snap_gap
    # A: repair 24-target ordering, apply actual path-distance cutoff and land mask.
    endpoints = []
    for angle in range(0, 360, 15):
        target = (origin.x + 1600 * math.sin(math.radians(angle)), origin.y + 1600 * math.cos(math.radians(angle)))
        target_node = min(nodes, key=lambda n: math.dist(n[:2], target))
        route = LineString([p[:2] for p in paths[target_node]])
        endpoints.append(route.interpolate(min(remaining, route.length)))
    endpoints.sort(key=lambda p: math.atan2(p.y - snap.y, p.x - snap.x))
    area_a = include_edge_buildings(Polygon([(p.x, p.y) for p in endpoints]))
    # B: every reachable segment contributes; no 6 m side corridor is added.
    samples = [line.interpolate(float(d)) for line in reached
               for d in np.linspace(0, line.length, max(2, math.ceil(line.length / 5) + 1))]
    area_b = include_edge_buildings(concave_hull(MultiPoint(samples), ratio=.12, allow_holes=True))
    # C: complete street cells, matched to non-bridge/subway reachable links.
    # 2 m is matching tolerance only, not a polygon buffer around each path.
    selected = [block for block in blocks if block.distance(frontage) < 2]
    area_c = include_edge_buildings(unary_union(selected))
    for method, area in [('A', area_a), ('B', area_b), ('C', area_c)]:
        # 5 cm tolerance is for numerical coverage accounting only; never rendered.
        measure_area = area.buffer(.05)
        reached_inside = network.intersection(measure_area).length
        # GEOS exact line differences can treat interpolated collinear segments as
        # separate because of floating-point rounding. 1 cm is accounting only.
        unsupported = reference_network.intersection(measure_area).difference(network.buffer(.01))
        excluded_inside = unsupported.length
        cuts = sum(b.intersection(area).area > .1 and b.difference(area).area > .1 for b in buildings)
        metrics = {
            'method': method, 'budget_m': budget, 'network_budget_m': round(remaining, 2),
            'area_m2': round(area.area), 'reachable_network_m': round(network.length),
            'network_inside_percent': round(100 * reached_inside / network.length, 1),
            'unreached_paths_inside_m': round(excluded_inside),
            'included_paths_reachable_percent': round(100 * reached_inside / (reached_inside + excluded_inside), 1),
            'water_m2': round(area.difference(land).area, 1), 'cut_buildings': int(cuts),
            'valid': bool(area.is_valid), 'selected_blocks': len(selected) if method == 'C' else None,
        }
        results.append(metrics)
        features.append({'type': 'Feature', 'properties': metrics, 'geometry': mapping(transform(unproject, area))})
        features.append({'type': 'Feature', 'properties': {'method': method + '-outside', 'budget_m': budget},
                         'geometry': mapping(transform(unproject, unsupported))})
        print(json.dumps(metrics), flush=True)
    features.append({'type': 'Feature', 'properties': {'method': 'network', 'budget_m': budget},
                     'geometry': mapping(transform(unproject, network))})

# Validate the shared graph and all nine candidate outputs; report failures honestly.
checks = {
    'all_geometries_valid': all(r['valid'] for r in results),
    'no_water_overlap_above_1m2': all(r['water_m2'] <= 1 for r in results),
    'no_building_cuts_above_0_1m2': all(r['cut_buildings'] == 0 for r in results),
    'reachable_network_monotonic_within_1cm': all(reachable_geometries[a].difference(reachable_geometries[b].buffer(.01)).length < .01 for a, b in zip(BUDGETS, BUDGETS[1:])),
    'local_grade_screen_applied': all(d['grade'] <= LOCAL_GRADE + 1e-8 for _, _, d in graph.edges(data=True)),
    'overall_grade_bound_satisfied': max_overall <= OVERALL_GRADE,
}
view_bounds = unary_union([transform(project, shape(f['geometry'])) for f in features if f['properties']['method'] in ('A', 'B', 'C')]).envelope.buffer(100).envelope
context = []
for kind, geometries in [('building', buildings), ('block', blocks), ('street', streets), ('land', [land])]:
    for geometry in geometries:
        if geometry.intersects(view_bounds):
            display = geometry.intersection(view_bounds) if kind in ('land', 'street') else geometry
            context.append({'type': 'Feature', 'properties': {'kind': kind}, 'geometry': mapping(transform(unproject, display))})
context.append({'type': 'Feature', 'properties': {'kind': 'origin-connection'},
                'geometry': mapping(transform(unproject, LineString([origin, snap])))})
(OUT / 'results.geojson').write_text(json.dumps({'type': 'FeatureCollection', 'features': features}, separators=(',', ':')))
(OUT / 'context.geojson').write_text(json.dumps({'type': 'FeatureCollection', 'features': context}, separators=(',', ':')))
report = {
    'executed_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'settings': {'origin': ORIGIN, 'snap_gap_m': round(snap_gap, 2), 'snap_debited_from_budget': True,
                 'pace_m_s': PACE, 'overall_grade_deg': OVERALL_GRADE, 'local_grade_deg': LOCAL_GRADE,
                 'maximum_observed_net_route_grade_deg': round(max_overall, 3),
                 'scope': 'Enabled outdoor non-mechanical links; steps are screened by grade, not prohibited; no opening-hours or wheelchair-barrier filter.',
                 'network_nodes': len(graph), 'source_links': len(raw), 'connected_nodes': len(distances),
                 'excluded_source_links': excluded_links, 'buildings': len(buildings), 'street_cells': len(blocks),
                 'concave_hull_ratio': .12, 'network_sampling_m': 5, 'block_frontage_tolerance_m': 2,
                 'minimum_street_cell_area_m2': 150, 'node_rounding_xy_m': .01, 'node_rounding_z_m': .1,
                 'line_comparison_tolerance_m': .01, 'polygon_coverage_tolerance_m': .05},
    'checks': checks, 'results': results,
    'sources': {'network': 'https://portal.csdi.gov.hk/server/rest/services/common/landsd_rcd_1637222018065_52265/MapServer/0',
                'osm': 'https://www.openstreetmap.org/copyright', 'snapshot_date': '2026-11-16'},
    'limitations': ['The screenshot does not include slider values; runs use explicit common settings, not an exact replay.',
                    'Origin connection is a 7 m-scale straight snap allowance, not a surveyed entrance path.',
                    'Network graph connects coincident published XYZ vertices; topology is not field verified.',
                    'Street cells come from OSM ground-level road centrelines, not cadastral parcels or verified entrance boundaries.',
                    'OSM snapshot contains closed building ways; building multipolygon relations are not included.',
                    'Land mask resolves the coastline, not inland water or private/access-restricted land.',
                    'Unreached-path measurements are projected 2D length, combining over-budget, disconnected and grade-excluded paths.',
                    'A/B/C filled areas are study envelopes; they do not establish accessibility at every interior point.'],
    'packages': {p: importlib.metadata.version(p) for p in ['geopandas', 'shapely', 'networkx', 'numpy', 'pyproj', 'matplotlib']},
    'files_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT / 'data/frozen').glob('*.json')},
}
(OUT / 'report.json').write_text(json.dumps(report, indent=2))

fig, axes = plt.subplots(1, 3, figsize=(18, 7))
labels = ['A · Repaired 24-route outline', 'B · Outline from all reachable paths', 'C · Complete street blocks']
comparison_bounds = unary_union([transform(project, shape(f['geometry'])) for f in features
                                if f['properties']['method'] in ('A', 'B', 'C', 'network')
                                and f['properties']['budget_m'] == 300]).envelope.buffer(50).bounds
for ax, method, title in zip(axes, 'ABC', labels):
    gpd.GeoSeries([land], crs=2326).plot(ax=ax, color='#f6f5ef')
    footprints.plot(ax=ax, color='#d3d5ce', linewidth=0)
    feature = next(f for f in features if f['properties'].get('method') == method and f['properties']['budget_m'] == 300)
    area = transform(project, shape(feature['geometry']))
    gpd.GeoSeries([area], crs=2326).plot(ax=ax, color='#76bca2', alpha=.5, edgecolor='#13654d', linewidth=1.2)
    gpd.GeoSeries([reachable_geometries[300]], crs=2326).plot(ax=ax, color='#164fbe', linewidth=.9)
    unsupported = transform(project, shape(next(f['geometry'] for f in features if f['properties']['method'] == method + '-outside' and f['properties']['budget_m'] == 300)))
    if not unsupported.is_empty:
        gpd.GeoSeries([unsupported], crs=2326).plot(ax=ax, color='#ae3d5c', linewidth=.8, linestyle='--')
    ax.scatter([origin.x], [origin.y], color='#d55232', edgecolor='white', s=55, zorder=10)
    ax.set_xlim(comparison_bounds[0], comparison_bounds[2])
    ax.set_ylim(comparison_bounds[1], comparison_bounds[3])
    ax.set_facecolor('#c8def1')
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title(title)
    metrics = feature['properties']
    ax.text(.02, .02, f"{metrics['network_inside_percent']}% path coverage | {metrics['unreached_paths_inside_m']} m unreached paths inside", transform=ax.transAxes, fontsize=10, bbox={'facecolor': 'white', 'alpha': .9, 'edgecolor': 'none'})
fig.suptitle('300 m walking budget · blue: reachable paths · dashed rose: unreached paths included by fill', fontsize=14)
fig.text(.5, .03, 'Lands Department 3D Pedestrian Network; © OpenStreetMap contributors. Same 15° local / 30° overall limits. Study envelopes, not verified entrances.', ha='center', fontsize=10)
fig.savefig(OUT / 'comparison.png', dpi=160, bbox_inches='tight')
plt.close(fig)
print('Checks:', json.dumps(checks), flush=True)
if not all(checks.values()):
    raise RuntimeError('One or more geometry/network checks failed; consult report.json.')
