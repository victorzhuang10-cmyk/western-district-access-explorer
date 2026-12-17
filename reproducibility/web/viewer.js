/* Replays generated GeoJSON only. No live routing, map tiles or remote fonts. */
'use strict';
const data=window.A4_MAP_DATA,$=id=>document.getElementById(id);
let map,ready=false,markers=[],current,threeD=false;
const fc=features=>({type:'FeatureCollection',features});
const asFC=x=>!x?fc([]):x.type==='FeatureCollection'?x:fc([x]);
const targets=['Hill Road Rest Garden',"Whitty Street Children's Playground","Sai On Lane Children's Playground"];
const fmt=x=>Number(x).toLocaleString('en-HK',{maximumFractionDigits:1});
function scenario(){return $('model').value==='prototype'?data.scenarios[0]:data.scenarios.find(s=>s.metrics.budget_m===Number($('budget').value)&&s.metrics.local_cap_deg===Number($('cap').value));}
function coordinates(g){let out=[];function visit(x){if(typeof x[0]==='number')out.push(x);else for(const p of x)visit(p);}if(g?.type==='FeatureCollection')for(const f of g.features)out.push(...coordinates(f.geometry));else if(g?.type==='Feature')out=coordinates(g.geometry);else if(g?.type==='GeometryCollection')for(const x of g.geometries)out.push(...coordinates(x));else if(g?.coordinates)visit(g.coordinates);return out;}
function bounds(){const pts=[...coordinates(current.buffer),...coordinates(current.network),data.origin];return pts.reduce((b,p)=>[Math.min(b[0],p[0]),Math.min(b[1],p[1]),Math.max(b[2],p[0]),Math.max(b[3],p[1])],[Infinity,Infinity,-Infinity,-Infinity]);}
function fit(){if(!ready)return;const b=bounds();map.fitBounds([[b[0],b[1]],[b[2],b[3]]],{padding:{top:210,bottom:100,left:40,right:40},maxZoom:18.7,duration:0,pitch:threeD?52:0,bearing:threeD?-15:0});}
function marker(position,label,origin=false){const el=document.createElement('div');el.className='map-pin'+(origin?' origin':'');el.setAttribute('aria-label',label);const name=document.createElement('span');name.className='pin-label';name.textContent=label;el.append(name);markers.push(new maplibregl.Marker({element:el}).setLngLat(position).addTo(map));}
function update(){
 current=scenario();if(!current)throw Error('Unknown saved scenario');
 const m=current.metrics,proto=current.kind==='prototype';
 $('prototype-settings').hidden=!proto;$('controlled-settings').hidden=proto;$('buffer-key').hidden=!proto;
 $('network-m').textContent=fmt(m.reachable_network_m);$('candidate-count').textContent=m.candidate_count;
 $('map-title').textContent=proto?'FROZEN PROTOTYPE REPLAY':'A4 · FIXED-SNAP REACHABILITY';
 $('method-note').textContent=proto?'Re-executed browser engine at the screenshot settings. The fill is a land-clipped display envelope with whole edge buildings; it can include unreached paths.':'Exact paths exported by the controlled analysis. Buildings provide context. This analysis does not claim that an entire filled block is accessible.';
 $('sampling').textContent=`Original 3D vertex spacing is variable (${fmt(data.sampling.source_min_segment_m)}–${fmt(data.sampling.source_max_segment_m)} m). A4 rounds projected X/Y to 0.01 m and elevation to 0.1 m. Its local grade uses consecutive published vertices. The prototype additionally samples envelope geometry every ≤5 m; that does not provide extra measured elevations. Fixed A4 centre connection: ${fmt(data.origin_snap_m)} m.`;
 const ul=$('places');ul.replaceChildren();for(const name of targets){const candidate=m.candidates.find(p=>p.name===name),li=document.createElement('li'),detail=document.createElement('span');li.append(document.createTextNode(name));detail.textContent=candidate?`${fmt(candidate.distance_m)} m model route · candidate for field investigation`:'Not reached under this scenario';li.append(detail);ul.append(li);}
 $('build-id').textContent='BUILD '+data.build_id;
 location.hash=current.id;
 if(ready){
  map.getSource('reached').setData(asFC(current.network));map.getSource('routes').setData(current.routes);map.getSource('buffer').setData(asFC(current.buffer));
  const color=proto?['case',['==',['get','reachable'],true],'#6ea68e','#ffffff']:'#ffffff';
  map.setPaintProperty('buildings-2d','fill-color',color);map.setPaintProperty('buildings-3d','fill-extrusion-color',color);
  for(const pin of markers)pin.remove();markers=[];marker(data.origin,'COMMUNITY CENTRE',true);
  for(const route of current.routes.features){const p=route.geometry.coordinates.at(-1);marker(p,route.properties.name);}
  fit();$('map-status').textContent='Reproduced locally · no API requests · '+fmt(m.reachable_network_m)+' m reached';
 }else renderSVG();
 window.A4_REPLAY_STATE={scenario:current.id,network_m:m.reachable_network_m,candidate_count:m.candidate_count,build_id:data.build_id,view:threeD?'3d':'2d'};
}
function geometryPath(g,project){if(!g)return'';if(g.type==='Feature')return geometryPath(g.geometry,project);if(g.type==='FeatureCollection')return g.features.map(f=>geometryPath(f,project)).join('');if(g.type==='GeometryCollection')return g.geometries.map(x=>geometryPath(x,project)).join('');if(g.type==='Polygon')return g.coordinates.map(r=>r.map((p,i)=>(i?'L':'M')+project(p).join(',')).join('')+'Z').join('');if(g.type==='MultiPolygon')return g.coordinates.map(p=>geometryPath({type:'Polygon',coordinates:p},project)).join('');if(g.type==='LineString')return g.coordinates.map((p,i)=>(i?'L':'M')+project(p).join(',')).join('');if(g.type==='MultiLineString')return g.coordinates.map(c=>geometryPath({type:'LineString',coordinates:c},project)).join('');return'';}
function renderSVG(){
 if(ready)return;
 const b=bounds(),width=1000,height=850,dx=Math.max(.0002,b[2]-b[0]),dy=Math.max(.0002,b[3]-b[1]),scale=Math.min(850/(dx*Math.cos(data.origin[1]*Math.PI/180)),530/dy),cx=(b[0]+b[2])/2,cy=(b[1]+b[3])/2;
 const project=p=>[500+(p[0]-cx)*Math.cos(data.origin[1]*Math.PI/180)*scale,510-(p[1]-cy)*scale];
 const path=(g,fill,stroke,w)=>`<path d="${geometryPath(g,project)}" fill="${fill}" stroke="${stroke}" stroke-width="${w}" fill-rule="evenodd"/>`;
 let svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" role="img" aria-label="Reproduced 2D map">`;
 svg+=path(data.land,'#eff3ed','none',0)+path(data.streets,'none','#d4dfd7',1.2);
 svg+=path(current.buffer,'#8dbaa670','#276e55',2);
 for(const f of data.buildings.features)svg+=path(f,current.kind==='prototype'&&f.properties.reachable?'#7dab94':'white','#b6c7bd',.45);
 svg+=path(current.network,'none','#287f64',2)+path(current.routes,'none','#104d3e',4);
 const [x,y]=project(data.origin);svg+=`<circle cx="${x}" cy="${y}" r="9" fill="#cf5438" stroke="white" stroke-width="3"/><text x="${x+14}" y="${y-14}" font-family="sans-serif" font-size="14" font-weight="bold" fill="#8c3426">COMMUNITY CENTRE</text></svg>`;
 $('fallback').innerHTML=svg;$('fallback').hidden=false;
}
function setView(value){threeD=value;$('view-2d').setAttribute('aria-pressed',String(!value));$('view-3d').setAttribute('aria-pressed',String(value));if(ready){map.setLayoutProperty('buildings-2d','visibility',value?'none':'visible');map.setLayoutProperty('buildings-3d','visibility',value?'visible':'none');fit();window.A4_REPLAY_STATE.view=value?'3d':'2d';}else if(value){$('map-status').textContent='WebGL unavailable: showing the complete 2D SVG map. Use a WebGL-capable browser for 3D.';}}
for(const id of ['model','budget','cap'])$(id).addEventListener('change',update);
$('view-2d').onclick=()=>setView(false);$('view-3d').onclick=()=>setView(true);$('reset').onclick=fit;
$('download-geojson').onclick=()=>{const features=[...asFC(current.network).features,...current.routes.features,...asFC(current.buffer).features,...data.buildings.features,{type:'Feature',properties:{name:'Western District Elderly Community Centre'},geometry:{type:'Point',coordinates:data.origin}}].map(f=>({...f,properties:{...f.properties,scenario:current.id}}));const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(fc(features))],{type:'application/geo+json'}));a.download=current.id+'.geojson';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);};
const initial=data.scenarios.find(s=>s.id===location.hash.slice(1));if(initial&&initial.kind!=='prototype'){$('model').value='a4';$('cap').value=String(initial.metrics.local_cap_deg);$('budget').value=String(initial.metrics.budget_m);}
update();
try{
 map=new maplibregl.Map({container:'map',style:{version:8,sources:{},layers:[{id:'background',type:'background',paint:{'background-color':'#b8d4df'}}]},center:data.origin,zoom:16.5,attributionControl:false,preserveDrawingBuffer:true});
 map.on('load',()=>{
  for(const [id,d] of Object.entries({land:asFC(data.land),streets:data.streets,buildings:data.buildings,reached:asFC(current.network),routes:current.routes,buffer:asFC(current.buffer)}))map.addSource(id,{type:'geojson',data:d});
  map.addLayer({id:'land',source:'land',type:'fill',paint:{'fill-color':'#eff3ed'}});
  map.addLayer({id:'streets',source:'streets',type:'line',paint:{'line-color':'#cedbd2','line-width':3}});
  map.addLayer({id:'buffer-fill',source:'buffer',type:'fill',paint:{'fill-color':'#75af94','fill-opacity':.32}});
  map.addLayer({id:'buffer-line',source:'buffer',type:'line',paint:{'line-color':'#256d55','line-width':3}});
  map.addLayer({id:'buildings-2d',source:'buildings',type:'fill',paint:{'fill-color':'white','fill-outline-color':'#a9bdb0'}});
  map.addLayer({id:'buildings-3d',source:'buildings',type:'fill-extrusion',layout:{visibility:'none'},paint:{'fill-extrusion-color':'white','fill-extrusion-height':['get','render_height'],'fill-extrusion-base':0,'fill-extrusion-opacity':1}});
  map.addLayer({id:'reached',source:'reached',type:'line',paint:{'line-color':'#287f64','line-width':3}});
  map.addLayer({id:'route-halo',source:'routes',type:'line',paint:{'line-color':'white','line-width':8}});
  map.addLayer({id:'routes',source:'routes',type:'line',paint:{'line-color':'#104d3e','line-width':4}});
  map.addControl(new maplibregl.NavigationControl(),'bottom-right');ready=true;$('fallback').hidden=true;update();
 });
 map.on('error',e=>{console.error(e.error);if(!ready){$('map-status').textContent='WebGL unavailable · local 2D SVG fallback active';renderSVG();}});
}catch(e){console.warn(e);$('map-status').textContent='WebGL unavailable · local 2D SVG fallback active';renderSVG();}
