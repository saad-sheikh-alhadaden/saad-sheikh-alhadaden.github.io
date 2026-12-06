(() => {
  "use strict";
  const service="https://rclmncdvyyvuebzxxrdj.supabase.co";
  const key="sb_publishable_9dQB91ygrEaolICoABnunw_jQHd9Uk-";
  const $=id=>document.getElementById(id);
  const el=(tag,value)=>{const node=document.createElement(tag);node.textContent=value;return node;};
  async function api(action,payload={},token="") {
    const headers={"Content-Type":"application/json",apikey:key};
    if(token) headers.Authorization="Bearer "+token;
    const resp=await fetch(service+"/functions/v1/saad-store-reviews",{
      method:"POST",headers,body:JSON.stringify({action,...payload}),credentials:"omit",cache:"no-store",
      referrerPolicy:"no-referrer",signal:AbortSignal.timeout(10000)
    });
    const data=await resp.json();
    if(!resp.ok) throw new Error(data?.error||"server");
    return data;
  }
  async function signIn(email,password) {
    const resp=await fetch(service+"/auth/v1/token?grant_type=password",{
      method:"POST",headers:{apikey:key,"Content-Type":"application/json"},credentials:"omit",
      cache:"no-store",referrerPolicy:"no-referrer",signal:AbortSignal.timeout(10000),
      body:JSON.stringify({email:email.trim(),password})
    });
    const data=await resp.json();
    if(!resp.ok||!data.access_token) throw new Error("login_required");
    return data.access_token;
  }
  const publicReviewUrl="https://saad1910.com/store-review/";
  const customerLink=token=>publicReviewUrl+"#token="+token;
  async function shareLink(url) {
    if(typeof navigator.share==="function") {
      try {await navigator.share({title:"تقييم متجر SAAD",url});return "shared";}
      catch(error){if(error?.name==="AbortError") return "cancelled";}
    }
    try{await navigator.clipboard.writeText(url);return "copied";}
    catch{return "manual";}
  }
  function publicShare() {
    const trigger=$("sr-public-share");
    if(!trigger) return;
    const feedback=$("sr-public-share-feedback"), status=$("sr-public-share-status");
    const manual=$("sr-public-share-manual"), field=$("sr-public-share-url");
    trigger.hidden=false;
    trigger.addEventListener("click",async()=>{
      if(trigger.disabled) return;
      trigger.disabled=true;feedback.hidden=true;manual.hidden=true;status.textContent="";
      try{
        const result=await shareLink(publicReviewUrl);
        if(result==="copied"){
          feedback.hidden=false;status.textContent="تم نسخ رابط التقييم. فيك تلصقه عالواتساب.";
        }else if(result==="manual"){
          feedback.hidden=false;manual.hidden=false;
          status.textContent="انسخ رابط التقييم من هون.";
          field.value=publicReviewUrl;field.focus();field.select();
        }
      }finally{trigger.disabled=false;}
    });
  }
  const score=n=>String(n)+" / 5";
  function home() {
    const card=$("store-experience"); if(!card) return;
    if(location.hash==="#store-experience") requestAnimationFrame(()=>card.scrollIntoView({block:"start"}));
    let loaded=false;
    const load=()=>{if(loaded) return; loaded=true; api("stats").then(data=>{
      if(!Number.isInteger(data.count)||data.count<1) return;
      $("sr-average").textContent=score(data.average)+" · عدد التقييمات: "+data.count;
      $("sr-average").hidden=false;
    }).catch(()=>{});};
    if("IntersectionObserver" in window){
      const o=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){o.disconnect();load();}}, {rootMargin:"150px"});
      o.observe(card);
    }else load();
  }
  function publicComments() {
    const section=$("sr-customer-reviews"), wrap=$("sr-public-comments");
    if(!section||!wrap) return;
    api("stats").then(data=>{
      if(!Array.isArray(data.comments)) return;
      for(const review of data.comments){
        if(!review||!Number.isInteger(review.rating)||review.rating<1||review.rating>5||
           typeof review.comment!=="string"||!review.comment.trim()) continue;
        const item=el("article","");
        item.append(el("bdi",score(review.rating)),el("p",review.comment));
        wrap.append(item);
      }
      section.hidden=!wrap.childElementCount;
    }).catch(()=>{});
  }
  function customer() {
    const linked=new URLSearchParams(location.hash.slice(1)).get("token")||"";
    let privateLink=/^[a-f0-9]{64}$/.test(linked);
    const storageKey="saad.store-review.browser-key.v1";
    const valid=value=>/^[a-f0-9]{64}$/.test(value||"");
    const getKey=()=>{try{const key=localStorage.getItem(storageKey);return valid(key)?key:"";}catch{return "";}};
    let token=privateLink?linked:getKey();
    let touched=false;
    const form=$("sr-review"), status=$("sr-status"), submit=form.querySelector("button");
    const ratings=[...form.querySelectorAll("input[name=rating]")];
    const say=message=>{status.textContent=message;};
    const showStars=()=>{const picked=Number(form.elements.rating.value);ratings.forEach(i=>i.nextElementSibling.textContent=Number(i.value)<=picked?"★":"☆");};
    const commentPrivacy=()=>{
      const visible=!!form.elements.comment.value.trim();
      $("sr-comment-privacy").hidden=!visible;
      if(!visible) form.elements.share_comment.checked=false;
    };
    form.addEventListener("input",()=>{touched=true;showStars();commentPrivacy();});
    function guestKey(){
      const latest=getKey();
      if(latest) return latest;
      if(token) return token;
      const bytes=crypto.getRandomValues(new Uint8Array(32));
      const generated=Array.from(bytes,b=>b.toString(16).padStart(2,"0")).join("");
      try{localStorage.setItem(storageKey,generated);}catch{}
      return generated;
    }
    const fill=data=>{
      if(data.rating) form.elements.rating.value=String(data.rating);
      form.elements.comment.value=data.comment||"";
      form.elements.share_comment.checked=!!data.share_comment;
      submit.textContent=data.rating?"حفظ التعديل":"إرسال التقييم";
      showStars();commentPrivacy();
    };
    if(token) {
      submit.disabled=true;
      api(privateLink?"read":"guest_read",{token}).then(data=>{
        if(!touched) fill(data);
        if(data.rating){
          submit.textContent="حفظ التعديل";
          say("فيك تعدّل تقييمك من هون.");
        }
      }).catch(error=>{
        if(error.message==="invalid_link"&&privateLink){
          privateLink=false;token=getKey();
        }
      }).finally(()=>{submit.disabled=false;});
    }
    form.addEventListener("submit",async event=>{
      event.preventDefault();
      if(!form.reportValidity()||submit.disabled) return;
      submit.disabled=true;
      try{
        if(!privateLink) token=guestKey();
        const data=await api(privateLink?"save":"guest_save",{
          token,rating:Number(form.elements.rating.value),comment:form.elements.comment.value,
          share_comment:form.elements.share_comment.checked
        });
        fill(data);say("انحفظ تقييمك. شكراً إلك!");
        status.setAttribute("tabindex","-1");status.focus();
      }catch(error){
        if(error.message==="invalid_link" && privateLink){
          privateLink=false;token=getKey();say("الرابط الخاص مو صالح. فيك ترسل تقييمك مرة تانية من هون.");
        }else if(error.message==="rate_limited") say("في ضغط مؤقت. جرّب الإرسال بعد شوي.");
        else say("ما انحفظ التقييم. جرّب مرة تانية.");
      }finally{submit.disabled=false;}
    });
  }
  function admin() {
    const login=$("sr-login"), invite=$("sr-invite"), status=$("sr-status"), list=$("sr-admin-feedback");
    let session="";
    const adminAPI=(op,args)=>api(op,args,session);
    function logout() {
      session=""; login.reset(); invite.reset(); list.replaceChildren(); $("sr-link").value=""; $("sr-code").value="";
      $("sr-invite-result").hidden=true; $("sr-administration").hidden=true; login.hidden=false;
    }
    function failed(error,message) {
      if(error.message==="login_required") {logout();status.textContent="سجّل الدخول بحساب إدارة المتجر.";}
      else status.textContent=message;
    }
    function showFeedback(rows) {
      list.replaceChildren(el("h2","آخر التقييمات"));
      if(!rows.length) list.append(el("p","لسه ما وصل تقييم."));
      for(const row of rows){
        const item=el("article","");item.append(el("bdi",score(row.rating)));
        if(row.comment) item.append(el("p",row.comment));
        if(row.comment && row.share_comment) {
          const btn=el("button",row.published_comment?"إخفاء التعليق":"عرض التعليق بدون اسم");
          btn.type="button";btn.className="sr-button sr-secondary";
          btn.addEventListener("click",async()=>{
            btn.disabled=true;
            try{
              await adminAPI("admin_moderate",{id:row.id,updated_at:row.updated_at,publish:!row.published_comment});
              showFeedback(await adminAPI("admin_feedback"));
            }catch(error){failed(error,"تعذّر تحديث عرض التعليق.");btn.disabled=false;}
          });
          item.append(btn);
        }
        list.append(item);
      }
    }
    login.addEventListener("submit",async event=>{
      event.preventDefault();
      const btn=login.querySelector("button");if(btn.disabled) return;btn.disabled=true;
      try{
        const pending=signIn(login.elements.email.value,login.elements.password.value);
        login.elements.password.value="";
        session=await pending;
        const feedback=await adminAPI("admin_feedback");
        login.hidden=true;$("sr-administration").hidden=false;status.textContent="";
        showFeedback(feedback);
      }catch(error){failed(error,"ما قدرنا نفتّح لوحة التقييمات. جرّب مرة تانية.");}
      finally{btn.disabled=false;}
    });
    invite.addEventListener("submit",async event=>{
      event.preventDefault();
      const btn=invite.querySelector("button");if(btn.disabled) return;btn.disabled=true;
      $("sr-invite-result").hidden=true;$("sr-link").value=""; $("sr-code").value="";
      try{
        const result=await adminAPI("admin_invite",{phone:invite.elements.phone.value});
        if(!/^[a-f0-9]{64}$/.test(result.token)||!/^[A-F0-9]{12}$/.test(result.code)) throw new Error("server");
        $("sr-link").value=customerLink(result.token);
        $("sr-code").value=result.code.match(/.{4}/g).join("-");
        $("sr-invite-result").hidden=false;invite.reset();status.textContent="الرابط والرمز جاهزين للنسخ.";
      }catch(error){failed(error,error.message==="invalid_phone"?"تأكد من كتابة رقم واتساب كامل.":"تعذّر إنشاء الرابط. جرّب مرة تانية.");}
      finally{btn.disabled=false;}
    });
    function copy(button,field,label){
      $(button).addEventListener("click",async()=>{
        try{await navigator.clipboard.writeText($(field).value);status.textContent="تم نسخ "+label+".";}
        catch{$(field).focus();$(field).select();status.textContent="فيك تنسخ "+label+" هلأ.";}
      });
    }
    copy("sr-copy","sr-link","الرابط");copy("sr-copy-code","sr-code","الرمز");
    $("sr-logout").addEventListener("click",()=>{logout();status.textContent="تم تسجيل الخروج.";});
  }
  const mode=document.body.dataset.srMode;
  if(mode==="customer") {customer();publicShare();publicComments();} else if(mode==="admin") admin(); else home();
})();
