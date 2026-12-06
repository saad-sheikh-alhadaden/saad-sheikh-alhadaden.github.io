const url = Deno.env.get("SUPABASE_URL")!;
const service = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const anon = Deno.env.get("SUPABASE_ANON_KEY")!;
const origins = new Set(["https://saad1910.com", "https://www.saad1910.com"]);
const guestActions = new Set(["stats","read","save","verify_code","guest_read","guest_save"]);
const adminActions = new Set(["admin_invite","admin_feedback","admin_moderate"]);
async function rpc(name: string, body: unknown, key: string, auth = "Bearer " + key) {
  return await fetch(url + "/rest/v1/rpc/" + name, {method:"POST",
    headers:{apikey:key,Authorization:auth,"Content-Type":"application/json"},body:JSON.stringify(body)});
}
function normalizePhone(raw: unknown) {
  if(typeof raw!=="string" || raw.length>40) return "";
  const s=raw.trim().replace(/[٠-٩]/g,d=>String(d.charCodeAt(0)-1632))
    .replace(/[۰-۹]/g,d=>String(d.charCodeAt(0)-1776)).replace(/[\s()-]/g,"");
  if(/^09\d{8}$/.test(s)) return "963"+s.slice(1);
  if(/^9\d{8}$/.test(s)) return "963"+s;
  const n=s.replace(/^\+|^00/,"");
  return /^[1-9]\d{7,14}$/.test(n) && (!n.startsWith("963") || /^9639\d{8}$/.test(n)) ? n : "";
}
Deno.serve(async req => {
  const origin=req.headers.get("origin");
  const headers: Record<string,string> = {"Cache-Control":"no-store","Vary":"Origin","Referrer-Policy":"no-referrer","X-Content-Type-Options":"nosniff","Content-Type":"application/json"};
  if(origin && origins.has(origin)) Object.assign(headers,{"Access-Control-Allow-Origin":origin,"Access-Control-Allow-Methods":"POST, OPTIONS","Access-Control-Allow-Headers":"authorization, apikey, content-type"});
  const json=(data: unknown,status=200)=>new Response(JSON.stringify(data),{status,headers});
  if(origin && !origins.has(origin)) return json({error:"forbidden"},403);
  if(req.method==="OPTIONS") return new Response(null,{status:204,headers});
  if(req.method!=="POST") return json({error:"method_not_allowed"},405);
  const bytes=Number(req.headers.get("content-length"));
  if(bytes>8192) return json({error:"too_large"},413);
  let input;
  try {
    const reader=req.body?.getReader();
    if(!reader) return json({error:"invalid_request"},400);
    let size=0; const decoder=new TextDecoder(); let body="";
    for (;;) {
      const part=await reader.read(); if(part.done) break;
      size+=part.value.byteLength;
      if(size>8192) { await reader.cancel(); return json({error:"too_large"},413); }
      body+=decoder.decode(part.value,{stream:true});
    }
    input=JSON.parse(body+decoder.decode());
    if(!input || typeof input!=="object" || Array.isArray(input)) return json({error:"invalid_request"},400);
  } catch { return json({error:"invalid_request"},400); }
  const action=input.action;
  if(!guestActions.has(action) && !adminActions.has(action)) return json({error:"invalid_request"},400);
  let args={};
  try {
    if(adminActions.has(action)) {
      const userAuth=req.headers.get("authorization") ?? "";
      if(!/^Bearer [\w.-]{32,4096}$/.test(userAuth)) return json({error:"login_required"},401);
      const check=await rpc("is_saad_admin",{},anon,userAuth);
      if(!check.ok || await check.json() !== true) return json({error:"login_required"},401);
      if(action==="admin_invite") {
        const phone=normalizePhone(input.phone);
        if(!phone) return json({error:"invalid_phone"},400);
        args={phone};
      } else if(action==="admin_moderate") args={id:input.id,updated_at:input.updated_at,publish:input.publish===true};
    }
    if(action==="verify_code") {
      const phone=normalizePhone(input.phone);
      const code=typeof input.code==="string" && input.code.length<=32
        ? input.code.trim().replace(/[٠-٩]/g,d=>String(d.charCodeAt(0)-1632))
          .replace(/[۰-۹]/g,d=>String(d.charCodeAt(0)-1776)).replace(/[\s-]/g,"").toUpperCase() : "";
      if(!phone || !/^[A-F0-9]{12}$/.test(code)) return json({error:"invalid_code"},400);
      args={phone,code};
    }
    if(["read","save","guest_read","guest_save"].includes(action)) {
      if(typeof input.token!=="string" || !/^[a-f0-9]{64}$/.test(input.token)) return json({error:"invalid_link"},404);
      args={token:input.token};
      if(action==="save" || action==="guest_save") {
        if(!Number.isInteger(input.rating) || input.rating<1 || input.rating>5) return json({error:"invalid_rating"},400);
        if(typeof input.comment!=="string" || [...input.comment].length>600) return json({error:"invalid_comment"},400);
        args={...args,rating:input.rating,comment:input.comment,share_comment:input.share_comment===true};
      }
    }
    const backend=(action==="guest_read"||action==="guest_save")?"saad_reviews_guest_dispatch":"saad_reviews_dispatch";
    const result=await rpc(backend,{op:action,args},service);
    if(!result.ok) return json({error:"service_unavailable"},503);
    const data=await result.json();
    return json(data,data?.error==="invalid_link" ? 404 : data?.error==="rate_limited" ? 429 : data?.error ? 400 : 200);
  } catch { return json({error:"service_unavailable"},503); }
});
