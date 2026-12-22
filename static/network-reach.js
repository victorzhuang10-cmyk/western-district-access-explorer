/* Frozen local network analysis. Sources and limits: data/walking-*.json. */
(function (root) {
  'use strict';
  const definition = '+proj=tmerc +lat_0=22.3121333333333 +lon_0=114.178555555556 +k=1 +x_0=836694.05 +y_0=819069.8 +ellps=intl +towgs84=-162.619,-276.959,-161.764,0.067753,-2.243648,-1.158828,-1.094246 +units=m +no_defs';
  let loading;
  class Heap {
    constructor(){this.items=[];}
    push(entry){const a=this.items;let i=a.length;a.push(entry);while(i){const p=(i-1)>>1;if(a[p][0]<=entry[0])break;a[i]=a[p];i=p;}a[i]=entry;}
    pop(){const a=this.items,first=a[0],last=a.pop();if(a.length){let i=0;while(i*2+1<a.length){let child=i*2+1;if(child+1<a.length&&a[child+1][0]<a[child][0])child++;if(a[child][0]>=last[0])break;a[i]=a[child];i=child;}a[i]=last;}return first;}
  }
  const length=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
  const grade=(dz,distance)=>Math.atan2(Math.abs(dz),Math.max(.01,distance))*180/Math.PI;
  function parts(g){return g.type==='Polygon'?[g.coordinates]:g.type==='MultiPolygon'?g.coordinates:[];}
  function bbox(g){const b=[Infinity,Infinity,-Infinity,-Infinity];for(const poly of parts(g))for(const ring of poly)for(const p of ring){b[0]=Math.min(b[0],p[0]);b[1]=Math.min(b[1],p[1]);b[2]=Math.max(b[2],p[0]);b[3]=Math.max(b[3],p[1]);}return b;}
  function overlaps(a,b){return a[0]<=b[2]&&a[2]>=b[0]&&a[1]<=b[3]&&a[3]>=b[1];}
  function edgeBoxes(g){const result=[];for(const poly of parts(g))for(const ring of poly)for(let i=1;i<ring.length;i++){const a=ring[i-1],b=ring[i];result.push([Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[0],b[0]),Math.max(a[1],b[1])]);}return result;}
  function mapCoordinates(g,fn){return {type:g.type,coordinates:g.type==='Polygon'?g.coordinates.map(r=>r.map(fn)):g.coordinates.map(p=>p.map(r=>r.map(fn)))};}
  function closest(point,a,b){const dx=b[0]-a[0],dy=b[1]-a[1],den=dx*dx+dy*dy;const t=den?Math.max(0,Math.min(1,((point[0]-a[0])*dx+(point[1]-a[1])*dy)/den)):0;const q=[a[0]+dx*t,a[1]+dy*t,a[2]+(b[2]-a[2])*t];return {t,point:q,gap:length(point,q)};}
  async function load(){
    if(!loading)loading=(async()=>{
      if(!root.turf||!root.proj4)throw Error('Local GIS libraries could not load. Reload the page.');
      const [network,context,hullModule]=await Promise.all([
        fetch(new URL('data/walking-network.json?v=crit-check-v2',typeof document==='undefined'?root.location.href:document.baseURI)).then(r=>{if(!r.ok)throw Error('Bundled pedestrian network unavailable');return r.json();}),
        fetch(new URL('data/walking-context.json',typeof document==='undefined'?root.location.href:document.baseURI)).then(r=>{if(!r.ok)throw Error('Bundled building context unavailable');return r.json();}),
        import('./vendor/concaveman-1.2.1.mjs')
      ]);
      const nodes=network.nodes,offset=network.meta.offset;
      const toLocal=p=>{const q=root.proj4('EPSG:4326',definition,p.slice(0,2));return [q[0]-offset[0],q[1]-offset[1]];};
      const toWorld=p=>{const q=root.proj4(definition,'EPSG:4326',[p[0]+offset[0],p[1]+offset[1]]);return [q[0],q[1]];};
      const edges=network.edges.map(([u,v,direction,type],id)=>({u,v,direction,type,id,metadata:network.edge_meta?.[id]||{location:1},lift:[10,18].includes(type),stairs:[12,20].includes(type),length:length(nodes[u],nodes[v]),grade:grade(nodes[v][2]-nodes[u][2],length(nodes[u],nodes[v]))}));
      const adjacency=Array.from({length:nodes.length},()=>[]);
      for(const edge of edges){if(edge.direction!==-1)adjacency[edge.u].push({to:edge.v,edge});if(edge.direction!==1)adjacency[edge.v].push({to:edge.u,edge});}
      return {nodes,edges,adjacency,context,meta:network.meta,toLocal,toWorld,hull:hullModule.default,
        buildings:context.buildings.map((feature,id)=>({feature,id,bounds:bbox(feature.geometry)}))};
    })().catch(error=>{loading=null;throw error;});
    return loading;
  }
  async function analyze({origin,budget,routeGrade,stepGrade,places=[],includeUnderground=true,avoidStairs=false,useLifts=true,analysisOnly=false}){
    const data=await load(),t=root.turf;
    const nodes=data.nodes,originXY=data.toLocal(origin),ext=data.meta.extent_wgs84;
    if(origin[0]<ext[0]||origin[0]>ext[2]||origin[1]<ext[1]||origin[1]>ext[3])throw Error('Origin is outside the bundled Western District network. Move the origin back into the study area.');
    const eligible=edge=>edge.metadata.location!==3&&(includeUnderground||edge.metadata.location===1)&&(!avoidStairs||!edge.stairs)&&(!edge.lift||useLifts)&&(edge.lift||edge.grade<=stepGrade);
    let best;
    // Fix the physical street connection before applying grade; never teleport
    // the origin to a distant gentle link or a tunnel projected beneath it.
    for(const edge of data.edges){if(edge.metadata.location!==1||edge.lift||edge.stairs)continue;const hit=closest(originXY,nodes[edge.u],nodes[edge.v]);if(!best||hit.gap<best.gap)best={...hit,edge};}
    if(!best||best.gap>100)throw Error('No mapped street connection within 100 m of this origin.');
    const start=best.point,dist=new Float64Array(nodes.length).fill(Infinity),parent=new Int32Array(nodes.length).fill(-1),heap=new Heap(),remaining=budget-best.gap;
    // Two labels per vertex distinguish arriving in a lift from entering one.
    // A wait is charged once per continuous lift ride, not per XYZ sample.
    const costs=new Float64Array(nodes.length*2).fill(Infinity),horizontal=new Float64Array(nodes.length*2).fill(Infinity),labelParent=new Int32Array(nodes.length*2).fill(-1),labelEdge=new Int32Array(nodes.length*2).fill(-1),bestLabel=new Int32Array(nodes.length).fill(-1);
    const liftWait=data.meta.lift_wait_seconds??45,liftSpeed=data.meta.lift_vertical_speed_m_s??1;
    function seed(node,d){const total=best.gap+d,label=node*2;if(eligible(best.edge)&&total<=budget){costs[label]=total;horizontal[label]=total;labelEdge[label]=best.edge.id;heap.push([total,label]);}}
    if(best.edge.direction!==-1)seed(best.edge.v,best.edge.length*(1-best.t));
    if(best.edge.direction!==1)seed(best.edge.u,best.edge.length*best.t);
    while(heap.items.length){const [cost,label]=heap.pop();if(cost!==costs[label])continue;const u=label>>1;for(const {to:v,edge} of data.adjacency[u]){if(!eligible(edge))continue;const next=v*2+(edge.lift?1:0),travel=edge.lift?Math.hypot(edge.length,nodes[v][2]-nodes[u][2])/liftSpeed+((label&1)?0:liftWait):edge.length,candidate=cost+travel,h=horizontal[label]+edge.length;if(candidate>budget||candidate>=costs[next])continue;costs[next]=candidate;horizontal[next]=h;labelParent[next]=label;labelEdge[next]=edge.id;heap.push([candidate,next]);}}
    for(let n=0;n<nodes.length;n++){const label=costs[n*2]<=costs[n*2+1]?n*2:n*2+1;if(Number.isFinite(costs[label])){bestLabel[n]=label;dist[n]=costs[label];parent[n]=labelParent[label]>=0?labelParent[label]>>1:-1;}}
    const segments=[],samples=[];
    function addSegment(a,b){if(length(a,b)<.001)return;segments.push([a,b]);const count=Math.max(1,Math.ceil(length(a,b)/5));for(let i=0;i<=count;i++)samples.push([a[0]+(b[0]-a[0])*i/count,a[1]+(b[1]-a[1])*i/count]);}
    function acceptedInterval(from,to,horizontalCost,maxLength){
      const full=length(from,to),n=Math.min(full,maxLength);if(n<=0||!Number.isFinite(horizontalCost))return null;
      const dz=to[2]-from[2],ratio=Math.tan(routeGrade*Math.PI/180),a=from[2]-start[2];let low=0,high=n;
      // Apply start-to-arrival net grade at each candidate point, not at every
      // transit vertex: a lift descent may precede a level public passage.
      for(const sgn of [1,-1]){const slope=sgn*dz/full-ratio,intercept=sgn*a-ratio*horizontalCost;if(slope>1e-10)high=Math.min(high,-intercept/slope);else if(slope< -1e-10)low=Math.max(low,-intercept/slope);else if(intercept>0)return null;}
      return high>low?[Math.max(0,low),Math.min(n,high)]:null;
    }
    for(const edge of data.edges){if(!eligible(edge)||edge.lift)continue;const a=nodes[edge.u],b=nodes[edge.v],L=edge.length;if(!L)continue;
      const x=edge.direction!==-1?acceptedInterval(a,b,horizontal[bestLabel[edge.u]],budget-dist[edge.u]):null;
      const y=edge.direction!==1?acceptedInterval(b,a,horizontal[bestLabel[edge.v]],budget-dist[edge.v]):null;
      const interpolate=(p,q,f)=>[p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f,p[2]+(q[2]-p[2])*f];
      const intervals=[x,y?[L-y[1],L-y[0]]:null].filter(Boolean);
      // Merge partial origin-edge reach with endpoint-based reach before adding
      // geometry. Counting them separately duplicated this street's length and
      // made reported branch totals depend on linear subdivision.
      if(edge===best.edge&&remaining>0)for(const [endpoint,allowed,sign] of [[b,edge.direction!==-1,1],[a,edge.direction!==1,-1]]){
        if(!allowed)continue;const seedInterval=acceptedInterval(start,endpoint,best.gap,remaining);
        if(seedInterval)intervals.push(sign===1?[best.t*L+seedInterval[0],best.t*L+seedInterval[1]]:[best.t*L-seedInterval[1],best.t*L-seedInterval[0]]);
      }
      intervals.sort((p,q)=>p[0]-q[0]);const merged=[];
      for(const interval of intervals){const last=merged[merged.length-1];if(last&&last[1]>=interval[0])last[1]=Math.max(last[1],interval[1]);else merged.push(interval.slice());}
      for(const [low,high] of merged)addSegment(interpolate(a,b,low/L),interpolate(a,b,high/L));
    }
    const computedPlaces=places.map(place=>{if(!place.target_coordinates)return routeTo(place);const choices=place.target_coordinates.map(coordinates=>routeTo({...place,coordinates}));return choices.filter(p=>p.route_exists).sort((a,b)=>a.duration_s-b.duration_s)[0]||choices[0]||routeTo(place);});
    const auditFeatures=data.edges.filter(edge=>!eligible(edge)&&(edge===best.edge||Number.isFinite(dist[edge.u])||Number.isFinite(dist[edge.v]))).map(edge=>t.feature({type:'LineString',coordinates:[[...data.toWorld(nodes[edge.u]),nodes[edge.u][2]],[...data.toWorld(nodes[edge.v]),nodes[edge.v][2]]]}, {edge_id:edge.id,type:edge.type,...edge.metadata,grade_deg:edge.grade,reason:edge.metadata.location===3?'paid area':avoidStairs&&edge.stairs?'stairs excluded':edge.lift&&!useLifts?'lift disabled':!includeUnderground&&edge.metadata.location===2?'indoor excluded':'local grade limit'}));
    const audit={type:'FeatureCollection',features:auditFeatures};
    const resultMeta={...data.meta,snap_gap_m:best.gap,origin_edge_id:best.edge.id,origin_source_id:best.edge.metadata.source_id,origin_grade_deg:best.edge.grade,include_underground:includeUnderground,avoid_stairs:avoidStairs,use_lifts:useLifts,reachable_length_m:segments.reduce((sum,[a,b])=>sum+length(a,b),0)};
    if(analysisOnly)return {places:computedPlaces,audit,meta:resultMeta};
    // Include the budget-debited estimated entrance connections in the display
    // envelope, so accepted destination routes cannot stick out of the buffer.
    for(const place of computedPlaces)if(place.route_exists)for(let i=1;i<place.path.length;i++){
      const a=data.toLocal(place.path[i-1]),b=data.toLocal(place.path[i]),count=Math.max(1,Math.ceil(length(a,b)/5));
      for(let j=0;j<=count;j++)samples.push([a[0]+(b[0]-a[0])*j/count,a[1]+(b[1]-a[1])*j/count]);
    }
    if(samples.length<3)return {feature:null,places:computedPlaces,buildings:[],network:{type:'FeatureCollection',features:[]},audit,meta:{...resultMeta,reachable_length_m:0}};
    const unique=[...new Map(samples.map(p=>[p[0].toFixed(3)+','+p[1].toFixed(3),p])).values()];
    const ring=data.hull(unique,2,15);if(ring.length<4)throw Error('Reach is a single path at these limits; increase the walking or grade allowance to form an area.');
    let area=t.intersect(t.featureCollection([t.polygon([ring]),t.feature(data.context.land)]));
    if(!area)throw Error('No reachable land area at these limits.');
    const included=new Set();
    for(let iteration=0;iteration<=data.buildings.length;iteration++){
      const bounds=bbox(area.geometry),boundary=edgeBoxes(area.geometry),partial=[];
      for(const building of data.buildings){if(included.has(building.id)||!overlaps(bounds,building.bounds)||!boundary.some(b=>overlaps(b,building.bounds)))continue;
        const intersection=t.intersect(t.featureCollection([area,building.feature]));if(!intersection)continue;
        const outside=t.difference(t.featureCollection([building.feature,area]));
        if(outside){partial.push(building.feature);included.add(building.id);}
      }
      if(!partial.length)break;
      area=t.union(t.featureCollection([area,...partial]));
    }
    const worldGeometry=mapCoordinates(area.geometry,data.toWorld),worldArea=t.feature(worldGeometry,{
      method:'Reachable walking links with optional unpaid passages and lifts; local concave envelope; land clip; whole edge-building union',network_snapshot:data.meta.snapshot,
      walk_time_seconds:budget,equivalent_distance_m:budget,max_route_slope_deg:routeGrade,max_step_slope_deg:stepGrade,
      reachable_network_m:Math.round(segments.reduce((sum,[a,b])=>sum+length(a,b),0)),snap_gap_m:Math.round(best.gap*100)/100,local_network:true,
      limitation:'Study envelope; each point or entrance inside is not verified. One shortest accepted label per vertex may omit longer alternatives under a restrictive overall grade.'
    });
    const areaBounds=bbox(area.geometry),areaBoundary=edgeBoxes(area.geometry);
    const buildingFeatures=data.buildings.map(b=>{
      const boundaryHit=overlaps(b.bounds,areaBounds)&&areaBoundary.some(edge=>overlaps(edge,b.bounds));
      const representative=parts(b.feature.geometry)[0]?.[0]?.[0];
      const reachable=overlaps(b.bounds,areaBounds)&&(boundaryHit?t.booleanIntersects(b.feature,area):t.booleanPointInPolygon(representative,area));
      return t.feature(mapCoordinates(b.feature.geometry,data.toWorld),{...b.feature.properties,reachable});
    });
    const network=t.featureCollection([t.multiLineString(segments.map(([a,b])=>[data.toWorld(a),data.toWorld(b)]))]);
    function routeTo(place){
      const point=data.toLocal(place.coordinates);let target;
      // Choose the nearest eligible physical link, independently of budget, to avoid
      // falsely snapping a destination onto whichever distant link happens to be reached.
      for(const edge of data.edges){if(edge.metadata.location!==1||edge.lift)continue;const hit=closest(point,nodes[edge.u],nodes[edge.v]);if(!target||hit.gap<target.gap)target={...hit,edge};}
      if(!target||target.gap>40)return {...place,localNetwork:true,routeAnalysis:true,route_exists:false,route_source:'Bundled network; no entrance link within 40 m'};
      const edge=target.edge,options=[];
      if(!eligible(edge))return {...place,localNetwork:true,routeAnalysis:true,route_exists:false,route_source:'Physical destination link fails the selected stair or grade limit'};
      if(edge.direction!==-1)options.push({node:edge.u,cost:dist[edge.u]+edge.length*target.t});
      if(edge.direction!==1)options.push({node:edge.v,cost:dist[edge.v]+edge.length*(1-target.t)});
      if(edge===best.edge){const delta=target.t-best.t;if((delta>=0&&edge.direction!==-1)||(delta<=0&&edge.direction!==1))options.push({node:-1,cost:best.gap+Math.abs(delta)*edge.length});}
      options.sort((a,b)=>a.cost-b.cost);const option=options[0],total=(option?.cost??Infinity)+target.gap;
      const finalHorizontal=(option?.node>=0?horizontal[bestLabel[option.node]]:best.gap)+(option?.node===edge.u?edge.length*target.t:option?.node===edge.v?edge.length*(1-target.t):Math.abs(target.t-best.t)*edge.length)+target.gap;
      if(!Number.isFinite(total)||total>budget||grade(target.point[2]-start[2],finalHorizontal)>routeGrade)return {...place,localNetwork:true,routeAnalysis:true,route_exists:false,route_source:'Bundled network; not reached under current limits'};
      let coords=[],routeEdges=[];if(option.node>=0){let label=bestLabel[option.node];while(label>=0){coords.push(nodes[label>>1]);routeEdges.push(data.edges[labelEdge[label]]);label=labelParent[label];}coords.reverse();routeEdges.reverse();}
      coords=[start,...coords,target.point];
      const world=coords.map(p=>[...data.toWorld(p),p[2]]);world.unshift([origin[0],origin[1],start[2]]);world.push([place.coordinates[0],place.coordinates[1],target.point[2]]);
      const stepRows=coords.slice(1).map((p,i)=>{const e=i===0?best.edge:i===coords.length-2?edge:routeEdges[i];return {edge_id:e?.id,type:e?.type,lift:!!e?.lift,stairs:!!e?.stairs,...e?.metadata,horizontal_m:length(coords[i],p),rise_m:p[2]-coords[i][2],sample_grade_deg:grade(p[2]-coords[i][2],length(p,coords[i])),from:[...data.toWorld(coords[i]),coords[i][2]],to:[...data.toWorld(p),p[2]]};}).filter(s=>s.horizontal_m>.001||Math.abs(s.rise_m)>.001);
      const steepest=stepRows.filter(s=>!s.lift).reduce((m,s)=>Math.max(m,s.sample_grade_deg),0),walkHorizontal=stepRows.reduce((sum,s)=>sum+s.horizontal_m,0)+best.gap+target.gap;
      return {...place,path:world,routeAnalysis:true,route_exists:true,accessible:true,duration_s:total,distance_m:walkHorizontal,equivalent_budget_m:total,
        walking_horizontal_m:walkHorizontal,route_steps:stepRows,stair_m:stepRows.filter(s=>s.stairs).reduce((sum,s)=>sum+s.horizontal_m,0),underground_m:stepRows.filter(s=>s.location===2&&!s.lift).reduce((sum,s)=>sum+s.horizontal_m,0),lift_segments:stepRows.filter(s=>s.lift).length,
        route_grade_deg:grade(target.point[2]-start[2],walkHorizontal),max_step_slope_deg:steepest,
        route_source:'LandsD outdoor + unpaid indoor network · 1 m/s walking · lifts: estimated 45 s wait + 1 m/s travel · entrances/hours unverified',localNetwork:true};
    }
    return {feature:worldArea,places:computedPlaces,buildings:buildingFeatures,network,audit,meta:{...resultMeta,reachable_length_m:worldArea.properties.reachable_network_m}};
  }
  let worker,pending,sequence=0;
  function calculate(options){
    if(typeof window==='undefined'||!root.Worker)return analyze(options);
    if(pending){worker.terminate();worker=null;pending.reject(new DOMException('Superseded by newer limits','AbortError'));pending=null;}
    if(!worker){
      worker=new Worker(new URL('network-worker.js?v=crit-check-v2',document.baseURI));
      worker.onmessage=event=>{if(!pending||event.data.id!==pending.id)return;const task=pending;pending=null;event.data.error?task.reject(Error(event.data.error)):task.resolve(event.data.result);};
      worker.onerror=event=>{if(pending){pending.reject(Error(event.message||'Local network worker failed'));pending=null;}worker.terminate();worker=null;};
    }
    return new Promise((resolve,reject)=>{pending={id:++sequence,resolve,reject};worker.postMessage({id:sequence,options});});
  }
  root.BufferNetwork={load,analyze,calculate};
})(typeof window==='undefined'?globalThis:window);
