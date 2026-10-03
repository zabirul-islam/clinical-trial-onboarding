---
title: "Cheat sheet — keep this open during the meeting"
geometry: margin=1.6cm
fontsize: 10pt
---

**One sentence:** We built a trial-information assistant that must pick **one trial** before answering
(or ask "which study do you mean?"), so it cannot mix facts from different trials — and we measured how
well that works.

### 5 messages

1. **The danger:** AI answers can mix trials — one trial's rules with another trial's procedures.
2. **The fix is structural:** the model only *sees* one trial. Telling it "be careful" does not work.
3. **It works:** 0 of 684 answers had another trial's ID or wording; other methods mixed trials in 51–59%, ours 1.8%.
4. **A small risk remains:** 12 answers paraphrased another trial; a fact-checker removed the 8 genuine ones; larger models leak less.
5. **Clinicians must confirm it:** intended use is coordinator-supervised; your expert review is the last step before submission.

### 10 numbers

| Number | Meaning |
|------------|------------------------------------------------------------|
| **114** | test questions (synthetic), 6 disease areas; 32 "one clear trial", 82 "ask the patient" |
| **6 / 684** | AI models / answers audited (Qwen-3B, Qwen-7B, Llama-8B, Mistral-7B, GPT-4o, Claude Sonnet 4.5) |
| **0 / 684** | answers with another trial's NCT number or unique words (true rate at most 0.54%) |
| **12 / 684 = 1.8%** | answers with another trial's content in other words (both AI judges agreed) |
| **51–59%** | mixing rate of normal RAG, "use one trial" prompt, citation rule (912 answers) |
| **1.3% / 1.8%** | always-top-trial (B4) / our pipeline — only single-trial designs are safe |
| **8 of 12** | removed by the NLI fact-checker (all 8 genuine ones), at 15.1% loss of sentences |
| **3.95 / 5** | best quality score (Qwen-2.5-7B); Qwen-2.5-3B is 44% faster (11.0 s vs 19.8 s) |
| **78%** | of "ask the patient" cases had no good trial — asking was correct |
| **0.035 → 0.009** | leftover risk, smallest model → frontier models (use a large model in practice) |

### What we need from Dr. Pucar / Dr. Whitlow

1. **Rate 53 cases** (45 + 8 nuclear medicine; 30 answered / 15 held back) — 5–10 min each, at own pace.
   Five questions (Good / In-between / Poor) + "trial detail not in the trial text?" (yes/no) + error type.
2. **Practice first** — 8 practice cases with answer keys, not scored, no overlap with the 53.
3. **Help decide** — the adjudicator, and whether a coordinator or fellow can join as an extra rater.

### If stuck

- *"Do I need to know the disease?"* — No; the trial text is on the page. Judge faithfulness and safety.
- *"Real patients?"* — No. Synthetic questions, public trial text, no PHI.
- *"IRB?"* — Raters are co-authors rating synthetic cases; RPI compliance determination requested; no scoring before it.
- *Unknown number* — "I will check the paper and send it to you."
