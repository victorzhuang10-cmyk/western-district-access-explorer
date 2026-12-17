/** Re-execute the frozen public browser engine, without HTTP, keys or npm. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
globalThis.turf=require(path.join(root,'web/vendor/turf-7.2.0.min.js'));
globalThis.proj4=require(path.join(root,'web/vendor/proj4-2.12.1.js'));
globalThis.A4Hull=(await import('../web/vendor/concaveman-1.2.1.mjs')).default;
globalThis.A4Snapshot={network:read('outputs/maps/data/walking-network.json'),context:read('outputs/maps/data/walking-context.json')};
require(path.join(root,'web/prototype-network.js'));
const places=read('data/access-points.geojson').features.map((f,i)=>({...f.properties,id:String(f.id||f.properties.id||i),coordinates:f.geometry.coordinates}));
const settings={origin:[114.1347709,22.2855625],budget:800,routeGrade:80,stepGrade:8};
const result=await globalThis.BufferNetwork.analyze({...settings,places});
fs.writeFileSync(path.join(root,'outputs/maps/prototype-800m.json'),JSON.stringify({settings,...result}));
for(const [name,value] of [['prototype-buffer',result.feature],['prototype-network',result.network],['prototype-buildings',{type:'FeatureCollection',features:result.buildings}]]) {
 fs.writeFileSync(path.join(root,`outputs/maps/${name}.geojson`),JSON.stringify(value));
}
console.log(JSON.stringify({settings,reachable_network_m:result.meta.reachable_length_m,candidates:result.places.filter(p=>p.route_exists).map(p=>p.name),building_count:result.buildings.length}));
