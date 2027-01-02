/* Only the embedded storefront conversation. Never changes the Worker, quote or basket. */
const installSaadShowerPhotos = (frame, photos, stylesheet) => {
  const d=frame.contentDocument, w=frame.contentWindow, thread=d?.querySelector('#chat #thread');
  if (!thread || thread.hasAttribute('data-saad-photos-ready')) return;
  thread.setAttribute('data-saad-photos-ready','');
  if (stylesheet) {
    const link=d.createElement('link');
    link.rel='stylesheet'; link.href=stylesheet; d.head.append(link);
  }
  const normalized=s=>String(s||'').replace(/[\u064B-\u065F\u0670ـ]/g,'').replace(/[أإآ]/g,'ا')
    .replace(/[؟?!.،:()]+/g,' ').replace(/\s+/g,' ').trim();
  const names='حمام|شاور|شور|دش|دوش|بانيو';
  const phrase=new RegExp('(^|\\s)(?:ال)?خلاط (?:ال)?('+names+')(?=$|\\s)','u');
  const short=new RegExp('^(?:لل|ال)?('+names+')$','u');
  const mode=s=>/(?:^|\s)(?:ال)?(?:دفن|مخفي|مخبية)(?:$|\s)/u.test(s) ? 'دفن'
    : /(?:^|\s)(?:ال)?(?:ظاهر|طاهر|خارجي)(?:$|\s)/u.test(s) ? 'ظاهر' : '';
  const already=/تاسيس جديد|جديد من الصفر|لسا ما ركبنا|السواد مركب|القلب مركب|بد[كي] وجه|بد[كي] بياض/u;
  const constraints=/\d|(?:^|\s)(?:مخرجين|مخرج|مخارج|خطين|كروم|ذهبي|اسود|ابيض|black|rose gold|روز جولد|روز غولد|ميزانية|سعر)(?:$|\s)/iu;
  const prompt2='تمام، خلاط دوش دفن. السواد (قلب الدفن) مركّب بالحيط، ولا التأسيس جديد؟';
  function route(body) {
    const q=normalized(body.question);
    const customerQ=q.replace(/^(?:مرحبا|اهلا(?: وسهلا)?|صباح الخير|مسا الخير|مساء الخير)(?: فيك)? /u,'');
    if (/^(?:(?:ممكن |فيك )?(?:بعتلي|ابعثلي|ابعتلي|اعطيني|عطيني|هات) |(?:شو|وين) )?(?:رابط|لينك) (?:موقع(?:كم|كن|كون)?|الموقع|المتجر)(?: (?:الالكتروني|الرسمي|سعد|تبعكن))?$/u.test(customerQ)) {
      return {answer:'هاد رابط متجر سعد الإلكتروني.',links:[{name:'افتح متجر سعد',url:'https://saad1910.com/'}]};
    }
    const fitQ=customerQ.toLowerCase().replace(/ة/g,'ه').replace(/ى/g,'ي').replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15));
    // A cart display is not a confirmed invoice, and a cached number is not today's rate.
    const currencyQ=/سعر (?:ال)?صرف|سعر الدولار|(?:تغير|ارتفع|نزل) (?:ال)?صرف|الدولار اغلي|الدولار ارخص|فرق (?:ال)?صرف/u.test(fitQ);
    const stageQ=/طلب|فاتوره|سله|اغراض/u.test(fitQ);
    if((currencyQ||/مبلغ|قيمه|السعر|فاتوره|بدفع|فرق/u.test(fitQ))&&stageQ&&
       !/استرجاع|استرداد|ارجاع|تسريب|كفال|انخصم|سحبوا|دفعت|سددت/u.test(fitQ)){
      const noConfirmQ=fitQ.replace(/بعد ما اكدت|اول ما اكدت|وقت ما اكدت/gu,'');
      if(/ما اكد|ما تاكد|لسا ما|مو م(?:و)?كد|قبل (?:ال)?تاكيد|فاتور[هه] (?:مبدئيه|بدائيه)|مسوده|بس حاط/u.test(noConfirmQ)){
        return {answer:'إذا القطع بس بالسلة أو عندك فاتورة مبدئية وما تأكّد الطلب، المبلغ بالليرة مو مثبت. راجع الإجمالي الظاهر بالسلة وقت تأكيد الطلب، لأنه ممكن يتغيّر إذا تغيّر سعر التحويل.'};
      }
      if(currencyQ&&/اكدت|تاكد (?:ال)?طلب|تاكيد (?:ال)?طلب|الفاتوره النهائيه|فاتورتي النهائيه|ثبت/u.test(fitQ)&&
       /بكرا|بعد|تغير|فرق|الدولار اغلي|ثبت/u.test(fitQ)){
        return {answer:'بعد ما فريق سعد يأكّد الطلب والمبلغ النهائي بالليرة، ما بيتغيّر هالمبلغ لمجرّد إن سعر الصرف تغيّر بعدها. إذا اللي عندك بس رقم بالسلة أو فاتورة مبدئية، لسه مو تأكيد نهائي.'};
      }
    }
    if(/^(?:سعر (?:ال)?صرف|(?:قديش|كم|اديه|شو) سعر (?:ال)?صرف)(?: |$)/u.test(fitQ)&&!stageQ&&
       !/القانون|توقع|السوق السودا|الصراف|مصرف|بلد|سعر رسمي|ليش|كيف|غيرو|بدل/u.test(fitQ)){
      return {answer:'السلة بتحتسب الإجمالي بالليرة حسب سعر التحويل المعروض فيها وقت الطلب. ما فيني أكّد رقم اليوم من المحادثة؛ الرقم اللي ظاهر بالسلة عندك هو المرجع قبل التأكيد.'};
    }
    const fitPrev=normalized(String(body.context||'').split('\n').reverse().find(line=>/^الزبون\s*:/u.test(line))?.replace(/^الزبون\s*:\s*/u,'')||'').toLowerCase();
    const fitWC=/تواليت|مرحاض|كرسي حمام|كرسي معلق/u;
    const roundLink={name:'مقاس التواليت المعلّق راوند',url:'https://saad1910.com/wall-toilet-round/'};
    if((fitWC.test(fitQ)||fitWC.test(fitPrev))&&
       /المساحه (?:كلها|الكليه)|العرض (?:كله|الكلي)|عرض (?:الفتحه|المكان)|(?:محل|مكان) عرضو|بين (?:الحيطين|الجدارين)/u.test(fitQ)&&
       /(?:^| )36 ?(?:سم|سنتيمتر|cm)?(?= |$)/u.test(fitQ)&&
       !/سعر|كفال|استلمت|ارجاع|تسريب/u.test(fitQ)){
      return {answer:'عرض الكرسي مو هو عرض مكان التركيب المطلوب. إذا الفراغ كله 36 سم والكرسي عرضه 36 سم، ما بيضل أي فراغ عالجوانب. قلّي العرض الصافي بين الحيطين بعد التبليط والعمق المتاح، وخلّي الفني يتأكد من مخطط الموديل والمسافات قبل الشراء.'};
    }
    // Only the two exact Round/Cube models have the new white internal-bidet choice.
    const wcRound=/راوند|round|مدور|دايري|دائري/u, wcCube=/كيوب|cube|مربع/u;
    const wcInternal=/شطاف(?:ه)? (?:ال)?داخلي|شطاف(?:ه)? (?:ال)?مدمج|شطاف (?:جوا|داخل)|شطاف(?:ه)? من جوا/u;
    const wcGuard=/بدون (?:ال)?شطاف|ما بدي شطاف|مو (?:ال)?شطاف داخلي|كفال|استلمت|وصلني|شريت|اشتريت|تنظيف|تسريب|تركيب شطاف على|صيان|عطل|خلاط|خزان/u;
    const wcPrev=fitPrev.replace(/ة/g,'ه').replace(/ى/g,'ي');
    // Jewel has its own verified white-only catalog option; preserve exact follow-up context.
    const jewelModel=/(?:^| )(?:ال)?(?:جوهره|jewel|s[ .]*t[ .]*801(?: w)?)(?= |$)/iu;
    const jewelFloor=t=>jewelModel.test(t)&&fitWC.test(t)&&!/معلق|مدور|مربع|كيوب|راوند|مقارنه|الفرق بين/u.test(t);
    const jewelFollow=/^(?:طيب |و ?|تمام )?(?:مع )?(?:ال)?شطاف(?:ه)? (?:ال)?(?:داخلي|مدمج)(?: (?:كم|قديش|شو|بكم|السعر|بصير|بيصير|سعره|بيطلع|بيكلف|بس))*$/u.test(fitQ)&&jewelFloor(wcPrev)&&!wcGuard.test(wcPrev);
    if(wcInternal.test(fitQ)&&(jewelFloor(fitQ)||jewelFollow)&&!wcGuard.test(fitQ)&&
       !/اسود|black|ذهبي|دهبي|gold|عاجي|بيج|رمادي|gray|grey|برونز|bronze|روز|rose|زهري|pink|اخضر|green|ازرق|blue/u.test(fitQ)&&
       (!jewelFollow||!/اسود|black|رمادي|gray|gold|ذهبي|دهبي|روز|rose|زهري|pink/u.test(wcPrev))){
      const p=typeof products==='object'&&products?products['floor-toilet-st-801-w']:null;
      const links=[{name:'تواليت أرضي جوهرة S.T 801 W',url:'https://saad1910.com/floor-toilet-st-801-w/'}];
      if(p?.defaultColor==='WHITE'&&Object.hasOwn(p.colorLabels||{},'WHITE-BIDET')&&Number.isFinite(p.price)&&Number.isFinite(p.prices?.['WHITE-BIDET'])&&p.prices['WHITE-BIDET']>p.price){
        return {answer:'جوهرة S.T 801 W الأبيض: $'+p.price+' بدون الشطاف و$'+p.prices['WHITE-BIDET']+' مع الشطاف الداخلي (إضافة $'+(p.prices['WHITE-BIDET']-p.price)+'). فعّل خيار «إضافة شطّاف داخلي» بصفحة القطعة قبل الإضافة للسلة؛ التوفّر بحاجة تأكيد.',links};
      }
      return {answer:'راجع صفحة تواليت جوهرة لنتأكد من خيار الشطاف الداخلي وسعره قبل الطلب.',links};
    }
    const wcFollow=!fitWC.test(fitQ)&&fitWC.test(wcPrev)&&wcInternal.test(wcPrev)&&
      /شطاف/u.test(fitQ)&&/رمادي|gray|ابيض|white|مدور|مربع|راوند|كيوب/u.test(fitQ);
    if((fitWC.test(fitQ)&&wcInternal.test(fitQ)||wcFollow)&&!wcGuard.test(fitQ)){
      const shape=wcRound.test(fitQ)||wcCube.test(fitQ)?fitQ:wcFollow?wcPrev:fitQ;
      const round=wcRound.test(shape), cube=wcCube.test(shape);
      const wall=/معلق/u.test(fitQ)||wcFollow&&/معلق/u.test(wcPrev);
      const gray=/رمادي|gray/u.test(fitQ);
      const otherColor=/اسود|black|ذهبي|دهبي|gold|عاجي|بيج|ivor|برونز|bronze|روز|rose/u.test(fitQ);
      if(wall&&(round||cube)&&!/ارضي|بابلز|bubbles|ميلانو|نيرو|جوهرة|جوهره|ارابيسك|عربي/iu.test(fitQ)&&!otherColor){
        const models=[...(round?[['wall-toilet-round','المدوّر','49 × 36']]:[]),...(cube?[['wall-toilet-cube','المربّع','52 × 36']]:[])];
        // Read exact option and prices from the current storefront catalog, not old training numbers.
        const catalog=typeof products==='object'&&products?products:{};
        const links=models.map(([key,label])=>({name:'التواليت '+label+(gray?' الرمادي':' الأبيض'),url:'https://saad1910.com/'+key+(gray?'-gray':'')+'/'}));
        if(gray){
          const rows=models.map(([key,label])=>[label,catalog[key+'-gray']]);
          if(rows.every(([,p])=>p?.defaultColor==='GRAY'&&!Object.hasOwn(p.colorLabels||{},'WHITE-BIDET')&&Number.isFinite(p.price))){
            return {answer:'بالرمادي، '+rows.map(([label,p])=>label+' $'+p.price).join('، ')+'، وما في خيار شطاف داخلي بصفحات هالموديلات الرمادية. الخيار موجود بالأبيض؛ الشطاف اليدوي منفصل.',links};
          }
          return {answer:'ما فيني أؤكد خيار الشطاف الداخلي بالرمادي من المحادثة. راجع صفحة الموديل المحدد.',links};
        }
        const rows=models.map(([key,label,size])=>[label,size,catalog[key]]);
        if(rows.every(([, ,p])=>p?.defaultColor==='WHITE'&&Object.hasOwn(p.colorLabels||{},'WHITE-BIDET')&&Number.isFinite(p.price)&&Number.isFinite(p.prices?.['WHITE-BIDET']))){
          return {answer:rows.map(([label,size,p])=>label+' الأبيض '+size+' سم (عمق × عرض)، $'+p.price+' بدون الشطاف و$'+p.prices['WHITE-BIDET']+' مع الشطاف الداخلي (إضافة $'+(p.prices['WHITE-BIDET']-p.price)+').').join(' ')+' عند الطلب فعّل خيار «إضافة شطّاف داخلي» بصفحة القطعة قبل الإضافة للسلة. الشطاف اليدوي منفصل.',links};
        }
        return {answer:'راجع صفحة الموديل للتأكد من خيار الشطاف الداخلي وسعره قبل الطلب.',links};
      }
      return {answer:'الشطاف الداخلي غير الشطاف اليدوي. قلّي اسم الموديل أو العرض اللي بدك ياه لنتأكد من خيار الشطاف الداخلي قبل الطلب.'};
    }
    if(fitWC.test(fitQ)&&/معلق/u.test(fitQ)&&/خزان دفن/u.test(fitQ)&&
       /شطاف(?:ه)? يدوي|شطاف (?:ال)?بارد/u.test(fitQ)&&
       !/بدون|ما بدي|مو شطاف|كفال|استلمت|وصلني|اشتريت|تسريب/u.test(fitQ)){
      return {answer:'في ثلاث قطع منفصلة: كرسي معلّق، خزان دفن، وشطاف يدوي مستقل لخط مي بارد. هاي أمثلة من الكتالوج، مو تأكيد إنها بتركب على تأسيسك. قلّي مقاس الحيّز وإذا خزان الدفن مركّب أو لسا، لنتأكد قبل الطلب.',
        links:[roundLink,{name:'خيارات خزان دفن GROHE',url:'https://saad1910.com/grohe-cistern/'},{name:'شطاف يدوي كروم مع محبس',url:'https://saad1910.com/bidet-sprayer-set-with-shut-off-valve/'}]};
    }
    const ferrariFitName=/(?:^| )(?:فيراري|فراري|ferrari)(?= |$)/u;
    if((ferrariFitName.test(fitQ)||ferrariFitName.test(fitPrev)&&/هالموديل|هاد الموديل|شاشته|هالشاور/u.test(fitQ))&&
       /شاشه|شاشته|عداد الحراره/u.test(fitQ)&&/ضغط|تدفق|كهربا|بار|ضعيف/u.test(fitQ)&&
       !/كفال|صيان|عطل|شريته|اشتريت|استلمت|وصلني|بطلت|وقفت|ما عادت/u.test(fitQ)){
      return {answer:'شاشة الشاور الذكي بتعتمد على تدفّق المي، والضغط الضعيف ممكن يمنعها تشتغل. بصفحة فيراري ما في حدّ ضغط منشور للشاشة، فما فيني أعطيك رقم محدّد لهالموديل. إذا المي عندك ضعيفة، خَلّي الفني يقيس الضغط أثناء جريانها، ومنقارن القياس بمواصفات الموديل قبل الطلب.',
        links:[{name:'مواصفات شاور فيراري',url:'https://saad1910.com/shower-ferrari/'}]};
    }
    if(/(?:^| )(?:فيراري|فراري|ferrari)(?= |$)/u.test(fitQ) &&
       !/الفرق بين|قارن|مقارن|كفال|صيان|عطل/u.test(fitQ) &&
       /فتحات?|التوصيل|التمديد|الارتفاع|ارتفاع|المسافه/u.test(fitQ)) {
      const range='بشاور فيراري، الكتالوج بيحدّد ارتفاع فتحات التوصيل من الأرض النهائية بين 90 و110 سم. هاد غير المسافة بين الفتحتين.';
      return {answer:range+(/(?:^| )70(?= |سم|cm|$)/u.test(fitQ)
        ?' إذا الـ70 سم هي الارتفاع من الأرض، فهي أقل من النطاق. وإذا قصدك بين الفتحتين، ما فيني أكّد التركيب من هالقياس لحاله. قلّي كيف قسته.'
        :' قلّي القياس اللي عندك من الأرض النهائية لمركز فتحات المي. والمسافة بين الفتحتين منأكدها حسب مخطط التركيب.'),
        links:[{name:'مواصفات شاور فيراري',url:'https://saad1910.com/shower-ferrari/'}]};
    }
    if(/(?:^| )(?:ال)?(?:كبسه|زر الشطف|لوح الشطف)(?:ها)?(?= |$)/u.test(fitQ)&&
       /خزان|سيفون|مخفي|كروهي|غروهي|grohe/u.test(fitQ)&&
       /لحال|عندي|مركب|قديم|توافق|بتركب|بدل|تبديل/u.test(fitQ)&&
       !/كفال|عطل|خرب|عالق|علق|استلمت|راجع|كيف فك|كيف بركب|تسريب/u.test(fitQ)) {
      return {
        answer:'إذا الخزان راكب، '+(/كروم|chrome/u.test(fitQ)?'لون الكروم لحاله ما بيحدّد التوافق. ':'مو كل كبسة بتركب على كل خزان. ')+
          'قلّي ماركة وموديل الخزان، أو ابعت لخدمة العملاء صورة الكبسة القديمة والكود إذا ظاهر، ومنتأكد من القطعة قبل الطلب.'+
          (/بدي (?:ال)?خزان|(?:مع|و)خزان/u.test(fitQ)?' وإذا بدك خزان جديد مع الكبسة، قلّي لنعطيك الخيار المناسب.':''),
        links:[{name:'صفحة خزان دفن GROHE',url:'https://saad1910.com/grohe-cistern/'}]
      };
    }
    if(/(?:^| )(?:بالجمله|للجمله|تاجر|تجار)(?= |$)|(?:^| )بيع جمله(?= |$)/u.test(fitQ)&&
       /اشتري|بدي|طلب|موديل|قطع|كيف|ترتيب|بتبيع|حد ادني|اقل شي|توريد/u.test(fitQ)&&
       !/سعر|كفال|ارجاع|استرداد|استلمت|وصلني|شحنه ما وصلت|مو بالجمله|مو تاجر/u.test(fitQ)) {
      return {
        answer:'للجملة الحد الأدنى 12 قطعة بالمجموع، وفيك تختار موديلات مختلفة؛ مو لازم 12 من نفس الموديل. للتنسيق مع السيد أحمد تواصل معنا مع اسمك واسم المعرض وموقعه، والموديلات والكميات اللي بدك ياها.',
        links:[{name:'التنسيق مع معرض المناخلية',url:'https://wa.me/963944881127'}]
      };
    }
    // Store addresses should not depend on conversational inference.
    const placeQuestion = /^(?:(?:و?وين|فين|اين) (?:في|موجود(?:ين|ه|ة)?|صار) |(?:و?وين|فين|اين) |(?:شو|ما(?: هو)?) )?(?:(?:ال)?(?:موقع|عنوان|عناوين|فروع|فرع|معرض|مقر)(?:ات)?(?:كم|كن|كون)?(?: (?:ال)?(?:شرك[ةهت]|متجر|محل|معرض|مقر|فرع|فروع)(?:ت?(?:كم|كن|كون))?)?(?: (?:الرئيسي|بدمشق|في دمشق|سعد|المناخلية|عين ترما))?|(?:ال)?(?:شرك[ةهت]|متجر|محل)(?:ت?(?:كم|كن|كون))?|انتو)$/u;
    const asksWhere = /^(?:و?وين|فين|اين|شو|ما(?: هو)?)(?: |$)/u.test(customerQ);
    const branchName = /عين ترما|المناخلي[ةه]/u;
    const branchIntent = /^(?:و?وين|فين|اين|شو|ما(?: هو)?) (?:موقع |عنوان |مكان )?(?:فرع |معرض )?(?:عين ترما|المناخلي[ةه])$/u;
    const addressQ=customerQ.replace(/ (?:بالضبط|تماما)$/u,'');
    if ((asksWhere && placeQuestion.test(addressQ) || branchIntent.test(addressQ) || /^(?:عنوان|موقع) (?:الشركة|المعرض|المقر الرئيسي)$|^عنوان(?:كم|كن|كون)$|^فروع(?:كم|كن|كون)$/u.test(addressQ)) &&
        !/الكتروني|رابط|اونلاين|ويب|سايت|النت/u.test(addressQ)) {
      const main='المعرض الرئيسي بدمشق: شارع الملك فيصل، مقابل قوس المناخلية.';
      const second='فرع ريف دمشق: عين ترما، دوّار السفينة.';
      return {
        answer:/عين ترما/u.test(addressQ)?second:(branchName.test(addressQ)||/الرئيسي$/u.test(addressQ)?main:main+' '+second),
        links:[{name:'العناوين والخريطة',url:'https://saad1910.com/branches/#contact'}]
      };
    }
    const mainBranch=/(?:المناخلي[ةه]|فرع (?:ال)?رئيسي|معرض (?:ال)?رئيسي|فرع دمشق)/u;
    const ainBranch=/عين ترما/u;
    const prevVisit=normalized(String(body.context||'').split('\n').reverse().find(l=>/^الزبون\s*:/u.test(l))?.replace(/^الزبون\s*:\s*/u,'')||'');
    const branchInfo={name:'الفروع والخريطة',url:'https://saad1910.com/branches/#contact'};
    if(/^(?:و?بدمشق وين|و?وين بدمشق|و?(?:ب)?المناخلي[ةه] وين|و?وين (?:ب)?المناخلي[ةه])$/u.test(addressQ)&&ainBranch.test(prevVisit)&&/فرع|معرض|وين|مرق|زور|بتفتح/u.test(prevVisit)) {
      return {answer:'المعرض الرئيسي بدمشق: شارع الملك فيصل، مقابل قوس المناخلية.',links:[branchInfo]};
    }
    if(mainBranch.test(customerQ)!==ainBranch.test(customerQ)&&/دوام|فاتح|بتفتح|بتسكر|الجمعة|(?:مرق|زور|اجي).*(?:بكرا|اليوم|الساع[ةه])/u.test(customerQ)&&!/اجتماع|موعد خاص|حجز|شحن|توصيل/u.test(customerQ)) {
      const isAin=ainBranch.test(customerQ);
      const address=isAin?'فرع عين ترما: ريف دمشق، دوّار السفينة.':'معرض المناخلية بدمشق: شارع الملك فيصل، مقابل قوس المناخلية.';
      return {answer:address+' الدوام العادي من '+(isAin?'10':'8:30')+' الصبح لـ6 المسا بالشتا و7 بالصيف. الفرع مسكّر الجمعة وأيام العيدين.',links:[branchInfo]};
    }
    // Answer brand-only questions directly, without substituting a product or brand.
    const groheName = '(?:(?:ماركة|شركة|براند|البراند) )?(?:(?:ال)?(?:جروهي|غروهي|كروهي|قروهي)|grohe)';
    const milanoCompareName = '(?:(?:ماركة|شركة|براند|البراند) )?(?:(?:ال)?ميلانو(?: ايطالي[اةه]?)?|milano(?: italy)?)';
    const preferenceLead = '(?:(?:ايهما|ايهن|اي واحد|مين|شو) (?:احسن|افضل|الافضل|بتفضل(?:وا)?|بتختار(?:وا)?|بتنصح(?:ني|ونا)?)|بتفضل(?:وا)?|بتنصح(?:ني|ونا)?)';
    const compareLead = '(?:شو الفرق بين|الفرق بين|قارن(?:لي| لي)? بين|مقارنه? بين|مقارنة بين)';
    const optionJoin = '(?:ولا|او|ام|مقابل|versus|vs)';
    const lhs=groheName, rhs=milanoCompareName;
    const pair = '(?:'+lhs+' '+optionJoin+' '+rhs+'|'+rhs+' '+optionJoin+' '+lhs+')';
    const betweenPair = '(?:'+lhs+' و ?'+rhs+'|'+rhs+' و ?'+lhs+')';
    const compareTail = '(?: (?:للحمام|بالحمام|بشكل عام|من ناحية الجودة|من حيث الجودة|بالجودة|لحمام فخم))?';
    const comparison = new RegExp('^(?:(?:'+preferenceLead+' )?'+pair+'|'+compareLead+' '+betweenPair+'|'+preferenceLead+' بين '+betweenPair+')'+compareTail+'$', 'iu');
    const compareQuestion = normalized(q).replace(/^(?:مرحبا|اهلا|صباح الخير|مسا الخير|مساء الخير)(?: فيك)? /u,'');
    const lastCompareTurn = String(body.context||'').split('\n').at(-1)?.toLocaleLowerCase('ar') || '';
    const followupPreference = new RegExp('^(?:'+preferenceLead+')'+compareTail+'$', 'iu').test(compareQuestion) &&
      /(?:grohe|جروهي|غروهي|كروهي|قروهي)/iu.test(lastCompareTurn) && /(?:milano|ميلانو)/iu.test(lastCompareTurn);
    if(comparison.test(compareQuestion)||followupPreference) return {answer:"من ناحية الجودة، جروهي علامة أوروبية معروفة بمستواها العالي. وبنظرنا، ميلانو إيطاليا بتقدّم جودة ما بتقلّ عنها، مع تصاميم أجرأ وخطوط أبعد عن المألوف.\n\nإذا بدّك حمّام فخم إلو شخصية، من تفاصيل الخلاط لشكل الشاور، فاختيارنا إلك ميلانو إيطاليا."};
    const groheTopic = new RegExp(
      '^(?:' + groheName +
      '|(?:شو|ايش|ما) (?:رايك|رايكم|تقييمك|تقييمكم|نصيحتك) (?:ب ?|في |عن |حول |بالنسبة ل ?)?' + groheName +
      '|(?:بتنصحني|بتنصحوني|بتنصح) (?:ب ?|في |عن )?' + groheName +
      '|(?:شو(?: هي)?|مين|ما هي|احكيلي عن|احكي لي عن|خبرني عن|عرفني على|what is|tell me about) ' + groheName +
      '|' + groheName + ' (?:منيحة|منيح|كويسة|كويس|بتنصحني فيها))$', 'iu');
    if (groheTopic.test(customerQ.replace(/ (?:للحمام|بالحمام|بشكل عام)$/u,''))) {
      return {
        answer:'جروهي ماركة معروفة بالأدوات الصحية. إذا عم تختار للحمّام، المهم تختار الموديل اللي بيناسب تركيبك. قلّي شو القطعة اللي بدّك ياها وبشفلك شو عنا.',
        links:[{name:'قسم GROHE بمتجر سعد',url:'https://saad1910.com/grohe/'}]
      };
    }
    const turns=String(body.context||'').split('\n').map(normalized);
    const users=turns.filter(l=>l.startsWith('الزبون ')).map(l=>l.slice(7));
    const last=users.at(-1)||'';
    const lastBot=turns.filter(l=>l.startsWith('المساعد ')).at(-1)||'';
    const milano = /\bmilano\b|(?:^|\s)(?:ال|ل|لل|ب|بـ|بال|و|وال|ـ)?ميلانو(?=$|\s)/iu.test(q);
    const brandName = '(?:(?:(?:شركة|علامة|ماركة|براند|البراند) )?(?:(?:ال)?ميلانو(?: (?:ايطالي[اةه]?|italy))?|milano(?: italy)?))';
    const brandIntro = '(?:(?:و?مين|من|شو|ما)(?: (?:هي|هو|هني|هنن|بتكون|بيكون|يعني|معناها|قصة))?|عرفني على|عرفونا على|احكيلي عن|احكي لي عن|خبرني عن|who is|what is|tell me about)';
    const brandIdentity = new RegExp('^(?:' + brandIntro + ' ' + brandName + '|' + brandName + ' (?:مين|شو (?:هي|يعني)))$', 'iu');
    const milanoOverview = new RegExp(
      '^(?:' + brandName + '|(?:شو|ايش|ما) (?:رايك|رايكم|تقييمك|تقييمكم) (?:ب ?|في |عن )?' + brandName +
      '|(?:شو|ايش) (?:عندك|عندكن|عندكم|متوفر|في عندك|في عندكن|في عندكم) من ' + brandName +
      '|(?:شو|ايش|ما هي) (?:ال)?(?:بضايع|منتجات|اصناف|تشكيلة) ' + brandName +
      '|(?:بضايع|منتجات|اصناف|تشكيلة) ' + brandName + ')$', 'iu');
    const agency = /وكال[هة]|وكيل|(?:^|\s)وكلا(?:[ءؤئ])?(?:ها|هن|هم|نا|كن|كم)?(?=$|\s)|موزع|حصري|exclusive|distribut(?:or|ion)|agent/iu.test(q);
    const why = /(?:^|\s)(?:و?ليش|لماذا|ليه|شو سبب|ما سبب|why)(?=$|\s)/iu.test(q);
    const choice = /اخت(?:رت|رنا|يار)|اعتمد|اخدت|تعامل|cho(?:ose|se)|select/iu.test(q);
    const afterAgency = /الوكيل والموزع الحصري المعتمد.*milano italy/iu.test(lastBot);
    const related = /الوكال[هة]|اختيارها|اختارتها|اختروها|اختياركم|اخترتوها|اخترتوهن|اخترتو|اخترتا/iu.test(q);
    const shortWhy = /^(?:ليش(?: هي| هيك)?|وليش|ليه|لماذا|why)$/iu.test(q);
    const commercial = /سعر|اسعار|تكلف|كلف[هة]|كفال|ضمان|warranty|price|تركيب|مخرج|مخارج|موديل|خلاط|كاتالوج|كتالوج|catalog|صور[هة]|وثيق[هة]|شهاد[هة]|certificate/iu.test(q);
    const agencyReply = 'شركة سعد شيخ الحدادين هي الوكيل والموزّع الحصري المعتمد لـ Milano Italy للأدوات الصحية في سوريا.';
    const milanoRange = 'عنا من Milano Italy خلاطات للمطبخ والحمّام، أطقم خلاطات، شاورات وكراسي تواليت، بالإضافة لخلاطات الدفن.';
    const productBrandQ=customerQ.replace(/ (?:بشكل عام|عموما)$/u,'');
    const justAskedMilano=milanoOverview.test(last.replace(/^(?:مرحبا|اهلا(?: وسهلا)?|صباح الخير|مسا الخير|مساء الخير) /u,'').replace(/ (?:بشكل عام|عموما)$/u,''));
    const contextualAgency=justAskedMilano&&/(?:ميلانو|milano)/iu.test(lastBot)&&
      /^(?:و?مين|من) (?:وكلا(?:[ءؤئ])?ها|وكيلها|الوكيل|وكيل(?:كن|كم|ها)?|موزعها) (?:بسوريا|في سوريا|بالسوريا)$/u.test(customerQ);
    if(contextualAgency) return {answer:agencyReply};
    if (brandIdentity.test(productBrandQ) || milanoOverview.test(productBrandQ)) {
      return {answer:'ميلانو إيطاليا علامة إيطالية للأدوات الصحية. ' + milanoRange + ' ' + agencyReply};
    }
    if (!commercial) {
      // A shared name does not establish a shared brand or distribution territory.
      if(milano&&agency){
        const namesake=/(?:^| )(?:ميلانو|milano) (?:تبع |تبعت |الخاصة ب |فرع )?(?:دبي|dubai|الامارات|uae)(?= |$)/iu.test(q);
        const abroad=/(?:^| )(?:ب(?:لبنان|العراق|الاردن|الامارات|دبي|السعودية|تركيا|مصر|الكويت|قطر|البحرين|عمان)|(?:في|ب) (?:لبنان|العراق|الاردن|الامارات|دبي|السعودية|تركيا|مصر|الكويت|قطر|البحرين|عمان)|(?:in )?(?:lebanon|iraq|jordan|dubai|uae|saudi arabia|turkey|egypt|kuwait|qatar|bahrain|oman))(?= |$)/iu.test(q);
        if(namesake)return {answer:'ميلانو دبي أو الإمارات مو بالضرورة نفس علامة Milano Italy. ابعتلنا صورة الشعار أو اسم الموديل لنتأكد من الشركة المقصودة. المعلومة المؤكدة عنا هي وكالتنا لـ Milano Italy في سوريا، مو لعلامة تانية بتتشابه بالاسم.'};
        if(abroad)return {answer:'المعلومة المؤكدة عنا هي وكالتنا لـ Milano Italy في سوريا. ما عندي معلومات موثّقة عن الوكيل بالبلد التاني، وما فيني أكّد وكالة خارج سوريا.'};
      }
      const storyReply = 'اخترنا Milano Italy لتصاميمها العصرية، وجرأة خطوطها، وأناقة تفاصيلها.';
      if (why && (milano || afterAgency && (related || shortWhy)) &&
        (choice || agency || related || shortWhy || /^(?:ليش|لماذا|ليه|why)\s+(?:ال)?(?:ميلانو|milano)(?:\s+(?:ايطاليا|italy))?$/iu.test(q))) {
        return {answer:milano && agency ? agencyReply + ' ' + storyReply : storyReply};
      }
      if (milano && agency) return {answer:agencyReply + ' ' + milanoRange};
    }
    // Do not mistake a compatibility question about an existing core for a new installation.
    const technical=q.replace(/ة/g,'ه').replace(/ى/g,'ي');
    const exactGrohe=/(?:^| )(?:ال)?(?:جروهي|غروهي|كروهي|قروهي|grohe)(?= |$)/iu.test(technical);
    const concealedCore=/(?:^| )(?:ال)?(?:قلب|سواد)(?= |$)/u.test(technical);
    const exterior=/(?:^| )(?:ال)?(?:وجه|بياض|واجهه|غطا|غطاء)(?= |$)/u.test(technical);
    const fit=/يركب|تركب|بيفوت|بيناسب|يمشي|متوافق|توافق|بدل|تبديل|بلا تكسير|بدون تكسير/u.test(technical);
    const noCore=/(?:ما عندي|ما عندنا|ما في|ما فيه|لسه ما|لسا ما|مو مركب|مش مركب|بدون) (?:ال)?(?:قلب|سواد)|(?:قلب|سواد)(?: [\p{L}\d-]+){0,4} (?:مو مركب|مش مركب|مو راكب|مش راكب)/u.test(technical);
    const serviceIntent=/كفال|ضمان|رجع|رد المصاري|استرجاع|وصلني غلط/u.test(technical);
    if(exactGrohe&&concealedCore&&exterior&&fit&&!noCore&&!serviceIntent){
      const crossBrand=/(?:^| )(?:ال)?(?:ميلانو|milano|شميتد|شميت|schmidt)(?= |$)/iu.test(technical);
      const old=/قديم|من زمان|\b(?:33964000|33964001|33963000|33961000)\b/u.test(technical);
      return {
        answer:(crossBrand?'ما فينا نأكد إنّ وجه ماركة تانية بيركب على قلب غروهي المركّب. أغلب خيارات ميلانو وشميتد بتجي قلب ووجه مع بعض. ':
          old?'قلب غروهي القديم إله وجوه بتوافق جيله، ومو كل وجه جديد بيركب عليه. ':
          'توافق وجه غروهي بيعتمد على موديل القلب وجيله وعدد المخارج. ')+
          'قبل الشراء، ورجينا صورة الوجه القديم وصورة القلب إذا ظاهر، وقلّي عدد المخارج. هيك فينا نتأكد إذا في وجه مطابق بيركب على القلب الحالي من دون تكسير.',
        links:[{name:'قسم خلاطات وملحقات غروهي',url:'https://saad1910.com/grohe/'}]
      };
    }

    const oldTrimBrand=/(?:^| )(?:ال)?(?:ميلانو|milano|شميتد|شميت|schmidt)(?= |$)/iu;
    const usersPrev=users.slice(-3).join(' ').replace(/ة/g,'ه').replace(/ى/g,'ي');
    const oldTrim=(t)=>oldTrimBrand.test(t)&&/(?:^| )(?:ال)?(?:قلب|سواد)(?= |$)/u.test(t)&&/(?:^| )(?:ال)?(?:وجه|بياض|واجهه)(?= |$)/u.test(t)&&/قديم|مركب|بالحيط/u.test(t);
    const measure=/شو لازم قيس|شو بقيس|كيف قيس|شو القياس|شو لازم اقيس|ما بعرف الكود|ما بعرف الموديل/u.test(technical);
    if(!serviceIntent&&!noCore&&!exactGrohe&&((oldTrim(technical)&&/لحال|يركب|تركب|تكسير|اكسر|بدل/u.test(technical))||(measure&&oldTrim(usersPrev)&&!/(?:^| )(?:ال)?(?:جروهي|غروهي|كروهي|grohe)(?= |$)/iu.test(usersPrev)))) {
      return {answer:'فينا نتأكد إذا في بياض متوافق مع السواد المركّب قبل ما نقرر تبديل الطقم. ابعتلنا صورة واضحة للبياض القديم وللسواد إذا ظاهر، وقلّي عدد المخارج. إذا مراكز الخلاط والمحوّل ظاهرة، قيس المسافة من مركز الخلاط لمركز المحوّل (من محور لمحور) من دون فك أو تكسير. ما فينا نضمن التوافق قبل فحص الموديل؛ وإذا ما لقينا وجه مطابق، بيكون تبديل السواد والبياض هو الخيار البديل.'};
    }

    const recent=users.slice(-3).join(' ');
    const isBath=users.slice(-3).some(l=>l.match(phrase)?.[2]==='بانيو');
    const entryMode=mode(q), previousMode=mode(recent);
    const explicit=q.match(phrase), bare=q.match(short);
    const showerTopic=phrase.test(last)||short.test(last)||lastBot.includes('تمام خلاط دوش')||
      lastBot.includes('خلاط دفن للدوش')||lastBot.includes('فهمت عليك خلاط دوش');
    const exactMode=/^(?:(?:ال)?(?:دفن|مخفي|ظاهر|طاهر|خارجي))$/u.test(q);
    const hadClarifier=lastBot.includes('خلاط دوش او بانيو')||lastBot.includes('خلاط دوش دفن')||lastBot.includes('خلاط دوش ظاهر');
    if (exactMode&&hadClarifier&&entryMode==='دفن') return {answer:prompt2,choices:['السواد مركّب','التأسيس جديد']};
    if (explicit||bare&&(showerTopic||previousMode==='دفن')) {
      const mount=entryMode||previousMode;
      if (mount==='دفن'&&!already.test(q)&&!already.test(recent)&&!constraints.test(q)) return {answer:prompt2,choices:['السواد مركّب','التأسيس جديد']};
      const finalName=explicit?.[2]==='بانيو'||bare?.[1]==='بانيو'?'خلاط بانيو بمصب':'خلاط دوش';
      const text=explicit?q.replace(phrase, (_,gap)=>gap+finalName):finalName;
      return {question:text+(entryMode||!mount?'':' '+mount)};
    }
    if (hadClarifier&&already.test(q)&&q.length<70) return {question:(isBath?'خلاط بانيو بمصب دفن. ':'خلاط دوش دفن. ')+q};
    if (hadClarifier&&/^(?:للدوش بس|مع مصب بانيو)$/u.test(q)) return {question:'خلاط دوش ظاهر '+q};
    return null;
  }

  const owned=(value,type)=>{
    if (typeof value!=='string'||!value.trim()) return null;
    try{
      const u=new URL(value,w.location.href);
      if (u.origin!==w.location.origin||u.username||u.password) return null;
      if (type==='image'&&!/^\/assets\/[a-z\d][a-z\d._-]*\.(?:webp|avif|png|jpe?g)$/i.test(u.pathname)) return null;
      if (type==='product'&&(!/^\/(?:[a-z\d-]+\/)+$/i.test(u.pathname)||u.pathname.startsWith('/assistant/'))) return null;
      return u.href;
    } catch { return null; }
  };
  const finishAliases={
    'ذهبي':'GOLD','دهبي':'GOLD','براش جولد':'BRUSHED GOLD','ذهبي مفرش':'BRUSHED GOLD',
    'روز غولد':'ROSE GOLD','روز جولد':'ROSE GOLD','كروم':'CHROME','رمادي':'GRAY','اسود':'BLACK'
  };
  function photoFor(card) {
    if (!card||typeof card.sku!=='string') return null;
    const product=Object.hasOwn(photos,card.sku)?photos[card.sku]:null;
    const finish=[card.catalogVariant,card.variant].map(normalized).map(x=>finishAliases[x]||x.toUpperCase().replace(/[-_]/g,' '))
      .find(x=>product&&Object.hasOwn(product,x));
    const catalog=finish?product[finish]:null;
    const image=owned(card.image||'', 'image')||owned(catalog||'', 'image');
    const page=owned(card.url||'', 'product')||(product?owned('/'+card.sku+'/', 'product'):null);
    if (!image&&!page) return null;
    return {image,page,label:String(card.name||'').slice(0,200)};
  }
  const photoByMessage=new WeakMap();
  const open=(href,label,className)=>{
    const a=d.createElement('a');a.textContent=label;a.href=href;a.target='_blank';a.rel='noopener noreferrer';a.className=className;
    return a;
  };
  function addPhoto(button,photo) {
    if (button.parentElement?.classList.contains('saad-mini-product')) return;
    const card=d.createElement('div');card.className=photo.image?'saad-mini-product':'saad-mini-product saad-mini-no-photo';
    const wrap=d.createElement('div');wrap.className='saad-mini-copy';
    button.before(card);wrap.append(button);
    if(photo.image){
      const large=open(photo.image,'','saad-mini-photo');
      large.setAttribute('aria-label','كبّر صورة '+photo.label);
      const img=d.createElement('img');img.src=photo.image;img.alt=photo.label;img.loading='lazy';img.decoding='async';
      img.addEventListener('error',()=>{large.remove();card.classList.add('saad-mini-no-photo');},{once:true});
      large.append(img);card.append(large);
    }
    if(photo.page)wrap.append(open(photo.page,'صفحة القطعة','saad-mini-details'));
    card.append(wrap);
  }
  function decorate() {
    for(const s of thread.querySelectorAll('.saad-pack [data-role="accessory"]')){
      const bySku=photoByMessage.get(s.closest('.msg.bot'));
      if (!bySku) continue;
      for(const b of s.querySelectorAll('button[data-control]')){
        if (b.parentElement?.classList.contains('saad-mini-copy')) continue;
        const photo=bySku.get(b.dataset.control);
        if(photo)addPhoto(b,photo);
      }
    }
  }
  const observe=new w.MutationObserver(decorate);
  observe.observe(thread,{childList:true,subtree:true});

  // Keep the worker's own rendered conversation, choices, prices, and cart.
  // Normalise only the public conversation request; decorate only its accessory response.
  const native=w.fetch.bind(w);
  async function prismaStatus(data,signal) {
    const q=normalized(data.question);
    const prisma=/(?:^| )(?:بريزما|بريسما|prisma)(?= |$)/iu;
    const qDigits=q.replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15));
    const named=prisma.test(q);
    const barrel=/(?:^| )(?:ال)?برميل(?:يه|ية)?(?= |$)|freestanding/iu.test(q);
    const clearSize=/(?:^| )(?:بعرض|عرض(?:ها|ه)?|بقطر|قطر(?:ها|ه)?|(?:فتحه|فتحة) (?:عرضها )?|ما (?:تزيد|بتزيد) عن|حدها|حتى) ?36(?: ?(?:سم|سنتيمتر|cm))?(?= |$)/iu.test(qDigits)||/(?:^| )36 ?(?:سم|سنتيمتر|cm) (?:بال)?عرض(?= |$)/iu.test(qDigits);
    const needsFit=clearSize&&(barrel||named&&/بديل|متل|مثل|نفس (?:الفكره|الفكرة|الستايل|شكل (?:ال)?برميل)|(?:بس|شي) متوفر/u.test(q))&&
      !/روكيا|روتشيا|roccia|ولا|مقارن[هة]|الفرق بين|صباب|خلاط|جرن حط|فوق الرخام|استلمت|وصلني|شريت|اشتريت|كفال|صيان|ارجع|استبدال/u.test(q);
    const fitReply='لعرض 36 سم ما بقدر أكّد بديل برميل قائم بنفس المقاس من الكتالوج. جرن الحط مو نفس التركيب؛ إذا بيناسبك خيار فوق سطح، فيني فرجيك أجران بهالمقاس.';
    if(needsFit&&!named)return {answer:fitReply};
    if(!named||!needsFit&&(/روكيا|روتشيا|roccia|ولا|مقارن[هة]|الفرق بين|صباب|خلاط|بديل/u.test(q)||
       !(/^(?:بريزما|بريسما|prisma)$/iu.test(q)||/مغسل|برميل|صور|ورجي|فرجي|اعرض|اطلب|اشتري|متوفر|تتوفر|موجود|خلصت|كمية|كميه|بدي/u.test(q)))) return null;
    const url=new URL('/prisma-freestanding-basin/',w.location.origin).href;
    const page={name:'صفحة مغسلة بريزما وصورها',url};
    let answer='هاي صفحة مغسلة بريزما وصورها. فيك تشوف حالة التوفّر فيها.';
    try {
      const r=await native(url,{signal,cache:'no-store'});
      if(r.ok) {
        const doc=new w.DOMParser().parseFromString(await r.text(),'text/html');
        const offers=[...doc.querySelectorAll('script[type="application/ld+json"]')].flatMap(s=>{
          try{const item=JSON.parse(s.textContent);return item['@type']==='Product'?[item.offers].flat():[];}catch{return [];}
        });
        if(offers.length&&offers.every(o=>o?.url===url&&/^https?:\/\/schema\.org\/OutOfStock$/u.test(o.availability))) {
          answer='مغسلة بريزما نفدت كميتها حالياً، فما فيك تطلبها هلّق. صورها ومواصفاتها بعدها موجودة بصفحتها.';
        }
      }
    } catch { /* Do not invent inventory when the live listing cannot be verified. */ }
    return {answer:needsFit?answer+' '+fitReply:answer,links:[page]};
  }

  // Preserve named sold-out models and explicit finishes without returning orderable cards.
  async function namedStockPhoto(data,signal) {
    const clean=t=>normalized(t).toLowerCase().replace(/ة/g,'ه').replace(/ى/g,'ي');
    const q=clean(data.question);
    const model=t=>/(?:^| )(?:love|لوف|خلاط (?:ال)?قلب)(?= |$)/iu.test(t)?'love':/(?:^| )(?:dragon|دراجون|دراغون|خلاط (?:ال)?تنين)(?= |$)/iu.test(t)?'dragon':'';
    const intent=t=>/خلاط|مغسل|عندك|عندكن|متوفر|موجود|ورجي|فرجي|صور|نفد|خلص|مخلص|لون|سعر|بدي|اطلب/u.test(t);
    const service=t=>/كفال|ضمان|صيان|تصليح|تسريب|استرجاع|استبدال|استلمت|وصلني|شريت|اشتريت/u.test(t);
    if(service(q)||/فرق بين|مقارنه|بديل/u.test(q))return null;
    const last=String(data.context||'').split('\n').reverse().find(l=>/^الزبون\s*:/u.test(l))?.replace(/^الزبون\s*:\s*/u,'')||'';
    const photoFollow=/(?:ورجيني|فرجيني|اعرضلي|بدي شوف|هات) (?:صورته|صورتها|الصور)(?: بس)?$/u.test(q);
    const explicitPhoto=/(?:^| )(?:صوره|صور|الصوره|الصور)(?= |$)/u.test(q);
    let key=model(q);
    if(!key&&photoFollow&&intent(clean(last)))key=model(clean(last));
    if(!key||!intent(q))return null;
    const url=new URL('/'+key+'/',w.location.origin).href;
    const title=key==='love'?'خلاط القلب LOVE':'خلاط DRAGON';
    const links=[{name:'صفحة '+title+' وصوره',url}];
    const unknown={answer:'هاي صفحة '+title+' وصوره. ما فيني أكّد التوفّر حالياً.',links};
    try {
      const response=await native(url,{signal,cache:'no-store'});
      if(!response.ok||response.url&&response.url!==url)return unknown;
      const doc=new w.DOMParser().parseFromString(await response.text(),'text/html');
      const p=JSON.parse(doc.querySelector('script#store-product-schema[type="application/ld+json"]')?.textContent||'null');
      if(!p||p.url!==url||String(p.model).toLowerCase()!==key)return unknown;
      const out=o=>/^https?:\/\/schema\.org\/OutOfStock$/u.test(o?.availability||'');
      const inStock=o=>/^https?:\/\/schema\.org\/InStock$/u.test(o?.availability||'');
      if(key==='love'&&p['@type']==='Product'&&p.offers?.url===url){
        if(!out(p.offers))return inStock(p.offers)?null:unknown;
        const image=owned(Array.isArray(p.image)?p.image[0]:p.image,'image');
        return {answer:'خلاط القلب LOVE نفدت كميته حالياً، بس فيك تشوف صوره على صفحة القطعة.',links:(photoFollow||explicitPhoto)&&image?[{name:'صورة خلاط القلب LOVE',url:image},...links]:links};
      }
      if(key==='dragon'&&p['@type']==='ProductGroup'&&Array.isArray(p.hasVariant)){
        const finishOf=t=>/\bblue\b|(?:^| )(?:ال)?ازرق(?= |$)/iu.test(t)?'BLUE':/رمادي|\bgr[ae]y\b/iu.test(t)?'GRAY':/ذهبي|دهبي|\bgold\b/iu.test(t)?'GOLD':/اسود|\bblack\b/iu.test(t)?'BLACK':'';
        const finish=finishOf(q)||(photoFollow&&model(clean(last))==='dragon'?finishOf(clean(last)):'');
        if(!finish)return null;
        const variant=p.hasVariant.find(x=>String(x.color).toUpperCase()===finish);
        if(!variant)return {answer:'اللون المطلوب مو ضمن ألوان خلاط DRAGON بالكتالوج. فيك تشوف الألوان الفعلية بصفحة القطعة.',links};
        const exact=new URL(url);exact.searchParams.set('color',finish);
        if(variant.url!==exact.href||variant.offers?.url!==exact.href)return unknown;
        if(inStock(variant.offers))return null;
        if(!out(variant.offers))return unknown;
        const img=owned(Array.isArray(variant.image)?variant.image[0]:variant.image,'image');
        const label={GRAY:'الرمادي',GOLD:'الذهبي',BLACK:'الأسود'}[finish]||finish;
        return {answer:'اللون '+label+' من خلاط DRAGON نفدت كميته حالياً. فيك تشوف صورته، بس مو متاح للطلب.',links:[...(img?[{name:'صورة DRAGON '+label,url:img}]:[]),{name:'صفحة اللون '+label,url:exact.href}]};
      }
      return unknown;
    } catch {return unknown;}
  }


  // Exact named customer requests: preserve the requested photo and the
  // separate drinking-water line. Do not infer water modes or availability.
  async function exactNamedPhoto(data,signal) {
    const q=normalized(data.question).toLowerCase().replace(/ة/g,'ه').replace(/ى/g,'ي');
    if(/كفال|ضمان|صيان|تصليح|تسريب|استرجاع|استبدال|استلمت|وصلني|شريت|اشتريت|فرق بين|مقارنه/u.test(q))return null;
    const nobili=/(?:^| )(?:نوبيلي|نوبيلى|nobili)(?= |$)/iu.test(q)&&/خلاط|مجلي|صور|ورجي|فرجي|متوفر|عندك/u.test(q);
    const ferrari=/(?:^| )(?:فيراري|فراري|ferrari)(?= |$)/iu.test(q);
    const head=ferrari&&/(?:^| )(?:راس|رأس|طاسه) (?:ال)?(?:دش|دوش|شاور)(?= |$)/u.test(q)&&/(?:^| )(?:ال)?كروم(?= |$)|\bchrome\b/iu.test(q);
    const full=ferrari&&!head&&/(?:شاور|دوش|دش) (?:فيراري|فراري|ferrari)/iu.test(q)&&/كامل/u.test(q)&&/رمادي|\bgr[ae]y\b/iu.test(q)&&/ورجي|فرجي|صور|اعرض/u.test(q)&&!/راس|رأس|طاسه/u.test(q);
    if(!nobili&&!head&&!full)return null;
    async function read(slug,expected) {
      const url=new URL('/'+slug+'/',w.location.origin).href;
      const response=await native(url,{signal,cache:'no-store'});
      if(!response.ok||response.url&&response.url!==url)return null;
      const doc=new w.DOMParser().parseFromString(await response.text(),'text/html');
      const p=JSON.parse(doc.querySelector('script#store-product-schema[type="application/ld+json"]')?.textContent||'null');
      if(!p||p['@type']!=='Product'||p.url!==url||!expected.test(String(p.name)))return null;
      const images=[p.image].flat().map(x=>owned(x,'image')).filter(Boolean);
      return {p,url,images,button:doc.querySelector('#'+slug+' button[data-add-cart]')};
    }
    const out=o=>/^https?:\/\/schema\.org\/OutOfStock$/u.test(o?.availability||'');
    const exactOffer=(o,item)=>o?.url===item.url&&o.priceCurrency==='USD'&&Number.isFinite(Number(o.price))&&Number(o.price)>0;
    const dollars=o=>'$'+Number(o.price).toLocaleString('en-US',{maximumFractionDigits:2});
    const link=(name,url)=>({name,url});
    if(nobili){
      const slug='nobili-3in1-kitchen-mixer', page=new URL('/'+slug+'/',w.location.origin).href;
      const links=[link('صفحة نوبيلي',page)];
      const unknown={answer:'هاي صفحة نوبيلي. ما فيني أكّد التوفّر من المحادثة هلّق.',links};
      try{
        const n=await read(slug,/\bNobili 3in1\b/i);
        if(!n||!exactOffer(n.p.offers,n))return unknown;
        if(!out(n.p.offers))return null;
        const photo=n.images[0];if(photo)links.unshift(link('صورة نوبيلي الكروم',photo));
        let answer='خلاط مجلى ثلاثي نوبيلي نفدت كميته حالياً، بس صوره بعدها موجودة.';
        if(/بديل/u.test(q)&&/(?:شرب|خط منفصل)/u.test(q)){
          const sh=await read('shurity-3in1-kitchen-mixer',/\bShurity 3in1\b/i).catch(()=>null);
          const o=sh?.p.offers;
          if(sh&&exactOffer(o,sh)&&!out(o)&&sh.button&&!sh.button.hasAttribute('disabled')&&!sh.button.hasAttribute('data-stock-unavailable')&&/كروم/u.test(sh.p.description||'')&&/مياه الشرب/u.test(sh.p.description||'')&&sh.images[0]){
            answer+=' كبديل بخط مي شرب منفصل، خلاط شوريتي الثلاثي كروم ظاهر متاح للطلب بالكتالوج بسعر '+dollars(o)+'. من دون ما نفترض إنو الفلتر مرفق.';
            links.push(link('صورة شوريتي الكروم',sh.images[0]),link('صفحة شوريتي',sh.url));
          }else answer+=' ما قدرت أكّد بديل متاح بخط مي شرب منفصل هلّق.';
        }
        return {answer,links};
      }catch{return unknown;}
    }
    const slug=head?'head-shower-ferrari':'shower-ferrari';
    const page=new URL('/'+slug+'/',w.location.origin).href;
    const links=[link(head?'صفحة رأس دش فيراري':'صفحة شاور فيراري الكامل',page)];
    const unknown={answer:'هاي صفحة الموديل الصحيح. ما قدرت أكّد الصورة أو المواصفات المطلوبة حالياً.',links};
    try{
      const item=await read(slug,head?/Head Shower Ferrari/i:/شاور فيراري Shower Ferrari/i);
      if(!item)return unknown;
      const offer=head?[item.p.offers].flat().find(o=>String(o?.name).toLowerCase()==='chrome'):item.p.offers;
      const photo=item.images.find(x=>head?/\/ferrarihead-chrome\.webp$/i.test(new URL(x).pathname):/\/shower-ferrari-refresh-gray-1-[a-z0-9]+\.webp$/i.test(new URL(x).pathname));
      if(!photo||!exactOffer(offer,item))return unknown;
      links.unshift(link(head?'صورة رأس دش فيراري كروم':'صورة شاور فيراري الرمادي',photo));
      const answer=head?'هاد رأس دش فيراري العلوي لحالو، كروم، سعره '+dollars(offer)+'. وصفه بالكتالوج رأس دش دائري، وما بيأكّد وجود شلال؛ منتأكد من المواصفات قبل الطلب. مو نفس الشاور الكامل.':'هاد شاور فيراري الكامل بالرمادي، سعره '+dollars(offer)+'. هاي صورته وصفحته، والتوفّر والتركيب بحاجة تأكيد.';
      return {answer,links};
    }catch{return unknown;}
  }

  // If the assistant's narrow matching misses a catalog color, show verified
  // individual listings. Never treat these cards as a bundle or fit guarantee.
  const colorPages={
    concealed:{
      'Rose Gold':['lunaire-digital-blus-concealed-shower','st-r-concealed-basin'],
      Black:['eclipse-flow-concealed-shower','eclipse-flow-concealed-basin']
    },
    surface:['java-mix-shower-mixer','java-mix-mini-basin-mixer']
  };
  const colorLabels = new Map([
    ['اسود','Black'],['الاسود','Black'],['black','Black'],
    ['روز جولد','Rose Gold'],['روز غولد','Rose Gold'],['روز گولد','Rose Gold'],['rose gold','Rose Gold'],['rose','Rose Gold'],
    ['ذهبي','Gold'],['دهبي','Gold'],['gold','Gold'],['الذهبي','Gold'],
    ['براش جولد','Brushed Gold'],['براش غولد','Brushed Gold'],['بروش جولد','Brushed Gold'],['ذهبي مفرش','Brushed Gold'],['brushed gold','Brushed Gold'],
    ['براش روز جولد','Brushed Rose Gold'],['براش روز غولد','Brushed Rose Gold'],['brushed rose gold','Brushed Rose Gold'],
    ['كروم','Chrome'],['chrome','Chrome'],['رمادي','Gray'],['gray','Gray'],['grey','Gray'],
    ['ابيض','White'],['الابيض','White'],['white','White'],['اسود وروز غولد','Black and Rose Gold'],['اسود وروز جولد','Black and Rose Gold'],
    ['black and rose gold','Black and Rose Gold'],['black & rose gold','Black and Rose Gold'],
  ]);
  const stockColor = s=>normalized(s).toLowerCase().replace(/[-_]/g,' ').replace(/^(?:اللون|لون)\s+/u,'').trim();
  const catalogColor = s=>colorLabels.get(stockColor(s))||'';
  const colorToken = new RegExp('(?:^|\\s)('+[...colorLabels.keys()].sort((a,b)=>b.length-a.length).map(x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?=$|\\s)', 'giu');
  function inSentenceColor(value) {
    const found=[...stockColor(value).matchAll(colorToken)].map(m=>colorLabels.get(m[1].toLowerCase()));
    return found.length===1 ? found[0] : '';
  }
  // Lunaire's name also matches the complete set. Keep explicit basin requests
  // on the basin and keep short continuation turns tied to that same piece.
  function lunaireBasinReply(data,index) {
    if(!index)return null;
    const sku='lunaire-digital-blus-concealed-basin';
    const explicitBasin=q=>{
      const s=normalized(q).replace(/ة/g,'ه');
      return /\blunaire digital blus\b/iu.test(s)&&/(?:^| )(?:ال)?خلاط (?:ال)?مغسله(?: |$)/u.test(s)&&
        !/طقم|(?:شاور|دوش|دش|بانيو)|(?:^| )(?:مو|مش|غير)(?: |$)/u.test(s);
    };
    const closeFollowup=q=>/^(?:و)?(?:ورجيني|فرجيني|اعرضلي|هات)(?: (?:صورتها|صورته|الصور|الصوره|الصورة))?$/u.test(normalized(q));
    const q=data.question;
    const onlyColor=catalogColor(q);
    let anchor=q, finish=inSentenceColor(q);
    if(!explicitBasin(q)){
      if(!onlyColor&&!closeFollowup(q))return null;
      const turns=String(data.context||'').split('\n').filter(l=>/^الزبون\s*:/u.test(l)).reverse();
      anchor='';
      finish=onlyColor;
      for(const line of turns) {
        const previous=line.replace(/^الزبون\s*:\s*/u,'');
        const prevColor=catalogColor(previous);
        if(explicitBasin(previous)){
          anchor=previous;
          finish=finish||inSentenceColor(previous);
          break;
        }
        if(!prevColor&&!closeFollowup(previous))break;
        finish=finish||prevColor;
      }
    }
    if(!anchor)return null;
    const rows=index.filter(p=>p.sku===sku);
    const match=resolveSaadCatalogModel(anchor,rows,()=>finish,catalogColor);
    if(!match)return null;
    if(finish&&(SAAD_COLOR_FALLBACK_STOCK[sku]||[]).some(c=>catalogColor(c)===finish)) {
      return {...match,cards:[],answer:'لون '+finish+' من خلاط مغسلة دفن لونير نفدت كميته حالياً. فيك تختار لون تاني من الموجود أو تشوف صور القطعة بصفحتها.'};
    }
    if(finish&&match.cards?.length) {
      return {...match,answer:'هاد خلاط مغسلة دفن لونير باللون '+finish+'، وهاي صورته من كتالوج سعد.'};
    }
    return match;
  }
  function catalogRows(role, finish) {
    return (SAAD_MATCHING_CATALOG[role]||[]).flatMap(card=>{
      if(finish&&catalogColor(card.variant)!==finish)return [];
      const image=owned(card.image,'image'), url=owned(card.url,'product');
      return image&&url ? [{...card,image,url,variant:catalogColor(card.variant)||card.variant}] : [];
    }).sort((a,b)=>a.cents-b.cents);
  }
  const wantsLowest = /(?:^|\s)(?:ال)?ارخص|اقل سعر|اقل الاسعار|اوطى سعر|اقتصادي|cheapest/iu;
  const legacyBathOption = /(?:^|\s)(?:مع مصب(?: بانيو)?|بمصب|حنفية بانيو)(?=$|\s)/u;
  const displayRequest = /^(?:(?:و)?(?:ورجيني|فرجيني|اعرضلي|اعرض لي|هات|بدي شوف)(?: .*)?|شو ناطر)$/u;
  function showBathConversation(body) {
    const q=normalized(body.question);
    const turns=String(body.context||'').split('\n').map(normalized).filter(x=>x.startsWith('الزبون ')).map(x=>x.slice(7));
    const prior=turns.slice(-5).join(' ');
    const direct=phrase.test(q)||legacyBathOption.test(q)&&!/^مع مصب(?: بانيو)?$/u.test(q);
    const followup=displayRequest.test(q)||Boolean(catalogColor(q))||legacyBathOption.test(q)||/^(?:ال)?ظاهر$/u.test(q);
    if(!direct&&!(followup&&phrase.test(prior)))return null;
    const mount=mode(q)||(!direct?mode(turns.slice(-3).reverse().find(x=>mode(x))||''):'');
    if(mount==='دفن')return null;
    if(/تركيب|مقاس|ضمان|كفالة|خربان|تصليح|صيانة|شو الفرق|من وين|خلاط مغسلة|خلاط تواليت|حمام كامل|طقم|مجلى|مطبخ|مجاري|اكسسوار|جرن|كابينت|خزانة|موديل\s+\S+|بلا مصب|بدون مصب|\d/u.test(q)&&!/^مع مصب(?: بانيو)?$/u.test(q))return null;
    const relevant=q+(!direct?' '+prior:'');
    if(/جروهي|غروهي|ميلانو|\b(?:milano|grohe)\b/iu.test(relevant))return null;
    const finish=catalogColor(q)||inSentenceColor(q)||(!direct?turns.slice(-3).reverse().map(t=>catalogColor(t)||inSentenceColor(t)).find(Boolean):'');
    const requestedColors=[...stockColor(q).matchAll(colorToken)];
    if(requestedColors.length>1&&!finish)return null;
    const cheapest=wantsLowest.test(q)||!direct&&wantsLowest.test(prior);
    const rows=catalogRows('surfaceBath',finish).filter((c,i,all)=>all.findIndex(x=>x.sku===c.sku)===i);
    if(!rows.length)return null;
    const variety = cheapest||finish ? [] : [
      rows.find(c=>c.sku.startsWith('clearance-')),
      rows.find(c=>c.sku.startsWith('java-')),
      rows.find(c=>!c.sku.startsWith('java-')&&!c.sku.startsWith('clearance-'))
    ].filter(Boolean);
    const cards=[...variety,...rows].filter((c,i,all)=>all.findIndex(x=>x.sku===c.sku)===i).slice(0,3);
    return {answer:(cheapest?'هاد أرخص خلاط حمّام عادي لقيته بالكتالوج، وبعده خيارات قريبة.':'هاي خيارات لخلاطات الحمّام العادية.')+(finish?' اللون: '+finish+'.':''),
      cards};
  }
  async function repairColorReply(request, result, signal) {
    const question=normalized(request.question), answer=normalized(result?.answer);
    const turns=String(request.context||'').split('\n').map(normalized).filter(x=>x.startsWith('الزبون ')).map(x=>x.slice(7));
    const narrowMiss=/ما قدرت اثبت.*(?:بنفس التشطيب|من الكتالوج)|ما لقيت موديل مطابق بهالشروط بقسم الدفن|ما تاكدنا من.*خلاط|ورجيك الصور?|ما لقيت صورة مطابقة/u.test(answer);
    if(!narrowMiss||result.bundle||result.missing)return null;
    const finish=catalogColor(question)||inSentenceColor(question)||catalogColor(result.flow15?.finish||request.flow15?.finish)||turns.slice(-3).reverse().map(t=>catalogColor(t)||inSentenceColor(t)).find(Boolean);
    if(!finish)return null;
    const recent=turns.slice(-5).join(' ');
    // Never override a brand request, mixed finish, an existing core or face-only request.
    const all=question+' '+recent;
    if(/ميلانو|جروهي|غروهي|\b(?:milano|grohe|schmidt)\b|(?:السواد|القلب) مركب|وجه بس|بياض بس|خلاط قديم|اسود (?:و|مع)روز|بروش روز|براش روز|brushed rose/i.test(all))return null;
    const flow=result.flow15||request.flow15||{};
    const state=result.state||request.state||{};
    const mount=mode(question)||({concealed:'دفن',surface:'ظاهر',exposed:'ظاهر',visible:'ظاهر'}[flow.mode])||mode(recent)||
      (/بقسم الدفن/.test(answer)?'دفن':'');
    const pair=/الدوش وخلاط المغسلة|الشاور وخلاط المغسلة|خلاط دوش.*خلاط مغسلة/u.test(answer)||
      /(?:شاور|دوش|دش|بانيو).*خلاط (?:ال)?مغسلة/u.test(question);
    const role=pair?'pair':(state.type==='shower'||state.type==='basin'?state.type:mode(question)&&/خلاط (?:ال)?مغسلة/u.test(question)?'basin':mode(question)&&/(?:دوش|شاور|بانيو)/u.test(question)?'shower':'');
    if(!role)return null;
    if(!mount){
      if(role!=='pair'||!catalogColor(question))return null;
      return {...result,answer:'في خيارات بالـ '+finish+'. حتى فرجيك القطع الصح، بدّك خلاطات دفن ولا ظاهرة؟',
        cards:[],choices:['بدي خلاطات دفن للحمّام','بدي خلاطات ظاهرة للحمّام']};
    }
    const groups=mount==='دفن'?['concealedShower','concealedBasin']:['surfaceBath','surfaceBasin'];
    const wanted=role==='pair'?groups:[groups[role==='shower'?0:1]];
    const preferred=mount==='دفن'?colorPages.concealed[finish]:colorPages.surface;
    const cards=wanted.map(group=>{
      const choices=catalogRows(group,finish);
      return (preferred&&choices.find(c=>c.sku===preferred[groups.indexOf(group)]))||choices[0];
    }).filter(Boolean);
    if(!cards.length||signal?.aborted)return null;
    let message='هاي خيارات '+(mount==='دفن'?'دفن':'ظاهرة')+' بالـ '+finish+' من كتالوج سعد.';
    if(role==='pair')message+=' هاد عرض للقطع، مو تسعير حمّام كامل.';
    if(cards.length<wanted.length)message+=' عرضت بس القطعة اللي تأكدت من لونها وصورتها.';
    const cap=Number(flow.budget||state.cap||0);
    if(cap>0&&cards.some(c=>c.cents/100>cap))message+=' في خيار فوق الميزانية المذكورة.';
    if(mount==='دفن')message+=' عدد المخارج والتوافق مع السواد المركّب بحاجة تأكيد.';
    return {...result,answer:message,cards,choices:(result.choices||[]).filter(label=>catalogColor(label)!==finish)};
  }

  let modelIndexRequest;
  function getModelIndex() {
    if (!modelIndexRequest) modelIndexRequest=native(SAAD_MODEL_INDEX_URL)
      .then(r=>r.ok?r.json():Promise.reject(Error("Catalog index unavailable")))
      .then(rows=>Array.isArray(rows)?rows.map(p=>p.sku==='toki-basin-tap'&&p.url==='/toki-basin-tap/'?
        {...p,name:p.name.replace('حنفية جرن توكي','حنفية جرن تركي'),keys:[...new Set([...p.keys,'حنفية جرن تركي'])]}:p):null)
      .catch(()=>{modelIndexRequest=undefined;return null;});
    return modelIndexRequest;
  }


  // Numbered Luxury photos are distinct variants of the same model.
  // Ottoman basin references must not turn a tap request into a basin sale.
  async function exactLuxuryOrToki(data,signal) {
    const clean=t=>normalized(t).toLowerCase().replace(/ة/g,'ه').replace(/ى/g,'ي');
    const q=clean(data.question);
    const guard=/كفال|ضمان|صيان|تصليح|تسريب|استرجاع|استبدال|استلمت|وصلني|شريت|اشتريت|فرق بين|قارن|مقارن|تركيب|كيف ركب|توافق|متوافق|بتركب|مو بدي|ما بدي|بدون|(?:^| )(?:مو|مش|غير) (?:ال)?(?:اسود|ذهبي|دهبي|كروم|black|gold|chrome)(?= |$)/u;
    const lux=t=>/(?:^| )(?:خلاط (?:ال)?مغسله لاكشوري|mixer 3 outlet luxury)(?= |$)/u.test(t);
    const tap=t=>/(?:^| )(?:حنفيه جرن (?:تركي|توكي)|toki basin tap)(?= |$)/u.test(t);
    const ottomanTap=/(?:^| )(?:ال)?حنفي[هة](?= |$)/u.test(q)&&/عثماني/u.test(q)&&
      /جرن (?:حمام )?عثماني/u.test(q)&&/ورجي|فرجي|صور|اعرض|هات/u.test(q);
    const last=clean(String(data.context||'').split('\n').reverse().find(line=>/^الزبون\s*:/u.test(line))?.replace(/^الزبون\s*:\s*/u,'')||'');
    const colorPhrase=t=>t.replace(/^(?:و ?|طيب )/u,'').replace(/^(?:اللون|لون) /u,'');
    const namedColor=t=>{
      const match=/(?:^| )(?:ال)?(اسود|black|ذهبي|دهبي|gold|كروم|chrome)(?:[- ]([12]))?(?= |$)/iu.exec(t);
      if(!match)return '';
      const colors={اسود:'BLACK',black:'BLACK',ذهبي:'GOLD',دهبي:'GOLD',gold:'GOLD',كروم:'CHROME',chrome:'CHROME'};
      return colors[match[1].toLowerCase()]+(match[2]?'-'+match[2]:'');
    };
    // An explicit rejected finish followed by one positive photo request is not a mixed-color comparison.
    const compound=t=>{
      if(!lux(t))return '';
      const excluded=t.match(/(?:^| )(?:غير|مو|مش|بدون|مختلف عن) (?:ال)?(اسود|black|ذهبي|دهبي|gold|كروم|chrome)(?= |$)/iu);
      const wanted=t.match(/(?:^| )(?:و?ورجيني|و?فرجيني|و?اعرضلي|و?هات) (?:ال)?(اسود|black|ذهبي|دهبي|gold|كروم|chrome)(?:[- ]([12]))?(?= |$)/iu);
      if(!excluded||!wanted||wanted.index<=excluded.index)return '';
      const rest=t.replace(excluded[0],' ').replace(/\s+/g,' ').trim();
      if(guard.test(rest)||/روز|rose|براش|brushed|بروش|مع لون|خلاط مجلى|شاور|ازرق|blue|ابيض|white|رمادي|gray|grey|برونز|bronze|اخضر|green|وردي|pink/u.test(rest))return '';
      const choices=[...rest.matchAll(/(?:^| )(?:و)?(?:ال)?(?:اسود|black|ذهبي|دهبي|gold|كروم|chrome)(?:[- ][12])?(?= |$)/giu)];
      const target=namedColor(wanted[0]);
      const omit=namedColor(excluded[0]);
      return choices.length===1&&target&&omit&&target.split('-')[0]!==omit.split('-')[0]?target:'';
    };
    const compoundColor=compound(q);
    if(!q||guard.test(q)&&!compoundColor)return null;
    const exactFollow=/^(?:ال)?(?:اسود|black|ذهبي|دهبي|gold|كروم|chrome)(?:[- ](?:1|2))?(?: بس)?$/iu.test(colorPhrase(q));
    const luxury=lux(q)||exactFollow&&lux(last)&&(!guard.test(last)||compound(last));
    // Keep comparisons, requests for other named models, and mixed colors on normal paths.
    const distinctColors=[...q.matchAll(/(?:^| )(?:و)?(?:ال)?(?:اسود|black|ذهبي|دهبي|gold|كروم|chrome)(?:[- ][12])?(?= |$)/giu)];
    if(luxury&&(distinctColors.length>1&&!compoundColor||/روز|rose|براش|brushed|بروش|مع لون|خلاط مجلى|شاور/u.test(q)))return null;
    if(!luxury&&!tap(q)&&!ottomanTap)return null;
    if(!luxury&&/خلاط|شاور|مقارنه|بديل/u.test(q))return null;
    const sku=luxury?'luxury-3-outlet':'toki-basin-tap';
    const index=await getModelIndex();
    const p=index?.find(x=>x.sku===sku&&x.url==='/'+sku+'/');
    const title=luxury?'خلاط مغسلة لاكشوري':'حنفية جرن تركي';
    const links=[{name:'صفحة '+title,url:'https://saad1910.com/'+sku+'/'}];
    const unknown={answer:'هاي صفحة '+title+'. ما قدرت أكّد الصورة أو السعر المطلوب حالياً.',links};
    if(signal?.aborted||!p||!Array.isArray(p.finishes))return unknown;
    const requested=luxury?(compoundColor||namedColor(exactFollow?colorPhrase(q):q)):'BRONZE';
    const otherColor=luxury?(!requested&&/ازرق|blue|ابيض|white|رمادي|gray|grey|برونز|bronze|اخضر|green|وردي|pink/u.test(q)):
      /اسود|black|كروم|chrome|رمادي|gray|ابيض|white|ذهبي|دهبي|gold|روز|rose|اخضر|green|ازرق|blue/u.test(q);
    const variants=p.finishes.filter(row=>Array.isArray(row)&&typeof row[0]==='string'&&Number.isSafeInteger(row[1])&&row[1]>0&&typeof row[2]==='string'&&row[2].startsWith('/assets/')&&!row[2].includes('..'));
    const rows=otherColor?[]:variants.filter(([v])=>luxury
      ? /^(?:GOLD|BLACK|CHROME)-[12]$/u.test(v)&&(!requested||v===requested||v.startsWith(requested+'-'))
      : v==='BRONZE');
    const choices=variants.map(([v])=>title+' '+v).slice(0,6);
    if(!rows.length)return {...unknown,answer:'اللون المطلوب مو ظاهر ضمن خيارات '+title+' بالكتالوج.',choices};
    const cards=rows.map(([variant,cents,img])=>({sku,name:luxury?p.name:'حنفية جرن تركي · Toki Basin Tap',variant,catalogVariant:variant,cents,image:'https://saad1910.com'+img,url:links[0].url}));
    return {answer:luxury?'هاي صور '+title+(requested?' باللون المطلوب':'')+'، كل بطاقة لخيار مختلف من نفس الموديل. السعر ظاهر على كل بطاقة؛ التوفّر بحاجة تأكيد.':
      'هاي حنفية جرن تركي بالبرونز، قطعة منفصلة عن الجرن. السعر الظاهر على البطاقة للقطعة الواحدة؛ التوافق مع تمديداتك والتوفّر بحاجة تأكيد.',
      cards,links,choices:rows.length>1?rows.map(([v])=>title+' '+v):[]};
  }

  // Keep the guided basin question synced with the four public catalog families.
  const basinOptions = [
    {label:'مغاسل فوم',aliases:['فوم','مغسلة فوم'],path:'/cabinet-luxury/',text:'مغاسل الفوم مع خزانة بتتفصّل حسب المقاس. شوف التصاميم بالقسم، وإذا عجبك موديل قلّي اسمه والعرض المتاح عندك.'},
    {label:'مغاسل غرانيت',aliases:['غرانيت','مغسلة غرانيت'],path:'/granite-basins/',text:'هاي مغاسل الغرانيت. بتلاقي المقاسات بصفحة كل موديل. إذا عجبك موديل، قلّي اسمه حتى ننسّق الخلاط معه.'},
    {label:'مغاسل بورسلان قطعة واحدة معلّقة',aliases:['بورسلان','بورسلان قطعة واحدة معلقة'],path:'/porcelain/',legacy:'بورسلان لحالها'},
    {label:'أجران ديكور فوق الرخام',aliases:['أجران ديكور','أجران حوض ديكور','أجران حوط ديكور'],path:'/decorative-vessel-basins/',text:'جرن الديكور يُباع لحاله، من دون سطح أو كابينة. بتقدر تركّبه فوق سطح رخام، أو فوق كابينة خشب أو فوم مجهّزة لتركيبه.'}
  ];
  const basinKey = text => normalized(text).replace(/جرانيت/g,'غرانيت').replace(/ة/g,'ه').replace(/ى/g,'ي');
  const westernDigits = text => text.replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15));
  const basinPrompt = 'شو نوع المغسلة اللي بدك ياها؟';
  const basinLink = option => ({name:option.label+' بالمتجر',url:new URL(option.path,w.location.origin).href});
  function guidedBasinChoice(data) {
    const lastBot = String(data.context||'').split('\n').reverse().find(line=>/^المساعد\s*:/u.test(line));
    if (!lastBot || basinKey(lastBot.replace(/^المساعد\s*:\s*/u,''))!==basinKey(basinPrompt)) return null;
    const q=basinKey(data.question);
    const foamWithWidth=/^(?:بدي |بدي شوف |بدنا |بدي اختار |بختار )?(?:(?:ال)?مغسله |(?:ال)?مغاسل )?فوم (?:بعرض|عرض|عرضها|عرضه) ([0-9٠-٩۰-۹]{2,3}) ?(?:سم|سنتيمتر|cm)$/iu.exec(q);
    if(foamWithWidth) {
      const width=westernDigits(foamWithWidth[1]);
      if(Number(width)>0) return {...basinOptions[0],text:'تمام، مغسلة فوم بعرض '+Number(width)+' سم. شوف التصاميم بالقسم، وقلّي أي موديل عجبك لنتأكّد من تفاصيل التفصيل.'};
    }
    return basinOptions.find(option=>[option.label,...option.aliases].some(label=>basinKey(label)===q)) || null;
  }
  function updateBasinMenu(result) {
    if (basinKey(result?.answer)!==basinKey(basinPrompt) || !Array.isArray(result.choices) ||
        !['بورسلان لحالها','مغسلة مع خزانة'].every(label=>result.choices.includes(label))) return null;
    return {...result, choices:basinOptions.map(option=>option.label)};
  }

  const mirrorSection = {name:'قسم المرايا بالمتجر',url:'https://saad1910.com/bathroom-mirrors/'};
  const mirrorModels = [
    ['led-mirror-round-70','مرآة دائرية LED · قطر 70 سم'],
    ['led-mirror-arched-80x60','مرآة مقوّسة LED · 80×60 سم'],
    ['led-mirror-rectangular-80x60','مرآة مستطيلة LED · 80×60 سم'],
    ['led-mirror-oval-80x45','مرآة بيضاوية LED · 80×45 سم'],
    ['led-mirror-oval-90x45','مرآة بيضاوية LED · 90×45 سم']
  ];
  async function decorBasinDetails(data) {
    const clean = text=>basinKey(text).replace(/،/g,' ').replace(/\s+/gu,' ').trim();
    const q=clean(data.question);
    const turns=String(data.context||'').split('\n');
    const users=turns.filter(l=>/^الزبون\s*:/u.test(l)).slice(-5).map(l=>clean(l.replace(/^الزبون\s*:\s*/u,'')));
    const replies=turns.filter(l=>/^المساعد\s*:/u.test(l));
    const lastReply=clean(replies.at(-1)||'');
    const decor = /(?:جرن|اجران)(?: (?:حوض|حوط))? ديكور|اجران فوق الرخام/u;
    const decorContext=users.some(t=>decor.test(t)) && !/(?:مغاسل? فوم|مغاسل? غرانيت|مغاسل? بورسلان)/u.test(users.at(-1)||'');
    const cabinet = /(?:كابين[هة]|كباين|كبين[هة]|خزان[هة]|خزاين|خزائن)/u;
    const custom = /تفصيل|تفصل|منفصل|بتعمل|تصنيع|بتصنع|بتسو/u;
    const mirror = /مراي[هة]|مرايا|مراه|مرايه|mirror/iu;
    const simpleMirror = /^(?:(?:بدي|بدي شوف|ورجيني|فرجيني|عرضلي|اعرضلي|هات|شو عندكن من|شو في|عندكن) )?(?:(?:ال)?مرايا|(?:ال)?مرايه|(?:ال)?مراه|mirrors?)(?: (?:للحمام|خيارات|خياراتها|صورها))?$/iu;
    // Kitchen cabinetry is not part of the foam bathroom-cabinet service.
    const kitchen = /(?:^| )(?:للمطبخ|بالمطبخ|عالمطبخ|المطبخ|مطبخ|مطابخ|المطابخ)(?= |$)/u;
    const bathroom = /(?:^| )(?:للحمام|بالحمام|الحمام|حمام|حمامات)(?= |$)/u;
    if(custom.test(q)&&cabinet.test(q)&&kitchen.test(q)&&!bathroom.test(q)) {
      return {answer:'ما منفصّل خزائن مطبخ. التفصيل عنا مخصّص لكباين الحمّام بالفوم.'};
    }
    const cabinetOnly=/(?:كابين[هة]|كبين[هة]|خزان[هة])(?: (?:فوم|معلق[هة]?|ارضي[هة]?)){0,2} (?:لحالها|لوحدها)|(?:لوحدها|لحالها) (?:الكابين[هة]|الخزان[هة])/u;
    const foam=/(?:^| )فوم(?= |$)/u.test(q);
    const priceWords=/سعر|كلف[هة]|تكلف[هة]|قديش|اديش|كم|شقد|حساب/u;
    const previous=users.at(-1)||'';
    const priceAsk=priceWords.test(q)||cabinet.test(previous)&&priceWords.test(previous)&&/قصدي|مو موديل جاهز|نفس/u.test(q);
    const floor=/(?:^| )(?:ارضي[هة]?|عالارض|ع الارض|على الارض)(?= |$)/u.test(q);
    const hanging=/(?:^| )(?:معلق[هة]?|عالحيط|ع الحيط|على الحيط|جداري[هة]?)(?= |$)/u.test(q);
    const customCabinet=custom.test(q)&&(cabinet.test(q)||decorContext&&/^(?:بتفصلو|بتفصلوا|بتفصلولي|في تفصيل|بتعملو تفصيل)$/u.test(q));
    const foamQuote=foam&&cabinet.test(q)&&priceAsk&&(cabinetOnly.test(q)||/جرن من عند|جرن تبع/u.test(q));
    if((customCabinet||foamQuote)&&!kitchen.test(q)&&!/كفال|صيان|استلمت|وصلني|تسريب|عطل/u.test(q)) {
      // The service is for SAAD vessels, not for outside basins or furniture.
      const otherBasin=/(?:جرن|مغسله)(?: [\p{L}]+){0,3} (?:من (?:محل|معرض|شركه) (?:تاني[هه]?|ثاني[هه]?|غيركن|غيركم)|من برا|مو من عندكن|مش من عندكن|من غيركن|من مكان تاني)/u.test(q);
      if(otherBasin)return {answer:'تفصيل كباين الفوم عنا مخصّص لأجران متجر سعد، مو للأجران اللي من محل تاني. فيك تشوف الأجران الموجودة بالمتجر.',links:[basinLink(basinOptions[3])]};
      const numbers=westernDigits(q);
      const marked=[...numbers.matchAll(/(?:^| )(?:بعرض|عرض(?:ها|ه)?) ([0-9]{2,3})(?: ?(?:سم|سنتيمتر|cm))?(?= |$)/giu)];
      const measured=[...numbers.matchAll(/(?:^| )([0-9]{2,3}) ?(?:سم|سنتيمتر|cm)(?= |$)/giu)];
      const widths=marked.length?marked:measured;
      const width=widths.length===1?Number(widths[0][1]):0;
      const rate='منفصّل كباين فوم لأجران متجر سعد، بسعر $2 لكل سم من عرض الكابينة، وإذا أرضية منضيف $20 ثابتة.';
      const excluded=' هاد سعر الكابينة وحدها، ما بيشمل الجرن ولا المراية. المقاس والتركيب النهائيين بحاجة تأكيد.';
      if(width>0&&priceAsk){
        const base=width*2;
        const quote=floor&&!hanging?'الكابينة الفوم الأرضية بعرض '+width+' سم بتطلع $'+(base+20)+' ($'+base+' + $20 للأرضية).':
          hanging&&!floor?'الكابينة الفوم المعلّقة بعرض '+width+' سم بتطلع $'+base+'، على أساس $2 لكل سم من العرض.':
          'الكابينة الفوم بعرض '+width+' سم: المعلّقة $'+base+'، والأرضية $'+(base+20)+'.';
        return {answer:quote+excluded+' التفصيل مخصّص لأجران متجر سعد.',links:[basinLink(basinOptions[0])]};
      }
      return {answer:rate+' الجرن بينباع لحاله. قلّي عرض الكابينة وهل بدك ياها معلّقة ولا أرضية لنحسبها.',links:[basinLink(basinOptions[0])]};
    }
    const narrowLimit = /(?:ما (?:تزيد|بتزيد|يتجاوز|تتجاوز) عن|بحد اقصى|كحد اقصى|حدها|ما تكون اعرض من) ([0-9]{2,3})(?: ?(?:سم|سنتيمتر|cm))?(?= |$)/iu.exec(westernDigits(q));
    const maxWidth = mirror.test(q)&&narrowLimit&&!/سعر|تركيب بالعرض|افقيه?|ارتفاع|طول/u.test(q)&&
      /(?:عرض|اعرض|كابين|مغسل|سم|cm)/iu.test(q) ? Number(narrowLimit[1]) : 0;
    const narrow = maxWidth>0&&maxWidth<60;
    const showMirrors = simpleMirror.test(q) ||
      (mirror.test(q)&&!/[0-9٠-٩۰-۹]|سعر|تركيب|كفال|ضمان/u.test(q)&&/ورجي|فرجي|اعرض|عندكن|خيارات|بدي شوف/u.test(q)) ||
      (lastReply.includes('مرايه')&&lastReply.includes('لتكمل')&&/^(?:اي|ايوه|ورجيني|فرجيني|هات الخيارات|شو الخيارات|ورجيني الخيارات|فرجيني الخيارات)$/u.test(q));
    if(showMirrors||narrow) {
      const index=await getModelIndex();
      const cards=[];
      // Only the two oval listings are verified at 45 cm wide in portrait.
      const models = !narrow ? mirrorModels : maxWidth>=45
        ? mirrorModels.filter(([sku])=>/^led-mirror-oval-(?:80|90)x45$/u.test(sku)) : [];
      if(Array.isArray(index)) for(const [sku,name] of models) {
        const item=index.find(p=>p.sku===sku&&p.url==='/'+sku+'/');
        const finish=item?.finishes?.find(f=>Array.isArray(f)&&typeof f[0]==='string'&&Number.isInteger(f[1])&&owned(f[2],'image'));
        if(finish)cards.push({sku,name,variant:finish[0]==='STANDARD'?'':finish[0],cents:finish[1],image:owned(finish[2],'image'),url:new URL(item.url,w.location.origin).href});
      }
      if(narrow) return {answer:cards.length
        ? 'هالخيارات البيضاوية عرضها 45 سم إذا تركّبت بالطول متل الصورة. تأكّد من عرض الحيط الصافي ومكان التثبيت قبل الاختيار.'
        : 'ما عندي خيار بعرض '+maxWidth+' سم أو أقل متأكّد منه حالياً. فيك تشوف المقاسات بقسم المرايا.',
        cards,links:[mirrorSection]};
      return {answer:cards.length?'هي خيارات من قسم المرايا. شوف الشكل والمقاس اللي بيناسب مغسلتك.':'هي خيارات المرايا ومقاساتها بقسم المرايا بالمتجر.',cards,links:[mirrorSection]};
    }
    if ((decorContext||/مغسل[هة]/u.test(q))&&/(?:شو|ايش|شو اللي) (?:بضل|بيضل|ناقص|بيلزم|لازم|بحتاج)|(?:كمل|كمّل|تكمل|تكمله) (?:ال)?مغسله/u.test(q)) {
      return {answer:'لتكمّل المغسلة، بتضلّ المراية. إذا بتحب، بفرجيك الخيارات من قسم المرايا.'};
    }
    if(decor.test(q)&&/لحال|لحالو|شو بيجي|شو بيركب|على شو|عشو|بدي|ورجيني|فقط/u.test(q)&&!/سعر|كم|\d/u.test(q)) {
      return {answer:basinOptions[3].text,links:[basinLink(basinOptions[3])]};
    }
    return null;
  }

  function afterSalesReply(data) {
    const q=normalized(data.question).toLowerCase().replace(/ة/g,'ه').replace(/ى/g,'ي');
    const order=/(?:^| )(?:وصلن[يي]|وصلتن[يي]|استلمت(?:ها|ه)?|شريت(?:ها|ه)?|اشتريت(?:ها|ه)?|اخدت(?:ها|ه)?|اخذت(?:ها|ه)?|دفعت|طلبت(?:ها|ه|و)?)(?= |$)|من عندكن|من عندكون|فاتورت[يي]/u.test(q);
    // A requested different finish is not evidence that the delivered finish was wrong.
    const wrong=/غير (?:مطابق|اللي طلبت|يلي طلبت|اللون اللي طلبت)|مو (?:مطابق|اللي طلبت|يلي طلبت|نفس (?:الطلب|اللون))|(?:مو|مش|مانو) (?:متل|مثل) ما طلبت|ب(?:لون|مقاس) غلط|قطعه غلط|لون مختلف عن (?:اللي طلبت|يلي طلبت|اللون اللي طلبت|اللون يلي طلبت|طلبي|الطلب|المطلوب)|بعثتولي شي غلط/u.test(q)||/(?:^| )(?:استلمت|وصلني|وصلتني)(?: (?:ال)?(?:خلاط|منتج|قطعه))? غير اللون يلي طلبت/u.test(q);
    const differentColor=/لون مختلف/u.test(q);
    const matchingReceipt=/(?:^| )(?:متل|مثل|نفس) ما طلبت|(?:^| )(?:مطابق لطلبي|مطابق للطلب|اللون صحيح|اللون اللي طلبته|اللون يلي طلبته)(?= |$)/u.test(q);
    const uncertainMatch=/(?:ما|مو|مش|مانو) (?:وصلني|اجاني|استلمت|كان|متل|مثل|نفس|مطابق|اللون صحيح)/u.test(q);
    const defect=/تغير (?:لونو|لونه|لونها|اللون)|تقشر|خرب(?:ت)?|(?:فيه|فيها|طلع) (?:عيب|تهريب|كسر)|صار (?:ينقط|يسرب)|(?:^|(?<!ما)(?<!ما عاد) )و?صار (?:في|عندي) (?:تسريب|تهريب)(?= |$)|عطل/u.test(q);
    const buying=/(?:^| )(?:اشتري|اشتريه|اشتريها|اطلب|قبل الشرا|قبل ما اشتري|لسا ما شريت)(?= |$)/u.test(q);
    const returning=/(?:^| )(?:ارجع(?:ه|ها|و)?|رجع(?:ه|ها|و)?|ارجاع|استرجاع|استرداد)(?= |$)|(?:ارجع|رجع) (?:الخلاط|القطعه|المنتج)|ترجعولي المصاري/u.test(q);
    const exchanging=/(?:^| )(?:بدل(?:ه|ها|و)?|بتبدل(?:وه|وها|ولي|وه؟)?|بدلولي|تبديل|استبدال)(?= |$)/u.test(q);
    const bareExchange=/^(?:طيب )?(?:(?:بدي|فيني|ممكن|فيكن|كيف بدي) )?(?:بدله|بدلها|بدلو|بدل (?:ال)?(?:خلاط|قطعه|منتج)(?: (?:بانيو|مغسله|تواليت|مجلي|دش|شاور))?(?: [a-z-]*[0-9٠-٩]+[a-z0-9-]*)?)$/u.test(q);
    const terms={name:'سياسة المتجر',url:'https://saad1910.com/store-policy/'};
    const answer=text=>({answer:text,links:[terms]});
    const warranty=/كفال|ضمان/u;
    const invoice=/فاتور[هةت]/u;
    const date=/بتبلش|بتبدا|بتنحسب|بداي[هة]|من (?:استلام(?:ي)?|تاريخ|وقت|يوم)|(?:^| )امتى (?:ال)?كفال/u;
    const abroad=/خارج سوريا|(?:برا|بره|لبر[اه])(?: سوريا)?(?= |$)|(?:ب|في )?(?:المانيا|السويد|فرنسا|الامارات|السعوديه|لبنان|الاردن|تركيا|اوروبا)(?= |$)/u;
    const shipping=/شحن|نبعت|بتبعت|بيوصل|توصل|توصيل/u;
    const noInvoice=t=>/(?:^| )و?(?:ما معي|مو معي|مش معي|ما عندي|بلا|بدون|ما لقيت|ضايعه|ضيعت|ضاعت)(?= ).{0,14}فاتور|فاتور.{0,14}(?:ضاعت|ضايعه|مفقود)/u.test(t);
    const previous=normalized(String(data.context||'').split('\n').reverse().find(line=>/^الزبون\s*:/u.test(line))?.replace(/^الزبون\s*:\s*/u,'')||'').replace(/ة/g,'ه');
    const warrantyContext=warranty.test(q)||order&&defect;
    const missing=noInvoice(q)&&(warrantyContext||
      /^(?:طيب )?(?:ما معي|مو معي|مش معي|ما عندي|ضاعت) (?:ال)?فاتور[هة](?: تبعي)?$/u.test(q)&&warranty.test(previous));
    const service={name:'التواصل مع متجر سعد',url:'https://saad1910.com/branches/#contact'};
    const sparePattern=/(?:قطعه|قطع) (?:تبديل|غيار|صيانه)(?: |$)|(?:قطعه|قطع) (?:ال)?(?:تبديل|غيار|صيانه)/u;
    const spare=sparePattern.test(q);
    const domestic=/(?:^| )(?:ل|ب|في )?(?:الحسكه|حلب|حماه|حما[هة]|حمص|دمشق|ريف دمشق|ادلب|الرقه|دير الزور|طرطوس|اللاذقيه|درعا|السويداء|القنيطره|سوريا)(?= |$)|محافظ[هة] (?:تاني[هة]|اخر[ىي])/u.test(q);
    const expiredPattern=/بعد (?:انتهاء|خلصت) (?:ال)?كفال|(?:خلصت|انتهت) (?:ال)?كفال|خارج (?:ال)?كفال|(?:ال)?كفاله (?:خلصت|انتهت)|من ست سنين|من سته سنين|من (?:[6-9]|[1-9][0-9]) (?:سنين|سنه|سنوات)/u;
    const expired=expiredPattern.test(q);
    const contextualExpired=expired&&buying&&/(?:^| )(?:ال)?قطعه(?= |$)/u.test(q)&&
      sparePattern.test(previous)&&expiredPattern.test(previous)&&/(?:^| )(?:اشتريت|شريت)(?= |$)|من عندكن|من عندكون/u.test(previous);
    if (buying && !order && !contextualExpired) return null;
    if (order && wrong) return answer('إذا وصلك المنتج مختلف عن طلبك، فيك تختار تبديل أو إرجاع مع استرداد كامل. تكاليف شحن الإرجاع أو التبديل علينا بعد ما نتأكّد من عدم المطابقة. تواصل معنا من صفحة سياسة المتجر.');
    if (order && !defect && matchingReceipt && !uncertainMatch && (returning || exchanging || /غيرت رايي/u.test(q))) return answer('بما إن القطعة مطابقة لطلبك، ما في استرداد للمبلغ لمجرد تغيير الرأي. فيك تطلب تبديلها خلال 3 أيام من الاستلام، ويسمح بفتح العبوة للمعاينة فقط، بشرط ما تكون تركّبت أو انستخدمت. شحن التبديل عليك.');
    if (order && !defect && differentColor) return answer('قصدك وصلك لون غير اللي طلبته، ولا اللون مطابق لطلبك وحابب تبدّله بلون تاني؟ إذا ثبت عدم المطابقة، شحن التبديل أو الإرجاع علينا وفيك تختار استرداد كامل. إذا المنتج مطابق، شحن التبديل عليك ضمن مهلة 3 أيام، بشرط عدم التركيب أو الاستخدام، وما في استرداد لمجرد تغيير الرأي.');
    if(warranty.test(q)&&invoice.test(q)&&date.test(q)) {
      return answer('كفالة سعد بتبلّش من تاريخ استلام الفاتورة، مو من تاريخ استلام القطعة أو سحبها من مستودع الأمانات.');
    }
    // An explicitly expired paid spare is not a warranty claim, even with shipping or a missing invoice.
    if((order&&spare&&expired||contextualExpired)&&!returning&&!wrong){
      const base='حتى بعد انتهاء الكفالة، فيك تشتري قطعة تبديل متوافقة لحالها بدل ما تبدّل الخلاط كله. ابعت صورة الخلاط والموديل أو مرجع الشراء لخدمة العملاء، مو هون بالمحادثة، ليحدّدوا القطعة ويأكدوا توفّرها وسعرها.';
      const delivery=shipping.test(q)||contextualExpired&&shipping.test(previous)?' وخدمة العملاء بتأكدلك إمكانية الشحن وتكلفته قبل ما تطلبها.':'';
      return {answer:base+delivery,links:[service,terms]};
    }
    if(missing||warrantyContext&&abroad.test(q)&&shipping.test(q)) {
      const prep='إذا الفاتورة مو معك، جهّز اسم المشتري وتاريخ الشراء وفيديو قصير يوضّح المشكلة، وابعتهن لخدمة العملاء، مو هون بالمحادثة.';
      const exportWarranty='إذا القطعة انشحنت لبرّا سوريا وثبت إن العطل مشمول بالكفالة، شحن القطعة البديلة بأول سنتين أو قطعة الصيانة خلال السنوات الثلاث التالية بيكون علينا. هاد ما بيشمل شحن الطلب الأصلي. تواصل معنا لنرتّب الحالة ونأكد إذا في داعي ترجع القطعة.';
      const over=warrantyContext&&abroad.test(q)&&shipping.test(q);
      return {answer:[over?exportWarranty:'كفالة سعد للمنتجات المشمولة: تبديل أول سنتين وصيانة التلات سنين التالية، بعد التحقّق من الحالة.',missing?prep:''].filter(Boolean).join('\n\n'),links:[service,terms]};
    }
    if(warrantyContext&&order&&spare&&shipping.test(q)&&domestic&&!abroad.test(q)&&!expired&&!returning&&!wrong){
      return {answer:'إذا تأكّدنا إن العطل مشمول بكفالة سعد، شحن قطعة التبديل أو الصيانة للمحافظة بيكون على حسابنا. ابعت صورة الموديل ومرجع الشراء لخدمة العملاء، مو هون بالمحادثة، ليأكدوا التغطية ويرتّبوا الشحن.',links:[service,terms]};
    }
    if (order && defect) return answer('منراجع تغيّر اللون أو العطل ضمن شروط كفالة سعد. الكفالة 5 سنين للمنتجات المشمولة: تبديل أول سنتين وصيانة التلات سنين التالية، بعد التحقّق من الحالة. تواصل معنا من صفحة سياسة المتجر.');
    if (returning && /(?:^| )(?:بدي|فيني|ممكن|كيف) (?:ارجع|رجع|استرجع)|(?:^| )(?:ارجاع|استرجاع|استرداد)(?= |$)/u.test(q) || order && (returning || exchanging)) return answer('إذا المنتج مو مطابق لطلبك، فيك تختار التبديل أو الإرجاع مع استرداد كامل، والشحن علينا بعد التحقّق. إذا مطابق، ما في استرداد، بس فيك تطلب تبديله خلال 3 أيام من الاستلام بشرط ما يكون تركّب أو انستخدم، وشحن التبديل عليك.');
    if (bareExchange) return {answer:'قصدك تبدّل قطعة استلمتها منّا، ولا بدّك تشوف موديل أو لون تاني قبل الشراء؟'};
    return null;
  }

  // The Ottoman basin has complete, named finishes that must not be reduced
  // to generic Black/White or mistaken for the separate Black Marble mixer set.
  async function ottomanBasinReply(data) {
    const clean = value=>normalized(value).normalize('NFKC').toLowerCase()
      .replace(/ة/g,'ه').replace(/ى/g,'ي').replace(/[ـ_-]/gu,' ').replace(/\s+/gu,' ').trim();
    const named = /(?:^| )(?:(?:ال)?جرن(?: (?:ال)?حمام)? (?:ال)?عثماني|ottoman hammam basin)(?= |$)/u;
    const aliases = [
      ['Warm Ivory', ['warm ivory','وورم ايفوري','وارم ايفوري','عاجي دافئ','عاجي','العاجي']],
      ['Pearl White', ['pearl white','بيرل وايت','ابيض لؤلؤي','الابيض اللؤلؤي','لؤلؤي']],
      ['White Marble', ['white marble','وايت ماربل','رخامي ابيض','ابيض مرخم','ابيض رخامي']],
      ['Black Marble', ['black marble','بلاك ماربل','رخامي اسود','اسود مرخم','اسود رخامي']],
      ['Burgundy Ombre', ['burgundy ombre','بورغندي اومبري','بورغندي','خمري متدرج','عنابي متدرج']],
      ['Black Speckle', ['black speckle','بلاك سبيكل','بلاك سبكل','اسود منقط','اسود منمش']],
    ];
    const finishOf = value => {
      const phrase=' '+clean(value)+' ';
      const hits=aliases.filter(([,labels])=>labels.some(label=>phrase.includes(' '+clean(label)+' ')));
      return hits.length===1 ? hits[0][0] : '';
    };
    const after = /كفال|ضمان|صيان|تصليح|استلمت|وصلني|شريت|اشتريت|تسريب|استرجاع|استرداد|فرق بين|قارن|توافق|متوافق|كيف ركب|كيف بركب/u;
    const q=clean(data.question);
    if(!q||after.test(q))return null;
    const explicit=named.test(q);
    const short = value => {
      const s=clean(value);
      if(!finishOf(s)) return /^(?:و)?(?:ورجيني|فرجيني|اعرضلي|هات)(?: (?:صورتو|صورته|صورتها|الصور|الصوره))?$/u.test(s);
      // A color-only continuation can be a choice button or a natural request.
      return aliases.some(([,labels])=>labels.some(label=>{
        const color=clean(label);
        return new RegExp('^(?:(?:و)?(?:طيب |ورجيني |فرجيني |اعرضلي |بدي شوف |بدي |باللون |اللون |لون |و ))?'+color+'(?: بس)?$','u').test(s);
      }));
    };
    let finish=finishOf(q);
    if(!explicit) {
      if(!short(q)) return null;
      const turns=String(data.context||'').split('\n').filter(l=>/^الزبون\s*:/u.test(l)).reverse();
      let anchor=false;
      for(const line of turns) {
        const previous=clean(line.replace(/^الزبون\s*:\s*/u,''));
        if(after.test(previous))break;
        if(named.test(previous)) { anchor=true; finish=finish||finishOf(previous); break; }
        if(!short(previous))break;
        finish=finish||finishOf(previous);
      }
      if(!anchor)return null;
    }
    const canonical='https://saad1910.com/ottoman-hammam-basin/';
    const page={name:'صفحة جرن الحمام العثماني وصوره',url:canonical};
    if(explicit&&/(?:حنفي|خلاط|صنبور)/u.test(q)&&/(?:مع|بيجي|بيشمل|شامل|ضمن|لحالو|لوحده|السعر)/u.test(q)) {
      return {answer:'السعر بصفحة جرن الحمّام العثماني للجرن وحده، ما بيشمل الحنفيتين أو أي خلاط. مقاس الجرن قطر 35 سم وارتفاع 25 سم. قلّي تفاصيل التأسيس لنقدر نتأكد من اختيار الحنفيات بشكل منفصل.',links:[page]};
    }
    const index=await getModelIndex();
    const product=Array.isArray(index)&&index.find(p=>p.sku==='ottoman-hammam-basin'&&p.url==='/ottoman-hammam-basin/');
    if(!product) return {answer:'هاد جرن الحمّام العثماني. فيك تشوف الألوان والسعر والتوفّر بصفحته.',links:[page]};
    const rows=product.finishes.filter(([v,cents,img])=>aliases.some(([label])=>clean(label)===clean(v))&&Number.isInteger(cents)&&cents>0&&owned(img,'image'));
    const genericFinish=!finish&&/(?:^| )(?:ابيض|الابيض|اسود|الاسود|ازرق|رمادي|اخضر|ذهبي|دهبي|white|black|blue|gray|grey|green|gold)(?= |$)/u.test(q);
    const picked=finish?rows.filter(([v])=>clean(v)===clean(finish)):genericFinish?[]:rows;
    const cards=picked.map(([v,cents,img])=>({
      sku:product.sku,name:product.name,variant:v,catalogVariant:v,cents,image:owned(img,'image'),
      url:canonical+'?color='+encodeURIComponent(v)
    }));
    const choices=finish&&cards.length?[]:rows.map(([v])=>'جرن حمام عثماني '+v);
    return {
      answer:cards.length?(finish?'هاد جرن الحمّام العثماني بلون '+finish+'، وهاي صورته.':'إي عنا جرن الحمّام العثماني، قطره 35 سم وارتفاعه 25 سم. هاي الألوان الموجودة، والسعر للجرن فقط.')
        :genericFinish?'قلّي أي لون من الخيارات المحددة بدك ياه، حتى فرجيك صورته الصحيحة.':'اللون المطلوب مو ظاهر ضمن الألوان المتاحة للطلب حالياً. شوف خياراته بصفحة الجرن.',
      cards,choices,links:[page]
    };
  }

  async function namedMixerSet(data,signal) {
    const q=normalized(data.question).normalize('NFKC').toLowerCase().replace(/ة/g,'ه').replace(/ى/g,'ي').replace(/[ـ-]/gu,' ');
    const dallas=/(?:^| )(?:دالاس|دلاس|dallas)(?= |$)/u.test(q);
    const marble=/(?:^| )(?:(?:ب|بال|ال)?طقم (?:ال)?مرخم|بلاك ماربل|black marble)(?= |$)/u.test(q);
    if(!dallas&&!marble || /فرق بين|قارن|مقارن[هة]|تركيب|كيف بركب|توافق|متوافق|كفال|ضمان|صيان|تصليح|بديل|مصبوب|دفن/u.test(q))return null;
    const link=(key,name)=>({name,url:new URL('/mixer-sets/'+key+'/',w.location.origin).href});
    if(dallas&&marble)return {answer:'هدول طقم دالاس وطقم مرخم. قلّي أي واحد بدك شوف أو أي قطعة بتهمّك.',links:[link('dallas','طقم دالاس'),link('black-marble','طقم مرخم')]};
    const key=dallas?'dallas':'black-marble', name=dallas?'طقم دالاس':'طقم مرخم';
    const collection=link(key,'صفحة '+name+' وصوره');
    const parts=[
      ['kitchen','خلاط مجلى شاك',/(?:^| )(?:ال)?(?:مجلي|مطبخ|kitchen)(?= |$)/u],
      ['basin','خلاط مغسلة',/(?:^| )(?:ال)?(?:مغسله|basin)(?= |$)/u],
      ['bath','خلاط بانيو',/(?:^| )(?:ال)?(?:بانيو|bath|bathtub)(?= |$)/u],
      ['bidet','خلاط تواليت',/(?:^| )(?:ال)?(?:تواليت|بيديه|bidet|toilet)(?= |$)/u],
    ];
    const picked=parts.filter(p=>p[2].test(q));
    const pieces=dallas?'بانيو، مغسلة وتواليت':'مجلى شاك، مغسلة، بانيو وتواليت';
    if(dallas&&picked.some(p=>p[0]==='kitchen')) {
      return {answer:'طقم دالاس ما فيه خلاط مجلى. قطعه هي خلاطات البانيو والمغسلة والتواليت.',links:[collection]};
    }
    if(picked.length!==1)return {answer:'هاد '+name+'. بيضمّ خلاطات '+pieces+'. فيك تشوف صور القطع وتفاصيلها بصفحة الطقم.',links:[collection]};
    const [type,title]=picked[0], sku=key+'-'+type+'-mixer', url=new URL('/'+sku+'/',w.location.origin).href;
    const page={name:'صفحة '+title+' وصوره',url};
    let answer='هاد '+title+' من '+name+'. فيك تشوف صوره وتفاصيله بصفحة القطعة.';
    try{
      const response=await native(url,{signal,cache:'no-store'});
      if(response.ok && (!response.url || response.url===url)) {
        const doc=new w.DOMParser().parseFromString(await response.text(),'text/html');
        const p=JSON.parse(doc.querySelector('script#store-product-schema[type="application/ld+json"]')?.textContent||'null');
        const offer=p?.offers;
        if(p?.['@type']==='Product' && p.url===url && p.sku===sku && offer?.url===url) {
          if(/^https?:\/\/schema\.org\/OutOfStock$/u.test(offer.availability||'')) {
            return {answer:'هاد '+title+' من '+name+'، بس الكمية نافدة حالياً. صوره وتفاصيله موجودة بصفحته.',links:[page,collection]};
          }
          const image=Array.isArray(p.image)&&owned(p.image[0],'image');
          const cents=Number(offer.price)*100;
          const variant=dallas?'White & Rose Gold':'Black Marble';
          if(image && offer.priceCurrency==='USD' && Number.isSafeInteger(cents) && cents>0) {
            return {answer,cards:[{sku,name:title+' · '+name,variant,catalogVariant:variant,cents,image,url}],links:[page,collection]};
          }
        }
      }
    }catch{ /* Product links still work when live catalog details cannot be read. */ }
    return {answer,links:[page,collection]};
  }

  w.fetch=async (input,init)=>{
    let url;
    try{url=new URL(typeof input==='string'?input:input.url,w.location.href);}catch{return native(input,init);}
    if(url.origin!==w.location.origin||url.pathname!=='/assistant/api/answer'||init?.method!=='POST'||typeof init.body!=='string')return native(input,init);
    let data, cue;
    try{data=JSON.parse(init.body);cue=route(data);}catch{return native(input,init);}
    if(!init.signal?.aborted) {
      const afterSales=afterSalesReply(data);
      if(afterSales)return new w.Response(JSON.stringify(afterSales),{headers:{'Content-Type':'application/json'}});
    }
    if(!init.signal?.aborted) {
      const prisma=await prismaStatus(data,init.signal);
      if(prisma&&!init.signal?.aborted)return new w.Response(JSON.stringify(prisma),{headers:{'Content-Type':'application/json'}});
    }
    if(!init.signal?.aborted) {
      const specific=await exactLuxuryOrToki(data,init.signal);
      if(specific&&!init.signal?.aborted)return new w.Response(JSON.stringify(specific),{headers:{'Content-Type':'application/json'}});
    }
    if(!cue?.answer&&!init.signal?.aborted) {
      const exactPhoto=await exactNamedPhoto(data,init.signal);
      if(exactPhoto&&!init.signal?.aborted)return new w.Response(JSON.stringify(exactPhoto),{headers:{'Content-Type':'application/json'}});
      const stockPhoto=await namedStockPhoto(data,init.signal);
      if(stockPhoto&&!init.signal?.aborted)return new w.Response(JSON.stringify(stockPhoto),{headers:{'Content-Type':'application/json'}});
    }
    if(!cue?.answer&&!init.signal?.aborted) {
      const ottoman=await ottomanBasinReply(data);
      if(ottoman&&!init.signal?.aborted)return new w.Response(JSON.stringify(ottoman),{headers:{'Content-Type':'application/json'}});
    }
    if(!cue?.answer&&!init.signal?.aborted) {
      const namedSet=await namedMixerSet(data,init.signal);
      if(namedSet&&!init.signal?.aborted)return new w.Response(JSON.stringify(namedSet),{headers:{'Content-Type':'application/json'}});
    }
    const basinPick=guidedBasinChoice(data);
    if(basinPick&&!init.signal?.aborted) {
      // Only porcelain has an equivalent guided checkout-independent type on the responder.
      // Other families get a catalog-specific answer, never misclassified as porcelain or vanity.
      if(!basinPick.legacy) return new w.Response(JSON.stringify({
        answer:basinPick.text,links:[basinLink(basinPick)],flow15:{active:false,done:true}
      }),{headers:{'Content-Type':'application/json'}});
      cue={question:basinPick.legacy};
    }
    if(!basinPick&&!init.signal?.aborted) {
      const details=await decorBasinDetails(data);
      if(details&&!init.signal?.aborted)return new w.Response(JSON.stringify(details),{headers:{'Content-Type':'application/json'}});
    }
    if (!init.signal?.aborted && !cue?.answer && String(data.question||'').trim() &&
        !(data.flow15?.active && !data.flow15?.done)) {
      try {
        const index=await getModelIndex();
        let match=lunaireBasinReply(data,index)||(index&&resolveSaadCatalogModel(data.question,index,inSentenceColor,catalogColor));
        const onlyColor=catalogColor(data.question);
        const shortMount=normalized(data.question).replace(/ة/g,'ه').replace(/ى/g,'ي');
        const mountPick = /^(?:ال)?(?:جداريه?|حائطيه?|عالحيط|ع الحيط|على الحيط|علي الحيط|عالجدار)(?: بس)?$/u.test(shortMount) ? 'جدارية SR' :
          /^(?:ال)?(?:شك|عالمجلي|عالرخامه|فوق المجلي|علي السطح)(?: بس)?$/u.test(shortMount) ? 'شك SR' : '';
        const asksPhoto = /^(?:ورجيني|فرجيني|اعرضلي|هات)(?: (?:صورتها|صورته|الصوره|الصور))?$/u.test(shortMount);
        const srTurnFinish=inSentenceColor(data.question);
        const srTurnShape=srTurnFinish?stockColor(shortMount).replace(colorToken,' ').replace(/\s+/g,' ').trim():'';
        const srTurnMount=/^(?:بدي |باخد |خليها |خليه )?(?:ال)?(?:جداريه?|حائطيه?|عالحيط|ع الحيط|على الحيط|علي الحيط|عالجدار)(?: (?:و?اذا|في|و?باللون|لون|ورجيني|و?فرجيني|و?اعرضلي|صورتها|صورته|الصور|الصوره|بس))*$/u.test(srTurnShape)?'جدارية SR':
          /^(?:بدي |باخد |خليها |خليه )?(?:ال)?(?:شك|عالمجلي|عالرخامه|فوق المجلي|علي السطح)(?: (?:و?اذا|في|و?باللون|لون|ورجيني|و?فرجيني|و?اعرضلي|صورتها|صورته|الصور|الصوره|بس))*$/u.test(srTurnShape)?'شك SR':'';
        if (!match && index && (onlyColor || mountPick || asksPhoto || srTurnMount) && !data.state?.type) {
          const last=String(data.context||'').split('\n').reverse()
            .find(l=>/^الزبون\s*:/u.test(l))?.replace(/^الزبون\s*:\s*/u,'') || '';
          const previous=last&&resolveSaadCatalogModel(last,index,inSentenceColor,catalogColor);
          const product=previous?.cards?.[0]?.sku;
          const srChoice=previous?.choices?.length===2 &&
            previous.choices.some(c=>c.includes('مجلى شك SR')) &&
            previous.choices.some(c=>c.includes('مجلى جدارية SR'));
          if (srChoice && (mountPick || onlyColor || srTurnMount)) {
            const followup=srTurnMount||mountPick||last;
            match=resolveSaadCatalogModel(followup,index,()=>srTurnMount?srTurnFinish:onlyColor||inSentenceColor(last),catalogColor);
          } else if(product&&previous.cards.every(c=>c.sku===product)) {
            const followup=index.filter(p=>p.sku===product);
            match=resolveSaadCatalogModel(last,followup,()=>onlyColor||inSentenceColor(last),catalogColor);
          }
        }
        if(match&&!init.signal?.aborted) return new w.Response(JSON.stringify(match),{headers:{'Content-Type':'application/json'}});
      } catch { /* Leave conversation available if exact matching cannot run. */ }
    }
    if (!init.signal?.aborted) {
      const bath=showBathConversation(data);
      if(bath)return new w.Response(JSON.stringify(bath),{headers:{'Content-Type':'application/json'}});
    }
    if (!cue?.answer && !init.signal?.aborted) {
      // Interrupting an active guided flow is limited to complete, known questions;
      // short picks such as a color, budget, or size still go to the worker.
      const faq=findSaadKnowledge(data.question,Boolean(data.flow15?.active&&!data.flow15?.done));
      if(faq)return new w.Response(JSON.stringify({answer:faq.answer}),{headers:{'Content-Type':'application/json'}});
    }

    if (cue?.answer && !init.signal?.aborted) {
      return new w.Response(JSON.stringify(cue),{headers:{'Content-Type':'application/json'}});
    }
    const waiting=[...thread.querySelectorAll('.msg.bot')].at(-1);
    const response=await native(input,cue?.question?{...init,body:JSON.stringify({...data,question:cue.question})}:init);
    if (response.ok && !init.signal?.aborted) {
      try {
        const result=await response.clone().json();
        const menu=updateBasinMenu(result);
        if(menu)return new w.Response(JSON.stringify(menu),{headers:{'Content-Type':'application/json'}});
        if(basinPick?.legacy&&result.flow15?.basin==='porcelain')return new w.Response(JSON.stringify({
          ...result,links:[...(Array.isArray(result.links)?result.links:[]),basinLink(basinPick)]
        }),{headers:{'Content-Type':'application/json'}});
        const repaired=await repairColorReply(data,result,init.signal);
        if(repaired)return new w.Response(JSON.stringify(repaired),{headers:{'Content-Type':'application/json'}});
      } catch { /* Leave the original reply alone if catalog verification fails. */ }
    }
    if (waiting&&response.ok) {
      response.clone().json().then(result=>{
        const pieces=result?.bundle?.accessories?.luxury;
        if(!Array.isArray(pieces))return;
        const found=new Map(pieces.slice(0,30).map(c=>[c?.sku,photoFor(c)]).filter(([,p])=>p));
        if(found.size){photoByMessage.set(waiting,found);decorate();}
      }).catch(()=>{});
    }
    return response;
  };
};
