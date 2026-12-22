// Frozen-data audit of the actual original browser engine. No external requests.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {fileURLToPath,pathToFileURL} from 'node:url';
const req=createRequire(import.meta.url),R=process.cwd(),P=path.join(R,'static'),O=path.join(R,'output/a4/underground-rerun');
fs.mkdirSync(O,{recursive:true});
globalThis.turf=req(path.join(P,'vendor/turf-7.2.0.min.js'));
globalThis.proj4=req(path.join(P,'vendor/proj4-2.12.1.js'));
globalThis.location={href:pathToFileURL(path.join(P,'network-worker.js')).href};
globalThis.fetch=async u=>{assert.equal(new URL(u).protocol,'file:');return {ok:true,json:async()=>JSON.parse(fs.readFileSync(fileURLToPath(u),'utf8'))};};
req(path.join(P,'network-reach.js'));
const data=await BufferNetwork.load(),CAP=Math.atan(1/12)*180/Math.PI,origin=[114.1347709,22.2855625];
const facilities=JSON.parse(fs.readFileSync(path.join(P,'data/access-points.geojson'))).features.map((f,i)=>({...f.properties,id:String(i),coordinates:f.geometry.coordinates}));
const wanted=['Hill Road Rest Garden',"Whitty Street Children's Playground","Sai On Lane Children's Playground"];
const promenade=JSON.parse(fs.readFileSync(path.join(P,'data/promenade-targets.geojson'))).features.find(f=>f.properties.name==='WWFM promenade');
const selected=[...facilities.filter(p=>wanted.includes(p.name)),{...promenade.properties,coordinates:promenade.geometry.coordinates}];
const baseNodes=data.nodes.map(n=>[...n]),baseEdges=data.edges,baseAdj=data.adjacency,baseGrades=baseEdges.map(e=>e.grade);
const opts={origin,budget:600,routeGrade:30,stepGrade:CAP,includeUnderground:true,avoidStairs:true,useLifts:true,analysisOnly:true};
const run=(extra={})=>BufferNetwork.analyze({...opts,places:selected,...extra});
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const grade=(dz,L)=>Math.atan2(Math.abs(dz),Math.max(.01,L))*180/Math.PI;
function restore(){data.nodes=baseNodes.map(n=>[...n]);data.edges=baseEdges;data.adjacency=baseAdj;for(const e of baseEdges)e.grade=baseGrades[e.id];}
function row(r){return {reached:r.places.filter(p=>p.route_exists).map(p=>p.name),network_m:r.meta.reachable_length_m};}
const strict=await run(),loose=await run({stepGrade:15});
assert.equal(strict.places.filter(p=>p.route_exists).length,0);
// Complete grade-screened origin component. Direction and stairs/lifts match the viewer.
const startEdge=baseEdges[strict.meta.origin_edge_id];
const eligible=e=>e.metadata.location!==3&&!e.stairs&&(e.lift||e.grade<=CAP);
const reached=new Set(),queue=[];
if(eligible(startEdge)){if(startEdge.direction!==-1)queue.push(startEdge.v);if(startEdge.direction!==1)queue.push(startEdge.u);}
for(let i=0;i<queue.length;i++){const u=queue[i];if(reached.has(u))continue;reached.add(u);for(const {to,edge} of baseAdj[u])if(eligible(edge)&&!reached.has(to))queue.push(to);}
const cut=baseEdges.filter(e=>!eligible(e)&&((reached.has(e.u)&&e.direction!==-1&&!reached.has(e.v))||(reached.has(e.v)&&e.direction!==1&&!reached.has(e.u))));
const originXY=data.toLocal(origin),au=baseNodes[startEdge.u],av=baseNodes[startEdge.v],dx=av[0]-au[0],dy=av[1]-au[1];
const t0=Math.max(0,Math.min(1,((originXY[0]-au[0])*dx+(originXY[1]-au[1])*dy)/(dx*dx+dy*dy))),chainage=new Map();
if(startEdge.direction!==1)chainage.set(startEdge.u,strict.meta.snap_gap_m+startEdge.length*t0);
if(startEdge.direction!==-1)chainage.set(startEdge.v,strict.meta.snap_gap_m+startEdge.length*(1-t0));
for(let iteration=0;iteration<reached.size;iteration++)for(const u of reached)for(const {to,edge} of baseAdj[u])if(reached.has(to)&&eligible(edge)){assert(!edge.lift,'Walking chainage diagnostic requires no lifts in the strict component');const next=(chainage.get(u)??Infinity)+edge.length;if(next<(chainage.get(to)??Infinity))chainage.set(to,next);}
const cutFeatures=cut.map(e=>({type:'Feature',properties:{edge_id:e.id,...e.metadata,type:e.type,reason:e.stairs?'coded stairs':'sample grade',horizontal_m:e.length,signed_rise_m:data.nodes[e.v][2]-data.nodes[e.u][2],sample_grade_deg:e.grade,reachable_end_chainage_m:Math.min(chainage.get(e.u)??Infinity,chainage.get(e.v)??Infinity),grade_bounds_0_1m:[grade(Math.max(0,Math.abs(data.nodes[e.v][2]-data.nodes[e.u][2])-.2),e.length),grade(Math.abs(data.nodes[e.v][2]-data.nodes[e.u][2])+.2,e.length)],grade_bounds_0_2m:[grade(Math.max(0,Math.abs(data.nodes[e.v][2]-data.nodes[e.u][2])-.4),e.length),grade(Math.abs(data.nodes[e.v][2]-data.nodes[e.u][2])+.4,e.length)],from_reachable:reached.has(e.u),to_reachable:reached.has(e.v)},geometry:{type:'LineString',coordinates:[e.u,e.v].map(i=>[...data.toWorld(data.nodes[i]),data.nodes[i][2]])}}));
// Every outgoing arc of this component must stay inside or belong to this complete cut.
const cutIds=new Set(cut.map(e=>e.id));
for(const u of reached)for(const a of baseAdj[u])assert(reached.has(a.to)||cutIds.has(a.edge.id));
const thresholds=[];
for(const place of selected){let a=0,b=30;for(let i=0;i<19;i++){const m=(a+b)/2,r=await run({budget:2000,stepGrade:m,places:[place]});if(r.places[0].route_exists)b=m;else a=m;}
 thresholds.push({destination:place.name,budget_s:2000,stairs_excluded:true,first_cap_deg_upper:b,bisection_interval_deg:b-a});}
// Route-specific stairs and actual sampled steepness, rather than inference from angle.
const routeRows=[],routeFeatures=[];
for(const avoidStairs of [false,true])for(const cap of [8,12,15,30]){
 const r=await run({stepGrade:cap,avoidStairs});
 for(const p of r.places){const steps=p.route_steps||[],steep=steps.filter(s=>!s.lift).sort((a,b)=>b.sample_grade_deg-a.sample_grade_deg)[0];
  routeRows.push({destination:p.name,cap_deg:cap,stairs_excluded:avoidStairs,reached:p.route_exists,distance_m:p.distance_m??null,seconds:p.duration_s??null,stair_horizontal_m:p.stair_m??null,stair_sample_count:steps.filter(s=>s.stairs).length,stair_source_ids:[...new Set(steps.filter(s=>s.stairs).map(s=>s.source_id))],max_grade_deg:p.max_step_slope_deg??null,steepest_sample:steep??null});
  if(p.route_exists)routeFeatures.push({type:'Feature',properties:{destination:p.name,cap_deg:cap,stairs_excluded:avoidStairs,steps},geometry:{type:'LineString',coordinates:p.path}});
 }
}
// Edgewise grade bounds for |delta z| <= epsilon. These perturb local screening
// only, keeping source arrival heights and lift costs fixed. Optimistic bounds
// may require mutually inconsistent heights and are not feasible terrains.
const elevation=[];
for(const epsilon of [.1,.2])for(const bound of ['optimistic_edge_bound','pessimistic_edge_bound']){
 for(const e of baseEdges){const dz=Math.abs(baseNodes[e.v][2]-baseNodes[e.u][2]);e.grade=grade(bound==='optimistic_edge_bound'?Math.max(0,dz-2*epsilon):dz+2*epsilon,e.length);}
 const r=await run({places:facilities});elevation.push({epsilon_m:epsilon,scenario:bound,...row(r)});restore();
}
// Coherent, repeatable vertex perturbations. These are scenarios, not confidence levels.
for(const epsilon of [.1,.2])for(const seed of [17,71,241]){
 for(let i=0;i<data.nodes.length;i++){let h=Math.imul(i+1,2654435761)^seed;h=Math.imul(h^(h>>>16),2246822507);h=Math.imul(h^(h>>>13),3266489909);h=(h^(h>>>16))>>>0;data.nodes[i][2]=baseNodes[i][2]+epsilon*(h/4294967295*2-1);}
 for(const e of baseEdges)e.grade=grade(data.nodes[e.v][2]-data.nodes[e.u][2],e.length);
 const r=await run({places:facilities});elevation.push({epsilon_m:epsilon,scenario:'coherent_vertex_scenario',seed,...row(r)});restore();
}
// Find a coherent bounded-height witness on the 8-degree Rest Garden route.
// Interval propagation is exact for a fixed chain of source vertices. It does
// not assert a global optimum over all possible paths.
const garden=(await run({stepGrade:8,places:selected.filter(p=>p.name===wanted[0])})).places[0];
const ids=[];
for(const s of garden.route_steps){const e=baseEdges[s.edge_id],p=data.toLocal(s.from),q=data.toLocal(s.to);let u,v;
 if(dist(p,baseNodes[e.u])+dist(q,baseNodes[e.v])<=dist(p,baseNodes[e.v])+dist(q,baseNodes[e.u]))[u,v]=[e.u,e.v];else[u,v]=[e.v,e.u];
 if(!ids.length)ids.push(u);assert.equal(ids.at(-1),u,'Source edge chain must be contiguous');ids.push(v);
}
assert.equal(new Set(ids).size,ids.length,'Witness requires a simple path');
function intervalFit(eps,witness=false){const k=Math.tan(CAP*Math.PI/180),ranges=[];
 for(let i=0;i<ids.length;i++){let low=baseNodes[ids[i]][2]-eps,high=baseNodes[ids[i]][2]+eps;if(i){const L=dist(baseNodes[ids[i-1]],baseNodes[ids[i]]);low=Math.max(low,ranges[i-1][0]-k*L);high=Math.min(high,ranges[i-1][1]+k*L);}if(low>high+1e-12)return null;ranges.push([low,high]);}
 if(!witness)return true;const z=Array(ids.length);z[z.length-1]=Math.max(ranges.at(-1)[0],Math.min(ranges.at(-1)[1],baseNodes[ids.at(-1)][2]));
 for(let i=z.length-2;i>=0;i--){const d=k*dist(baseNodes[ids[i]],baseNodes[ids[i+1]]),low=Math.max(ranges[i][0],z[i+1]-d),high=Math.min(ranges[i][1],z[i+1]+d);z[i]=Math.max(low,Math.min(high,baseNodes[ids[i]][2]));}return z;}
let ea=0,eb=10;for(let i=0;i<45;i++){const m=(ea+eb)/2;if(intervalFit(m))eb=m;else ea=m;}
const epsilonWitness=eb+1e-7,zWitness=intervalFit(epsilonWitness,true);
ids.forEach((id,i)=>{data.nodes[id][2]=zWitness[i];assert(Math.abs(zWitness[i]-baseNodes[id][2])<=epsilonWitness+1e-8);});
for(const e of baseEdges)e.grade=grade(data.nodes[e.v][2]-data.nodes[e.u][2],e.length);
const wr=await run({places:facilities});assert(wr.places.some(p=>p.name===wanted[0]&&p.route_exists));
const witness={definition:'Minimum uniform per-vertex error bound for this fixed, full-edge Rest Garden path to satisfy 1:12. Coherent witness, not a global minimum over all routes or a measurement-error estimate.',epsilon_m:epsilonWitness,...row(wr),vertices:ids.map((id,i)=>({node_id:id,source_z:baseNodes[id][2],witness_z:zWitness[i],delta_z:zWitness[i]-baseNodes[id][2]}))};restore();
// Sampling test adds private interior node IDs per parent edge. Crossings do not join.
const sampling=[];
const baseline=await run({stepGrade:15,places:facilities,budget:600});
for(const maxSegment of [2.5,1.25]){
 const nodes=baseNodes.map(n=>[...n]),edges=[];
 for(const e of baseEdges){const count=Math.max(1,Math.ceil(e.length/maxSegment)),chain=[e.u];
  for(let j=1;j<count;j++){chain.push(nodes.length);nodes.push(baseNodes[e.u].map((v,k)=>v+(baseNodes[e.v][k]-v)*j/count));}chain.push(e.v);
  for(let j=0;j<count;j++){const u=chain[j],v=chain[j+1],L=dist(nodes[u],nodes[v]);edges.push({...e,id:edges.length,u,v,length:L,grade:grade(nodes[v][2]-nodes[u][2],L),metadata:{...e.metadata,parent_edge_id:e.id}});}
 }
 data.nodes=nodes;data.edges=edges;data.adjacency=Array.from({length:nodes.length},()=>[]);for(const e of edges){if(e.direction!==-1)data.adjacency[e.u].push({to:e.v,edge:e});if(e.direction!==1)data.adjacency[e.v].push({to:e.u,edge:e});}
 const r=await run({stepGrade:15,budget:600,places:facilities}),deltas=r.places.filter(p=>p.route_exists).map(p=>{const b=baseline.places.find(x=>x.id===p.id);assert(b.route_exists);return Math.abs(p.duration_s-b.duration_s);});
 assert.deepEqual(row(r).reached,row(baseline).reached);assert(Math.abs(r.meta.reachable_length_m-baseline.meta.reachable_length_m)<1e-5);assert(Math.max(...deltas)<1e-5);
 sampling.push({max_segment_m:maxSegment,nodes:nodes.length,edges:edges.length,...row(r),max_route_seconds_delta:Math.max(...deltas),network_length_delta_m:r.meta.reachable_length_m-baseline.meta.reachable_length_m});restore();
}
const summary={model:'Original browser network engine, frozen source-precision XYZ and unchanged topology',strict_cap_deg:CAP,scenario_budget_s:600,stairs_excluded:true,strict:{...row(strict),component_vertices:reached.size,frontier_edges:cutFeatures.map(f=>f.properties)},thresholds,elevation_scenarios:elevation,fixed_path_height_witness:witness,route_inventory:routeRows,sampling:{baseline:row(baseline),tests:sampling,interpretation:'Subdivision invariance only. Linear interpolation adds no observed terrain. Parent edges have private interior IDs, so crossings cannot create new topology.'},limits:['No vertical-accuracy specification or calibrated error distribution. Error tests do not estimate probabilities.','Edgewise bound scenarios alter local eligibility only. They are not feasible terrain models or bounds on the complete time/net-grade calculation.','Strict frontier is the complete outgoing cut of the origin component. Individual members are not necessarily universal bottlenecks.','Caps and budget are model settings, not medical limits. No field walking times or entrance survey.','Stair source features and samples do not establish tread geometry or suitability.']};
fs.writeFileSync(path.join(O,'technical-checks.json'),JSON.stringify(summary,null,2));
fs.writeFileSync(path.join(O,'strict-frontier.geojson'),JSON.stringify({type:'FeatureCollection',features:cutFeatures}));
fs.writeFileSync(path.join(O,'route-inventory.geojson'),JSON.stringify({type:'FeatureCollection',features:routeFeatures}));
console.log(JSON.stringify({strict:summary.strict,thresholds,elevation:elevation.map(x=>({...x})),witness:{epsilon_m:witness.epsilon_m,reached:witness.reached},sampling},null,2));
