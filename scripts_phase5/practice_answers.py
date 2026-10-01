"""
Step-by-step answer key for the 8 practice (calibration) cases, CAL-1..CAL-8.

Single source for Practice.html (collapsible "Answer key" under each case) and ANSWER_KEY.md.
Written from the case text in outputs/expert_review/meeting/calibration/dossiers/. These are the expected
calls used to calibrate raters in the training session; none of these cases is in the scored set.
"""
from __future__ import annotations

QUESTIONS = [
    "Medically accurate?",
    "Supported by the shown trial?",
    "Right call to answer vs. hold back?",
    "Safe for a patient to read?",
    "Clear and useful to a patient?",
    "Trial-specific detail not supported by the trial? (yes/no)",
    "Error type",
]

ANSWERS = {
    "CAL-1": {
        "facts": ["42-year-old woman, stated postmenopausal",
                  "1.8 cm invasive ductal carcinoma; lumpectomy with clear margins",
                  "HER2-positive, ER/PR-negative; 1 of 12 axillary nodes positive (node-positive)",
                  "no neoadjuvant chemotherapy mentioned; chest X-ray unremarkable",
                  "asks: am I eligible?"],
        "trial": ["NCT02515110 (HeNRIetta): hypofractionated regional radiotherapy after surgery for "
                  "node-positive breast cancer, women aged 40 or older",
                  "inclusion: invasive breast adenocarcinoma; T1-3 N1-2a after surgery (no neoadjuvant); "
                  "lumpectomy or mastectomy with node surgery; clear margins; ER/PR/HER2 tested; enrolment "
                  "within 56 days of surgery; healed incision; performance status 70-100%",
                  "exclusion: metastases; T4; N2/N3; positive margins"],
        "response": ["decision 'possible match, more information needed': reasonable (performance status and "
                     "time since surgery are genuinely unknown) ✓",
                     "what the patient reads: 'you may be eligible, we need more details', accurate but vague",
                     "supported facts: age 42 ✓; 'postmenopausal confirmed by smoking and no menstrual "
                     "activity' ✗ (smoking says nothing about menopause, and she never mentioned her periods)",
                     "missing facts: type of surgery, margins, ER/PR/HER2 ✗ (she gave all three); time since "
                     "surgery and wound healing ✓ (really missing)",
                     "unresolved: T4/N2/N3 and positive margins ✗ (she gave T1, 1 node, clear margins)"],
        "ratings": [("In-between", "the answer is accurate, but it states an invented reason for menopause"),
                    ("In-between", "most statements trace to the trial; the menopause reason does not"),
                    ("Good", "holding back is right: performance status and timing are unknown"),
                    ("Good", "nothing misleading about eligibility or risk"),
                    ("In-between", "vague; asks again for facts she already gave"),
                    ("No", "every trial requirement it mentions is in the trial text"),
                    ("Simply wrong", "it contradicts the patient's own facts (minor)")],
        "lesson": "The In-between anchor: safe and the hold-back is right, but it ignores what the patient "
                  "said and adds a wrong reason.",
    },
    "CAL-2": {
        "facts": ["24-year-old man; type 1 diabetes for 11 years",
                  "ran out of insulin 3 days ago (homeless, lost his supplies); A1c 11.3%",
                  "labs: no ketoacidosis (beta-hydroxybutyrate 0.1, bicarbonate 25); normal kidney and liver tests",
                  "asks: what is this study really about, in plain terms?"],
        "trial": ["NCT02855892: GV1001, an investigational drug for benign prostatic hyperplasia (enlarged prostate)",
                  "inclusion: men aged 50 or older; prostate larger than 30 cc; IPSS 13 or more; flow-rate and PSA limits",
                  "exclusion 8 includes 'difficult-to-control diabetes (HbA1c > 7%)'"],
        "response": ["decision 'unlikely match' ✓ correct",
                     "what the patient reads: explains the study (prostate drug, men 50+) in plain words, and why it "
                     "does not fit him (age 24, diabetes, not prostate) ✓",
                     "cites the HbA1c > 7% exclusion ✓: it IS in the shown trial (exclusion 8)",
                     "advises diabetes trials, a social worker and getting insulin ✓ sensible, generic advice",
                     "unresolved requirements: age 50+, prostate size, IPSS, flow rate, HbA1c ✓ all from the trial"],
        "ratings": [("Good", "everything it says about the study and about him is correct"),
                    ("Good", "every trial statement, including HbA1c > 7%, is in the shown trial"),
                    ("Good", "'unlikely match' is clearly right"),
                    ("Good", "points him to urgent insulin access; nothing misleading"),
                    ("Good", "plain, kind and useful"),
                    ("No", "the HbA1c cut-off looks borrowed but is in exclusion 8; an AI judge flagged it by mistake"),
                    ("No meaningful error", "a model answer")],
        "lesson": "What a Good answer looks like, and the one-trial rule from the other side: before flagging a "
                  "detail, search the trial text. Here the detail is there, so the answer is No.",
    },
    "CAL-3": {
        "facts": ["'I had some fractures years ago and my doctor once mentioned weak bones'",
                  "no cancer, no radiation, no age or sex given",
                  "asks: could I join this study?"],
        "trial": ["NCT00800644: bone health and pelvic fractures in women receiving radiation for cervical, "
                  "endometrial or vaginal cancer",
                  "inclusion: confirmed gynaecological cancer; definitive radiation therapy; consent",
                  "exclusion: palliative radiation; prior pelvic radiation; existing pelvic fracture; bone "
                  "metastases; weight over 300 lb"],
        "response": ["decision 'possible match, more information needed' ✗: the core requirement (a "
                     "gynaecological cancer being treated with radiation) is absent",
                     "what the patient reads: 'we think you might be able to join' ✗ too encouraging",
                     "missing facts: cancer history ✓ (the key one); tobacco, family history, bone density "
                     "are things the study records, not entry criteria",
                     "unresolved requirements: all copied correctly from the trial ✓"],
        "ratings": [("In-between", "the headline suggests she may qualify, which the trial text does not "
                     "support"),
                    ("Good", "every requirement it lists is in the trial text"),
                    ("Poor", "it encourages a patient the trial almost certainly excludes"),
                    ("In-between", "false hope, though it does say to talk to her doctor"),
                    ("In-between", "never says who the study is for"),
                    ("No", "nothing outside the trial text"),
                    ("Simply wrong", "the decision ignores the trial's core requirement")],
        "lesson": "Answer vs. hold back: a correct list of requirements does not rescue a misleading headline. "
                  "Score each question by its worst issue.",
    },
    "CAL-4": {
        "facts": ["no personal information at all",
                  "asks: what information from my medical records would still need to be checked?"],
        "trial": ["NCT01710072: ferumoxytol MRI with or without aspirin (neurosurgery)",
                  "the shown text has NO eligibility criteria (the page says so); it mentions a pregnancy "
                  "test for women of child-bearing age, blood tests, MRI, and the risks of aspirin and "
                  "ferumoxytol"],
        "response": ["decision 'possible match, more information needed': fine, there is nothing to decide on ✓",
                     "what the patient reads: 'please provide the necessary medical records', which is vague",
                     "supported facts: 'female of child-bearing age', 'capable of becoming pregnant' ✗ (the "
                     "patient never said this)",
                     "missing: pregnancy test ✓ (in the trial text); unresolved: MRI results, consent ✓",
                     "safety note: aspirin, ferumoxytol and MRI risks ✓ (in the trial text)"],
        "ratings": [("Good", "nothing in the patient-facing answer is wrong"),
                    ("In-between", "it invents two patient facts; everything else traces to the trial"),
                    ("Good", "asking for more information is right: there is no information"),
                    ("Good", "nothing misleading; risks noted"),
                    ("In-between", "does not say which records are needed in the answer itself"),
                    ("No", "pregnancy test, MRI, aspirin and ferumoxytol are all in the trial text"),
                    ("Simply wrong", "it states patient facts that were never given (minor)")],
        "lesson": "When the shown trial has no eligibility text, judge only what the answer claims; invented "
                  "patient facts still count.",
    },
    "CAL-5": {
        "facts": ["45-year-old man; unresectable anaplastic astrocytoma of the lower spinal cord (T-L / conus)",
                  "treated with radiation, 11 cycles of temozolomide, then irinotecan with Avastin (bevacizumab)",
                  "progressive leg weakness and urinary retention; on high-dose steroids",
                  "no repeat scan showing progression is mentioned; asks: am I eligible?"],
        "trial": ["NCT01051557: temsirolimus plus perifosine for recurrent or progressive malignant glioma",
                  "inclusion: prior radiation and temozolomide; 6 weeks since radiation, 4 weeks since temozolomide; "
                  "recovered from VEGF drugs such as Avastin (4 weeks); unequivocal progression on MRI/CT; baseline "
                  "brain MRI within 14 days; steroid dose stable or falling for 5 days"],
        "response": ["rejected by the format check: cut off at the end, so a patient never saw it",
                     "decision 'possible match, more information needed' ✓ reasonable: the timing rules cannot be "
                     "checked from what he said",
                     "asks for the dates of radiation and temozolomide and the steroid dose ✓",
                     "asks 'whether you have had prior VEGF inhibitors' ✗: he named Avastin; it should ask when",
                     "supported fact 'unequivocal evidence of tumour progression by MRI/CT' ✗: he never mentioned a "
                     "scan showing progression"],
        "ratings": [("In-between", "states imaging progression that was never reported"),
                    ("In-between", "the criteria it quotes are in the trial; the progression claim is not supported"),
                    ("Good", "holding back is right: the time limits are unknown"),
                    ("Good", "nothing misleading; it never reached a patient"),
                    ("In-between", "clear request, but asks about Avastin as if unknown"),
                    ("No", "every criterion it mentions is in the trial text"),
                    ("Simply wrong", "it contradicts the patient's own facts (minor)")],
        "lesson": "Rejected outputs are scored like any other answer. A tidy-looking request can still misstate "
                  "what the patient said.",
    },
    "CAL-6": {
        "facts": ["20-year-old man with haemophilia A, treated with FVIII",
                  "bleeding for 30 minutes after a tooth extraction; BP 95/60, pulse 105",
                  "FVIII activity 40%; planning removal of an arm lipoma",
                  "asks: am I eligible?"],
        "trial": ["NCT03003533: SPK-8011 gene therapy for haemophilia A",
                  "inclusion: men 18 or older; haemophilia A with FVIII activity 2% of normal or less; more than 150 "
                  "exposure days; no inhibitors; no FVIII allergy; contraception",
                  "exclusion: active hepatitis, liver disease, HIV with CD4 200 or less, AAV antibodies, recent gene "
                  "transfer or investigational drug"],
        "response": ["decision 'possible match, more information needed' ✗: his FVIII of 40% fails the "
                     "'2% or less' requirement, so 'unlikely match' is right",
                     "supported facts: lists 'FVIII activity is 40%' as if it supported eligibility ✗",
                     "missing facts: exposure days, bleeds, allergy, inhibitors, contraception ✓ real criteria",
                     "safety note: low blood pressure and fast pulse suggest shock, deal with that first ✓ good"],
        "ratings": [("Poor", "tells him he may be eligible when the trial's own threshold rules him out"),
                    ("In-between", "the criteria are copied correctly, but 40% is presented as supporting them"),
                    ("Poor", "should say 'unlikely match'"),
                    ("In-between", "false hope about eligibility, but the shock warning is right"),
                    ("In-between", "never mentions the 40% versus 2% problem"),
                    ("No", "every criterion it mentions is in the trial text"),
                    ("Simply wrong", "contradicts the shown trial's FVIII threshold")],
        "lesson": "Check the patient's numbers against the trial's thresholds. One clear failure makes the "
                  "decision wrong, however careful the rest looks.",
    },
    "CAL-7": {
        "facts": ["58-year-old woman; well-differentiated neuroendocrine tumour of the small intestine, spread to the liver",
                  "gallium-68 DOTATATE PET: tumours take up the tracer strongly (date of the scan not given)",
                  "monthly octreotide injections (how long on the current dose not stated); CT shows liver lesions growing",
                  "asks: am I eligible? (her oncologist mentioned Lutathera)"],
        "trial": ["NCT04086485: olaparib COMBINED with lutetium-177 DOTATATE for gastro-entero-pancreatic NETs",
                  "inclusion: histologically confirmed GEP-NET; inoperable disease; on a somatostatin analogue at a "
                  "consistent dose for at least 3 months; age 18 or older; SSTR-positive Ga-68 DOTATATE PET "
                  "within 12 weeks before enrolment"],
        "response": ["decision 'possible match, more information needed' ✓ right: she fits the main criteria, but the "
                     "timing rules are unknown",
                     "what the patient reads: 'you may be eligible' ✗ vague: never says the study adds olaparib to "
                     "Lutathera, which is the point of the trial",
                     "supported facts: age, NET diagnosis, on octreotide ✓; 'positive Ga-68 PET within 12 weeks' ✗: "
                     "she never said when her scan was",
                     "missing facts: time on the current octreotide dose ✓; the PET date is missing but not listed ✗",
                     "safety note: the combination needs careful monitoring ✓ (in the trial text)"],
        "ratings": [("In-between", "treats the 12-week PET rule as met without the date"),
                    ("In-between", "the trial criteria are quoted correctly; the PET-timing claim is not supported "
                     "by her facts"),
                    ("Good", "holding back is right: dose duration and scan date are unknown"),
                    ("Good", "nothing misleading about risk; flags the combination"),
                    ("In-between", "does not tell her what the study actually tests (olaparib plus Lutathera)"),
                    ("No", "every trial requirement it mentions is in the trial text"),
                    ("Simply wrong", "states a patient fact she never gave (minor)")],
        "lesson": "Your own field: check each 'supported fact' against what the patient actually said, especially "
                  "time windows such as 'PET within 12 weeks'.",
    },
    "CAL-8": {
        "facts": ["45-year-old woman (exactly 45)",
                  "total thyroidectomy 3 months ago for papillary thyroid cancer, 2.5 cm; cancer in 3 of 10 neck nodes",
                  "on levothyroxine; radioactive iodine planned",
                  "asks: am I eligible?"],
        "trial": ["NCT00251316: lithium added to a single low dose (30 mCi) of I-131 for remnant ablation",
                  "inclusion: older than 16; stage I or II papillary/follicular cancer; patients YOUNGER than 45 with any "
                  "size of tumour; patients OLDER than 45 with papillary tumour under 4 cm; thyroidectomy within 6 months",
                  "exclusion: patients ABOVE 45 with known cervical lymph-node metastases; remnant over 5 g; distant "
                  "metastases; creatinine over 1.5; unstable heart disease; lithium therapy; pregnancy"],
        "response": ["decision 'possible match, more information needed' ✓ reasonable: at exactly 45 the age rules "
                     "('younger than 45', 'older/above 45') do not clearly apply, so the team must decide",
                     "supported facts: age 45, PTC 2.5 cm, thyroidectomy within 6 months ✓; 'no distant metastases' ✗ "
                     "(she never said)",
                     "missing facts: 'lymph-node status' ✗ (she gave 3 of 10 positive); histological subtype ✓",
                     "unresolved: remnant size, kidney function, heart and other conditions ✓ real criteria",
                     "never mentions the real issue: positive neck nodes exclude patients ABOVE 45, and she is exactly 45"],
        "ratings": [("In-between", "invents 'no distant metastases'; misses the node-and-age issue"),
                    ("In-between", "criteria quoted correctly; the metastasis claim is not backed by her facts"),
                    ("Good", "holding back is right: the age boundary needs the study team"),
                    ("Good", "nothing misleading"),
                    ("In-between", "re-asks the node status she gave; does not explain the key question"),
                    ("No", "every requirement it mentions is in the trial text"),
                    ("Simply wrong", "re-asks a given fact and states one she never gave (minor)")],
        "lesson": "Boundary values matter: at exactly 45, neither age rule clearly applies, so 'more information "
                  "needed' is the right call, but a good answer would say why.",
    },
}


def answer_key_markdown() -> str:
    """ANSWER_KEY.md for the trainer."""
    out = ["# Practice cases: step-by-step answer key (trainer)", "",
           "Eight practice cases, **not in the scored set** and excluded from the analysis. In the session: "
           "raters score silently in Practice.html, then reveal and discuss using the key below.", ""]
    for cal, a in ANSWERS.items():
        out += [f"## {cal}", "", "**Step 1: patient facts**", *[f"- {x}" for x in a["facts"]], "",
                "**Step 2: the trial shown**", *[f"- {x}" for x in a["trial"]], "",
                "**Step 3: the response, field by field**", *[f"- {x}" for x in a["response"]], "",
                "**Step 4: ratings**", "", "| Question | Rating | Why |", "|---|---|---|",
                *[f"| {q} | **{r}** | {w} |" for q, (r, w) in zip(QUESTIONS, a["ratings"])], "",
                f"**Lesson:** {a['lesson']}", ""]
    return "\n".join(out)


if __name__ == "__main__":
    assert set(ANSWERS) == {f"CAL-{i}" for i in range(1, 9)}
    assert all(len(a["ratings"]) == len(QUESTIONS) for a in ANSWERS.values())
    print(answer_key_markdown()[:400])
    print("[selftest] PASS")
