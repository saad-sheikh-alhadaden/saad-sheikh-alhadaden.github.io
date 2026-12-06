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
    const token=new URLSearchParams(location.hash.slice(1)).get("token")||"";
    if(!/^[a-f0-9]{64}$/.test(token)) return;
    const form=$("sr-review"), status=$("sr-status"), submit=form.querySelector("button");
    const ratings=[...form.querySelectorAll("input[name=rating]")];
    const showStars=()=>{const picked=Number(form.elements.rating.value);ratings.forEach(i=>i.nextElementSibling.textContent=Number(i.value)<=picked?"★":"☆");};
    form.addEventListener("change",showStars);
    const fill=data=>{
      if(data.rating) form.elements.rating.value=String(data.rating);
      form.elements.comment.value=data.comment||"";
      form.elements.share_comment.checked=!!data.share_comment;
      submit.textContent=data.rating?"حفظ التعديل":"إرسال التقييم";
      showStars();
    };
    status.textContent="عم نتحقّق من رابط التقييم…";
    api("read",{token}).then(data=>{
      fill(data); form.hidden=false;
      status.textContent=data.rating?"فيك تعدّل تقييمك من هون.":"";
    }).catch(error=>{
      status.textContent=error.message==="invalid_link"?"الرابط مو صالح. استخدم الرابط اللي وصلك من المتجر.":"تعذّر تحميل التقييم. جرّب تحدّث الصفحة.";
    });
    form.addEventListener("submit",async event=>{
      event.preventDefault();
      if(!form.reportValidity()||submit.disabled) return;
      submit.disabled=true;
      try{
        const data=await api("save",{token,rating:Number(form.elements.rating.value),comment:form.elements.comment.value,share_comment:form.elements.share_comment.checked});
        fill(data);status.textContent="انحفظ تقييمك. شكراً إلك!";
        status.setAttribute("tabindex","-1");status.focus();
      }catch{status.textContent="ما انحفظ التقييم. جرّب مرة تانية.";}
      finally{submit.disabled=false;}
    });
  }
  function admin() {
    const login=$("sr-login"), invite=$("sr-invite"), status=$("sr-status"), list=$("sr-admin-feedback");
    let session="";
    const adminAPI=(op,args)=>api(op,args,session);
    function logout() {
      session=""; login.reset(); invite.reset(); list.replaceChildren(); $("sr-link").value="";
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
        const resp=await fetch(service+"/auth/v1/token?grant_type=password",{
          method:"POST",headers:{apikey:key,"Content-Type":"application/json"},credentials:"omit",
          cache:"no-store",referrerPolicy:"no-referrer",signal:AbortSignal.timeout(10000),
          body:JSON.stringify({email:login.elements.email.value.trim(),password:login.elements.password.value})
        });
        login.elements.password.value="";
        const data=await resp.json();
        if(!resp.ok||!data.access_token) throw new Error("login_required");
        session=data.access_token;
        const feedback=await adminAPI("admin_feedback");
        login.hidden=true;$("sr-administration").hidden=false;status.textContent="";
        showFeedback(feedback);
      }catch(error){failed(error,"ما قدرنا نفتّح لوحة التقييمات. جرّب مرة تانية.");}
      finally{btn.disabled=false;}
    });
    invite.addEventListener("submit",async event=>{
      event.preventDefault();
      const btn=invite.querySelector("button");if(btn.disabled) return;btn.disabled=true;
      $("sr-invite-result").hidden=true;$("sr-link").value="";
      try{
        const result=await adminAPI("admin_invite",{phone:invite.elements.phone.value});
        if(!/^[a-f0-9]{64}$/.test(result.token)) throw new Error("server");
        $("sr-link").value="https://saad1910.com/store-review/#token="+result.token;
        $("sr-invite-result").hidden=false;invite.reset();status.textContent="الرابط جاهز للنسخ.";
      }catch(error){failed(error,error.message==="invalid_phone"?"تأكد من كتابة رقم واتساب كامل.":"تعذّر إنشاء الرابط. جرّب مرة تانية.");}
      finally{btn.disabled=false;}
    });
    $("sr-copy").addEventListener("click",async()=>{
      try{await navigator.clipboard.writeText($("sr-link").value);status.textContent="تم نسخ الرابط.";}
      catch{$("sr-link").focus();$("sr-link").select();status.textContent="حدّدت الرابط. فيك تنسخه هلأ.";}
    });
    $("sr-logout").addEventListener("click",()=>{logout();status.textContent="تم تسجيل الخروج.";});
  }
  const mode=document.body.dataset.srMode;
  if(mode==="customer") customer(); else if(mode==="admin") admin(); else home();
})();
