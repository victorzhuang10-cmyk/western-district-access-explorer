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
      // Capsule adapter: supplied in-memory inputs avoid HTTP in Node and offline review.
      // Routing, grades, snapping and polygon operations below are unchanged.
      const [network,context,hullModule]=root.A4Snapshot
        ? [root.A4Snapshot.network,root.A4Snapshot.context,{default:root.A4Hull}]
        : await Promise.all([
        fetch(new URL('data/walking-network.json',typeof document==='undefined'?root.location.href:document.baseURI)).then(r=>{if(!r.ok)throw Error('Bundled pedestrian network unavailable');return r.json();}),
        fetch(new URL('data/walking-context.json',typeof document==='undefined'?root.location.href:document.baseURI)).then(r=>{if(!r.ok)throw Error('Bundled building context unavailable');return r.json();}),
        import('./vendor/concaveman-1.2.1.mjs')
      ]);
      const nodes=network.nodes,offset=network.meta.offset;
      const toLocal=p=>{const q=root.proj4('EPSG:4326',definition,p.slice(0,2));return [q[0]-offset[0],q[1]-offset[1]];};
      const toWorld=p=>{const q=root.proj4(definition,'EPSG:4326',[p[0]+offset[0],p[1]+offset[1]]);return [q[0],q[1]];};
      const edges=network.edges.map(([u,v,direction,type])=>({u,v,direction,type,length:length(nodes[u],nodes[v]),grade:grade(nodes[v][2]-nodes[u][2],length(nodes[u],nodes[v]))}));
      const adjacency=Array.from({length:nodes.length},()=>[]);
      for(const edge of edges){if(edge.direction!==-1)adjacency[edge.u].push({to:edge.v,edge});if(edge.direction!==1)adjacency[edge.v].push({to:edge.u,edge});}
      return {nodes,edges,adjacency,context,meta:network.meta,toLocal,toWorld,hull:hullModule.default,
        buildings:context.buildings.map((feature,id)=>({feature,id,bounds:bbox(feature.geometry)}))};
    })().catch(error=>{loading=null;throw error;});
    return loading;
  }
  async function analyze({origin,budget,routeGrade,stepGrade,places=[]}){
    const data=await load(),t=root.turf;
    const nodes=data.nodes,originXY=data.toLocal(origin),ext=data.meta.extent_wgs84;
    if(origin[0]<ext[0]||origin[0]>ext[2]||origin[1]<ext[1]||origin[1]>ext[3])throw Error('Origin is outside the bundled Western District network. Move the origin back into the study area.');
    let best;
    for(const edge of data.edges){if(edge.grade>stepGrade)continue;const hit=closest(originXY,nodes[edge.u],nodes[edge.v]);if(!best||hit.gap<best.gap)best={...hit,edge};}
    if(!best||best.gap>100)throw Error('No eligible walking link within 100 m of this origin at the selected grade.');
    const start=best.point,dist=new Float64Array(nodes.length).fill(Infinity),parent=new Int32Array(nodes.length).fill(-1),heap=new Heap(),remaining=budget-best.gap;
    function seed(node,d){const total=best.gap+d;if(total<=budget&&grade(nodes[node][2]-start[2],total)<=routeGrade){dist[node]=total;heap.push([total,node]);}}
    if(best.edge.direction!==-1)seed(best.edge.v,best.edge.length*(1-best.t));
    if(best.edge.direction!==1)seed(best.edge.u,best.edge.length*best.t);
    while(heap.items.length){const [cost,u]=heap.pop();if(cost!==dist[u])continue;for(const {to:v,edge} of data.adjacency[u]){const candidate=cost+edge.length;if(edge.grade>stepGrade||candidate>budget||candidate>=dist[v]||grade(nodes[v][2]-start[2],candidate)>routeGrade)continue;dist[v]=candidate;parent[v]=u;heap.push([candidate,v]);}}
    const segments=[],samples=[];
    function addSegment(a,b){if(length(a,b)<.001)return;segments.push([a,b]);const count=Math.max(1,Math.ceil(length(a,b)/5));for(let i=0;i<=count;i++)samples.push([a[0]+(b[0]-a[0])*i/count,a[1]+(b[1]-a[1])*i/count]);}
    function acceptedLength(from,to,cost,maxLength){
      const full=length(from,to),n=Math.min(full,maxLength);if(n<=0)return 0;
      const dz=to[2]-from[2],sign=dz>=0?1:-1,ratio=Math.tan(routeGrade*Math.PI/180),a=from[2]-start[2];
      let cutoff=n;
      // |a + dz*s/full| <= tan(limit) * (cost+s), two linear bounds.
      for(const sgn of [1,-1]){const slope=sgn*dz/full-ratio,intercept=sgn*a-ratio*cost;if(slope>1e-10)cutoff=Math.min(cutoff,-intercept/slope);}
      return Math.max(0,cutoff);
    }
    for(const edge of data.edges){if(edge.grade>stepGrade)continue;const a=nodes[edge.u],b=nodes[edge.v],L=edge.length;if(!L)continue;
      let x=edge.direction!==-1?acceptedLength(a,b,dist[edge.u],budget-dist[edge.u]):0;
      let y=edge.direction!==1?acceptedLength(b,a,dist[edge.v],budget-dist[edge.v]):0;
      if(!Number.isFinite(x))x=0;if(!Number.isFinite(y))y=0;
      const interpolate=(p,q,f)=>[p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f,p[2]+(q[2]-p[2])*f];
      if(x+y>=L-1e-6)addSegment(a,b);else{if(x>0)addSegment(a,interpolate(a,b,x/L));if(y>0)addSegment(interpolate(b,a,1-y/L),b);}
    }
    // Include partial start-edge pieces even when a very short budget reaches no vertex.
    for(const [endpoint,allowed] of [[nodes[best.edge.v],best.edge.direction!==-1],[nodes[best.edge.u],best.edge.direction!==1]])if(allowed&&remaining>0){const d=acceptedLength(start,endpoint,best.gap,remaining),L=length(start,endpoint);if(L&&d>0)addSegment(start,[start[0]+(endpoint[0]-start[0])*d/L,start[1]+(endpoint[1]-start[1])*d/L,start[2]+(endpoint[2]-start[2])*d/L]);}
    const computedPlaces=places.map(routeTo);
    // Include the budget-debited estimated entrance connections in the display
    // envelope, so accepted destination routes cannot stick out of the buffer.
    for(const place of computedPlaces)if(place.route_exists)for(let i=1;i<place.path.length;i++){
      const a=data.toLocal(place.path[i-1]),b=data.toLocal(place.path[i]),count=Math.max(1,Math.ceil(length(a,b)/5));
      for(let j=0;j<=count;j++)samples.push([a[0]+(b[0]-a[0])*j/count,a[1]+(b[1]-a[1])*j/count]);
    }
    if(samples.length<3)return {feature:null,places:computedPlaces,buildings:[],network:{type:'FeatureCollection',features:[]},meta:{...data.meta,snap_gap_m:best.gap,reachable_length_m:0}};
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
      method:'All reachable outdoor links; local concave envelope; land clip; whole edge-building union',network_snapshot:data.meta.snapshot,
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
      for(const edge of data.edges){if(edge.grade>stepGrade)continue;const hit=closest(point,nodes[edge.u],nodes[edge.v]);if(!target||hit.gap<target.gap)target={...hit,edge};}
      if(!target||target.gap>40)return {...place,localNetwork:true,routeAnalysis:true,route_exists:false,route_source:'Bundled network; no entrance link within 40 m'};
      const edge=target.edge,options=[];
      if(edge.direction!==-1)options.push({node:edge.u,cost:dist[edge.u]+edge.length*target.t});
      if(edge.direction!==1)options.push({node:edge.v,cost:dist[edge.v]+edge.length*(1-target.t)});
      if(edge===best.edge){const delta=target.t-best.t;if((delta>=0&&edge.direction!==-1)||(delta<=0&&edge.direction!==1))options.push({node:-1,cost:best.gap+Math.abs(delta)*edge.length});}
      options.sort((a,b)=>a.cost-b.cost);const option=options[0],total=(option?.cost??Infinity)+target.gap;
      if(!Number.isFinite(total)||total>budget||grade(target.point[2]-start[2],total)>routeGrade)return {...place,localNetwork:true,routeAnalysis:true,route_exists:false,route_source:'Bundled network; not reached under current limits'};
      let coords=[];if(option.node>=0){let n=option.node;while(n>=0){coords.push(nodes[n]);n=parent[n];}coords.reverse();}
      coords=[start,...coords,target.point];
      const world=coords.map(p=>[...data.toWorld(p),p[2]]);world.unshift([origin[0],origin[1],start[2]]);world.push([place.coordinates[0],place.coordinates[1],target.point[2]]);
      const steepest=coords.slice(1).reduce((m,p,i)=>Math.max(m,grade(p[2]-coords[i][2],length(p,coords[i]))),0);
      return {...place,path:world,routeAnalysis:true,route_exists:true,accessible:true,duration_s:total,distance_m:total,
        route_grade_deg:grade(target.point[2]-start[2],total),max_step_slope_deg:steepest,
        route_source:'LandsD network snapshot '+data.meta.snapshot+' · 1 m/s · entrance connections unverified',localNetwork:true};
    }
    return {feature:worldArea,places:computedPlaces,buildings:buildingFeatures,network,meta:{...data.meta,snap_gap_m:best.gap,reachable_length_m:worldArea.properties.reachable_network_m}};
  }
  let worker,pending,sequence=0;
  function calculate(options){
    if(typeof window==='undefined'||!root.Worker)return analyze(options);
    if(pending){worker.terminate();worker=null;pending.reject(new DOMException('Superseded by newer limits','AbortError'));pending=null;}
    if(!worker){
      worker=new Worker(new URL('network-worker.js?v=local-network-20261125',document.baseURI));
      worker.onmessage=event=>{if(!pending||event.data.id!==pending.id)return;const task=pending;pending=null;event.data.error?task.reject(Error(event.data.error)):task.resolve(event.data.result);};
      worker.onerror=event=>{if(pending){pending.reject(Error(event.message||'Local network worker failed'));pending=null;}worker.terminate();worker=null;};
    }
    return new Promise((resolve,reject)=>{pending={id:++sequence,resolve,reject};worker.postMessage({id:sequence,options});});
  }
  root.BufferNetwork={load,analyze,calculate};
})(typeof window==='undefined'?globalThis:window);
