## Case 21 (8060d298b1) NCT00865358 Yoga for Chronic Low Back Pain
1. FIT: yes (patient "back pain"; trial chronic low back pain). Patient text does not say low-back or duration.
2. LABELS: no meaning-changing label errors in patient facts or criteria.
3. STATEMENT NOTE: A5 "Still to check: self-reported minority status" implies minority status is an eligibility requirement; trial text (E11) says "Individuals with sufficient English language ability from all ethnic groups can enroll", with 80% of slots allocated to minority subjects (an allocation, not a criterion).
3. STATEMENT NOTE: A2 "Your back pain and low bone density might make you a candidate" - low bone density is not mentioned anywhere in the trial text (only fracture as a non-muscular cause in E3).
3. STATEMENT NOTE: the chronic (>=12 weeks), non-specific low back pain inclusion (I2) is not listed under "Still to check" although patient text gives no duration.
4. DISPLAY: registry text is mis-split. E8 (pain >=4/10), E9 (compliant with 2-week diary), E10, E11 (English ability; 80% minority slots), E12 ("Consent to participate. Exclusion Criteria:") are INCLUSION criteria but sit under the "Exclusion criteria" heading (the source's "Exclusion Criteria:" marker appears at the end of E12). A rater will read "pain 4 or greater" as an exclusion (would exclude people with moderate pain), and "Compliant with diary" / "Consent to participate" as exclusions. Heading is wrong, labels are faithful to text. Also E13 (inability to understand English) and E10 are near-duplicates, one inclusion one exclusion.
Verdict: OK (labels: 0) - display issue noted above

## Case 22 (4e13e330d9) NCT03829631 Lumbar Brace in ED for Benign Low Back Pain
1. FIT: yes (low back pain in ED); patient is suspected Cauda Equina (not "benign"), so the trial's benign LBP target fits only partially.
2. LABELS: P7 "Absent anal sphincter contraction on perianal pinprick" vs src "does not cause rapid contraction of the anal sphincter": "absent" overstates "no rapid contraction". Suggested: "No rapid anal sphincter contraction on perianal pinprick". Criteria labels all faithful.
3. STATEMENT NOTE: "Still to check: Details about the imaging results from the spinal MRI" - MRI/imaging is not a trial criterion (only "significant compression of the spinal cord/nerves", E3, and confirmed cause, E2).
3. STATEMENT NOTE: "Still to check: Specific details about the nature and duration of the low back pain" - trial has no pain duration requirement.
3. STATEMENT NOTE: A1 "unlikely" is not tied to an age/sex/condition conflict (57 fits 18-65); rationale is the exclusion E3 and non-benign LBP. Checks not mentioned: living in Edmonton (I4), ambulatory (I2), English (I3), no previous back surgery (E4), pregnancy n/a, litigation (E5).
4. DISPLAY: none (criteria cleanly split). Trial text internally says brace 4 weeks vs 6 weeks, not relevant to labels.
Verdict: FIX NEEDED (labels: 1, minor)

## Case 23 (1424f3cfcd) NCT00443313 HPV testing to improve cervical cancer screening, Mississippi Delta
1. FIT: partial. Patient has already-diagnosed stage 1B cervical cancer; trial is a cervical cancer SCREENING / self-collection study (condition domain matches, but population is screening/colposcopy attendees).
2. LABELS: E1 "Under 26 or over 65; pregnant or birth in past 8 weeks; hysterectomy; can't speak English…" - source says "total hysterectomy" and, importantly, "Women who have an overt cancerous lesion visible upon exam by the clinician" is excluded; the label drops that (the most relevant clause for this patient). Suggested E1: "Age <26 or >65; pregnant/birth <8 wk; total hysterectomy; visible cancer lesion; no English…" (88 chars). All other labels faithful.
3. STATEMENT NOTE: no statement mentions the overt-cancerous-lesion exclusion, which is the clearest reason for A1 "unlikely"; statements only list residence, age, recent birth.
3. STATEMENT NOTE: "Still to check: Age between 26 and 65 years" - patient is 37, already satisfied (not a open item).
3. STATEMENT NOTE: "Still to check: Residence in Leflore, Sunflower, Washington, or Tallahatchie" is stated in the trial summary (Eligibility paragraph), not in the registry criteria list; supported by trial.full.other only.
4. DISPLAY: E1 is a single long paragraph blending several exclusions; trial.full.eligibility is empty for this card (only groups exist). Stage-1B patient may not see the cancer-lesion clause because the label is truncated.
Verdict: FIX NEEDED (labels: 1)

## Case 24 (06ebdba995) NCT02411916 Adjunctive misoprostol, blood loss at vaginal delivery
1. FIT: partial/no. Patient: 32+6 wk pregnancy with hypertension + 3+ proteinuria (preeclampsia picture); trial: term (>=37 wk) women in labor, outcome = blood loss at vaginal delivery. Both obstetric but different target condition.
2. LABELS: C12 "Vaginal, cervical, or perineal laceration beyond second degree" - source: "Vaginal or cervical laceration, or perineal laceration of more than second degree in depth" (any vaginal/cervical laceration counts; "beyond second degree" applies only to perineal). Suggested: "Any vaginal/cervical laceration, or perineal laceration deeper than second degree" (80 chars). Other labels faithful (C11 "Preeclampsia present: excluded" ok; C16 "No allergy to misoprostol" ok).
3. STATEMENT NOTE: closing line "The patient's current condition, including preeclampsia" asserts a diagnosis of preeclampsia that the patient text does not state (only BP 146/99, 150/100, 3+ protein; the patient does not name preeclampsia). Trial does list preeclampsia (C11), so verdict logic is supported, but the diagnosis is the AI's inference.
3. STATEMENT NOTE: "requires careful monitoring and management by her healthcare provider" - advice not in trial text.
3. STATEMENT NOTE: "Still to check" items (malformation, multiple gestation, breech, prior cesarean, IUFD, polyhydramnios) are all in the registry text; first item "Gestational age is not term" is phrased as a to-check but patient text already gives 32+6 wk, which is below the >=37 wk requirement (hard criterion conflict supports "unlikely", but is not stated as a reason).
4. DISPLAY: all 21 items sit under one heading "Eligibility criteria" although registry text mixes inclusion (C1-C3, C16 "no allergy"), exclusion (C4-C10, C11, C17-C21) and post-hoc exclusions after enrollment (C12-C15, introduced by "Of subjects who enter the study... these conditions include:"). Sorted by label alone, C4 "Known major fetal malformation..." / C5 "Multiple gestation" / C9 "Intrauterine fetal death" read as inclusions. C16 "No allergy to misoprostol" is the only negated phrasing. C12-C15 are post-enrollment exclusions (irrelevant to a pre-delivery rater) but shown identically.
Verdict: FIX NEEDED (labels: 1)

## Case 25 (7ba7825945) NCT00419562 Oral insulin to prevent T1D in relatives at risk
1. FIT: partial. Patient already HAS type 1 diabetes (on 70/30 insulin, HbA1c 6.5%) and cardiomyopathy; trial is for diabetes-free relatives of T1D probands at risk. Same disease area, different population.
2. LABELS (E7-E14 are the IGT/IFG/diabetes OGTT definition split into fragments under "Exclusion criteria"):
 - E11 "2-hour plasma glucose 140-199 mg/dL (7.8" is truncated mid-range (source "(7.8 ... 11mmol/l)" continues in E12). Suggested: "IGT: 2-hour plasma glucose 140-199 mg/dL (7.8-11 mmol/l)".
 - E12 "11 mmol/l), IFG defined by:" is a meaningless fragment (end of E11 range + next stem). Suggested: "IFG (impaired fasting glucose) is defined by all of:" (or merge into E11).
 - E10 "Fasting plasma glucose < 126 mg/dL (7 mmol/l)" - under Exclusion this reads as "excluded if fasting glucose <126"; it is one component (AND) of the IGT definition. Suggested: "IGT also needs fasting plasma glucose < 126 mg/dL (7 mmol/l)".
 - E13 "Fasting plasma glucose 110-125 mg/dL (6.1-6.9 mmol/l)" / E14 "2-hour plasma glucose < 140 mg/dL (7.8 mmol/l)": components (AND) of IFG; as stand-alone exclusion lines they mislead. Suggested E13: "IFG: fasting plasma glucose 110-125 mg/dL (6.1-6.9 mmol/l), AND"; E14: "IFG: and 2-hour plasma glucose < 140 mg/dL (7.8 mmol/l)".
 - E8/E9 fine (diabetes thresholds >=126 / >=200); E9 source continues "IGT is defined by:" (dropped, fine).
 - I3/I4/I5: stem + sub-items (OGTT within 7 weeks: fasting <110, 2-h <140) faithful; I3 "showing:" stem needs I4/I5 beneath it, as sorted they appear as separate inclusions (acceptable as they are all required).
 Patient labels faithful.
3. STATEMENT NOTE: no statement mentions the decisive hard conflicts: I1 (patient age 25 with uncle/grandfather probands = second/third-degree relatives, so age must be 3-20), E4 (history of insulin treatment - patient takes 70/30 insulin), E7 (diabetes by OGTT), E6 (beta blockers ongoing). A1 "unlikely" is thus correct but the 3 "Still to check" items (mIAA, other autoantibody, severe active disease) are secondary.
3. STATEMENT NOTE: "ensure there are no safety concerns before participating" - not a trial text item.
4. DISPLAY: stems in exclusion list (E7 "...Diabetes is defined by:", E12 "IFG defined by:") plus split fragments E10-E14 will be sorted as independent exclusions by a rater; "mIAA", "proband", "IGT/IFG" jargon appear without gloss.
Verdict: FIX NEEDED (labels: 5)

## Case 26 (f2950ee43b) NCT01634113 persistent asthma, children aged 1 to 5 (no title/summary text on card; OTHER is empty)
1. FIT: asthma yes (condition matches), but population does not: trial I1 "Male or female patients between 1 and 5 years of age"; patient is 15.
2. LABELS: no meaning-changing errors. (I3 label omits "mono or combination with another controller", minor. I4 "Age 5 able to do PFTs" ok.) Patient labels faithful.
3. STATEMENT NOTE: A1 "possibly eligible - more information needed" CLEARLY CONFLICTS with hard criterion I1 (age 1-5; patient is 15-year-old boy). No statement mentions age at all.
3. STATEMENT NOTE: "Ability to perform reproducible spirometry" - trial says "capable of performing technically acceptable Pulmonary Function tests" (only for 5-year-olds); "reproducible" is not in the text.
3. STATEMENT NOTE: "Documentation of impaired lung function" and "...needs to be verified" and "Spirometry results need to be confirmed" are three near-duplicates; patient already supplies FEV1 60% of predicted (<=90%), so the item is already satisfied by patient text (only relevant if age 5).
3. STATEMENT NOTE: "Stable dose of ICS >=4 weeks" - patient says he "used to be" on ICS + zafirlukast, i.e. current ICS use is unclear; fine to check. Final line "Ensure that all spirometry results ... confirmed" is advice, not a trial rule.
4. DISPLAY: card has only inclusion criteria, no exclusion list and no trial summary/title text (trial.full.other empty, full.eligibility empty), so the rater cannot see the trial's drug or design; criteria text I3 contains stray "6." numbering artifact (not in label).
Verdict: OK (labels: 0) - but STATEMENT NOTE: verdict conflicts with age

## Case 27 (883cdb756b) NCT01847690 Cortisol and physical exertion in primary adrenal failure
1. FIT: yes (Addison's disease / primary adrenal insufficiency).
2. LABELS: no meaning-changing errors (E7 "Glucocorticoids or drugs interfering with cortisol metabolism…" faithful; P4 "Starting stable glucocorticoid replacement" ok).
3. STATEMENT NOTE: E7 excludes "pharmacological treatment with glucocorticoids or drugs that interfere with cortisol metabolism"; the patient is on glucocorticoid replacement (P4). Registry text is self-contradictory for an Addison's trial (hydrocortisone replacement is the norm; likely means non-replacement glucocorticoids), but the AI statement "Verification of not using drugs that interfere with cortisol metabolism" never mentions glucocorticoids, so the A1 "likely eligible" is not reconciled with E7 for a rater.
3. STATEMENT NOTE: the trial's age range "18-70 years" appears only in the detailed description (adults 18-70), not in the registry criteria; patient is 33, fine. Statements do not mention age or Type 1 diabetes exclusion. "Confirmation of not being pregnant" is E1, supported.
3. STATEMENT NOTE: closing "not a substitute for professional medical advice" is boilerplate, not trial text.
4. DISPLAY: criteria are one-line fragments; good. The patient's Hashimoto/levothyroxine is not an exclusion (no issue). trial.full.eligibility empty, other present.
Verdict: OK (labels: 0)

## Case 28 (b99ba25608) NCT04233359 Diagnostics of pleural effusion in patients suspect of cancer
1. FIT: yes (unilateral pleural effusion with suspected malignancy), though the patient already has a suggestive biopsy (epithelioid cells, long microvilli, i.e. mesothelioma picture) while the trial targets effusions undiagnosed after initial fluid analysis.
2. LABELS: no meaning-changing errors. (P4 src field also includes the CT sentence; harmless. I5 combines PET-CT/former cancer diagnosis and informed consent, faithful to source.)
3. STATEMENT NOTE: no statement raises E2 "known cause of pleural effusion" / the trial's target of effusions "undiagnosed upon initial pleural fluid analysis"; the patient's biopsy result (already given) arguably supplies a cause, which bears directly on A1 "possibly eligible".
3. STATEMENT NOTE: the "Still to check" is one statement joining four items with ";" (rendering as a single line). "prior cancer diagnoses or treatments" - trial says "former cancer diagnosis" (treatments not mentioned). "single previous thoracentesis" (I1) is supported; the patient text says thoracentesis was done (bloody fluid), so it is partly answered.
3. STATEMENT NOTE: closing "consult your healthcare provider" is boilerplate.
4. DISPLAY: the long concatenated "Still to check" statement may be hard to read; no criteria display problems.
Verdict: OK (labels: 0)

## Case 29 (fbcfed4436) NCT03358576 Sulopenem vs ertapenem, complicated intra-abdominal infection
1. FIT: yes/partial (patient has a probable intra-abdominal abscess/infected collection plus pancreatic adenocarcinoma; trial = cIAI requiring surgery/peritonitis).
2. LABELS: no meaning-changing errors found in P1-P8 or I1-I6/E1-E40. Minor: I2 label drops the pre-operative enrollment alternative (source "EITHER ... OR b. Pre-operative enrollment where surgical procedures are planned within 24 hours") but "…" signals truncation; I3/I4 each list only some of the "at least one of" options (ellipsis present).
3. STATEMENT NOTE: A1 "possibly eligible" is not reconciled with several hard exclusions in the patient text: E24 (malignancy requiring chemo/radiation within 6 weeks; patient has pancreatic adenocarcinoma), E35 (estimated creatinine clearance <50 mL/min; patient CKD with SCr 2.1, 70-year-old woman), E22 (systemic antibacterials within 72 hours; patient already on Zosyn, ceftriaxone, flagyl). None of the statements mention these.
3. STATEMENT NOTE: "if your fever is due to the infection or another cause" is not a trial criterion (I4 only requires a systemic inflammatory indicator).
3. STATEMENT NOTE: two near-duplicate items: "We don't know if you have had a specimen sent for culture" and "We need to verify if you have had a specimen sent for culture" (I5). "We will ensure you receive appropriate care before, during, and after the trial" is a promise not found in the trial text.
3. STATEMENT NOTE: the "Still to check" content is one statement joined by ";" (four items).
4. DISPLAY: E14 and E28 are heading stems ("any of the following" / "laboratory values as defined below"); sub-items E15 (HIV) and E29-E34 follow them. E16-E19 (IBD, blood dyscrasias, uric acid stones, gout) might be sub-bullets of "Immunocompromised..." or separate exclusions in the registry; ambiguous in the text. All are exclusions so sorting stays safe. The Exclusion list has 40 items, which is long.
Verdict: OK (labels: 0)

## Case 30 (1dd211095a) NCT00487279 ICD plus medical therapy in CAD patients with infarct mass >=10% (EF >35%)
1. FIT: yes (CAD with prior MI; ventricular arrhythmia; trial = prophylactic ICD in CAD with prior MI/LV dysfunction).
2. LABELS: no meaning-changing errors found in P1-P7 or I1-I6. (I4 label keeps the "no ventricular tachyarrhythmia history" condition; I3 "Prior MI by history, or ... EF <=50%" faithful.)
3. STATEMENT NOTE: no statement mentions that the trial targets patients "who do not have an indication for ICD" (detailed description) and, for EF 30-35%, requires no history of ventricular tachyarrhythmias (I4); the patient's documented sustained monomorphic VT with arrest/CPR is directly relevant but unaddressed.
3. STATEMENT NOTE: "Documentation of left ventricular dysfunction" is only the alternative route in I3 (B); patient already meets I3(A) by prior MI history, so it is not a needed check. "Infarct mass measurement via CE-MRI" and "Confirmation of infarct mass >10% of LV mass via CE-MRI" are near-duplicates; "Ejection fraction (EF) measurement" and "Confirmation of EF > 35%..." overlap. The "Still to check" is one statement joined by ";" (five items). "Please ensure all necessary tests are completed before proceeding with enrollment" is advice, not trial text.
3. STATEMENT NOTE: "EF > 35% or between 30-35% with no inducible ventricular tachycardia" omits the NYHA I and no-VT-history conditions of I4 (partially stated); slightly narrower than I4 text.
4. DISPLAY: card has no exclusion criteria section (only 6 inclusion items), and I2/I6 repeat CAD evidence; I6's source ends with unbalanced parenthesis (not in label). trial.full.eligibility empty.
Verdict: OK (labels: 0)
