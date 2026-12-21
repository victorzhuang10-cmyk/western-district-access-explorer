// Exercise the same engine and inputs loaded by the original map.html.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';
import {execFileSync} from 'node:child_process';
const req=createRequire(import.meta.url),root=process.cwd(),product=path.join(root,'static');
if(!fs.existsSync(path.join(root,'reproducibility/data/frozen/network.json')))execFileSync('python3',[path.join(root,'data/underground/prepare_sources.py')],{stdio:'inherit'});
globalThis.turf=req(path.join(product,'vendor/turf-7.2.0.min.js'));
globalThis.proj4=req(path.join(product,'vendor/proj4-2.12.1.js'));
globalThis.location={href:pathToFileURL(path.join(product,'network-worker.js')).href};
globalThis.fetch=async url=>{if(new URL(url).protocol!=='file:')throw Error('Network disabled');return {ok:true,json:async()=>JSON.parse(fs.readFileSync(fileURLToPath(url),'utf8'))};};
req(path.join(product,'network-reach.js'));
const data=await BufferNetwork.load(),raw=JSON.parse(fs.readFileSync('reproducibility/data/frozen/network.json','utf8')).features;
const points=[],dedup=new Set();
for(const f of raw){const name=f.attributes.AliasNameEN||'',group=name.includes('Promenade - Western Wholesale Food Market Section')?'WWFM promenade':name.toLowerCase()==='belcher bay promenade'?'Belcher Bay Promenade':null;if(!group)continue;for(const line of f.geometry.paths)for(const c of line){const id=group+'/'+c.map(n=>n.toFixed(3)).join(',');if(dedup.has(id))continue;dedup.add(id);points.push({id,name:group,kind:'green',coordinates:data.toWorld([c[0]-data.meta.offset[0],c[1]-data.meta.offset[1]])});}}
const rows=[],features=[],audits={},out=path.join(root,'output/a4/underground-rerun');fs.mkdirSync(out,{recursive:true});
for(const mode of ['outdoor_only','unpaid_passages','no_stairs','no_lifts']) for(const cap of [Math.atan(1/12)*180/Math.PI,8,12,15,30]){
 const opts={origin:[114.1347709,22.2855625],budget:2000,routeGrade:30,stepGrade:cap,places:points,includeUnderground:mode!=='outdoor_only',avoidStairs:mode==='no_stairs',useLifts:mode!=='no_lifts',analysisOnly:true};
 const r=await BufferNetwork.calculate(opts);
 if(mode==='unpaid_passages'&&cap<=8)audits[String(cap)]=r.audit;
 for(const group of ['WWFM promenade','Belcher Bay Promenade']){
  const best=r.places.filter(p=>p.name===group&&p.route_exists).sort((a,b)=>a.duration_s-b.duration_s)[0];
  const row={mode,cap_deg:cap,search_budget_s:2000,destination:group,distance_m:best?.distance_m??null,duration_s:best?.duration_s??null,minutes:best?best.duration_s/60:null,first_slider_budget_m:best?Math.ceil(best.duration_s/50)*50:null,max_sampled_grade:best?.max_step_slope_deg??null,stair_m:best?.stair_m??null,underground_m:best?.underground_m??null,lift_segments:best?.lift_segments??null,snap_gap_m:r.meta.snap_gap_m};
  rows.push(row);console.log(JSON.stringify(row));
  if(best)features.push({type:'Feature',properties:{...row,steps:best.route_steps},geometry:{type:'LineString',coordinates:best.path}});
 }
}
fs.writeFileSync(path.join(out,'promenade-results.json'),JSON.stringify({meta:data.meta,definition:'Same original GIS application engine, fixed physical outdoor origin connection; first contact with named promenade paths. 1 m/s walking; optional lifts estimate 45 s wait per continuous ride plus 1 m/s shaft travel. 30° net-route ceiling; no paid areas or trains.',rows},null,2));
fs.writeFileSync(path.join(out,'routes.geojson'),JSON.stringify({type:'FeatureCollection',features}));
for(const [cap,audit] of Object.entries(audits))fs.writeFileSync(path.join(out,`bottlenecks-${cap}.geojson`),JSON.stringify(audit));
const targets=Object.entries(Object.groupBy(points,p=>p.name)).map(([name,ps],i)=>({type:'Feature',id:'promenade-'+i,properties:{id:'promenade-'+i,name,kind:'green',target_coordinates:ps.map(p=>p.coordinates),facility_type:'Promenade path contact (entrance unverified)'},geometry:{type:'Point',coordinates:ps[0].coordinates}}));
fs.writeFileSync(path.join(product,'data/promenade-targets.geojson'),JSON.stringify({type:'FeatureCollection',features:targets}));
