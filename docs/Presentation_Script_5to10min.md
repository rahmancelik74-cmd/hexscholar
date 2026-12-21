# HexScholar — 5–10 Dakikalık Video Sunum Senaryosu & YouTube Teslim Rehberi

**Ders:** SE421 – Prompt Engineering (2026–2027 Fall)  
**Öğrenci:** Abdurrahman Çelik (220201003)  
**Hedef Süre:** ~7–8 dakika (Hocanın istediği **5–10 dakika** aralığının tam ortası)  
**Sunum Slaytı:** `docs/HexScholar_Slides.html` dosyasını Chrome/Edge'de açıp **F11** (Tam Ekran) yap, yön tuşlarıyla (`→` / `←`) ilerle.

---

## Kayıt Öncesi 1 Dakikalık Hazırlık
1. Arka planda **FastAPI Backend** ve **Next.js Dashboard**'ı çalıştır:
   - Terminal 1: `cd backend` → `..\.venv\Scripts\uvicorn.exe app.main:app --port 8000`
   - Terminal 2: `cd frontend` → `npm run dev`
2. Tarayıcıda iki sekme açık olsun:
   - Sekme 1: `docs/HexScholar_Slides.html` (Slaytlar)
   - Sekme 2: `http://localhost:3000` (Canlı HexScholar Dashboard)
3. Ekran kaydı için **OBS Studio**, **Windows Ekran Alıntısı Aracı (Win+Shift+R)** veya **Loom** kullan. Mikrofon sesini 10 saniyelik deneme kaydıyla kontrol et.

---

## Dakika Dakika Sunum Akışı (İngilizce Anlatım — Ders İngilizce Olduğu İçin Önerilir)

### [0:00 – 0:50] Slayt 1–2: Giriş & Problem Tanımı
> "Hello Professor Rohani and everyone. My name is Abdurrahman Çelik, student ID 220201003, and today I am presenting my SE421 Prompt Engineering final project: **HexScholar — A Multi-Agent Academic Research & Methodology Synthesis System Using Structured Prompt Engineering**."
>
> "When engineering students conduct a literature review, screening dozens of paper abstracts manually is slow. Using a general-purpose LLM with a single zero-shot prompt seems fast, but it fails in three critical ways: first, unstructured verbose paragraphs that are impossible to compare side-by-side; second, silent omission of technical constraints like sample size or hardware latency; and third, **metric hallucination**, where the model invents numbers that never existed in the abstract."

### [0:50 – 2:10] Slayt 3–4: 3-Ajanlı Mimari & Prompt Engineering Yöntemleri
> "To solve this, HexScholar replaces single-prompt queries with a sequential **3-Agent Task Chaining pipeline** backed by a programmatic Pydantic grounding guardrail."
> - "**Agent 1 (Methodology & Metric Extractor)** applies the **Five-Step Prompt Framework**, an **Intermediary Shorthand Language (`[M -> D -> R]`)**, and **Few-Shot Input/Output templates**—including a negative example that explicitly teaches the model to output `'Not Explicitly Stated'` whenever a parameter is missing."
> - "Before passing data forward, our **Programmatic Grounding Guardrail** verifies every numeric metric and dataset directly against the raw source abstract and sanitizes any ungrounded claim."
> - "**Agent 2 (Comparative Matrix Synthesizer)** consumes only verified Agent 1 JSON and builds a standardized **4-column Markdown comparison matrix** tailored for senior engineering students."
> - "**Agent 3 (Critical Peer Reviewer & Safety Auditor)** uses **Dual Role Assignment**—acting simultaneously as an IEEE Peer Reviewer and an Undergraduate Thesis Advisor—applying **4-step Chain-of-Thought reasoning** to audit grounding and propose realistic **1-semester capstone research gaps**."

### [2:10 – 5:30] CANLI DEMO (Sekme 2: `http://localhost:3000`)
*(Burada tarayıcıda Sekme 2'ye geç ve adım adım tıkla)*

1. **Preset Yükleme (2:10 – 2:35):**
   - Üstteki **"NLP & Retrieval-Augmented LLMs (3 Papers)"** butonuna tıkla (P1 CiteGuard-RAG, P2 SparseLoRA, P3 SchemaPrompt).
   - *"Here we have three real-style CS abstracts. Notice that P1 and P3 omit hardware latency, while P2 omits sample size—ideal for testing our hallucination guardrails."*
2. **Pipeline Çalıştırma & Agent 1 (2:35 – 3:25):**
   - **"Run HexScholar 3-Agent Synthesis"** butonuna tıkla.
   - **Agent 1** sekmesinde `[M -> D -> R]` shorthand satırını ve sarı renkli **`Fallback Flagged: hardware_latency / sample_size`** etiketlerini göster.
   - **"Inspect Raw JSON"** butonuna 5 saniye basıp katı JSON şemasını göster.
3. **Agent 2 — 4-Sütunlu Matris (3:25 – 4:00):**
   - **Agent 2: 4-Col Matrix** sekmesine tıkla.
   - *"Instead of verbose paragraphs, students get an apples-to-apples 4-column engineering table plus cross-paper trade-off insights."*
4. **Agent 3 — IEEE CoT, Audit & 1-Semester Research Gaps (4:00 – 4:45):**
   - **Agent 3: IEEE CoT & Audit** sekmesine tıkla.
   - 4 adımlı Chain-of-Thought izini, **AUDIT PASS (100.0%)** rozetini, 3 adet 1-dönemlik bitirme projesi önerisini ve alttaki **Programmatic Grounding Guardrail Log** tablosunu göster.
5. **Zero-Shot vs. HexScholar & Prompt Library (4:45 – 5:30):**
   - **Zero-Shot vs. HexScholar** sekmesine tıkla; sol taraftaki dağınık Zero-Shot paragrafı ile sağdaki yapılandırılmış çıktıyı kıyasla.
   - Üst menüden **Prompt Library (5)** sekmesine tıkla: *"Here is our documented prompt evolution from Stage 0 Zero-Shot through Stage 4 Agent 3."*
   - Üst menüden **CS-12 Evaluation** sekmesine tıkla ve benchmark ekranını göster.

### [5:30 – 7:00] Slayt 5–7: CS-12 Deneysel Değerlendirme, Hata Analizi & Sonuç
*(Sekme 1'deki slaytlara dön)*
> "To validate HexScholar quantitatively, I built the **CS-12 benchmark** containing 12 Computer Science abstracts across 4 subfields with 14 deliberately absent parameters, plus a **24-case adversarial hallucination injection stress test**."
> - "**96.67%** field extraction accuracy, **100%** strict JSON schema compliance, and **92.86%** missing-field fallback discipline."
> - "When we adversarially injected 24 fake metrics and latencies across the 12 papers, our programmatic grounding guardrail caught **24 out of 24 hallucinations (100% recall, 100% precision, 0 false positives)**, leaving **zero residual hallucinations**."
> - "Interestingly, our error analysis on Paper P10 (*KVCompress-4Bit*) revealed a subtle edge case where `'64k tokens'`—a context-window length—was misread as sample size by deterministic rules, proving why pairing semantic LLM few-shot prompts with deterministic numeric guardrails is stronger than either alone."
> - "In future work, we plan to extend HexScholar to full-text arXiv PDF ingestion and LaTeX/BibTeX export. Thank you for watching!"

---

## YouTube Yükleme ve STIX Teslim Kontrol Listesi (Çok Önemli!)
- [ ] Videoyu YouTube Studio'ya yükle ve görünürlüğü kesinlikle **"Liste Dışı (Unlisted)"** yap (**Özel / Private YAPMA!**).
- [ ] YouTube linkini tarayıcıda **Gizli Sekme (Incognito)** açarak test et — giriş yapmadan oynuyorsa tamamdır.
- [ ] GitHub reponu public olarak yükle (ve istersen `frontend/` klasörünü Vercel'e deploy et).
- [ ] `docs/HexScholar_Final_Report.docx` dosyasını Microsoft Word'de aç ve kapak tablosundaki iki kırmızı satırı doldur:
  1. **Presentation video:** YouTube Unlisted linkin
  2. **App / code link (optional):** GitHub (ve varsa Vercel) linkin
- [ ] Kaydet ve **25 Aralık 2026, 23:59**'dan önce **STIX** üzerinden sadece `.docx` raporunu yükle (video dosyasının kendisini STIX'e yükleme!).
