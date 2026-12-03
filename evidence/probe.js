const tls=require('tls');
const hosts=process.argv.slice(2);
(async()=>{for(const h of hosts){await new Promise(r=>{const s=tls.connect({host:h,port:443,servername:h,timeout:8000},()=>{const k=s.getEphemeralKeyInfo();console.log(`${h}\t${s.getProtocol()}\t${k.name||k.type}`);s.end();r();});s.on('error',e=>{console.log(`${h}\tERROR\t${e.code||e.message}`);r();});s.on('timeout',()=>{console.log(`${h}\tTIMEOUT`);s.destroy();r();});});}})();
