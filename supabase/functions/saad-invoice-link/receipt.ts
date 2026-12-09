type Entry={prices:Record<string,number>;final:boolean;one:boolean;maxDiscountRate?:number;name?:string;images?:Record<string,string>};
type Catalog={catalog:Record<string,Entry>;stock:Record<string,string[]|null>};
type Line={sku:string;variant:string;qty:number;unit:number;subtotal:number;name:string;image:string};
export type Receipt={items:Line[];total:number;saving:number;paymentMethod:string;governorate:string;currency:"USD"};
type SealedReceipt=Receipt & {serial:number};
const enc=new TextEncoder(), dec=new TextDecoder("utf-8",{fatal:true});
const store="https://saad1910.com";
const allGovernorates=new Set(["دمشق","ريف دمشق","حلب","إدلب","حمص","حماة","اللاذقية","طرطوس","درعا","السويداء","القنيطرة","دير الزور","الرقة","الحسكة"]);
const prepaid=new Set(["الحسكة","الرقة","دير الزور","إدلب","القنيطرة"]);
const start=Date.parse("2026-12-03T17:00:00+03:00");
const specialStart=Date.parse("2026-12-08T00:00:00+03:00");
const specialEnd=Date.parse("2026-12-09T00:00:00+03:00");
const end=Date.parse("2026-12-11T00:00:00+03:00");
const publicRate=(now:number)=>now<start||now>=end?0:now>=specialStart&&now<specialEnd?25:20;
const base64Pattern=/^[A-Za-z0-9_-]+$/;

function encode(bytes:Uint8Array) {
  let s="";
  for(let i=0;i<bytes.length;i+=8192) s+=String.fromCharCode(...bytes.subarray(i,i+8192));
  return btoa(s).replaceAll("+","-").replaceAll("/","_").replace(/=+$/,"");
}
function decode(s:string) {
  if(!base64Pattern.test(s)) throw new Error("encoding");
  return Uint8Array.from(atob(s.replaceAll("-","+").replaceAll("_","/").padEnd(Math.ceil(s.length/4)*4,"=")),c=>c.charCodeAt(0));
}
function hmac(scope:string,service:string) {
  return crypto.subtle.importKey("raw",enc.encode(scope+service),{name:"HMAC",hash:"SHA-256"},false,["sign","verify"]);
}
async function invitationRate(token:unknown,service:string,now:number) {
  if(typeof token!=="string"||!/^[-\w]{30,300}\.[-\w]{43}$/.test(token)) return 0;
  try {
    const [data,signature]=token.split(".");
    const authentic=await crypto.subtle.verify("HMAC",await hmac("saad-invitation:v1:",service),decode(signature),enc.encode(data));
    if(!authentic) return 0;
    const value=JSON.parse(dec.decode(decode(data)));
    return Number.isFinite(value.expiresAt)&&value.expiresAt>now&&[10,20].includes(value.rate)?value.rate:0;
  } catch {return 0;}
}
async function loadCatalog():Promise<Catalog> {
  const r=await fetch(store+"/invitation-price-catalog.json",{headers:{"cache-control":"no-cache"},redirect:"error",signal:AbortSignal.timeout(6000)});
  if(!r.ok||!r.body) throw new Error("catalog unavailable");
  const reader=r.body.getReader(), decoder=new TextDecoder("utf-8",{fatal:true});
  let text="", size=0;
  try {
    while(true){
      const {value,done}=await reader.read();
      if(done) break;
      size+=value.byteLength;
      if(size>2400000){void reader.cancel().catch(()=>{});throw new Error("catalog too large");}
      text+=decoder.decode(value,{stream:true});
    }
  } finally {reader.releaseLock();}
  const catalog=JSON.parse(text+decoder.decode());
  if(!catalog.catalog||!catalog.stock) throw new Error("invalid catalog");
  return catalog;
}

export async function priceInvoice(input:Record<string,unknown>,service:string,now=Date.now(),sourceOverride?:Catalog):Promise<Receipt|null>{
  const {items,governorate,paymentMethod,token}=input;
  if(!Array.isArray(items)||items.length<1||items.length>120||typeof governorate!=="string"||!allGovernorates.has(governorate)||
    typeof paymentMethod!=="string"||!["delivery","sham-cash","money-transfer"].includes(paymentMethod)||
    (prepaid.has(governorate)?paymentMethod==="delivery":paymentMethod==="money-transfer")) return null;
  let discount=publicRate(now);
  if(!discount && token!=null){
    discount=await invitationRate(token,service,now);
    if(!discount) return null;
  }
  const source=sourceOverride ?? await loadCatalog();
  const unique=new Set<string>(), singles=new Set<string>(), lines:Line[]=[];
  let total=0,saving=0;
  for(const item of items){
    if(!item||typeof item.sku!=="string"||!/^[a-z0-9-]{1,128}$/.test(item.sku)||
        typeof item.variant!=="string"||item.variant.length<1||item.variant.length>96||
        !Number.isSafeInteger(item.qty)||item.qty<1||item.qty>100000||!Object.hasOwn(source.catalog,item.sku)) return null;
    const entry=source.catalog[item.sku], id=JSON.stringify([item.sku,item.variant]);
    if(unique.has(id)||!Object.hasOwn(entry.prices,item.variant)) return null;
    unique.add(id);
    if(entry.one){
      if(item.qty!==1||singles.has(item.sku)) return null;
      singles.add(item.sku);
    }
    const blocked=Object.hasOwn(source.stock,item.sku)?source.stock[item.sku]:undefined;
    const finish=item.variant.trim().toUpperCase().split("|",1)[0].replace(/-(BIDET|BOX)$/,"");
    if(blocked===null||blocked?.includes(finish)) return null;
    const base=entry.prices[item.variant];
    if(!Number.isFinite(base)||base<=0) return null;
    const cap=Number.isInteger(entry.maxDiscountRate)?entry.maxDiscountRate!:100;
    if(cap<0||cap>100) return null;
    const price=Math.round(base*(100-(entry.final?0:Math.min(discount,cap))));
    const sum=price*item.qty;
    if(!Number.isSafeInteger(price)||!Number.isSafeInteger(sum)||price<1)return null;
    total+=sum;
    saving+=(Math.round(base*100)-price)*item.qty;
    const image=entry.images?.[item.variant]??"";
    if(typeof entry.name!=="string"||!entry.name.length||entry.name.length>240) return null;
    lines.push({sku:item.sku,variant:item.variant,qty:item.qty,unit:price,subtotal:sum,name:entry.name,
      image:typeof image==="string"&&/^\/assets\/[a-zA-Z0-9_.\/-]+$/.test(image)?image:""});
  }
  return Number.isSafeInteger(total)&&Number.isSafeInteger(saving)?{items:lines,total,saving,paymentMethod,governorate,currency:"USD"}:null;
}
const receiptMaterial=(id:string,payload:string,access:string)=>enc.encode(id+"."+access+"."+payload);
async function receiptKey(service:string){
  const key=await crypto.subtle.digest("SHA-256",enc.encode("saad-invoice-receipt:v2:key:"+service));
  return crypto.subtle.importKey("raw",key,"AES-GCM",false,["encrypt","decrypt"]);
}
export async function seal(id:string,payload:string,receipt:SealedReceipt,service:string,access:string){
  const plain=JSON.stringify(receipt);
  // Deterministic retries use a separately keyed nonce over this exact message.
  const signature=await crypto.subtle.sign("HMAC",await hmac("saad-invoice-receipt:v2:nonce:",service),enc.encode(id+"."+access+"."+payload+"."+plain));
  const iv=new Uint8Array(signature).subarray(0,12);
  const cipher=new Uint8Array(await crypto.subtle.encrypt({name:"AES-GCM",iv,additionalData:receiptMaterial(id,payload,access)},await receiptKey(service),enc.encode(plain)));
  const pack=new Uint8Array(iv.length+cipher.length);pack.set(iv);pack.set(cipher,iv.length);
  const data=encode(pack);
  if(data.length>999999) throw new Error("receipt too large");
  return "v2_"+String(data.length).padStart(6,"0")+data+payload;
}
export async function openSeal(id:string,value:string,service:string,access:string) {
  if(!/^v2_\d{6}/.test(value)||value.length>131072) return null;
  try{
    const length=Number(value.slice(3,9)), data=value.slice(9,9+length), payload=value.slice(9+length);
    if(length<40||payload.length<45||!base64Pattern.test(payload)) return null;
    const pack=decode(data);
    const plain=await crypto.subtle.decrypt({name:"AES-GCM",iv:pack.subarray(0,12),additionalData:receiptMaterial(id,payload,access)},await receiptKey(service),pack.subarray(12));
    return {receipt:JSON.parse(dec.decode(plain)) as SealedReceipt,payload};
  }catch{return null;}
}