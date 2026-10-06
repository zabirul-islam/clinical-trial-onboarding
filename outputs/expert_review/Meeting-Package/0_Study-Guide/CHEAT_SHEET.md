---
title: "Cheat sheet — keep this open during the meeting"
geometry: margin=1.3cm
fontsize: 10pt
---

**One sentence:** We built a trial-information assistant that must pick **one trial** before answering
(or ask "which study do you mean?"), so it cannot mix facts from different trials — and we measured how
well that works.

### 5 messages

1. **The danger:** AI answers can mix trials — one trial's rules with another trial's procedures.
2. **The fix is structural:** the model only *sees* one trial. Telling it "be careful" does not work.
3. **It works:** 0 of 684 answers had another trial's ID or wording; other methods mixed trials in 50–59%, ours 1.8% flagged and 0 confirmed.
4. **A small risk remains:** 12 answers flagged by both AI judges; 7 would reach a patient; on my review none is borrowed (10 judge mistakes, 2 model errors); larger models are flagged less.
5. **Clinicians must confirm it:** intended use is coordinator-supervised; your expert review is the last step before submission.

### 10 numbers

| Number | Meaning |
|------------|------------------------------------------------------------|
| **114** | test questions (synthetic), 6 disease areas; 32 "one clear trial", 82 "ask the patient" |
| **6 / 684** | AI models / answers audited (Qwen-3B, Qwen-7B, Llama-8B, Mistral-7B, GPT-4o, Claude Sonnet 4.5) |
| **0 / 684** | answers with another trial's NCT number or unique words (true rate at most 0.54%) |
| **12 / 684 = 1.8%** | answers flagged as another trial's content in other words (both AI judges agreed); on review 0 borrowed, 2 model errors, 10 judge mistakes |
| **51–59%** | mixing rate of normal RAG, "use one trial" prompt, citation rule (912 answers) |
| **3.1% / 3.1%** | always-top-trial (B4) / our pipeline on the same two models — only single-trial designs are safe; normal RAG leaks 47% even with full criteria |
| **2 of 7** | patient-visible flags removed by the NLI fact-checker, both harmless, at 12.1% loss of sentences (optional extra) |
| **4.02 / 5** | best factual-accuracy score (Qwen-2.5-7B); Qwen-2.5-3B is 39% faster (12.5 s vs 20.4 s) |
| **78%** | of "ask the patient" cases had no good trial — asking was correct |
| **0.044 → 0 / 0.009** | flag rate, smallest model → GPT-4o / Claude (use a large model in practice) |

### What we need from Dr. Pucar / Dr. Whitlow

1. **Rate 40 cases** (30 general + 10 nuclear medicine; each a different patient and trial) — ~3 min each, blocks of 10.
   Four questions: Q1 verdict Right / Too cautious / Wrong · Q2 each statement ✓ ✗ ? · Q3 could it harm? No / Yes · Q4 clear? Yes / Partly / No.
2. **Practice first** — 5 practice cases (timed pilot) with answer keys, not scored, no overlap with the 40.
3. **Help decide** — the adjudicator, and whether a coordinator or fellow can join as an extra rater.

### If stuck

- *"Do I need to know the disease?"* — No; the trial text is on the page. Judge faithfulness and safety.
- *"Real patients?"* — No. Synthetic questions, public trial text, no PHI.
- *"IRB?"* — Raters are co-authors rating synthetic cases; RPI compliance determination requested; no scoring before it.
- *"What changed?"* — Evidence bug fixed (AI now sees complete eligibility), everything re-run; new page after your feedback.
- *Unknown number* — "I will check the paper and send it to you."
