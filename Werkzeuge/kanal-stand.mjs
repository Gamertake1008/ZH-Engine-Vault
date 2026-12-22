// Fragt die Kanaele so ab wie der Launcher. Zeigt nie den Schluessel.
import crypto from "node:crypto"; import fs from "node:fs";
const s=Buffer.from(fs.readFileSync("C:/Users/leonh/judgement-schluessel/client.secret","utf8").trim(),"hex");
const g=async p=>{const t=Math.floor(Date.now()/1000);const r=await fetch("https://judgement.orbit-launcher.workers.dev"+p,{headers:{"x-judgement-auth":t+"."+crypto.createHmac("sha256",s).update(`${t}\n${p}`).digest("hex")}});return r.status+" "+(await r.text()).trim().split("\n").slice(0,3).join(",")};
let gut=0;for(let i=0;i<14&&gut<4;i++){const a=await g("/v1/channels/stable"),b=await g("/v1/channels/test");console.log(new Date().toLocaleTimeString("de"),"stable",a,"| test",b);gut=(a=="200 68"&&b=="200 69")?gut+1:0;await new Promise(r=>setTimeout(r,4000))}
console.log(await g("/v1/builds/68/manifest.txt"));process.exitCode=gut<4?1:0;
