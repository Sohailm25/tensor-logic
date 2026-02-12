# ModMed EMA® Medical Assistant Training Guide — Innovative Dermatology (Independence)

## TL;DR

> **Quick Summary**: Create a comprehensive, practice-specific training guide for new Medical Assistants at Innovative Dermatology (Independence location, Platinum Dermatology Partners) on the ModMed EMA® EHR system (iPad). Two deliverables: (1) comprehensive Markdown reference guide with screenshot placeholders, (2) extended Google Slides visual training deck. Both include a "Day in the Life" chronological walkthrough AND feature-by-feature breakdown.
> 
> **Deliverables**:
> - Comprehensive written Markdown guide (~10,000-15,000 words) with [SCREENSHOT] placeholders
> - Google Slides outline/script (~40-60 slides) extending Maha's existing 5-slide deck
> - Screenshot capture checklist for Maha to fill in placeholder images
> 
> **Estimated Effort**: Large (documentation-heavy, research-intensive)
> **Parallel Execution**: YES — 3 waves
> **Critical Path**: Research → Markdown Guide → Slides Deck → Screenshot Checklist

---

## Context

### Original Request
Sohail's wife Maha is a Medical Assistant at Platinum Dermatology Partners (Innovative Dermatology, Independence TX location). She started a 5-slide Google Slides deck titled "EMA Settings" covering login and initial setup. The goal is to create an exhaustive training guide covering the entire ModMed EMA workflow for new MAs — something that takes a brand-new hire from "never seen EMA" to competent day-to-day usage.

### Interview Summary

**Key Discussions:**
- **Format**: Both Google Slides (visual orientation aid) + comprehensive Markdown guide (searchable reference)
- **Depth**: Maximum hand-holding — step-by-step with screenshot placeholders for every workflow
- **Structure**: BOTH "Day in the Life" chronological walkthrough AND feature-by-feature breakdown, both exhaustive
- **Platform**: iPad only (primary MA device in exam rooms)
- **Practice-Specific**: Tailored to Innovative Dermatology Independence location

**Research Findings:**
- EMA v7.12.7 with ModMed Scribe 2.0 integration
- Practice URL: `pdptx.ema.md`, SSO: `sso.ema.md`
- EMA has Virtual Exam Room with body map, chief complaint, HPI, vitals, allergies, medications, ePrescribing, lab orders, pathology reqs, photo documentation, ICD-10/CPT auto-coding
- Office Flow view shows Waiting Room + individual rooms with time tracking
- EMA is touch-based, iPad-native, cloud-based

**Practice-Specific Details:**
- Location: Innovative Dermatology, Independence TX (shows as "Interactive Derm Independence" in EMA filters)
- 8 exam rooms total
- Rooms 5 & 7: Surgeries and procedures
- Rooms 1, 2, 3, 4, 6, 8: All other visit types
- Common visit types (priority order): Skin checks, Follow-ups, Acne/eczema, Biopsies, New patients, Biologic medication visits, Botox/filler
- Charting workflow: MAs tap impressions in Virtual Exam Room → add plans under each → type additional details as needed
- Skin checks have existing protocols; everything else is charted via impression → plan workflow

**Maha's Existing 5 Slides (to extend, not contradict):**
1. Title: "EMA Settings"
2. Login screen — memorize URL `pdptx.ema.md`
3. SSO login — `sso.ema.md` with username/password + update troubleshooting tip
4. Agenda vs Office Flow comparison — recommends Office Flow as default
5. Account Settings — set default home screen, enable background/crash recovery

### Metis Review

**Identified Gaps (addressed in plan):**

1. **MA Permission Scope** — Guide must only cover MA-accessible features. Tag uncertain items with `[VERIFY WITH MAHA]`. Resolved by adding validation task and guardrails.
2. **HIPAA Compliance** — Screenshot instructions must specify using demo/test patients. Added as guardrail.
3. **"Exhaustive" Scope Risk** — Defined as: every task an MA performs in a typical day/week at this specific practice. NOT every EMA feature.
4. **Slides vs Markdown Duplication** — Resolved: Write Markdown first (source of truth), derive Slides from it. Slides = orientation visual aid, Markdown = comprehensive searchable reference.
5. **Error Recovery Scenarios** — Added: crashes, wrong chart, lost Wi-Fi, wrong impression.
6. **Edge Cases** — Added: no-shows, same-day add-ons, room transfers, provider running late.
7. **Version Pinning** — Added disclaimer requirement for v7.12.7.
8. **Validation Questions** — Added as first task: 8 questions for Maha to answer before writing begins.

---

## Work Objectives

### Core Objective
Produce a complete, practice-specific training guide for new Medical Assistants at Innovative Dermatology (Independence) that covers the entire ModMed EMA® iPad workflow — from login to logout, feature by feature, with step-by-step instructions and screenshot placeholders.

### Concrete Deliverables
1. `guide/modmed-ema-ma-training-guide.md` — Comprehensive Markdown reference guide (10K-15K words)
2. `guide/modmed-ema-slides-outline.md` — Google Slides outline/script (40-60 slide descriptions)
3. `guide/screenshot-capture-checklist.md` — Checklist for Maha to capture all needed screenshots
4. `guide/quick-reference-card.md` — One-page cheat sheet of key navigation paths (bonus deliverable)

### Definition of Done
- [ ] Markdown guide covers ALL agreed visit types with step-by-step instructions
- [ ] "Day in the Life" section covers pre-shift → patient rooming loop → end of day
- [ ] Feature breakdown covers all MA-relevant EMA tabs/features
- [ ] Every section has at least one `[SCREENSHOT]` placeholder with capture description
- [ ] Pro Tips callouts for all 5 identified pain points
- [ ] Practice-specific details (rooms, URLs, visit types) are prominent
- [ ] No clinical decision guidance (what to diagnose, which medication)
- [ ] No real PHI in examples
- [ ] Version disclaimer (v7.12.7) present
- [ ] Slides outline matches Markdown guide structure (derived, not independent)
- [ ] Screenshot checklist is actionable for Maha

### Must Have
- Day in the Life walkthrough (login → patients → logout)
- Feature-by-feature breakdown of every MA-used tab
- Practice-specific room layout and workflows
- Screenshot placeholder for every workflow step
- Pain point callouts (tab navigation, Virtual Exam Room, impressions, Office Flow, Rx, fee ticket codes)
- Error recovery / troubleshooting section
- Fee ticket / billing codes workflow (MAs mark codes for front desk)
- Referral faxing workflow (MAs send referrals by fax — NOT referral plan creation)
- Consent forms / procedure documentation workflow
- HIPAA-safe examples throughout

### Must NOT Have (Guardrails)
- NO clinical decision guidance (what to diagnose, which medication to prescribe)
- NO provider-only features documented as MA tasks
- NO real patient names, DOBs, or PHI in examples
- NO PocketEMA, Kiosk, Desktop, or non-iPad workflows
- NO deep billing/PM system administration (MAs DO mark fee ticket codes — see Fee Ticket section)
- NO assumptions about features — tag unknowns as `[VERIFY WITH MAHA]`
- NO prose paragraphs for multi-step processes — always numbered lists
- NO coverage of features MAs never touch at this practice

---

## Verification Strategy (MANDATORY)

> **UNIVERSAL RULE: ZERO HUMAN INTERVENTION FOR VERIFICATION**
>
> All verification is structural/content review, not UI testing (this is a documentation project).

### Verification Approach
Since this is a documentation project (not code), verification means:
1. **Structural completeness** — every required section exists
2. **Content accuracy** — instructions match known EMA interface
3. **Consistency** — Slides and Markdown don't contradict
4. **Specificity** — screenshot placeholders are actionable
5. **Guardrail compliance** — no clinical decisions, no PHI, version-stamped

### Self-Check Commands
```bash
# Count screenshot placeholders (target: 60+)
grep -c "\[SCREENSHOT:" guide/modmod-ema-ma-training-guide.md

# Count VERIFY WITH MAHA tags (should be few, but present for unknowns)
grep -c "\[VERIFY WITH MAHA" guide/modmod-ema-ma-training-guide.md

# Count Pro Tip callouts (target: 15+)
grep -c "Pro Tip" guide/modmod-ema-ma-training-guide.md

# Word count (target: 10,000-15,000)
wc -w guide/modmod-ema-ma-training-guide.md

# Verify no PHI patterns (names, DOBs, SSNs)
grep -iE "(patient name|date of birth|SSN|123-)" guide/modmod-ema-ma-training-guide.md
```

---

## Execution Strategy

### Parallel Execution Waves

```
Wave 1 (Start Immediately — Parallel):
├── Task 1: Validation questions to Maha (blocking for accuracy)
├── Task 2: Deep EMA research pass (YouTube transcripts, official docs)
└── Task 3: Guide skeleton + structure planning

Wave 2 (After Wave 1 — Mostly Sequential):
├── Task 4: Write "Day in the Life" walkthrough (Markdown)
├── Task 5: Write Feature-by-Feature breakdown (Markdown)  
├── Task 6: Write Troubleshooting & Edge Cases section
└── Task 7: Write Visit-Type-Specific workflows

Wave 3 (After Wave 2 — Parallel):
├── Task 8: Derive Slides outline from Markdown guide
├── Task 9: Generate Screenshot Capture Checklist
├── Task 10: Create Quick Reference Card
└── Task 11: Final review, consistency check, guardrail audit
```

### Dependency Matrix

| Task | Depends On | Blocks | Can Parallelize With |
|------|------------|--------|---------------------|
| 1 | None | 4, 5, 6, 7 (accuracy) | 2, 3 |
| 2 | None | 4, 5, 6, 7 (content) | 1, 3 |
| 3 | None | 4, 5, 6, 7 (structure) | 1, 2 |
| 4 | 1, 2, 3 | 8, 9 | 5 (if well-structured) |
| 5 | 1, 2, 3 | 8, 9 | 4 (if well-structured) |
| 6 | 2 | 8 | 4, 5, 7 |
| 7 | 1, 2, 3 | 8, 9 | 4, 5, 6 |
| 8 | 4, 5, 6, 7 | 11 | 9, 10 |
| 9 | 4, 5, 6, 7 | 11 | 8, 10 |
| 10 | 4, 5 | 11 | 8, 9 |
| 11 | 8, 9, 10 | None | None (final) |

### Agent Dispatch Summary

| Wave | Tasks | Recommended Agents |
|------|-------|-------------------|
| 1 | 1, 2, 3 | task(category="writing", ...) for each, parallel |
| 2 | 4, 5, 6, 7 | task(category="writing", ...) — 4+5 parallel, 6+7 parallel |
| 3 | 8, 9, 10, 11 | task(category="writing", ...) for 8/9/10 parallel, 11 final |

---

## TODOs

- [x] 1. Maha Validation Questions (BLOCKING)

  **What to do**:
  - Present the following 8 validation questions to Sohail to relay to Maha
  - Record answers in a `guide/maha-answers.md` file
  - These answers directly affect content accuracy in Tasks 4-7
  
  **Validation Questions:**
  1. Do MAs enter impressions and plans in the Virtual Exam Room, or is that provider-only? Exactly which parts of the chart do MAs fill in vs. providers?
  2. Can MAs send prescriptions via ePrescribing, or only providers? Do MAs queue Rx for provider approval?
  3. Does Innovative Derm/Platinum have any existing corporate training materials for new MAs? (To avoid contradicting)
  4. How many providers work at the Independence location? Do different providers have different charting preferences MAs need to know?
  5. Do MAs interact with billing/charge capture at all? CPT codes, superbills, checkout charges?
  6. Do MAs take clinical photos inside EMA's built-in camera, or a separate app?
  7. Do MAs create referrals or handle prior authorizations in EMA?
  8. Is the guide for brand-new MAs (zero healthcare experience) or experienced MAs new to EMA?

  **Must NOT do**:
  - Do NOT proceed with writing the guide body until answers are received for at least questions 1, 2, and 8
  - Do NOT assume answers — leave as `[VERIFY WITH MAHA]` if unanswered

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []
    - Simple question relay task

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 2, 3)
  - **Blocks**: Tasks 4, 5, 6, 7 (accuracy-critical)
  - **Blocked By**: None

  **References**:
  - `.sisyphus/drafts/modmed-ema-ma-guide.md` — All interview context and decisions
  - Maha's existing 5 slides (in her Google Slides titled "EMA Settings")

  **Acceptance Criteria**:
  - [ ] All 8 questions presented clearly
  - [ ] Answers recorded in `guide/maha-answers.md`
  - [ ] At minimum, questions 1, 2, and 8 have answers before Tasks 4-7 begin

  **Agent-Executed QA Scenarios:**
  ```
  Scenario: Validation answers file exists and is complete
    Tool: Bash (grep/cat)
    Steps:
      1. cat guide/maha-answers.md
      2. Assert: File exists and contains answers for 8 questions
      3. Assert: Questions 1, 2, 8 have non-placeholder answers
    Expected Result: All critical questions answered
  ```

  **Commit**: NO (waiting for user input)

---

- [x] 2. Deep EMA Research Pass

  **What to do**:
  - Watch/read transcripts from key ModMed tutorial videos:
    - "Building a Note in EMA" (transcript already gathered — expand)
    - "How to Use ModMed | Step-by-Step Training" (YouTube, Phylux Express)
    - "ModMed Tutorial for Beginners" (YouTube, How to Hermione)
    - "Fast and Efficient Dermatology Documentation" (modmed.com)
    - "Video Demo of Clinical Documentation Tool" (modmed.com)
  - Review ModMed official training page: modmed.com/training-and-implementation
  - Extract specific UI navigation paths, button names, tab names, field labels
  - Document findings in `guide/research-notes.md`
  - Focus on: MA-specific workflows, iPad interface, dermatology-specific features

  **Must NOT do**:
  - Do NOT spend more than 2 hours on research — use what's available
  - Do NOT include provider-only workflow details
  - Do NOT trust forum posts over official docs — flag discrepancies

  **Recommended Agent Profile**:
  - **Category**: `writing`
  - **Skills**: [`research-external`]
    - `research-external`: Needed for web research, video transcript extraction, documentation analysis

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 1, 3)
  - **Blocks**: Tasks 4, 5, 6, 7
  - **Blocked By**: None

  **References**:
  - ModMed official: https://www.modmed.com/dermatology-ehr/
  - "Building a Note in EMA": https://www.modmed.com/resources/videos/building-a-note-in-ema
  - "Documenting With a Smarter Dermatology EHR": https://www.modmed.com/resources/videos/dermatology-ehr-emr-demo
  - "PocketEMA for Dermatology": https://www.modmed.com/resources/dermatology/dermatology-pocket-ema
  - YouTube tutorials: search "ModMed EMA tutorial medical assistant"
  - "Training With ModMed" guide: https://www.modmed.com/resources/educational-guides/training-with-modmed
  - Prior auth workflow: https://www.modmed.com/resources/videos/derm-wow-prior-auth-video
  - MedicalRecords.com review: https://www.medicalrecords.com/mrcbase/emr/modernizing-medicine-ema-dermatology

  **Acceptance Criteria**:
  - [ ] `guide/research-notes.md` created with structured findings
  - [ ] At least 5 video/article sources analyzed
  - [ ] Key navigation paths documented (e.g., "Home → Office Flow → Waiting Room → Change Room")
  - [ ] Button/field names extracted for accuracy in guide
  - [ ] Findings organized by: Login, Navigation, Office Flow, Visit Management, Documentation, Orders, Photos

  **Agent-Executed QA Scenarios:**
  ```
  Scenario: Research notes are comprehensive and structured
    Tool: Bash
    Steps:
      1. wc -w guide/research-notes.md → Assert > 2000 words
      2. grep -c "##" guide/research-notes.md → Assert > 6 sections
      3. grep -c "http" guide/research-notes.md → Assert > 5 source URLs
    Expected Result: Structured, sourced research document
  ```

  **Commit**: YES
  - Message: `docs(guide): add EMA research notes from official sources`
  - Files: `guide/research-notes.md`

---

- [x] 3. Guide Skeleton & Structure Planning

  **What to do**:
  - Create the full Table of Contents for both deliverables
  - Define section headers, ordering, and approximate word counts per section
  - Establish formatting conventions:
    - Screenshot placeholder format: `[SCREENSHOT: {Screen Name} — after {action} — showing {elements} — annotate {highlight}]`
    - Pro Tip format: `> **Pro Tip:** {content}`
    - Step format: numbered lists, never prose
    - Warning format: `> **⚠ Warning:** {content}`
    - Verify-with-Maha format: `> **[VERIFY WITH MAHA]:** {question}`
  - Create file stubs with headers only
  - Include version disclaimer template
  - Include HIPAA notice for screenshot capture

  **Must NOT do**:
  - Do NOT write actual content yet — structure only
  - Do NOT deviate from agreed structure without explicit approval

  **Recommended Agent Profile**:
  - **Category**: `writing`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 1, 2)
  - **Blocks**: Tasks 4, 5, 6, 7 (structural framework)
  - **Blocked By**: None

  **References**:
  - `.sisyphus/drafts/modmed-ema-ma-guide.md` — Full interview context, decisions, scope
  - Maha's 5 existing slides (described in draft) — must align with, not contradict

  **Acceptance Criteria**:
  - [ ] `guide/modmed-ema-ma-training-guide.md` exists with full ToC headers (no body content)
  - [ ] `guide/modmed-ema-slides-outline.md` exists with slide number stubs
  - [ ] Formatting conventions documented in guide header
  - [ ] Version disclaimer present
  - [ ] HIPAA screenshot notice present
  - [ ] Markdown guide ToC has 8+ major sections
  - [ ] Slides outline has 40+ slide stubs

  **Agent-Executed QA Scenarios:**
  ```
  Scenario: Guide skeleton has all required structural elements
    Tool: Bash
    Steps:
      1. grep -c "^#" guide/modmod-ema-ma-training-guide.md → Assert > 15 headers
      2. grep "SCREENSHOT" guide/modmod-ema-ma-training-guide.md | head -3 → Assert format matches convention
      3. grep -c "Version" guide/modmod-ema-ma-training-guide.md → Assert ≥ 1
      4. grep -c "HIPAA" guide/modmod-ema-ma-training-guide.md → Assert ≥ 1
    Expected Result: Well-structured skeleton ready for content
  ```

  **Commit**: YES
  - Message: `docs(guide): create guide skeleton with structure and conventions`
  - Files: `guide/modmod-ema-ma-training-guide.md`, `guide/modmed-ema-slides-outline.md`

---

- [x] 4. Write "Day in the Life" Walkthrough

  **What to do**:
  - Write the complete chronological walkthrough section of the Markdown guide
  - Structure as a narrative following an MA through an entire shift:
  
  **Section Outline:**
  ```
  ## Part 1: A Day in the Life of an MA at Innovative Dermatology
  
  ### Pre-Shift (Arriving & Setup)
  - Power on iPad, open EMA app
  - Login flow (pdptx.ema.md → SSO → credentials)
  - Verify default home screen is Office Flow
  - Review day's schedule in Agenda view
  - Check Tasks queue for pending items
  - Note which rooms are assigned, which providers are in
  
  ### First Patient of the Day
  - Check Office Flow: "Waiting Room — Ready to Room"
  - Tap patient → "Change Room" → assign to Room [X]
  - Open Visit
  - Verify demographics (name, DOB, insurance)
  - Chief Complaint entry
  - Allergies review/update
  - Medications review/update
  - Vitals entry (BP, HR, Temp, Weight, Height)
  - HPI documentation
  - Take clinical photos (if needed)
  - Notify provider patient is ready
  
  ### The Patient Rooming Loop (Repeat)
  - Same flow for each patient
  - Managing multiple rooms simultaneously
  - Handling walk-ins / same-day add-ons
  - Dealing with no-shows (marking in Office Flow)
  
  ### Assisting the Provider
  - Provider enters impressions/plans in Virtual Exam Room
  - MA assists with: procedure setup, specimen labeling, photo documentation
  - For procedures: present consent form to patient, capture signature, attach to visit
  - [VERIFY WITH MAHA: What does MA do during/after provider exam?]
  
  ### Fee Ticket / Billing Codes
  - After provider documents impressions and plans, EMA auto-generates codes
  - MA reviews the fee ticket: verify correct ICD-10 and CPT codes are marked
  - Mark/check codes on the patient's fee ticket so front desk knows what to bill
  - How codes flow from impressions/plans → fee ticket → front desk billing
  - Common code scenarios per visit type (skin check, biopsy, E&M, etc.)
  - [PAIN POINT CALLOUT: Understanding which codes to mark and when]
  
  ### Between Patients
  - Processing lab orders
  - Handling prescriptions (queuing for provider if MA can't send)
  - Pathology requisitions for biopsies
  - Marking fee ticket codes for completed visits
  - Faxing referrals when ordered by provider
  - Checking Tasks queue
  - Preparing next room
  
  ### Last Patient & End of Day
  - Close remaining visits
  - Verify all fee tickets have codes marked
  - Check for incomplete notes/tasks
  - Review pending prescriptions
  - Logout procedure
  ```

  - Include `[SCREENSHOT]` placeholder for every transition point
  - Add Pro Tips at pain points (tab navigation, Office Flow management)
  - Add ⚠ Warnings for common mistakes
  - Use practice-specific details (8 rooms, Rooms 5/7 surgical, "Interactive Derm Independence")

  **Must NOT do**:
  - Do NOT include clinical decision-making (which impression to select, diagnosis)
  - Do NOT write provider steps as MA responsibilities
  - Do NOT use prose paragraphs for multi-step processes — numbered lists only
  - Do NOT include real patient data in examples — use "Jane Doe, DOB 01/01/1980"

  **Recommended Agent Profile**:
  - **Category**: `writing`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Task 5, if structure from Task 3 is clear)
  - **Parallel Group**: Wave 2
  - **Blocks**: Tasks 8, 9, 10
  - **Blocked By**: Tasks 1 (answers), 2 (research), 3 (structure)

  **References**:
  - `guide/research-notes.md` — EMA navigation paths and feature details
  - `guide/maha-answers.md` — MA permission scope and role boundaries
  - `.sisyphus/drafts/modmod-ema-ma-guide.md` — Practice-specific details (rooms, visit types, URLs)
  - Maha's existing slides — login flow, Office Flow, Account Settings must match

  **Acceptance Criteria**:
  - [ ] Section covers: pre-shift, patient rooming loop, assisting provider, between patients, end of day
  - [ ] At least 20 `[SCREENSHOT]` placeholders in this section alone
  - [ ] At least 5 Pro Tips callouts
  - [ ] At least 3 ⚠ Warning callouts
  - [ ] All steps are numbered lists (no prose instruction paragraphs)
  - [ ] Practice-specific details present (room numbers, URLs, location name)
  - [ ] No clinical decision guidance
  - [ ] No real PHI in examples

  **Agent-Executed QA Scenarios:**
  ```
  Scenario: Day in the Life section is complete and compliant
    Tool: Bash
    Steps:
      1. grep -c "SCREENSHOT" in the Day in Life section → Assert ≥ 20
      2. grep -c "Pro Tip" in section → Assert ≥ 5
      3. grep -c "Warning" in section → Assert ≥ 3
      4. grep -c "^[0-9]" (numbered steps) → Assert > 30
      5. grep -i "diagnos\|prescribe medication\|clinical judgment" → Assert 0 matches (no clinical decisions)
    Expected Result: Complete chronological walkthrough meeting all criteria
  ```

  **Commit**: YES
  - Message: `docs(guide): write Day in the Life MA walkthrough`
  - Files: `guide/modmod-ema-ma-training-guide.md`

---

- [x] 5. Write Feature-by-Feature Breakdown

  **What to do**:
  - Write the comprehensive feature reference section of the Markdown guide
  - Cover every MA-relevant EMA feature/tab with step-by-step instructions:

  **Section Outline:**
  ```
  ## Part 2: Feature-by-Feature Guide
  
  ### Navigation & Home Screen
  - Top navigation bar (all icons explained)
  - Agenda tab (schedule view)
  - Notes tab
  - Office Flow tab (real-time patient tracking)
  - Switching between views
  - Patient Search
  - [PAIN POINT CALLOUT: Getting lost between tabs]
  
  ### Office Flow (Deep Dive)
  - Understanding the room layout view
  - Waiting Room section (Ready to Room count)
  - Room sections (Room 1-8)
  - Time tracking (time in room)
  - Changing rooms
  - Checking in / checking out
  - Filtering by location ("Interactive Derm Independence")
  - [PAIN POINT CALLOUT: Managing patient flow across 8 rooms]
  
  ### Opening & Managing Visits
  - "Open Visit" vs "Create Visit"
  - Visit statuses
  - Patient demographics verification
  - Visit type selection
  
  ### Chief Complaint
  - New visit chief complaint
  - Follow-up chief complaint (linking to previous visit)
  - Free-text entry
  
  ### Allergies
  - Reviewing existing allergies
  - Adding new allergies
  - Updating/removing allergies
  - No Known Allergies (NKA)
  
  ### Medications
  - Reviewing current medication list
  - Importing medication data
  - Updating medications
  - Medication reconciliation
  
  ### Vitals
  - Blood Pressure
  - Heart Rate
  - Temperature
  - Weight / Height / BMI
  - Pain Scale
  - Saving vitals
  
  ### HPI (History of Present Illness)
  - What to document
  - Free-text entry
  - Linking to chief complaint
  
  ### Virtual Exam Room & Body Map
  - Opening the Virtual Exam Room
  - The body diagram interface
  - Placing dots/markers on the body
  - Selecting impressions
  - Adding plans under impressions
  - Typing additional plan details
  - Reference dots for procedures
  - [PAIN POINT CALLOUT: Understanding the body map and impressions]
  - [PAIN POINT CALLOUT: Finding the right impression/plan]
  
  ### Clinical Photography
  - Opening the camera from within EMA
  - Taking photos
  - Attaching photos to the visit
  - Photo settings (size: Small — per Account Settings)
  - Photo best practices for derm
  
  ### Prescriptions (Rx)
  - Rx tab overview
  - [VERIFY WITH MAHA: Can MAs create/send Rx or only providers?]
  - Prescription queue
  - ePrescribing to pharmacy
  - Prior authorization (ePA) basics
  - [PAIN POINT CALLOUT: Complex Rx workflow]
  
  ### Lab Orders
  - Ordering labs from within a visit
  - Lab partner connections
  - Tracking pending results
  
  ### Pathology
  - Biopsy specimen documentation
  - Pathology requisition forms
  - Tracking pathology results
  
  ### Fee Ticket & Billing Codes
  - How impressions/plans auto-generate ICD-10 and CPT codes
  - Where to find the fee ticket in a visit
  - Reading the fee ticket: understanding code types (diagnosis vs procedure vs E&M)
  - Marking/checking codes for the front desk
  - Common code patterns by visit type:
    - Skin check → E&M code + any biopsy codes
    - Biopsy → pathology/specimen codes
    - Acne/eczema → E&M + medication management
    - New patient vs established patient E&M levels
    - Botox/filler → injection codes
  - Verifying codes before patient checkout
  - What to do when codes look wrong or are missing
  - [PAIN POINT CALLOUT: Understanding the fee ticket and which codes to mark]
  
  ### Referrals (Faxing Only)
  - When a referral is needed (provider decision, MA executes)
  - Finding the fax referral function in EMA
  - Selecting the referring specialist / facility
  - Attaching relevant visit notes or documents to the fax
  - Sending the referral fax
  - Confirming fax delivery status
  - NOTE: MAs send referral faxes only — referral plan creation is provider-only
  
  ### Consent Forms & Procedure Documentation
  - Where to find consent forms in EMA
  - Presenting consent forms to patients (on iPad or printed)
  - Capturing patient signature (if digital)
  - Attaching signed consent to the visit
  - Which procedures require consent (biopsies, Mohs, cosmetic)
  - Documenting consent completion in the chart
  
  ### Tasks & Queues
  - Tasks tab (pending items with badge count)
  - Task types
  - Completing tasks
  - Queues for managing workflow items
  
  ### Account & Settings
  - Covered in Maha's existing slides (reference, don't duplicate)
  - Quick recap of key settings
  
  ### Visit-Type-Specific Workflows
  (cross-reference from Task 7)
  ```

  - Each feature gets: description, step-by-step numbered instructions, `[SCREENSHOT]` placeholder(s), Pro Tips where applicable
  - Pain point callouts for the 5 identified areas

  **Must NOT do**:
  - Do NOT duplicate Maha's existing 5 slides content — reference it
  - Do NOT include provider-only features (signing notes, diagnosing)
  - Do NOT include deep PM system admin — but DO include fee ticket code marking (confirmed MA task)
  - Do NOT write in prose — numbered steps only for procedures

  **Recommended Agent Profile**:
  - **Category**: `writing`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Task 4, 6, 7 — if structure is clear)
  - **Parallel Group**: Wave 2
  - **Blocks**: Tasks 8, 9, 10
  - **Blocked By**: Tasks 1, 2, 3

  **References**:
  - Same as Task 4

  **Acceptance Criteria**:
  - [ ] 15+ feature sections written (including Fee Ticket, Referrals, Consent Forms)
  - [ ] At least 30 `[SCREENSHOT]` placeholders
  - [ ] At least 8 Pro Tips callouts
  - [ ] All 5 pain points have dedicated callout boxes
  - [ ] Every feature has numbered step-by-step instructions
  - [ ] Cross-references to "Day in the Life" where relevant
  - [ ] No provider-only features documented as MA tasks
  - [ ] No real PHI

  **Agent-Executed QA Scenarios:**
  ```
  Scenario: Feature breakdown is comprehensive and structured
    Tool: Bash
    Steps:
      1. grep -c "###" in Part 2 section → Assert ≥ 12 (feature headers)
      2. grep -c "SCREENSHOT" in Part 2 → Assert ≥ 30
      3. grep -c "PAIN POINT\|Pain Point\|pain point" → Assert ≥ 5
      4. grep -c "Pro Tip" in Part 2 → Assert ≥ 8
    Expected Result: All features documented with screenshots and callouts
  ```

  **Commit**: YES
  - Message: `docs(guide): write feature-by-feature EMA breakdown`
  - Files: `guide/modmod-ema-ma-training-guide.md`

---

- [x] 6. Write Troubleshooting & Edge Cases Section

  **What to do**:
  - Write a comprehensive troubleshooting section covering:
    - EMA crashes / freezes — recovery steps
    - Lost Wi-Fi / connectivity — does EMA auto-save?
    - Wrong patient chart opened — how to back out safely
    - Wrong impression entered — how to delete/undo
    - iPad battery dying mid-chart
    - EMA force-update prompt (from Maha's slide 3 tip)
    - Login issues (wrong URL, SSO failures, password reset)
    - Patient no-show — how to mark in Office Flow
    - Same-day add-on — how to accommodate walk-ins
    - Provider running late — managing the room queue
    - Patient transfer between rooms (especially to/from surgical rooms 5/7)
    - Multi-visit same patient (derm check + Botox same day)
  - Format as: Problem → Quick Fix → Detailed Steps

  **Must NOT do**:
  - Do NOT provide IT support guidance (hardware issues, iPad reset)
  - Do NOT include speculative fixes — only documented solutions

  **Recommended Agent Profile**:
  - **Category**: `writing`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Tasks 4, 5, 7)
  - **Parallel Group**: Wave 2
  - **Blocks**: Tasks 8, 11
  - **Blocked By**: Task 2 (research findings)

  **References**:
  - `guide/research-notes.md` — Error recovery information from official sources
  - Maha's slide 3 annotation — "try switching to a different EMA app on iPad" tip
  - `.sisyphus/drafts/modmod-ema-ma-guide.md` — Practice-specific room details

  **Acceptance Criteria**:
  - [ ] 10+ troubleshooting scenarios covered
  - [ ] Each scenario has: Problem description, Quick Fix (1-2 lines), Detailed Steps
  - [ ] Includes Maha's update prompt tip
  - [ ] Edge cases covered: no-shows, walk-ins, room transfers, multi-visit patients
  - [ ] `[SCREENSHOT]` placeholders for key error screens

  **Agent-Executed QA Scenarios:**
  ```
  Scenario: Troubleshooting section covers all identified edge cases
    Tool: Bash
    Steps:
      1. grep -ic "crash\|freeze\|wifi\|wrong.*chart\|no.show\|walk.in\|transfer\|battery" in section → Assert ≥ 8
      2. grep -c "Quick Fix" → Assert ≥ 10
    Expected Result: Comprehensive troubleshooting coverage
  ```

  **Commit**: YES
  - Message: `docs(guide): add troubleshooting and edge cases section`
  - Files: `guide/modmod-ema-ma-training-guide.md`

---

- [x] 7. Write Visit-Type-Specific Workflows

  **What to do**:
  - Write detailed workflows for each of the 7 agreed visit types:
  
  1. **Skin Check (Full Body Exam)**
     - Existing protocol reference
     - MA prep steps
     - Body map usage for full skin survey
     - Photo documentation for suspicious lesions
     
  2. **Follow-Up Visit**
     - Linking to previous visit/biopsy
     - Chief complaint: "Follow up" → find original note
     - Comparing to previous findings
     
  3. **Acne/Eczema Visit**
     - Chief complaint documentation
     - Medication management plan details
     - What to type into plan: medications to initiate, modify, discontinue
     
  4. **Biopsy Visit**
     - Virtual Exam Room → Impression → Biopsy by Shave plan
     - No additional typing needed (per Maha)
     - Pathology requisition
     - Specimen tracking
     
  5. **New Patient Visit**
     - Full intake process
     - All demographics, allergies, medications from scratch
     - Comprehensive HPI
     - Insurance verification notes
     
  6. **Biologic Medication Visit**
     - [VERIFY WITH MAHA: Specific workflow for biologic visits]
     - Medication management plan details
     - Prior authorization tracking
     
  7. **Cosmetic (Botox/Filler)**
     - [VERIFY WITH MAHA: Cosmetic visit workflow specifics]
     - Before/after photos
     - Consent documentation

  **Must NOT do**:
  - Do NOT include clinical decision details (which biopsy technique, which biologic)
  - Do NOT assume workflows not confirmed by Maha — use `[VERIFY WITH MAHA]` tags

  **Recommended Agent Profile**:
  - **Category**: `writing`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Tasks 4, 5, 6)
  - **Parallel Group**: Wave 2
  - **Blocks**: Tasks 8, 9
  - **Blocked By**: Tasks 1 (Maha's answers critical here), 2, 3

  **References**:
  - `guide/maha-answers.md` — MA role boundaries per visit type
  - `guide/research-notes.md` — "Building a Note in EMA" transcript for biopsy flow
  - `.sisyphus/drafts/modmod-ema-ma-guide.md` — Visit types list and charting details

  **Acceptance Criteria**:
  - [ ] All 7 visit types have dedicated subsections
  - [ ] Each visit type has: Overview, MA Pre-Exam Steps, During Exam, Post-Exam
  - [ ] Biopsy flow matches "no additional typing needed" per Maha
  - [ ] Medication management flow includes "initiate, modify, discontinue" detail per Maha
  - [ ] `[VERIFY WITH MAHA]` tags on biologic and cosmetic workflows
  - [ ] `[SCREENSHOT]` placeholder for each visit type's key screen

  **Agent-Executed QA Scenarios:**
  ```
  Scenario: All 7 visit types documented
    Tool: Bash
    Steps:
      1. grep -ic "skin check\|follow.up\|acne\|biopsy\|new patient\|biologic\|botox\|cosmetic" → Assert ≥ 7 distinct headers
      2. grep -c "VERIFY WITH MAHA" in section → Assert ≥ 2 (biologic + cosmetic)
    Expected Result: Complete visit-type coverage with appropriate verify tags
  ```

  **Commit**: YES
  - Message: `docs(guide): add visit-type-specific MA workflows`
  - Files: `guide/modmod-ema-ma-training-guide.md`

---

- [x] 8. Derive Google Slides Outline from Markdown Guide

  **What to do**:
  - Create a complete Google Slides outline/script based on the Markdown guide
  - Structure as: Slide number → Title → Bullet points (max 3) → Speaker notes → `[SCREENSHOT]` reference
  - Extend (not replace) Maha's existing 5 slides
  - Slides 1-5: Maha's existing content (note: "keep as-is")
  - Slides 6+: New content derived from Markdown guide
  
  **Suggested Slide Structure:**
  ```
  Slides 1-5: Maha's existing (EMA Settings, Login, SSO, Agenda/Office Flow, Account)
  Slides 6-8: Day in the Life Overview (pre-shift, patient loop, end of day)
  Slides 9-12: Office Flow Deep Dive
  Slides 13-16: Opening & Managing Visits
  Slides 17-19: Chief Complaint & HPI
  Slides 20-22: Allergies & Medications
  Slides 23-25: Vitals Entry
  Slides 26-30: Virtual Exam Room & Body Map (extra slides for pain point)
  Slides 31-33: Clinical Photography
  Slides 34-37: Prescriptions & Lab Orders
  Slides 38-40: Tasks & Queues
  Slides 41-47: Visit Type Quick References (one per type)
  Slides 48-52: Troubleshooting & Tips
  Slides 53-55: Quick Reference / Cheat Sheet summary
  ```

  - Include speaker notes for each slide (what to SAY during training)
  - Match Maha's visual style (purple theme based on existing slides)

  **Must NOT do**:
  - Do NOT contradict Maha's existing 5 slides
  - Do NOT duplicate full Markdown prose — slides are visual summaries
  - Do NOT create actual .pptx file — create the outline/script Maha can build from

  **Recommended Agent Profile**:
  - **Category**: `writing`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Tasks 9, 10)
  - **Parallel Group**: Wave 3
  - **Blocks**: Task 11
  - **Blocked By**: Tasks 4, 5, 6, 7

  **References**:
  - `guide/modmod-ema-ma-training-guide.md` — Source of truth for all content
  - Maha's existing 5 slides described in `.sisyphus/drafts/modmod-ema-ma-guide.md`

  **Acceptance Criteria**:
  - [ ] `guide/modmed-ema-slides-outline.md` has 40-55 slide descriptions
  - [ ] Each slide has: number, title, 1-3 bullet points, speaker notes, screenshot reference
  - [ ] Slides 1-5 marked as "Maha's existing — keep as-is"
  - [ ] Purple theme noted in style guide section
  - [ ] Speaker notes explain what to say during training
  - [ ] No content contradicts Maha's existing slides

  **Agent-Executed QA Scenarios:**
  ```
  Scenario: Slides outline is complete and consistent
    Tool: Bash
    Steps:
      1. grep -c "^### Slide" guide/modmed-ema-slides-outline.md → Assert ≥ 40
      2. grep -c "Speaker Notes" guide/modmed-ema-slides-outline.md → Assert ≥ 40
      3. grep "Slide 1\|Slide 2\|Slide 3\|Slide 4\|Slide 5" → Assert contains "existing" or "keep as-is"
    Expected Result: Complete slide outline ready for Maha to build
  ```

  **Commit**: YES
  - Message: `docs(guide): create Google Slides outline from training guide`
  - Files: `guide/modmed-ema-slides-outline.md`

---

- [x] 9. Generate Screenshot Capture Checklist

  **What to do**:
  - Extract ALL `[SCREENSHOT]` placeholders from the Markdown guide and Slides outline
  - Create an actionable checklist for Maha to capture each screenshot
  - For each screenshot:
    - Checkbox
    - Screenshot ID (e.g., "SS-01")
    - Description of what to capture
    - Which screen to be on
    - What action to perform before capture
    - What should be visible in the screenshot
    - Annotation instructions (what to highlight/circle/arrow)
    - HIPAA note: "Use demo/test patient — NO real patient data"
  - Group by workflow area
  - Include tips for iPad screenshot technique (Home + Power button)

  **Must NOT do**:
  - Do NOT include screenshots that require actual patient data
  - Do NOT assume Maha knows how to annotate — include basic instructions

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Tasks 8, 10)
  - **Parallel Group**: Wave 3
  - **Blocks**: Task 11
  - **Blocked By**: Tasks 4, 5, 6, 7

  **References**:
  - `guide/modmod-ema-ma-training-guide.md` — Source of all `[SCREENSHOT]` placeholders

  **Acceptance Criteria**:
  - [ ] `guide/screenshot-capture-checklist.md` created
  - [ ] Every `[SCREENSHOT]` from the guide has a corresponding checklist item
  - [ ] Each item has: ID, description, screen, preceding action, visible elements, annotation instructions
  - [ ] HIPAA reminder at top: "Use demo/test patient data ONLY"
  - [ ] iPad screenshot instruction included
  - [ ] Grouped by workflow area (matching guide structure)
  - [ ] 60+ checklist items (matching guide placeholder count)

  **Agent-Executed QA Scenarios:**
  ```
  Scenario: Checklist matches guide placeholders
    Tool: Bash
    Steps:
      1. Count [SCREENSHOT] in guide: grep -c "SCREENSHOT" guide/modmod-ema-ma-training-guide.md
      2. Count checklist items: grep -c "SS-" guide/screenshot-capture-checklist.md
      3. Assert: checklist count ≥ guide placeholder count
      4. grep "HIPAA\|demo.*patient\|test.*patient" guide/screenshot-capture-checklist.md → Assert ≥ 1
    Expected Result: 1:1 mapping between placeholders and checklist items
  ```

  **Commit**: YES
  - Message: `docs(guide): add screenshot capture checklist for Maha`
  - Files: `guide/screenshot-capture-checklist.md`

---

- [x] 10. Create Quick Reference Card

  **What to do**:
  - Create a one-page (printable) cheat sheet with:
    - Login: `pdptx.ema.md` → SSO → credentials
    - Key navigation paths (top bar icons → what they do)
    - Office Flow: room status meanings and actions
    - Patient rooming quick steps (5 numbered steps)
    - Vitals entry shortcut
    - Common EMA keyboard shortcuts / gestures
    - Emergency contacts (IT support, ModMed support: 561-235-7505)
    - Room assignments: Rooms 5 & 7 = surgery, others = general
    - Quick troubleshooting: Crash? → EHR runs in background (should auto-recover)
  - Design for printing on a single sheet (front and back if needed)
  - Use compact formatting, tables, and abbreviations

  **Must NOT do**:
  - Do NOT exceed 2 pages (this is a QUICK reference)
  - Do NOT duplicate the full guide — only the most essential items

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: YES (with Tasks 8, 9)
  - **Parallel Group**: Wave 3
  - **Blocks**: Task 11
  - **Blocked By**: Tasks 4, 5

  **References**:
  - `guide/modmod-ema-ma-training-guide.md` — Source for key navigation paths and shortcuts

  **Acceptance Criteria**:
  - [ ] `guide/quick-reference-card.md` created
  - [ ] Fits conceptually on 1-2 printed pages
  - [ ] Includes: login URL, navigation icons, rooming steps, vitals, troubleshooting
  - [ ] Practice-specific (room assignments, location name)
  - [ ] Uses tables and compact formatting

  **Agent-Executed QA Scenarios:**
  ```
  Scenario: Quick reference is concise and complete
    Tool: Bash
    Steps:
      1. wc -w guide/quick-reference-card.md → Assert < 1500 words
      2. grep "pdptx\|ema.md" guide/quick-reference-card.md → Assert ≥ 1
      3. grep "Room 5\|Room 7\|surg" guide/quick-reference-card.md → Assert ≥ 1
    Expected Result: Compact, printable quick reference
  ```

  **Commit**: YES
  - Message: `docs(guide): add printable quick reference card`
  - Files: `guide/quick-reference-card.md`

---

- [x] 11. Final Review, Consistency Check & Guardrail Audit

  **What to do**:
  - Run the complete verification checklist:
  
  **Structural Completeness:**
  - [ ] Markdown guide has all sections from Task 3 skeleton
  - [ ] Word count: 10,000-15,000 words
  - [ ] Screenshot placeholder count: 60+
  - [ ] Pro Tip count: 15+
  - [ ] All 7 visit types covered
  - [ ] Day in the Life covers full shift
  - [ ] Feature breakdown covers all MA-relevant tabs
  
  **Content Accuracy:**
  - [ ] All EMA navigation paths verified against research
  - [ ] No contradictions with Maha's existing 5 slides
  - [ ] Practice-specific details correct (URLs, rooms, location name)
  - [ ] Version v7.12.7 disclaimer present
  
  **Consistency:**
  - [ ] Slides outline matches Markdown guide structure
  - [ ] Screenshot checklist matches guide placeholders (1:1)
  - [ ] Terminology consistent (same button names, tab names throughout)
  
  **Guardrail Compliance:**
  - [ ] Zero clinical decision guidance
  - [ ] Zero real PHI
  - [ ] Zero provider-only features documented as MA tasks
  - [ ] Zero non-iPad content
  - [ ] `[VERIFY WITH MAHA]` tags on unconfirmed features
  - [ ] HIPAA notice in screenshot checklist
  
  - Fix any issues found
  - Create a summary of `[VERIFY WITH MAHA]` items for Sohail to relay

  **Must NOT do**:
  - Do NOT skip any checklist item
  - Do NOT remove `[VERIFY WITH MAHA]` tags — they're intentional flags

  **Recommended Agent Profile**:
  - **Category**: `writing`
  - **Skills**: []

  **Parallelization**:
  - **Can Run In Parallel**: NO (final task)
  - **Parallel Group**: Sequential (after Wave 3)
  - **Blocks**: None (final)
  - **Blocked By**: Tasks 8, 9, 10

  **References**:
  - All `guide/*.md` files
  - `.sisyphus/plans/modmod-ema-ma-guide.md` — This plan's acceptance criteria

  **Acceptance Criteria**:
  - [ ] All checklist items above verified and passing
  - [ ] Fix list documented and resolved
  - [ ] `[VERIFY WITH MAHA]` summary created for Sohail
  - [ ] All 4 deliverable files exist and are complete

  **Agent-Executed QA Scenarios:**
  ```
  Scenario: All deliverables exist and meet quality bars
    Tool: Bash
    Steps:
      1. ls guide/ → Assert 5+ files (training-guide, slides-outline, screenshot-checklist, quick-reference, research-notes, maha-answers)
      2. wc -w guide/modmod-ema-ma-training-guide.md → Assert 10000-15000
      3. grep -c "SCREENSHOT" guide/modmod-ema-ma-training-guide.md → Assert ≥ 60
      4. grep -c "Pro Tip" guide/modmod-ema-ma-training-guide.md → Assert ≥ 15
      5. grep -c "VERIFY WITH MAHA" guide/modmod-ema-ma-training-guide.md → Assert ≥ 2
      6. grep -ic "diagnos\|which medication\|clinical judgment" guide/modmod-ema-ma-training-guide.md → Assert 0
    Expected Result: All deliverables complete, compliant, and ready for Maha
  ```

  **Commit**: YES
  - Message: `docs(guide): complete ModMed EMA MA training guide - all deliverables`
  - Files: All `guide/*.md` files

---

## Commit Strategy

| After Task | Message | Files | Verification |
|------------|---------|-------|--------------|
| 2 | `docs(guide): add EMA research notes` | guide/research-notes.md | wc -w > 2000 |
| 3 | `docs(guide): create guide skeleton` | guide/*.md stubs | grep -c "^#" > 15 |
| 4 | `docs(guide): write Day in the Life` | guide/modmod-ema-ma-training-guide.md | grep -c "SCREENSHOT" ≥ 20 |
| 5 | `docs(guide): write feature breakdown` | guide/modmod-ema-ma-training-guide.md | grep -c "###" ≥ 12 |
| 6 | `docs(guide): add troubleshooting` | guide/modmod-ema-ma-training-guide.md | grep -c "Quick Fix" ≥ 10 |
| 7 | `docs(guide): add visit-type workflows` | guide/modmod-ema-ma-training-guide.md | grep -c visit types ≥ 7 |
| 8 | `docs(guide): create slides outline` | guide/modmed-ema-slides-outline.md | grep -c "Slide" ≥ 40 |
| 9 | `docs(guide): add screenshot checklist` | guide/screenshot-capture-checklist.md | grep -c "SS-" ≥ 60 |
| 10 | `docs(guide): add quick reference card` | guide/quick-reference-card.md | wc -w < 1500 |
| 11 | `docs(guide): final review - all deliverables complete` | all guide/*.md | full checklist passes |

---

## Success Criteria

### Verification Commands
```bash
# All files exist
ls guide/modmod-ema-ma-training-guide.md guide/modmed-ema-slides-outline.md guide/screenshot-capture-checklist.md guide/quick-reference-card.md guide/research-notes.md

# Word count in range
wc -w guide/modmod-ema-ma-training-guide.md  # Expected: 10000-15000

# Screenshot placeholders
grep -c "\[SCREENSHOT" guide/modmod-ema-ma-training-guide.md  # Expected: ≥ 60

# Pro Tips
grep -c "Pro Tip" guide/modmod-ema-ma-training-guide.md  # Expected: ≥ 15

# No clinical decisions
grep -ic "which medication to\|diagnos\|clinical judgment" guide/modmod-ema-ma-training-guide.md  # Expected: 0

# Visit types covered
grep -ic "skin check\|follow.up\|acne\|biopsy\|new patient\|biologic\|botox" guide/modmod-ema-ma-training-guide.md  # Expected: ≥ 7

# Slides count
grep -c "^### Slide" guide/modmed-ema-slides-outline.md  # Expected: ≥ 40

# Screenshot checklist matches
grep -c "SS-" guide/screenshot-capture-checklist.md  # Expected: ≥ 60
```

### Final Checklist
- [ ] All "Must Have" items present in guide
- [ ] All "Must NOT Have" guardrails respected
- [ ] Maha's existing 5 slides referenced (not contradicted)
- [ ] Practice-specific: URLs, room numbers, location name all correct
- [ ] Version disclaimer for EMA v7.12.7
- [ ] HIPAA notice on screenshot instructions
- [ ] `[VERIFY WITH MAHA]` tags on unconfirmed items
- [ ] All 4 deliverable files complete and consistent with each other
