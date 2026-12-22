import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const req=createRequire(import.meta.url),root=process.cwd(),dir=path.join(root,'static');
globalThis.turf=req(path.join(dir,'vendor/turf-7.2.0.min.js'));globalThis.proj4=req(path.join(dir,'vendor/proj4-2.12.1.js'));
const definition='+proj=tmerc +lat_0=22.3121333333333 +lon_0=114.178555555556 +k=1 +x_0=836694.05 +y_0=819069.8 +ellps=intl +towgs84=-162.619,-276.959,-161.764,0.067753,-2.243648,-1.158828,-1.094246 +units=m +no_defs',origin=[114.1347709,22.2855625],offset=proj4('EPSG:4326',definition,origin);
const nodes=[[0,0,0],[10,0,0],[10,0,-5],[10,0,-10],[20,0,-10],[20,0,0],[30,0,0]];
const edges=[[0,1,0,1],[1,2,0,10],[2,3,0,10],[3,4,0,1],[4,5,0,10],[5,6,0,1],[1,5,0,12],[0,6,0,1]];
const edge_meta=edges.map((e,i)=>({location:i===7?3:[1,2,3,4].includes(i)?2:1,source_id:i,name:'test-'+i}));
const fixture={meta:{offset,extent_wgs84:[114.11,22.265,114.16,22.30],lift_wait_seconds:45,lift_vertical_speed_m_s:1},nodes,edges,edge_meta};
globalThis.location={href:pathToFileURL(path.join(dir,'network-worker.js')).href};
globalThis.fetch=async url=>({ok:true,json:async()=>String(url).includes('walking-network')?fixture:{buildings:[],land:null}});
req(path.join(dir,'network-reach.js'));const data=await BufferNetwork.load();
const place={id:'target',coordinates:data.toWorld(nodes[6])},base={origin,budget:300,routeGrade:80,stepGrade:4.7636416907,places:[place],analysisOnly:true};
let r=await BufferNetwork.calculate({...base,avoidStairs:true});assert.equal(r.places[0].route_exists,true);assert.ok(Math.abs(r.places[0].duration_s-140)<.001);assert.equal(r.places[0].stair_m,0);assert.equal(r.places[0].max_step_slope_deg,0);assert.equal(r.places[0].route_steps.filter(s=>s.lift).length,3);assert.ok(Math.abs(r.places[0].walking_horizontal_m-30)<.001);
r=await BufferNetwork.calculate({...base,avoidStairs:false});assert.ok(Math.abs(r.places[0].duration_s-30)<.001);assert.equal(r.places[0].stair_m,10);
r=await BufferNetwork.calculate({...base,avoidStairs:true,useLifts:false});assert.equal(r.places[0].route_exists,false);
r=await BufferNetwork.calculate({...base,avoidStairs:true,includeUnderground:false});assert.equal(r.places[0].route_exists,false);
r=await BufferNetwork.calculate({...base,avoidStairs:true,budget:139});assert.equal(r.places[0].route_exists,false);
r=await BufferNetwork.calculate({...base,avoidStairs:true,routeGrade:3});assert.equal(r.places[0].route_exists,true);assert.ok(Math.abs(r.places[0].duration_s-140)<.001);
// A group must choose a reached contact, even when its first vertex is unreachable.
r=await BufferNetwork.calculate({...base,avoidStairs:true,places:[{...place,target_coordinates:[data.toWorld([500,500,0]),place.coordinates]}]});assert.equal(r.places[0].route_exists,true);
// An origin inside a link must not count overlapping seed/endpoint intervals twice.
const middle=data.toWorld([5,0,0]);
r=await BufferNetwork.calculate({...base,origin:middle,places:[],avoidStairs:true,includeUnderground:false,useLifts:false,budget:100});assert.ok(Math.abs(r.meta.reachable_length_m-10)<1e-5);
r=await BufferNetwork.calculate({...base,origin:middle,places:[],avoidStairs:true,includeUnderground:false,useLifts:false,budget:2});assert.ok(Math.abs(r.meta.reachable_length_m-2*(2-r.meta.snap_gap_m))<1e-5);
console.log('Passed: paid exclusion, coded-stair exclusion, underground toggle, lift toggle, continuous-ride wait, vertical lift grade, walking/time units, budget cutoff and grouped promenade contacts.');
