import fs from 'node:fs';import path from 'node:path';import http from 'node:http';import assert from 'node:assert/strict';import {createRequire} from 'node:module';
const req=createRequire(import.meta.url),{chromium}=req(process.env.GIS_PLAYWRIGHT_MODULE||'playwright');
const root=path.join(process.cwd(),'static'),out=path.join(process.cwd(),'output/a4/underground-rerun');
const server=http.createServer((request,response)=>{const name=decodeURIComponent(new URL(request.url,'http://localhost').pathname);const file=path.resolve(root,'.'+name+(name.endsWith('/')?'index.html':''));if(!file.startsWith(root+path.sep)){response.writeHead(403);response.end();return;}try{const data=fs.readFileSync(file),ext=path.extname(file);response.setHeader('Content-Type',({'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.geojson':'application/json','.css':'text/css','.png':'image/png','.svg':'image/svg+xml'})[ext]||'application/octet-stream');response.end(data);}catch{response.writeHead(404);response.end();}});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));const port=server.address().port;
let browser;const errors=[];
try{
 browser=await chromium.launch({headless:true,...(process.env.GIS_CHROME_EXECUTABLE?{executablePath:process.env.GIS_CHROME_EXECUTABLE}:{}),args:['--no-sandbox']});
 const page=await browser.newPage({viewport:{width:1600,height:1000}});page.on('pageerror',e=>errors.push(e.message));
 await page.goto(`http://127.0.0.1:${port}/map.html`,{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>state.localNetwork&&state.maplibre&&state.places.length===66,{timeout:120000});
 await page.evaluate(()=>{document.getElementById('distance').value=600;document.getElementById('step-slope').value=12;setRange();});
 await page.waitForFunction(()=>state.isochrone?.properties.equivalent_distance_m===600&&state.isochrone?.properties.max_step_slope_deg===12,{timeout:120000});
 const first=await page.evaluate(()=>({p:state.places.find(p=>p.id==='promenade-0'),area:JSON.stringify(state.isochrone.geometry),network:state.localNetworkMeta}));
 assert.ok(first.p.route_exists);assert.ok(Math.abs(first.p.duration_s-596.02719808433)<.05);assert.equal(first.network.include_underground,true);
 await page.screenshot({path:path.join(out,'map-600m-12deg.png')});
 await page.evaluate(()=>{document.getElementById('distance').value=550;setRange();});
 await page.waitForFunction(()=>state.isochrone?.properties.equivalent_distance_m===550,{timeout:120000});
 const second=await page.evaluate(()=>({p:state.places.find(p=>p.id==='promenade-0'),area:JSON.stringify(state.isochrone.geometry)}));assert.equal(second.p.route_exists,false);assert.notEqual(first.area,second.area);
 await page.evaluate(()=>{document.getElementById('distance').value=600;setRange();});await page.waitForFunction(()=>state.isochrone?.properties.equivalent_distance_m===600,{timeout:120000});
 await page.check('#avoid-stairs');await page.waitForFunction(()=>state.localNetworkMeta.avoid_stairs===true,{timeout:120000});
 await page.evaluate(()=>{state.sectionPlaceId='promenade-0';setView('section');});await page.screenshot({path:path.join(out,'route-section-browser.png')});assert.ok(await page.locator('#section-panel svg').count());
 await page.evaluate(()=>setView('reach'));await page.waitForTimeout(1000);await page.screenshot({path:path.join(out,'3d-reach-browser.png')});
 const summary=await page.evaluate(()=>({status:document.getElementById('data-status').textContent,route:state.places.find(p=>p.id==='promenade-0').duration_s,buffer:!!state.isochrone,layers:['unpaid-passages','route-bottlenecks','walk-buffer-fill','reach-block-buildings'].map(id=>({id,visibility:state.maplibre.getLayoutProperty(id,'visibility')}))}));
 assert.deepEqual(errors,[]);fs.writeFileSync(path.join(out,'browser-check.json'),JSON.stringify({passed:true,summary,errors},null,2));console.log(JSON.stringify({passed:true,summary}));
}finally{await browser?.close();await new Promise(resolve=>server.close(resolve));}
