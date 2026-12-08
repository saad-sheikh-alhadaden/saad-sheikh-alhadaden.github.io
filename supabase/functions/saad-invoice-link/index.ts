const storeOrigins = new Set(["https://saad1910.com", "https://www.saad1910.com"]);
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const maxBody = 132096;

async function boundedJSON(request: Request) {
  const size = Number(request.headers.get("content-length") || "0");
  if (size > maxBody || !request.body) throw new Error("invalid body");
  const stream = request.body.getReader();
  const decoder = new TextDecoder();
  let length = 0, text = "";
  while (true) {
    const {value, done} = await stream.read();
    if (done) break;
    length += value.byteLength;
    if (length > maxBody) {
      await stream.cancel();
      throw new Error("invalid body");
    }
    text += decoder.decode(value,{stream:true});
  }
  return JSON.parse(text + decoder.decode());
}

Deno.serve(async (request: Request) => {
  const origin = request.headers.get("origin") || "";
  const headers: Record<string,string> = {
    "Cache-Control":"no-store", "Content-Type":"application/json; charset=utf-8",
    "X-Robots-Tag":"noindex, nofollow, noarchive", "X-Content-Type-Options":"nosniff", "Vary":"Origin"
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
  if (!request.headers.get("content-type")?.startsWith("application/json")) return reply(415,{error:"content type"});
  let input;
  try { input = await boundedJSON(request); } catch { return reply(400,{error:"invalid request"}); }
  if (!input || typeof input.id !== "string" || !uuid.test(input.id)) return reply(400,{error:"invalid request"});
  let func, args;
  if (input.op === "read") {
    func="saad_read_invoice_link";
    args={p_share_id:input.id};
  } else if (input.op === "create" && typeof input.requestId === "string" && uuid.test(input.requestId) &&
      Number.isSafeInteger(input.serial) && input.serial > 0 && typeof input.payload === "string" &&
      input.payload.length >= 45 && input.payload.length <= 131072 && /^[A-Za-z0-9_-]+$/.test(input.payload)) {
    func="saad_create_invoice_link";
    args={p_request_id:input.requestId,p_serial:input.serial,p_share_id:input.id,p_payload:input.payload};
  } else return reply(400,{error:"invalid request"});
  try {
    const key=Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || "";
    const base=Deno.env.get("SUPABASE_URL") || "";
    if (!key || !base) return reply(503,{error:"temporarily unavailable"});
    const result = await fetch(base + "/rest/v1/rpc/" + func, {
      method:"POST", headers:{apikey:key,Authorization:"Bearer " + key,"Content-Type":"application/json"},
      body:JSON.stringify(args), signal:AbortSignal.timeout(7000)
    });
    if (!result.ok) return reply(503,{error:"temporarily unavailable"});
    const value=await result.json();
    if (input.op === "read") return typeof value === "string" ? reply(200,{payload:value}) : reply(404,{error:"not found"});
    return value === true ? reply(201,{created:true}) : reply(409,{error:"invoice unavailable"});
  } catch {
    return reply(503,{error:"temporarily unavailable"});
  }
});
