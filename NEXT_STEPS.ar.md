# Implantic — الخطوات التالية (يدوية، ما بعد POC)

> ملحق مرافق لـ `Implant-ID-Manual-Tasks.md`. سلّم العميل البرمجي إثبات
> المفهوم (المرحلة 0 → T2.7) على بيانات اصطناعية وعلى `localhost`.
> كل ما يلي **خارج نطاق العميل البرمجي** — يتطلب حكماً بشرياً، ومالاً،
> وبيانات، وموارد حوسبة، أو موافقات تنظيمية. كل بند يذكر معرّف المهمة،
> و*ما* يلزم فعله، و*كيف* يُنفَّذ، والمراجع / المورّدين الذين ستحتاجهم
> فعلياً.

يبقى إثبات المفهوم (POC) صالحاً ما دامت **جميع شروط الحدود الثلاثة قائمة**
(انظر `Implant-ID-Local-POC.md` §"POC boundary"):

1. بيانات اصطناعية / عامة فقط — لا توجد صور أشعة لمرضى حقيقيين.
2. تشغيل محلي فقط — `localhost`، غير معرّض للشبكة.
3. ليس جهازاً طبياً — كل شاشة لا تزال تحمل لافتة POC.

في اللحظة التي يُكسر فيها أي من هذه الشروط، ينتهي إثبات المفهوم وتصبح
**جميع** البنود في هذا المستند غير اختيارية.

---

## 1. أعمال إدارية — مكاسب سريعة (أقل من يوم)

### T0.1 — اختر الأنظمة الخمسة / الشركات المصنّعة الثلاث · `[H]`

**لماذا الآن:** يستعمل الكتالوج الاصطناعي عناصر نائبة `stub_*`. بمجرد
أن تقرر أي الأنظمة ترغب في التعرّف عليها، استبدل التسميات — لا حاجة
لأي تغيير في العقد لأن الشركة المصنّعة/النظام مجرد سلاسل نصية مبهمة
على مستوى البروتوكول.

**كيف:**

1. اختر بناءً على **توفر البيانات**، لا الحصة السوقية. ضع قائمة قصيرة
   بمرشحين تستطيع منطقياً جمع ≥ 100 صورة شعاعية لكل صنف منهم في T3.8
   (أحجام الحشود الواقعية لمجموعات بيانات الأسنان-الزرعات تتراوح بين
   100–500 / صنف للنماذج المبكرة؛ مثلاً Sukegawa وزملاؤه 2020).
2. عدّل `ml/fixtures/manifest.py::CLASSES` لاستبدال الخمس قيم النائبة —
   أبقِ المعرّفات قصيرة، بأسلوب kebab/snake.
3. أعد تنفيذ `make fixtures` و `make seed` حتى تتطابق قاعدة بيانات
   الكتالوج.
4. اكتب **بيان الاستخدام المقصود في فقرة واحدة** داخل
   `DECISIONS.md` (مثلاً: *"برمجية بحثية تقترح حتى ثلاثة أنظمة زرعات
   مرشّحة من صورة شعاعية ذروية داخل الفم؛ ليست جهازاً طبياً؛ للمراجعة
   من قبل أطباء مؤهلين على صور مزالة الهوية"*).

**مراجع لتثبيت الاختيار:**

- Sukegawa S. وزملاؤه — *Deep neural networks for dental implant system
  classification.* Biomolecules 2020. <https://doi.org/10.3390/biom10070984>
- Lee D-W. وزملاؤه — *Performance of a deep-learning algorithm for
  identifying implant systems.* J Periodontal Implant Sci. 2022.
  <https://doi.org/10.5051/jpis.2105980299>
- كتالوجات الشركات المصنّعة (للمرجعية البصرية):
  - Straumann <https://www.straumann.com/en/dental-professionals/products-and-solutions/implants.html>
  - Nobel Biocare <https://www.nobelbiocare.com/en-uk/implants>
  - Dentsply Sirona <https://www.dentsplysirona.com/en/discover/implants.html>
  - Osstem <https://www.osstem.com/products/implants>

### T0.3 — اعتماد العقد المجمَّد · `[A+R]`

تمت صياغته مسبقاً في `shared/contract/openapi.yaml` (v0.2.0). أعد قراءة
الملف وإما اقبل صياغة لافتة POC أو افتح تذكرة واحدة لكل تغيير ترغب فيه.
أي تعديل لاحق سيستلزم رفع رقم إصدار العقد وإعادة توليد الارتباطات على
الجانبين.

### T2.7 — مراجعة بالنقر عبر الواجهة · `[A+R]`

شغّل `make up` وامشِ في المسار التالي:
`http://127.0.0.1:8093/` ← تحليل جديد ← اسحب ملف
`ml/fixtures/out/img_0000.png` ← تحليل ← تحقق من نصوص "غير معروف /
واثق" ← أرسل تغذية راجعة ← /history.

تأكد من:
- ظهور لافتة POC على كل شاشة.
- ألا تطبع حالة "غير معروف" أي اسم تنبؤ أبداً.
- أن شارات القرار مرمّزة بالألوان بشكل منطقي لجمهورك.

---

## 2. البنية التحتية والحسابات — مطلوبة قبل أي نشر أو جولة تدريب

### T0.5 — توفير استضافة في المملكة المتحدة / الاتحاد الأوروبي · `[H]`

حتى النشر البحثي غير السريري يجب أن يبقى ضمن المملكة المتحدة / الاتحاد
الأوروبي لأن المشاركين في البحث يقيمون هناك.

**كيف:**

1. **اختر منطقة (region) خاضعة للولاية القضائية للمملكة المتحدة /
   الاتحاد الأوروبي** ووقّع اتفاقية معالجة البيانات (DPA) مع المزوّد.
   خيارات ملموسة:
   - AWS London `eu-west-2` — DPA: <https://aws.amazon.com/compliance/eu-data-protection/>
   - Microsoft Azure UK South — DPA عبر شروط الخدمات عبر الإنترنت.
   - GCP London `europe-west2` — DPA: <https://cloud.google.com/terms/data-processing-addendum>
   - مزوّدون سياديون بريطانيون: UKCloud، Civo (London)، Hetzner Helsinki
     `fsn1` (الاتحاد الأوروبي، متوافق مع GDPR).
2. **بيئة GPU** لـ T3.9. وحدة واحدة من T4 / A10 / L4 تكفي
   لإصدار MVP بخمسة أصناف — اطلبها عند الحاجة:
   - AWS `g4dn.xlarge` / `g5.xlarge` (eu-west-2)
   - GCP `n1-standard-4` + 1×T4 (europe-west2)
   - Lambda Labs (London/Frankfurt)  <https://lambdalabs.com/>
   - Paperspace gradient (eu-central)
3. **Postgres مُدارة** في المنطقة ذاتها، ضمن شبكة فرعية *خاصة*:
   - AWS RDS for PostgreSQL (eu-west-2)
   - Azure Database for PostgreSQL Flexible Server (UK South)
   - Crunchy Bridge (eu-west-2)
   - Supabase (eu-west-2) — فقط إذا قبلت معالجي بياناتها الفرعيين.
4. **مدير أسرار** — لا توضع أسرار في المستودع:
   - AWS Secrets Manager / Parameter Store
   - Azure Key Vault
   - GCP Secret Manager
   - HashiCorp Vault (مُستضاف ذاتياً) <https://developer.hashicorp.com/vault>
5. **قائمة وصول** — صغيرة وقابلة للإلغاء:
   - تسجيل دخول موحَّد (SSO) عبر Auth0 / Cognito / Azure AD /
     Google Workspace.
   - أو شبكة VPN / عقدة خروج Tailscale أمام التطبيق.
6. **الشبكة**: التطبيق + واجهة API + قاعدة البيانات على شبكة خاصة
   واحدة؛ طبقة الويب فقط هي العامة.

**حزمة الأدلة الواجب حفظها** (سيطلبها T4.6):
- إثبات المنطقة (لقطة شاشة من لوحة المزوّد).
- اتفاقية DPA موقّعة (PDF).
- مخطط شبكة من صفحة واحدة (تصدير من draw.io / Lucidchart).
- ملف قائمة الوصول مع مالكها.

عندما تُشغّل الحزمة على بنية تحتية حقيقية: عاود مراجعة قائمة D0.1 في
`DECISIONS.md` — يجب أن تعود المصادقة (شيفرة T1.1 لا تزال في سجلّ git
وقد أُزيلت في T1.1.1)، ويُستبدل عنوان SQLite بـ
`postgresql+psycopg://...`، وينبغي أن تتخلى صياغة اللافتة عن "POC"
لصالح "Research use only — not for clinical decisions".

---

## 3. البيانات — المسار الحرج (شهور)

### T3.8 — تحصيل البيانات الحقيقية، تنظيفها، توثيق المرجع، وترخيصها · `[H]`

**هذه هي العنق الطويلة.** ابدأ من اليوم الأول، بالتوازي مع كل شيء آخر.

**المهام الفرعية:**

1. **حدّد معايير الإدراج / الاستبعاد** للصور الشعاعية التي ستقبلها
   (نوع التصوير = ذروي / بانورامي، سنة المراجعة، أسنان بالغين،
   استبعاد الأجهزة التقويمية، إلخ).
2. **تفاوض على اتفاقيات تبادل البيانات** مع عيادة أو أكثر. لبيانات
   NHS في المملكة المتحدة:
   - NHS HRA Approvals  <https://www.hra.nhs.uk/approvals-amendments/what-approvals-do-i-need/>
   - NHS HRA Confidentiality Advisory Group (CAG)  <https://www.hra.nhs.uk/about-us/committees-and-services/confidentiality-advisory-group/>
   - مراجعة أخلاقيات REC (متناسبة / كاملة)  <https://www.hra.nhs.uk/approvals-amendments/types-research-approval/>
   - إرشادات ICO حول الأسس القانونية في GDPR للبحوث الصحية:
     <https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/scientific-research/>
3. **DPIA** (تقييم تأثير حماية البيانات) — مطلوب لأي معالجة لمعلومات
   صحية مُحدِّدة للهوية في التصوير الطبي.
   - قالب ICO: <https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/guide-to-accountability-and-governance/data-protection-impact-assessments/>
4. **إزالة الهوية** — جرّد وسوم DICOM، وضع تجزئة (hash) لمعرّفات
   المرضى. POC يجرّد بالفعل EXIF
   (`backend/app/ingest/anonymise.py`)؛ أضف مساراً يدرك DICOM قبل
   الاستيعاب. المراجع:
   - DICOM Standard PS3.15 Confidentiality Profile.
   - Aryanto K. وزملاؤه. *Free DICOM de-identification tools in
     clinical research.* Eur Radiol 2015.
5. **خط أنابيب التعليق التوضيحي (annotation):**
   - الأدوات: CVAT (مفتوحة المصدر) <https://www.cvat.ai/>، Label
     Studio <https://labelstud.io/>، RedBrick AI، V7 Darwin.
   - بروتوكول قارئَين + إجماع. سجّل معرّف كل مُعلِّق + الطابع الزمني
     (الأصل والمصدر هما ما سيطلبه T4.6).
   - خطّط لـ **≥ 200 صورة لكل صنف** قبل التدريب الجاد؛
     **≥ 500** للحصول على مقياس top-3 متين.
6. **التقسيمات**: تدريب / تحقق / **مجموعة اختبار محتجزة دون مساس**
   مجمَّدة في بداية T3.9. علّم كل قسم في MLflow.
7. **رخّص مجموعة البيانات** — سجّل من يملك الحقوق، وبند الغرض من
   الاستخدام، وتاريخ الإتلاف.

**مجموعات بيانات عامة يمكنك استعمالها كقاعدة أولية / مادة تدريب مسبق**
(لا توجد لديها تسميات مرجعية لأنظمة الزرع، لكنها مفيدة للتدريب المسبق
للكاشف):

- Tufts Dental Database (panoramic): <https://tdd.ece.tufts.edu/>
- Children's Dental Panoramic Radiographs dataset (Kaggle): <https://www.kaggle.com/datasets/sotinder/children-dental-panoramic-radiographs>
- DENTEX (TMI 2024): <https://dentex.grand-challenge.org/>

### T3.9 — تنفيذ تدريب حقيقي على حوسبة GPU حقيقية · `[H]`

يستخدم الشيفرة التي كتبها العميل البرمجي (T3.1–T3.5) — *التشغيل
والتكرار من مسؤوليتك*.

**سير العمل الملموس:**

1. جمّد إصداراً لمجموعة البيانات في MLflow (`mlflow.log_param("dataset",
   v1)`).
2. درّب كاشف YOLO11 أولاً؛ تحقق من **الاستدعاء (recall)**، وليس
   فقط mAP.
3. اقتطع نتائج الكشف وقت التدريب ← أنتج مجموعة بيانات المصنِّف.
4. درّب مصنِّف EfficientNetV2-S (timm). عزّز بـ:
   دوران ±10°، سطوع/تباين ±15 %، ضوضاء غاوسية σ ≤ 4،
   التواء منظوري صغير. **طابق المعالجة المسبقة للتدريب تماماً مع
   المعالجة المسبقة عند التقديم** (`backend/app/inference/`).
5. **اضبط درجة الحرارة (Temperature-scale)** للـ logits على قسم
   محتجز (Guo وزملاؤه 2017، *On Calibration of Modern Neural
   Networks*). تحقق من مخطط الموثوقية.
6. أنتج تقرير التقييم بـ top-1، **top-3**، مصفوفة الالتباس،
   والموثوقية لكل صنف.

**نقاط بداية المعاملات الفائقة** لخمسة أصناف من زرعات الصور الذروية /
البانورامية (من المراجع في §1):

- YOLO11n / YOLO11s، حجم الصورة 640، 100 epochs، حجم الدفعة 16.
- EfficientNetV2-S، حجم الصورة 224 (الاقتطاعات)، حجم الدفعة 64،
  AdamW lr 1e-4، جدولة جيب التمام، اضمحلال الوزن 1e-2.
- ضبط درجة الحرارة: سكالار وحيد T يُضبط على NLL على مجموعة التحقق.

**المزالق:** الضبط على مجموعة الاختبار (لا تفعل — لمسّها مرة واحدة في
النهاية)، التعزيز المفرط الذي يدمّر أنماط الأسنان (الخيوط)، عدم تطابق
المعالجة المسبقة بين التدريب والتقديم، تشغيلات غير مسجّلة (كل تشغيل في
MLflow مع git-sha ومعرّف مجموعة البيانات).

---

## 4. الحكم السريري / التنظيمي — بعد وجود نموذج حقيقي

### T3.10 — تقييم سريري / من قبل خبير الموضوع · `[H]`

شغّل النموذج المعاير على المجموعة المحتجزة. ثم:

1. **مراجعة طبيبَين** لنتائج top-3 الخاصة بالنموذج مقابل المرجع.
   بشكل مستقل. سجّل حالات الخلاف.
2. **حدّد عتبة معدّل "غير معروف"** المقبولة لاستخدامك المقصود
   (الافتراضيات في POC هي `0.60 / 0.10` — انظر
   `app/gating/decision.py`). العتبة قرار سريري، لا قرار تعلّم آلي.
3. **تصنيف أنماط الفشل** — دوّن أي الأصناف يخلط النموذج بينها
   (عناقيد متشابهة) وأي قطع أثرية في الصور الشعاعية يفشل عليها.
   تُغذّى هذه نحو `look_alikes` في الكتالوج.

المراجع:

- إطار IDEAL-D للتعلم الآلي في الجراحة: <https://www.idealcollaboration.net/wp-content/uploads/2019/02/IDEAL-Statement_-Recommendations-for-Reporting-Surgical-Innovation.pdf>
- إرشادات الإبلاغ DECIDE-AI: <https://www.decide-ai.org/>
- امتدادات CONSORT-AI / SPIRIT-AI إذا كنت تنوي نشر دراسة استباقية:
  <https://www.consort-statement.org/extensions/>

### T4.5 — النشر والتشغيل على مجموعة الاختبار المحتجزة الحقيقية · `[H]`

شغّل الحزمة في منطقة T0.5. أعد تفعيل المصادقة. أعد توجيه الواجهة
الخلفية إلى `InferenceSource` المدرَّب فعلياً (`INFERENCE=REAL`).
شغّل المجموعة المحتجزة مرة واحدة.

### T4.6 — بوابة التقييم + قائمة الامتثال للمملكة المتحدة · `[H]`

**بوابة التقييم (بحثية):**

- دقة top-3 تستوفي العتبة التي اخترتها في T3.10.
- المعايرة (ECE) تحت عتبتك.
- تحليل الإنصاف الديموغرافي / حسب الجهاز (لكل عيادة / لكل ماسح).
- موثَّق التباس كل صنف ومحتمل.

**المشهد التنظيمي البريطاني إذا تجاوزت يوماً مرحلة البحث:**

- **UK MDR 2002 (لوائح الأجهزة الطبية ما بعد خروج بريطانيا)** — دليل
  MHRA: <https://www.gov.uk/government/publications/in-vitro-diagnostic-medical-devices-guidance-on-legislation>
- **إرشادات MHRA للبرمجيات** — *Software and Artificial Intelligence
  (AI) as a Medical Device*: <https://www.gov.uk/government/publications/software-and-artificial-intelligence-ai-as-a-medical-device>
- **MDCG 2019-11** تصنيف برمجيات الأجهزة الطبية (لا تزال مفيدة).
- **EU MDR 2017/745** إذا أردت البيع داخل الاتحاد الأوروبي.
- **ISO 14971** إدارة المخاطر للأجهزة الطبية.
- **ISO 13485** نظام إدارة الجودة.
- **IEC 62304** دورة حياة برمجيات الجهاز الطبي.
- **IEC 82304-1** سلامة البرمجيات الصحية.
- **DCB0129 + DCB0160** — معايير السلامة السريرية في NHS Digital
  للنشر داخل NHS: <https://digital.nhs.uk/services/clinical-safety>
- **NICE Evidence Standards Framework (ESF) لتقنيات الصحة الرقمية**:
  <https://www.nice.org.uk/about/what-we-do/our-programmes/evidence-standards-framework-for-digital-health-technologies>

**الخصوصية:**

- UK GDPR + DPA 2018.
- إطار المساءلة الخاص بـ ICO.
- DCB0129/0160 يسيران جنباً إلى جنب مع DPIA.

ستحتاج إلى مستشار تنظيمي. أسماء تظهر في أعمال أجهزة الأسنان:
BSI، TÜV Süd، DEKRA، SGS، MDC Medical Device Certification.

---

## 5. قائمة مرجعية لتجاوز حدود POC

عند انقلاب **أي** مما يلي، توقف وأعد فتح هذه القائمة:

- [ ] قرّرت تمرير صورة شعاعية لمريض حقيقي عبر النظام.
- [ ] أردت أن يستخدم طبيبٌ المخرجات لاتخاذ قرار.
- [ ] نشرت ما بعد `localhost`.
- [ ] شاركت العنوان مع أي شخص خارج قائمة المشاركين البحثيين.

كل من هذه الحالات يستدعي المسارات الكاملة 1–4 من
`Implant-ID-Manual-Tasks.md`.

---

## 6. لقطة الحالة — ما تنفّذه الشيفرة فعلياً

للمرجعية عند التخطيط للبنود أعلاه:

- عقد API مجمّد (v0.2.0) في `shared/contract/openapi.yaml`.
- 100 اختبار pytest خلفي، 42 اختبار vitest أمامي، 3 اختبارات
  Playwright e2e — جميعها خضراء.
- محرك قوالب تفسيرات حتمي (بلا LLM، قائمة فتحات بيضاء) —
  `backend/app/explanation/`.
- بوابة ثقة + "غير معروف" (دالة نقية بعتبات 0.60 / 0.10) —
  `backend/app/gating/`.
- إزالة الهوية عند الاستيعاب (تجريد EXIF/IPTC/XMP/ICC/PNG text
  chunks، وتجزئة محتوى البايتات النظيفة فقط) — `backend/app/ingest/`.
- مخطط SQLite مع فرض المفاتيح الأجنبية + `feedback_events` للإلحاق
  فقط + `audit_log` — `backend/app/db/`.
- `InferenceSource` بدائي مع مسار fixture مطابق بالتجزئة — استبدله
  خلف الواجهة نفسها بالنموذج الحقيقي في T3.6.
- بوابة جودة Web Worker (تباين Laplacian) على الواجهة الأمامية.
- ثابت لافتة POC داخل تنسيق البروتوكول ذاته، لا في نص الواجهة فقط.

عندما تبلغ معلماً مما سبق، فإن مسار الشيفرة الذي يتصل به موجود
بالفعل — كل ما يلزمك هو ملء البيانات، أو الأوزان، أو القرارات،
أو مستندات الامتثال.
