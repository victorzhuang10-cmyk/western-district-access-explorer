importScripts('./vendor/turf-7.2.0.min.js','./vendor/proj4-2.12.1.js','./network-reach.js?v=underground-v1');
self.onmessage = async ({data:{id,options}}) => {
  try { self.postMessage({id,result:await self.BufferNetwork.analyze(options)}); }
  catch(error) { self.postMessage({id,error:error.message}); }
};
