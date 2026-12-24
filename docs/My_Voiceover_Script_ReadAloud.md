# HexScholar — Read-Aloud Voiceover Script (Synced 1:1 with `HexScholar_Presentation_Silent.mp4`)

- **Total Duration:** `06:45` (19 scenes, ~132 words/minute natural pace)
- **Video File:** `docs/HexScholar_Presentation_Silent.mp4`
- **Tip:** Keep a steady, relaxed tone. Pause ~1 second when each slide changes.

---

### [00:00 – 00:18] Slide 1 — Title & Introduction
Hello Professor Rohani, and hello everyone. My name is Abdurrahman Çelik, student ID 220201003, from Üsküdar University. Today, I am excited to present my SE421 Prompt Engineering final project: **HexScholar**, a multi-agent academic research and methodology synthesis system built using structured prompt engineering.

---

### [00:18 – 00:44] Slide 2 — Problem & Motivation
When we write a literature review as engineering students, reading dozens of abstracts manually takes a lot of time. Many students turn to general-purpose LLMs with a single zero-shot prompt, but that creates three serious problems. First, the output is long, unstructured text that is hard to compare side by side. Second, the model quietly skips key details like sample size or hardware latency. And third, it often hallucinates metrics that are not even in the abstract.

---

### [00:44 – 01:12] Slide 3 — System Architecture
To solve this, I designed HexScholar as a sequential three-agent task-chaining pipeline backed by a deterministic Python verification layer. Raw paper abstracts enter through our Next.js dashboard. Agent 1 extracts structured JSON records. Before anything moves forward, our programmatic grounding guardrail checks every single number and dataset directly against the source abstract and cleans any unsupported claim. Then Agent 2 builds a four-column comparison matrix, and Agent 3 performs a critical peer review and identifies feasible research gaps.

---

### [01:12 – 01:38] Slide 4 — SE421 Prompt Engineering Methods
Every agent applies specific prompt engineering techniques from our SE421 course. Agent 1 combines the Five-Step Prompt Framework, an intermediary shorthand format — Method, arrow, Dataset, arrow, Result — and few-shot examples. Crucially, one few-shot example teaches the model to write "Not Explicitly Stated" whenever a parameter is missing. Agent 2 formats the verified JSON for senior engineering students, and Agent 3 uses dual role assignment with four-step Chain-of-Thought reasoning.

---

### [01:38 – 02:02] Slide 5 — Inside Agent 1 & Guardrail Code
Prompt instructions alone cannot guarantee zero hallucinations, so I combined prompting with programmatic verification. On the left, you can see our negative few-shot JSON template explicitly flagging missing fields. On the right is our Python guardrail in `guardrails.py`. It extracts every numeric token from Agent 1's output and verifies that it exists verbatim in the original abstract. If a number is ungrounded, the guardrail flags it and resets the field to "Not Explicitly Stated."

---

### [02:02 – 02:20] Slide 6 — Tech Stack & Live Demo Transition
For the implementation, the backend runs on Python 3.12 with FastAPI and Pydantic v2. It supports live Google Gemini API, OpenAI GPT-4o API, and an offline interactive demo engine so anyone can test it without API keys. The frontend is built with Next.js 15, TypeScript, and Tailwind CSS. Now, let's look at the live dashboard.

---

### [02:20 – 02:42] Live Demo 1 — Workbench & CS-12 Presets
Here is the HexScholar dashboard running locally on localhost port 3000. At the top, I included four preset groups from our twelve-paper Computer Science benchmark, or you can paste any custom abstracts. Right now we have three NLP and RAG papers loaded: CiteGuard-RAG, SparseLoRA, and SchemaPrompt. Notice that some of these abstracts omit latency or sample size, which makes them great for testing our guardrails.

---

### [02:42 – 03:08] Live Demo 2 — Agent 1: [M -> D -> R] & Fallback Badges
When I click "Run HexScholar 3-Agent Synthesis," the top metrics immediately show three papers synthesized, 100 percent valid schema, a 100 percent grounding score with zero hallucinations, and three verified capstone gaps. Below, Agent 1 displays the compact Method-to-Dataset-to-Result shorthand for each paper. Look at the amber "Fallback Flagged" badges on the right: instead of guessing missing latencies or sample sizes, Agent 1 cleanly outputs "Not Explicitly Stated."

---

### [03:08 – 03:24] Live Demo 3 — Agent 1 Raw JSON View
If we click "Inspect Raw JSON," we can verify the exact Pydantic-validated structure passed between agents. Every field follows our strict schema, and from the top-right panel, students can copy or download the full report as Markdown or JSON with one click.

---

### [03:24 – 03:48] Live Demo 4 — Agent 2: 4-Column Comparative Matrix
Moving to the Agent 2 tab, instead of reading long paragraphs, we get a clean four-column engineering matrix comparing Paper and Core Methodology, Dataset and Scale, Key Metrics and Results, and Limitations and Trade-offs. Underneath the table, Agent 2 highlights cross-paper insights — for instance, pointing out that two out of three papers omit runtime latency, which blocks direct deployment comparisons.

---

### [03:48 – 04:14] Live Demo 5 — Agent 3: IEEE CoT & 1-Semester Research Gaps
In the Agent 3 tab, the system acts simultaneously as an IEEE Peer Reviewer and an Undergraduate Thesis Advisor. You can see the green "AUDIT PASS 100%" badge and the transparent four-step Chain-of-Thought reasoning trace. Based strictly on the verified bottlenecks, Agent 3 proposes three realistic, one-semester undergraduate capstone research gaps — each with its rationale, suggested methodology, target dataset, evaluation metric, and exact paper citations.

---

### [04:14 – 04:30] Live Demo 6 — Programmatic Grounding Guardrail Log
Scrolling down inside Agent 3 shows the Programmatic Grounding Guardrail Log. Every single parameter across all three papers is individually checked against the source abstract and labeled as VERIFIED or FALLBACK_CORRECT, giving complete transparency.

---

### [04:30 – 04:50] Live Demo 7 — Zero-Shot vs. HexScholar Comparison
I also built a side-by-side comparison tab. On the left, a naive zero-shot prompt produces vague summary paragraphs that drop technical metrics and give generic future work advice. On the right, HexScholar delivers structured shorthand, an aligned four-column matrix, and grounded capstone topics.

---

### [04:50 – 05:06] Live Demo 8 — Validated Prompt Engineering Library
In the Prompt Library tab, you can browse all five prompt stages we developed — from Stage 0 Naive Zero-Shot all the way to Stage 4 Agent 3 — inspect the exact system prompts and templates, and copy any template directly.

---

### [05:06 – 05:24] Live Demo 9 — CS-12 Benchmark Dashboard
Finally, the CS-12 Evaluation tab displays our quantitative benchmark inside the web app. Here you can see our headline scores — 96.67 percent extraction accuracy, 100 percent schema compliance, 92.86 percent fallback accuracy, and 100 percent guardrail recall — along with the 12-paper breakdown table.

---

### [05:24 – 05:36] Slide 7 — Dashboard Showcase Summary
That wraps up the live walkthrough of the HexScholar interface, showing both Agent 1's structured extraction and Agent 3's transparent Chain-of-Thought audit side by side.

---

### [05:36 – 06:00] Slide 8 — CS-12 Quantitative Prompt Progression
Now let's review our evaluation results on the CS-12 benchmark, which covers 12 Computer Science abstracts with 14 deliberately omitted parameters. Moving from Tier 0 Zero-Shot to Tier 1 Five-Step boosts JSON schema compliance from zero to 100 percent. Adding Agent 1's few-shot negative constraints lifts missing-field fallback accuracy to 92.9 percent. And adding Agent 3's guardrail achieves 100 percent hallucination detection recall.

---

### [06:00 – 06:27] Slide 9 — Subfield Accuracy, Stress Test & P10 Error Analysis
Looking deeper in Figure 3, HexScholar achieved 100 percent extraction accuracy across NLP, Computer Vision, and Graph ML, and 86.7 percent on Edge AI. Our error analysis on Paper P10 found an interesting edge case: the phrase "beyond 64k tokens" refers to a context window, not a dataset size, showing why pairing semantic LLM reasoning with deterministic numeric checks is stronger than either alone. In our adversarial stress test injecting 24 fake metrics and latencies, the guardrail caught all 24 out of 24 with zero false positives.

---

### [06:27 – 06:45] Slide 10 — Conclusion & Future Work
To conclude, HexScholar delivers a working multi-agent dashboard, a validated five-stage prompt library, and strong empirical reliability: 96.7 percent extraction accuracy, 100 percent schema compliance, 92.9 percent fallback discipline, and 24 out of 24 hallucinations caught. In future work, I plan to add full-text arXiv PDF ingestion and direct LaTeX export. All code is available on GitHub. Thank you for watching!
