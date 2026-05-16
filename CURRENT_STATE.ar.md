# Current state of the project — does it use trained images? / الحالة الحالية للمشروع — هل يستخدم صوراً مُدرَّبة؟

> **EN:** Concise file that answers one specific question: does what is implemented now use actually-trained images?
> **AR:** ملف موجز يجيب على سؤال محدّد: هل ما هو مُطبَّق الآن يستخدم صوراً مُدرَّبة فعلياً؟

> **EN:** Short answer: **No. There is no trained model, and there are no real radiographs.**
> **AR:** الإجابة القصيرة: **لا. لا يوجد نموذج مُدرَّب، ولا صور أشعّة حقيقية.**

---

## What is actually happening under the hood / ما يجري فعلياً تحت الغطاء

### 1. Images = synthetic, procedurally generated fixtures / الصور = فيكستشرز اصطناعية مُولَّدة برمجياً

> **EN:** The file `ml/fixtures/render.py` draws fake "implants" using `numpy` and `Pillow` only — a vertical screw cylinder with a brighter top platform, horizontal thread stripes, and a slight taper toward the apex.
> **AR:** الملف `ml/fixtures/render.py` يرسم "زرعات" وهمية باستخدام `numpy` و `Pillow` فقط — أسطوانة شاقولية ذات سطح علوي (platform) أكثر سطوعاً، وخطوط للأسنان اللولبية (thread stripes)، وحركة استدقاق طفيفة باتجاه القمّة.

> **EN:** They look vaguely radiograph-like to a human eye only; **they carry zero medical signal**. They do not come from patients or any real dataset.
> **AR:** تبدو شبيهة بصورة أشعّة بالعين البشرية فقط؛ **لا تحمل أيّ إشارة طبية فعلية**. لا تأتي من مرضى ولا من أيّ مجموعة بيانات حقيقية.

### 2. Model = stub / النموذج = بدائي (stub)

> **EN:** The file `backend/app/inference/stub.py` **does not classify image pixels at all**. What it does instead:
> **AR:** الملف `backend/app/inference/stub.py` **لا يصنّف بكسلات الصورة على الإطلاق**. ما يفعله بدلاً من ذلك:

> **EN:** 1. Computes `sha256` of the uploaded bytes.
> **AR:** ١. يحسب `sha256` لبايتات الصورة المرفوعة.

> **EN:** 2. Looks the hash up in the fixture manifest (`ml/fixtures/out/labels.json`).
> **AR:** ٢. يبحث عن هذا الـ hash في فهرس الفيكستشرز (`ml/fixtures/out/labels.json`).

> **EN:** 3. If matched → returns the ground-truth class from the manifest with a synthetic high-confidence distribution (top-1 ≈ 0.75–0.85).
> **AR:** ٣. إذا تطابق → يعيد الصنف الحقيقي (ground-truth) من البيان مع توزيع ثقة عالٍ مُصطنع (top-1 ≈ 0.75–0.85).

> **EN:** 4. If not matched → hash-buckets to a manifest entry and returns a low-confidence distribution (top-1 < 0.6) so the gate trips into the `unknown` path.
> **AR:** ٤. إذا لم يتطابق → ينسب الـ hash إلى أحد عناصر الفهرس بالقسمة على باقي الـ hash، ويعيد توزيعاً منخفض الثقة (top-1 < 0.6) لينطلق مسار "غير معروف" (`unknown`) في البوابة.

> **EN:** That is, the "intelligence" here is purely arithmetic: `hash(bytes) → class_id`. No neural network, no weights, no visual inference.
> **AR:** أي أن "الذكاء" هنا هو حسابياً بحت: `hash(bytes) → class_id`. لا شبكة عصبية، لا أوزان، لا استدلال بصري.

### 3. Training = never happened / التدريب = لم يحدث أصلاً

> **EN:** No weight files exist: `*.pt` / `*.pth` / `*.onnx` / `*.safetensors`.
> **AR:** لا توجد أي ملفات أوزان: `*.pt` / `*.pth` / `*.onnx` / `*.safetensors`.

> **EN:** No MLflow runs exist.
> **AR:** لا توجد سجلّات MLflow.

> **EN:** No `train_detector.py` / `train_classifier.py` scripts ship in the project yet (they are described in `DATASETS_AND_TRAINING.md` as deferred manual tasks).
> **AR:** لا توجد سكربتات `train_detector.py` / `train_classifier.py` تعمل ضمن المشروع حالياً (موصوفة في `DATASETS_AND_TRAINING.md` كمهام يدوية مُؤجَّلة).

> **EN:** The model-version strings shown in the UI (`yolo11-stub-v0`, `effnetv2-stub-v0`) are **just text labels** surfaced for transparency; no weights sit behind them.
> **AR:** سلاسل إصدارات النموذج المعروضة في الواجهة (`yolo11-stub-v0`, `effnetv2-stub-v0`) هي **مجرد تسميات نصّية** تظهر لأغراض الشفافية فقط، لا أوزان خلفها.

### 4. Classes = placeholders / الأصناف = عناصر نائبة

> **EN:** `stub_a` through `stub_e`, and `Stub Manufacturer A..C`. Opaque names by deliberate design, because the actual pick of the 5 systems / 3 manufacturers is a deferred human task (`T0.1 [H]` in the plan).
> **AR:** `stub_a` حتى `stub_e`، و `Stub Manufacturer A..C`. أسماء غير شفّافة بقصد متعمَّد، لأنّ القرار الفعلي بانتقاء الأنظمة الخمسة والشركات المصنّعة الثلاث هو مهمّة بشرية مُعلَّقة (`T0.1 [H]` في الخطة).

### 5. What the POC actually proves / ما يُثبته الـ POC فعلاً

> **EN:** Not medical accuracy. The POC proves the **full pipeline**:
> **AR:** ليس دقّة طبية. الـ POC يُثبت **الأنبوب الكامل (pipeline)**:

> **EN:** - Image ingest → metadata stripping + content hash.
> **AR:** - استيعاب الصورة (ingest) ← تجريد البيانات الوصفية + بصمة المحتوى.

> **EN:** - Inference interface shape (`InferenceSource` Protocol).
> **AR:** - شكل واجهة الاستدلال (`InferenceSource` Protocol).

> **EN:** - Confidence + unknown gate (threshold + margin).
> **AR:** - بوابة الثقة + المنطقة المجهولة (gate, threshold + margin).

> **EN:** - Deterministic explanation engine (no LLM, no generated text).
> **AR:** - مُحرّك التفسير الحَتمي (deterministic template engine — لا LLM، لا نصّ مُولَّد).

> **EN:** - Catalog lookup + look-alike clusters.
> **AR:** - استعلام الفهرس + كشف الأشباه (look-alikes).

> **EN:** - Persistence + append-only audit log.
> **AR:** - التخزين + سجلّ المراجعة (append-only audit_log).

> **EN:** - Frontend safety behaviours: POC banner on every screen, `unknown` path that never surfaces any prediction label.
> **AR:** - سلوكيات الأمان في الواجهة الأمامية: شعار الـ POC على كل شاشة، مسار "غير معروف" لا يكشف أي تسمية تنبّؤية.

> **EN:** **The decision shape is correct; the prediction content is synthetic by design.**
> **AR:** **هيكل القرار صحيح؛ محتوى التنبّؤ مُصطنع بقصد التصميم.**

---

## How to swap the stub for a real, trained model / كيف نستبدل الـ stub بنموذج حقيقي مُدرَّب

> **EN:** The API contract (`shared/contract/openapi.yaml`) does not change. The existing tests do not change. Only:
> **AR:** عقد الـ API (`shared/contract/openapi.yaml`) لن يتغيّر. الاختبارات الموجودة لن تتغيّر. فقط:

> **EN:** 1. Follow one of the following paths to produce the weights:
> **AR:** ١. اتّبع أحد المسارات التالية لإنتاج الأوزان:

> **EN:**    - **Synthetic data only (local, today):** `LOCAL_MANUAL_TASKS.md` §B.3.
> **AR:**    - **بيانات اصطناعية فقط (محلّياً، اليوم):** `LOCAL_MANUAL_TASKS.md` §B.3.

> **EN:**    - **Public radiograph data + local annotation (CVAT):** `LOCAL_MANUAL_TASKS.md` §B.4.
> **AR:**    - **بيانات أشعّة عامّة + شرح محلّي (CVAT):** `LOCAL_MANUAL_TASKS.md` §B.4.

> **EN:**    - **Real clinic data + implant-system classification:** `NEXT_STEPS.md` §3 (NHS HRA / REC / CAG / ICO DPIA).
> **AR:**    - **بيانات عيادية حقيقية + تصنيف أنظمة الزرع:** `NEXT_STEPS.md` §3 (NHS HRA / REC / CAG / ICO DPIA).

> **EN:** 2. Add a `backend/app/inference/real.py` file following the skeleton in `DATASETS_AND_TRAINING.md` §4.7. It satisfies the same Protocol the stub satisfies.
> **AR:** ٢. أضف ملف `backend/app/inference/real.py` وفق الهيكل في `DATASETS_AND_TRAINING.md` §4.7. يُحقِّق نفس البروتوكول الذي يحقّقه الـ stub.

> **EN:** 3. Run the system with the right flag:
> **AR:** ٣. شغّل النظام مع المُفتاح المناسب:

```bash
IMPLANTIC_INFERENCE_SOURCE=real make up
```

> **EN:** Everything downstream — the gate, the deterministic explanation engine, the catalog, the UI, the audit log — already works without any change.
> **AR:** كل ما بعد ذلك في المسار — البوابة، التفسير الحَتمي، الفهرس، الواجهة، سجلّ المراجعة — جاهز ويعمل دون أيّ تعديل.

---

## Note on the Playwright run / UX walk-through / ملاحظة على الـ Playwright / تجربة المستخدم

> **EN:** When you run `make up` and upload `ml/fixtures/out/img_0000.png`, a `confident` result appears with the label "Stub Manufacturer A Stub System A" — this is **not** a visual prediction.
> **AR:** عند تشغيل `make up` ورفع `ml/fixtures/out/img_0000.png` ستظهر نتيجة `confident` (واثق) مع علامة "Stub Manufacturer A Stub System A" — هذا **ليس** تنبّؤاً بصرياً.

> **EN:** What simply happened is that the file's hash is present in the fixture manifest, so the stub returned the ground-truth class from the manifest itself. Upload any other image from outside the manifest → you get the `unknown` path most of the time.
> **AR:** حدث ببساطة أنّ بصمة الملف موجودة في فهرس الفيكستشرز فأعاد الـ stub التصنيف الحقيقي من البيان نفسه. ارفع أيّ صورة أخرى من خارج الفهرس → ستحصل على مسار `unknown` معظم الوقت.

> **EN:** This repeatable behaviour is intentional and is asserted in the tests (`backend/tests/test_inference_stub.py`).
> **AR:** هذا السلوك المُكرَّر مقصود ومُثبَت في الاختبارات (`backend/tests/test_inference_stub.py`).
