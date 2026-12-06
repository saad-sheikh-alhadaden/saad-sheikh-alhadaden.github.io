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
  async function ensureOwner(token) {
    const response=await fetch(service+"/rest/v1/rpc/is_saad_admin",{
      method:"POST",headers:{apikey:key,Authorization:"Bearer "+token,"Content-Type":"application/json"},
      body:"{}",credentials:"omit",cache:"no-store",referrerPolicy:"no-referrer",signal:AbortSignal.timeout(10000)
    });
    if(!response.ok||await response.json()!==true) throw new Error("login_required");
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
      const wrap=$("sr-public-comments");
      if(Array.isArray(data.comments)) data.comments.forEach(review=>{
        const item=el("article",""); item.append(el("bdi",score(review.rating)),el("p",review.comment));wrap.append(item);
      });
      wrap.hidden=!wrap.childElementCount;
    }).catch(()=>{});};
    if("IntersectionObserver" in window){
      const o=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){o.disconnect();load();}}, {rootMargin:"150px"});
      o.observe(card);
    }else load();
  }
  function customer() {
    const linked=new URLSearchParams(location.hash.slice(1)).get("token")||"";
    let token=/^[a-f0-9]{64}$/.test(linked)?linked:"";
    let stageOpen=false;
    const form=$("sr-review"), status=$("sr-status"), submit=form.querySelector("button");
    const verify=$("sr-verification"), codeError=$("sr-code-error"), phone=form.elements.phone, code=form.elements.code;
    const ratings=[...form.querySelectorAll("input[name=rating]")];
    const say=message=>{status.textContent=message;};
    const showStars=()=>{const picked=Number(form.elements.rating.value);ratings.forEach(i=>i.nextElementSibling.textContent=Number(i.value)<=picked?"★":"☆");};
    form.addEventListener("change",showStars);
    const fill=data=>{
      if(data.rating) form.elements.rating.value=String(data.rating);
      form.elements.comment.value=data.comment||"";
      form.elements.share_comment.checked=!!data.share_comment;
      submit.textContent=data.rating?"حفظ التعديل":"إرسال التقييم";
      showStars();
    };
    const closeVerification=()=>{
      verify.hidden=true;stageOpen=false;phone.required=false;code.required=false;phone.value="";code.value="";
    };
    if(token) {
      submit.disabled=true;
      say("عم نتحقّق من رابط التقييم…");
      api("read",{token}).then(data=>{
        fill(data);say(data.rating?"فيك تعدّل تقييمك من هون.":"");submit.disabled=false;
      }).catch(error=>{
        if(error.message==="invalid_link") {
          token="";submit.disabled=false;
          say("الرابط مو صالح. فيك تختار النجوم وتأكد التقييم برمز من المتجر.");
        } else say("ما قدرنا نحمّل تقييمك السابق. جرّب تحدّث الصفحة قبل الحفظ.");
      });
    }
    form.addEventListener("submit",async event=>{
      event.preventDefault();
      if(!form.reportValidity()||submit.disabled) return;
      if(!token&&!stageOpen) {
        stageOpen=true;verify.hidden=false;phone.required=true;code.required=true;
        submit.textContent="تأكيد وحفظ التقييم";phone.focus();return;
      }
      submit.disabled=true;codeError.hidden=true;
      try{
        if(!token){
          const validated=await api("verify_code",{phone:phone.value,code:code.value});
          if(!/^[a-f0-9]{64}$/.test(validated.token)) throw new Error("invalid_code");
          token=validated.token;closeVerification();
        }
        const data=await api("save",{token,rating:Number(form.elements.rating.value),comment:form.elements.comment.value,share_comment:form.elements.share_comment.checked});
        fill(data);say("انحفظ تقييمك. شكراً إلك!");
        status.setAttribute("tabindex","-1");status.focus();
      }catch(error){
        if(error.message==="invalid_code"){
          codeError.textContent="تأكّد من الرقم والرمز. إذا الرمز قديم، اطلب واحد جديد.";
          codeError.hidden=false; code.focus();
        }else if(error.message==="invalid_link"){
          token="";say("الرابط مو صالح. اضغط إرسال وأكّد التقييم برمز من المتجر.");
        }else say("ما انحفظ التقييم. جرّب مرة تانية.");
      }finally{submit.disabled=false;}
    });
  }
  function ownerShare() {
    const open=$("sr-share-open"), dialog=$("sr-share-dialog");
    if(!open || !dialog || typeof dialog.showModal!=="function") return;
    const login=$("sr-share-login"), invite=$("sr-share-invite"), owner=$("sr-share-owner");
    const result=$("sr-share-result"), url=$("sr-share-url"), status=$("sr-share-status");
    let session="", generation=0;
    const say=message=>{status.textContent=message;};
    function clearInvite() {result.hidden=true;url.value="";invite.reset();}
    function render() {
      login.hidden=!!session;owner.hidden=!session;
      say(session?"بعد استلام الطلب، أنشئ رابط خاص من رقم الزبون.":"سجّل دخول بحساب إدارة المتجر.");
    }
    function forget() {
      generation++;session="";login.reset();clearInvite();render();
    }
    open.hidden=false;
    open.addEventListener("click",()=>{render();dialog.showModal();});
    $("sr-share-close").addEventListener("click",()=>dialog.close());
    dialog.addEventListener("close",()=>{generation++;clearInvite();login.elements.password.value="";});
    $("sr-share-logout").addEventListener("click",forget);
    login.addEventListener("submit",async event=>{
      event.preventDefault();
      const btn=login.querySelector("button");
      if(btn.disabled) return;
      const attempt=++generation;
      btn.disabled=true;
      const pending=signIn(login.elements.email.value,login.elements.password.value);
      login.elements.password.value="";
      try{
        const candidate=await pending;
        await ensureOwner(candidate);
        if(attempt!==generation||!dialog.open) return;
        session=candidate;render();invite.elements.phone.focus();
      }catch(error){
        if(attempt===generation && dialog.open) say(error.message==="login_required"?
          "تأكّد من بيانات حساب إدارة المتجر.":"تعذّر تسجيل الدخول. جرّب مرة تانية.");
      }finally{btn.disabled=false;}
    });
    invite.addEventListener("submit",async event=>{
      event.preventDefault();
      const btn=invite.querySelector("button");
      if(btn.disabled||!session) return;
      const attempt=++generation;
      btn.disabled=true;result.hidden=true;url.value="";
      try{
        const data=await api("admin_invite",{phone:invite.elements.phone.value},session);
        if(attempt!==generation||!dialog.open) return;
        if(!/^[a-f0-9]{64}$/.test(data.token)) throw new Error("server");
        url.value=customerLink(data.token);invite.reset();result.hidden=false;say("الرابط جاهز للنسخ.");
        $("sr-share-copy").focus();
      }catch(error){
        if(attempt!==generation||!dialog.open) return;
        if(error.message==="login_required"){forget();say("انتهت الجلسة. سجّل دخول من جديد.");}
        else say(error.message==="invalid_phone"?"تأكد من كتابة رقم واتساب كامل.":"تعذّر إنشاء الرابط. جرّب مرة تانية.");
      }finally{btn.disabled=false;}
    });
    const nativeShare=$("sr-share-native");
    nativeShare.hidden=typeof navigator.share!=="function";
    nativeShare.addEventListener("click",async()=>{
      if(!url.value||nativeShare.disabled) return;
      const intendedUrl=url.value;
      nativeShare.disabled=true;
      try{
        const result=await shareLink(intendedUrl);
        if(!dialog.open || url.value!==intendedUrl) return;
        if(result==="copied") say("تم نسخ الرابط الخاص.");
        if(result==="manual"){url.focus();url.select();say("حدّدت الرابط. فيك تنسخه هلأ.");}
      }finally{nativeShare.disabled=false;}
    });
    $("sr-share-copy").addEventListener("click",async()=>{
      if(!url.value) return;
      try{await navigator.clipboard.writeText(url.value);say("تم نسخ الرابط.");}
      catch{url.focus();url.select();say("حدّدت الرابط. فيك تنسخه هلأ.");}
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
  if(mode==="customer") {customer();publicShare();ownerShare();} else if(mode==="admin") admin(); else home();
})();
