import assert from "node:assert/strict";
import {priceInvoice,seal,openSeal} from "./receipt.ts";
const secret="local-fixture-key-never-a-production-credential";
const fixture={catalog:{
 regular:{prices:{CHROME:500},name:"Fixture product",images:{CHROME:"/assets/fixture.webp"}},
 jacuzzi:{prices:{WHITE:2450},name:"Fixture Jacuzzi",maxDiscountRate:10},
 grohe:{prices:{"feet|without-plate":100},name:"Fixture GROHE",maxDiscountRate:0},
 clearance:{prices:{CHROME:39.99},name:"Fixture clearance",final:true},
 discontinued:{prices:{CHROME:50},name:"Fixture blocked SKU"},
 disabledFinish:{prices:{CHROME:50,BLACK:50},name:"Fixture stock variant"},
 single:{prices:{CHROME:50,BLACK:50},name:"Fixture qty limit",one:true},
},stock:{discontinued:null,disabledFinish:["BLACK"]}};
const line=(sku,variant,qty=1)=>({sku,variant,qty});
const group={governorate:"دمشق",paymentMethod:"delivery",items:[line("regular","CHROME",2),line("jacuzzi","WHITE"),line("grohe","feet|without-plate"),line("clearance","CHROME")]};
const at=date=>new Date(date+"+03:00").valueOf();
const date=at("2026-12-09T08:00:00");
const calc=(o=group,t=date)=>priceInvoice(o,secret,t,fixture);
const q=await calc();
assert.deepEqual(q.items.map(x=>x.unit),[40000,220500,10000,3999]);
assert.equal(q.total,314499);
assert.equal((await calc(group,at("2026-12-08T12:00:00"))).items[0].unit,37500);
assert.equal((await calc(group,at("2026-12-11T00:00:00"))).items[0].unit,50000);
for(const items of [[line("regular","UNKNOWN")],[line("regular","CHROME",0)],[line("single","CHROME",2)],[line("discontinued","CHROME")],[line("disabledFinish","BLACK")],[line("regular","CHROME"),line("regular","CHROME")]]) assert.equal(await calc({...group,items}),null);
for(const governorate of ["الحسكة","الرقة","دير الزور","إدلب","القنيطرة"]){
 assert.equal(await calc({...group,governorate}),null);
 assert.ok(await calc({...group,governorate,paymentMethod:"money-transfer"}));
}
assert.equal(await calc({...group,paymentMethod:"money-transfer"}),null);
const enc=new TextEncoder();const future=at("2026-12-11T01:00:00");
const data=Buffer.from(JSON.stringify({rate:20,expiresAt:future+60000})).toString("base64url");
const key=await crypto.subtle.importKey("raw",enc.encode("saad-invitation:v1:"+secret),{name:"HMAC",hash:"SHA-256"},false,["sign"]);
const token=data+"."+Buffer.from(await crypto.subtle.sign("HMAC",key,enc.encode(data))).toString("base64url");
assert.equal((await calc({...group,token},future)).items[0].unit,40000);
assert.equal(await calc({...group,token},future+60001),null);
const id=crypto.randomUUID(),id2=crypto.randomUUID(), access=Buffer.from(crypto.getRandomValues(new Uint8Array(32))).toString("base64url");
const payload=Buffer.from(crypto.getRandomValues(new Uint8Array(80))).toString("base64url");
const seal1=await seal(id,payload,{...q,serial:123},secret,access);
assert.match(seal1,/^[a-zA-Z0-9_-]+$/);
assert.equal(seal1,await seal(id,payload,{...q,serial:123},secret,access));
assert.deepEqual(await openSeal(id,seal1,secret,access),{receipt:{...q,serial:123},payload});
assert.equal(await openSeal(id2,seal1,secret,access),null);
assert.equal(await openSeal(id,seal1,secret,"R".repeat(43)),null);
const tamper=seal1.slice(0,-2)+(seal1.at(-2)==="A"?"B":"A")+seal1.slice(-1);
assert.equal(await openSeal(id,tamper,secret,access),null);
assert.ok(!seal1.includes("Fixture"));
console.log("PASS pricing, time windows, invitation, payment restrictions, stock, and authenticated confidential invoice receipt.");
let handler;
globalThis.Deno={serve:(callback)=>{handler=callback},env:{get:key=>key==="SUPABASE_URL"?"https://mock.db":secret}};
const db=new Map(), requestId=crypto.randomUUID();
globalThis.fetch=async (url,opts)=>{
 if(url==="https://saad1910.com/invitation-price-catalog.json") return Response.json(fixture);
 const args=JSON.parse(opts.body);
 if(url.endsWith("/saad_create_invoice_link")){
  if(args.p_request_id!==requestId||args.p_serial!==123)return Response.json(false);
  if(!db.has(args.p_share_id))db.set(args.p_share_id,args.p_payload);
  return Response.json(true);
 }
 if(url.endsWith("/saad_read_invoice_link"))return Response.json(db.get(args.p_share_id)||null);
 throw new Error("Unexpected route");
};
await import("./index.ts");
const call=(body)=>handler(new Request("https://mock.function",{method:"POST",headers:{origin:"https://saad1910.com","content-type":"application/json"},body:JSON.stringify(body)}));
const current=(await (await call({op:"quote-v2",...group})).json()).receipt;
const input={op:"create-v2",id,payload,serial:123,requestId,receiptAccess:access,...group,expected:current.items.map(x=>x.unit)};
assert.equal((await call({...input,expected:[1,2,3,4]})).status,409);
assert.equal((await call({...input,serial:124})).status,409);
assert.equal(db.size,0);
assert.equal((await call(input)).status,201);
assert.equal((await call(input)).status,201);
assert.equal((await call({op:"read",id,receiptAccess:"X".repeat(43)})).status,409);
const read=await (await call({op:"read",id,receiptAccess:access})).json();
assert.equal(read.verified,true);assert.equal(read.receipt.total,current.total);
const old=crypto.randomUUID();db.set(old,payload);
assert.deepEqual(await (await call({op:"read",id:old})).json(),{payload,verified:false});
assert.equal((await call({op:"create",id:crypto.randomUUID()})).status,409);
console.log("PASS edge RPC integration with synthetic storage, legacy reads, rejecting price mismatches and invalid serials.");
