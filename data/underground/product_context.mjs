// Model both directions of the exercise trip with the existing original GIS engine.
// These outputs are not observations of the intended users or a product test.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
const root=process.cwd(),dir=path.join(root,'static'),req=createRequire(import.meta.url);
globalThis.turf=req(path.join(dir,'vendor/turf-7.2.0.min.js'));
globalThis.proj4=req(path.join(dir,'vendor/proj4-2.12.1.js'));
globalThis.location={href:pathToFileURL(path.join(dir,'network-worker.js')).href};
globalThis.fetch=async url=>{if(new URL(url).protocol!=='file:')throw Error('Network disabled');return {ok:true,json:async()=>JSON.parse(fs.readFileSync(fileURLToPath(url),'utf8'))};};
req(path.join(dir,'network-reach.js'));
const centre=[114.1347709,22.2855625],targets=JSON.parse(fs.readFileSync(path.join(dir,'data/promenade-targets.geojson'),'utf8')).features;
const target=targets.find(f=>f.properties.name==='WWFM promenade');
assert.ok(target,'Named target must exist');
const settings={budget:2000,routeGrade:30,stepGrade:12,includeUnderground:true,avoidStairs:true,useLifts:true,analysisOnly:true};
const a=await BufferNetwork.calculate({...settings,origin:centre,places:[{...target.properties,coordinates:target.geometry.coordinates}]});
const outward=a.places[0];assert.ok(outward.route_exists,'Recorded outward route must reproduce');
assert.ok(Math.abs(outward.distance_m-596.0268659031583)<.01,'Outward route must match the documented result');
const contact=outward.path.at(-1).slice(0,2);
const b=await BufferNetwork.calculate({...settings,origin:contact,places:[{id:'centre-return',name:'Western District Elderly Community Centre',coordinates:centre}]});
assert.ok(b.places[0].route_exists,'Independently routed return must exist in this recorded scenario');
function describe(p,label){
 if(!p?.route_exists)return {direction:label,route_exists:false};
 const walking=p.route_steps.filter(s=>!s.lift),extra=Math.max(0,p.duration_s-p.distance_m);
 return {direction:label,route_exists:true,distance_m:p.distance_m,model_seconds_at_1m_s:p.duration_s,
  walking_ascent_m:walking.reduce((n,s)=>n+Math.max(0,s.rise_m),0),walking_descent_m:walking.reduce((n,s)=>n+Math.max(0,-s.rise_m),0),
  max_walking_sample_grade_deg:p.max_step_slope_deg,stair_m:p.stair_m,unpaid_passage_m:p.underground_m,lift_segments:p.lift_segments,
  fixed_path_pace_illustrations:[1,.7,.5].map(speed=>({assumed_m_s:speed,minutes_without_stops:(p.distance_m/speed+extra)/60})),
  geometry:{type:'LineString',coordinates:p.path}};
}
const report={purpose:'Physical-product problem framing for independently walking older adults who may use a cane and have difficulty ascending slopes.',
 evidence_status:'Modelled routes plus separate informal author observations; no observed route times, participant tests or destination field surveys.',
 method:'Recompute each direction independently in the original GIS engine. Return is not inferred by reversing an outward polyline. Cumulative ascent/descent sum walking-sample rises; lift motion is excluded. Storage precision and sample spacing do not establish elevation accuracy.',
 settings:{...settings,pace_basis_m_s:1,source_input_revision:a.meta.revision,origin_connector_m:a.meta.snap_gap_m},
 limits:['Promenade contact and centre entrance are not surveyed.','The 12° local cap is exploratory, not a safe threshold for this user group.','Fixed-path pace illustrations are hypothetical, uncalibrated and exclude stops; they do not reoptimise routes or recompute reach.','An informal report of much slower progress cannot calibrate speed, fatigue, safe grade or product effectiveness.','Cumulative climb is a terrain-exposure indicator; it does not estimate physiological effort.'],
 routes:[describe(outward,'Centre to promenade'),describe(b.places[0],'Promenade to centre')]};
for(const row of report.routes){const points=row.geometry.coordinates,net=points.at(-1)[2]-points[0][2];assert.ok(Math.abs(row.walking_ascent_m-row.walking_descent_m-net)<1e-6,'Walking rises must agree with net source elevation for these lift-free routes');}
const out=path.join(root,'output/a4/underground-rerun/product-context.json');
fs.writeFileSync(out,JSON.stringify(report,null,2));
fs.writeFileSync(path.join(dir,'route-study/product-context.json'),JSON.stringify(report,null,2));
console.log(JSON.stringify(report.routes.map(({geometry,...row})=>row),null,2));
