/** Test the actual unchanged product engine and its own bundled inputs, offline. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const product=path.join(root,'outputs/product');
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
globalThis.turf=require(path.join(product,'vendor/turf-7.2.0.min.js'));
globalThis.proj4=require(path.join(product,'vendor/proj4-2.12.1.js'));
globalThis.location={href:pathToFileURL(path.join(product,'network-worker.js')).href};
// Transport shim only: load the original engine's file requests from this product.
// Non-file URLs are rejected. No application source or algorithm is patched.
globalThis.fetch=async url=>{
 if(new URL(url).protocol!=='file:')throw Error('Original-engine test forbids remote requests');
 const target=fileURLToPath(url),relative=path.relative(product,target);
 if(relative.startsWith('..')||path.isAbsolute(relative))throw Error('Input outside original product');
 return {ok:true,json:async()=>JSON.parse(fs.readFileSync(target,'utf8'))};
};
require(path.join(product,'network-reach.js'));
const places=JSON.parse(fs.readFileSync(path.join(product,'data/access-points.geojson'),'utf8')).features.map((f,i)=>({...f.properties,id:String(f.id||f.properties.id||i),coordinates:f.geometry.coordinates}));
const origin=[114.1347709,22.2855625];
const settings={origin,budget:800,routeGrade:80,stepGrade:8};
const result=await globalThis.BufferNetwork.calculate({...settings,places});
fs.mkdirSync(path.join(root,'outputs/maps'),{recursive:true});
fs.writeFileSync(path.join(root,'outputs/maps/prototype-800m.json'),JSON.stringify({settings,...result}));
for(const [name,value] of [['prototype-buffer',result.feature],['prototype-network',result.network],['prototype-buildings',{type:'FeatureCollection',features:result.buildings}]]) {
 fs.writeFileSync(path.join(root,`outputs/maps/${name}.geojson`),JSON.stringify(value));
}
const checks=[];
for(const [budget,routeGrade,stepGrade] of [[100,30,15],[300,30,15],[600,30,15],[2000,30,15]]){
 const r=await globalThis.BufferNetwork.calculate({origin,budget,routeGrade,stepGrade,places});
 checks.push({budget_m:budget,overall_grade_deg:routeGrade,local_grade_deg:stepGrade,reachable_network_m:r.meta.reachable_length_m,buffer_sha256:(await import('node:crypto')).createHash('sha256').update(JSON.stringify(r.feature)).digest('hex'),candidates:r.places.filter(p=>p.route_exists).map(p=>p.name)});
}
fs.writeFileSync(path.join(root,'outputs/product-engine-checks.json'),JSON.stringify({engine:'outputs/product/network-reach.js (unchanged original)',slider_cases:checks,screenshot_reachable_network_m:result.meta.reachable_length_m},null,2));
console.log(JSON.stringify({settings,reachable_network_m:result.meta.reachable_length_m,slider_cases:checks.map(x=>({budget:x.budget_m,paths:x.reachable_network_m}))}));
