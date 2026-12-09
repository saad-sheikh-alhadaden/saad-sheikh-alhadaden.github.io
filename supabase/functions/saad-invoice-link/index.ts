import { priceInvoice, seal, openSeal, type Receipt } from "./receipt.ts";

const storeOrigins = new Set(["https://saad1910.com", "https://www.saad1910.com"]);
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const maxBody = 165000;
const maxStorage = 131072;
const allowLegacyCreate = false;

async function boundedJSON(request: Request) {
  if (Number(request.headers.get("content-length") || "0") > maxBody || !request.body) throw new Error("invalid body");
  const stream = request.body.getReader(), decoder = new TextDecoder("utf-8", {fatal:true});
  let length = 0, text = "";
  try {
    while (true) {
      const {value, done} = await stream.read();
      if (done) break;
      length += value.byteLength;
      if (length > maxBody) { void stream.cancel().catch(() => {}); throw new Error("invalid body"); }
      text += decoder.decode(value,{stream:true});
    }
    return JSON.parse(text + decoder.decode());
  } finally {stream.releaseLock();}
}

const validReceiptAccess = (v:unknown): v is string => typeof v === "string" && /^[A-Za-z0-9_-]{43}$/.test(v);
const validUuid = (v:unknown): v is string => typeof v === "string" && uuid.test(v);

Deno.serve(async (request: Request) => {
  const origin = request.headers.get("origin") || "";
  const headers: Record<string,string> = {
    "Cache-Control":"no-store", "Content-Type":"application/json; charset=utf-8",
    "X-Robots-Tag":"noindex, nofollow, noarchive", "X-Content-Type-Options":"nosniff", "Vary":"Origin",
  };
  if (storeOrigins.has(origin)) {
    headers["Access-Control-Allow-Origin"] = origin;
    headers["Access-Control-Allow-Headers"] = "authorization, apikey, content-type";
    headers["Access-Control-Allow-Methods"] = "POST, OPTIONS";
  }
  const reply = (status: number, body: unknown) => new Response(JSON.stringify(body),{status,headers});
  if (!storeOrigins.has(origin)) return reply(403,{error:"origin"});
  if (request.method === "OPTIONS") return new Response(null,{status:204,headers});
  if (request.method !== "POST") return reply(405,{error:"method"});
  if (request.headers.get("content-type")?.split(";",1)[0].trim().toLowerCase() !== "application/json") return reply(415,{error:"content type"});
  let input;
  try { input = await boundedJSON(request); } catch { return reply(400,{error:"invalid request"}); }
  if (!input || typeof input !== "object" || Array.isArray(input)) return reply(400,{error:"invalid request"});
  const key=Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || "";
  const base=Deno.env.get("SUPABASE_URL") || "";
  if (!key || !base) return reply(503,{error:"temporarily unavailable"});
  async function rpc(func:string,args:unknown) {
    const response=await fetch(base+"/rest/v1/rpc/"+func,{
      method:"POST", headers:{apikey:key,Authorization:"Bearer "+key,"Content-Type":"application/json"},
      body:JSON.stringify(args), signal:AbortSignal.timeout(7000)
    });
    if(!response.ok) throw new Error("storage unavailable");
    return response.json();
  }
  try {
    if (input.op === "quote-v2") {
      const receipt=await priceInvoice(input,key);
      return receipt ? reply(200,{receipt}) : reply(409,{error:"cart"});
    }
    if (!validUuid(input.id)) return reply(400,{error:"invalid request"});
    if (input.op === "read") {
      const value=await rpc("saad_read_invoice_link",{p_share_id:input.id});
      if(typeof value !== "string") return reply(404,{error:"not found"});
      if(!value.startsWith("v2_")) return reply(200,{payload:value,verified:false});
      if(!validReceiptAccess(input.receiptAccess)) return reply(409,{error:"invoice verification failed"});
      const verified=await openSeal(input.id,value,key,input.receiptAccess);
      return verified ? reply(200,{...verified,verified:true}) : reply(409,{error:"invoice verification failed"});
    }
    if(input.op === "create" && !allowLegacyCreate) return reply(409,{error:"reload"});
    if((input.op !== "create-v2" && input.op !== "create") ||
      !validUuid(input.requestId) || !Number.isSafeInteger(input.serial) || input.serial<1 ||
      typeof input.payload!=="string" || input.payload.length<45 || input.payload.length>maxStorage ||
      !/^[A-Za-z0-9_-]+$/.test(input.payload) || input.payload.startsWith("v2_")) return reply(400,{error:"invalid request"});

    let payload=input.payload;
    if(input.op==="create-v2") {
      if(!validReceiptAccess(input.receiptAccess)) return reply(400,{error:"invalid request"});
      const receipt=await priceInvoice(input,key);
      if(!receipt || !matchesQuote(receipt,input.expected)) return reply(409,{error:"price changed"});
      payload=await seal(input.id, payload, {...receipt,serial:input.serial},key,input.receiptAccess);
      if(payload.length>maxStorage) return reply(413,{error:"size"});
    }
    const value=await rpc("saad_create_invoice_link",{p_request_id:input.requestId,p_serial:input.serial,p_share_id:input.id,p_payload:payload});
    if(value!==true) return reply(409,{error:"invoice unavailable"});
    if(input.op==="create-v2" && await rpc("saad_read_invoice_link",{p_share_id:input.id})!==payload) {
      return reply(409,{error:"invoice unavailable"});
    }
    return reply(201,{created:true,verified:input.op==="create-v2"});
  } catch {
    return reply(503,{error:"temporarily unavailable"});
  }
});

function matchesQuote(receipt:Receipt, expected:unknown) {
  if(!Array.isArray(expected)||expected.length!==receipt.items.length) return false;
  return receipt.items.every((line,i)=>line.unit===expected[i]);
}
