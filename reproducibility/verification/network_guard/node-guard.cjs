/* Test-only hook: fail any outbound Node connection or fetch. */
const fs=require('node:fs');
function blocked(){fs.appendFileSync(process.env.A4_NETWORK_LOG,'Node connection attempted\n');throw Error('Reproduction test forbids network connections');}
const net=require('node:net');net.connect=blocked;net.createConnection=blocked;net.Socket.prototype.connect=blocked;
require('node:tls').connect=blocked;
for(const name of ['node:http','node:https']){const m=require(name);m.request=blocked;m.get=blocked;}
globalThis.fetch=blocked;
