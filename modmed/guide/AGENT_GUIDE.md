# Agent Guide: ModMed EMA Training Slide Deck Creation

> **Purpose:** You are an AI agent tasked with creating Google Slides for a Medical Assistant training deck. This document tells you what every file in this directory contains, how they relate to each other, and how to use them to produce slides with appropriate illustrations.

---

## Your Mission

Create a Google Slides presentation that trains brand-new Medical Assistants (zero healthcare experience) at **Innovative Dermatology, Independence TX** on how to use **ModMed EMA® v7.12.7 on iPad**.

The slides extend an existing 5-slide deck created by Maha (an MA at the practice). Slides 1–5 already exist. You are creating Slides 6–55.

---

## Directory Map

```
guide/
├── AGENT_GUIDE.md                          ← YOU ARE HERE (this file)
├── modmed-ema-ma-training-guide.md         ← PRIMARY SOURCE OF TRUTH (50K words)
├── modmed-ema-slides-outline.md            ← SLIDE BLUEPRINT (55 slides, speaker notes)
├── screenshot-capture-checklist.md         ← VISUAL REFERENCE INDEX (134 items)
├── maha-answers.md                         ← PRACTICE-SPECIFIC GROUND TRUTH
├── research-notes.md                       ← EMA SYSTEM REFERENCE
└── quick-reference-card.md                 ← CONDENSED CHEAT SHEET
```

---

## File-by-File Guide

### 1. `modmed-ema-slides-outline.md` — YOUR PRIMARY BLUEPRINT

**What it is:** The slide-by-slide specification for every slide you need to create. This is your #1 working document.

**How to use it:** Each slide entry contains:
- **Slide number and title** — Use as the slide headline
- **Bullet Points** (max 3) — The text content for the slide body
- **Screenshot Reference** — Which screenshot/illustration belongs on this slide (e.g., `[SS-042]`)
- **Speaker Notes** — Verbatim text the trainer reads aloud during the presentation (put in Google Slides speaker notes field)

**Structure:**
| Section | Slides | Topic |
|---------|--------|-------|
| EXISTING (Maha's) | 1–5 | Login, SSO, Office Flow, Settings |
| Day in the Life | 6–19 | Chronological shift walkthrough |
| Feature Deep Dive | 20–34 | Impressions, fee tickets, Rx, labs, referrals |
| Visit-Type Workflows | 35–40 | Skin check, biopsy, new patient, cosmetic, etc. |
| Troubleshooting | 41–51 | Crashes, wrong chart, no-shows, walk-ins |
| Wrap-Up | 52–55 | Common mistakes, tips, resources, Q&A |

**Style Guide (from the file header):**
- **Theme:** Purple (match Maha's existing slides)
- **Max bullets per slide:** 3
- **Target audience:** Brand-new MAs, zero healthcare experience
- **Practice:** Innovative Dermatology, Independence TX, 8 exam rooms (Rooms 5 & 7 are surgical)

---

### 2. `modmed-ema-ma-training-guide.md` — THE COMPREHENSIVE SOURCE OF TRUTH

**What it is:** A 50,242-word, 7,426-line exhaustive training manual covering everything an MA needs to know. This is the deep-knowledge reservoir when you need more detail than the slides outline provides.

**When to use it:** 
- When the slides outline says something brief and you need to understand the full context
- When you need to create illustrations that show specific EMA screens or workflows
- When you need exact step-by-step sequences to decide what to illustrate
- When you need the exact wording of Pro Tips or Warnings to feature on slides

**Structure (4 Parts):**

| Part | Lines | Content | Use For Slides |
|------|-------|---------|----------------|
| **Part 1: A Day in the Life** | 18–1293 | Chronological walkthrough from login to logout. Pre-shift → first patient → rooming loop → provider assist → fee tickets → between patients → end of day | Slides 6–19: Step-by-step workflows with real sequence |
| **Part 2: Feature-by-Feature** | 1294–5894 | 18 deep-dive sections: Navigation, Office Flow, Visits, Chief Complaint, Allergies, Medications, Vitals, HPI, Virtual Exam Room/Body Map, Clinical Photography, Prescriptions/ePrescribing, Lab Orders, Pathology, Fee Ticket & Billing Codes, Referrals (fax), Consent Forms, Tasks & Queues, Account & Settings | Slides 20–34: Each feature gets specific screen descriptions you can illustrate |
| **Part 3: Visit-Type Workflows** | 5895–6897 | 7 visit types: Skin Check, Follow-Up, Acne/Eczema, Biopsy, New Patient, Biologic Medication, Cosmetic (Botox/Filler) | Slides 35–40: Visit-specific flow diagrams |
| **Part 4: Troubleshooting** | 6898–7426 | 12 scenarios: crashes, Wi-Fi loss, wrong chart, wrong impression, battery, force-update, login, no-show, walk-in, provider late, room transfer, multi-visit | Slides 41–51: Problem → solution visual pairs |

**Key formatting in this file:**
- `[SCREENSHOT: description]` — These are visual placeholders. Each one describes exactly what a screenshot/illustration should show. There are **132 of them**. Use these descriptions to create illustrations.
- `> **Pro Tip:**` — Practice tips from experienced MAs (97 total). Great for "Did you know?" callout boxes on slides.
- `> **⚠ Warning:**` — Common mistakes to avoid. Good for red/warning callout slides.

---

### 3. `screenshot-capture-checklist.md` — VISUAL REFERENCE INDEX

**What it is:** A numbered catalog of every screenshot needed, with detailed capture instructions. Each item tells you exactly what should be visible in the image.

**How to use it:** This is your illustration specification. When the slides outline references `[SS-042]`, look up SS-042 in this checklist to find:
- **What screen** to show (e.g., "Virtual Exam Room with body map open")
- **What action** preceded this screen (e.g., "After tapping a patient from Office Flow")
- **What to highlight** (e.g., "Annotate the impression selector dropdown")
- **What should be visible** (e.g., "Body diagram, impression list, plan options")

**Structure:**
- **Part 1** (lines 32–278): Day in the Life screenshots — login screens, Office Flow, rooming, vitals, etc.
- **Part 2** (lines 279–680): Feature screenshots — every EMA tab and tool
- **Part 3** (lines 681–848): Visit-type screenshots — visit-specific screens
- **Part 4** (lines 849–1044): Troubleshooting screenshots — error screens, recovery steps

**Cross-reference pattern:** Slide outline says `[SS-042]` → find `SS-042` in this file → read the description → create or source that illustration.

---

### 4. `maha-answers.md` — PRACTICE-SPECIFIC GROUND TRUTH

**What it is:** Verbatim answers from Maha (the MA who created the original 5 slides) to 8 validation questions about how things actually work at this specific practice.

**When to use it:** Whenever you need to verify practice-specific facts. These answers override any generic EMA documentation.

**Critical facts from Maha (use these, not assumptions):**

| Topic | Maha's Answer | Impact on Slides |
|-------|---------------|-----------------|
| **Who charts impressions/plans?** | MAs do — they listen to the provider in the exam room and chart in real-time | Slides about Virtual Exam Room should show MA actively charting |
| **Can MAs send Rx?** | YES — MAs can send prescriptions via ePrescribing directly | Do NOT show Rx as "queue for provider." Show MA sending directly. |
| **Existing training materials?** | NONE — no corporate training exists | This deck IS the training. Assume zero prior knowledge. |
| **Provider preferences?** | 3 providers at Independence, treat all as same preferences for now | No need for provider-specific slides |
| **Fee tickets?** | MAs mark codes on fee tickets generated by impressions/plans | Include fee ticket workflow prominently. Codes = new/established patient, biopsy, freeze, procedure |
| **Clinical photos?** | Taken inside EMA's built-in camera | Show EMA camera interface, not a separate app |
| **Referrals/Prior Auth?** | Referrals: fax through EMA. Prior Auth: Cover My Meds (separate system, NOT EMA) | Show fax referral in EMA. Do NOT show prior auth in EMA. |
| **Target audience?** | Brand new MAs with ZERO healthcare experience | Explain medical terms. Never assume they know what "HPI" or "impression" means. |

---

### 5. `research-notes.md` — EMA SYSTEM REFERENCE

**What it is:** Research gathered from 16 official ModMed sources (website, videos, training docs) about how EMA works.

**When to use it:** When you need technical accuracy about EMA's interface — button names, navigation paths, feature names, UI layout. The training guide was written from this research, but this file has the raw details.

**Key sections for illustration:**
- **Section 2: Navigation & Interface** (line 53) — Exact names and positions of top navigation icons, sub-navigation tabs. Use to ensure slide nav diagrams are accurate.
- **Section 3: Patient Chart Access** (line 109) — How patients are found and opened
- **Section 4: MA Workflows** (line 147) — Step-by-step operational procedures MAs follow
- **Section 7: Documentation Features** (line 388) — Virtual Exam Room, body map, adaptable favorites
- **Section 11: Key Terminology** (line 590) — Glossary of EMA-specific terms. Useful for "terminology" slides.

---

### 6. `quick-reference-card.md` — CONDENSED CHEAT SHEET

**What it is:** A 1,017-word one-page printable reference card. The most essential information distilled to its minimum.

**When to use it:** 
- As a template for Slides 54 (Resources & Support) — the support contacts and URLs are here
- As content for a potential "summary slide" or "print this out" slide
- When you need the shortest possible version of a workflow (e.g., the 6-step login or 10-step rooming sequence)

---

## How to Create Each Slide (Workflow)

For each slide (6 through 55):

1. **Read the slide entry** in `modmed-ema-slides-outline.md` — get title, bullets, speaker notes, screenshot reference
2. **Look up the screenshot ID** in `screenshot-capture-checklist.md` — understand what the visual should depict
3. **If you need more context**, find the corresponding section in `modmed-ema-ma-training-guide.md` using this mapping:

| Slide Range | Guide Section | Guide Lines |
|-------------|---------------|-------------|
| 6–8 | Part 1: Pre-Shift | 18–110 |
| 9–12 | Part 1: First Patient | 111–343 |
| 13–17 | Part 1: Rooming (CC, Allergies, Meds, Vitals, HPI) | 344–473 |
| 18–19 | Part 1: Photos & Provider Ready | 474–655 |
| 20 | Part 1: Patient Rooming Loop | 344–473 |
| 21–22 | Part 2: Virtual Exam Room & Body Map | 3189–3457 |
| 23 | Part 2: Clinical Photography | 3458–3742 |
| 24 | Part 2: Consent Forms | 5125–5388 |
| 25 | Part 2: Pathology | 4279–4542 |
| 26–28 | Part 2: Fee Ticket & Billing Codes | 4543–4872 |
| 29 | Part 2: Prescriptions (Rx) | 3743–4049 |
| 30 | Part 2: Lab Orders | 4050–4278 |
| 31 | Part 2: Referrals (Faxing Only) | 4873–5124 |
| 32 | Part 2: Tasks & Queues | 5389–5648 |
| 33–34 | Part 1: End of Day | 1077–1293 |
| 35 | Part 3: Skin Check | 5910–6043 |
| 36 | Part 3: Follow-Up + Acne/Eczema | 6044–6303 |
| 37 | Part 3: Biopsy Visit | 6304–6453 |
| 38 | Part 3: New Patient Visit | 6454–6638 |
| 39 | Part 3: Biologic Medication Visit | 6639–6758 |
| 40 | Part 3: Cosmetic (Botox/Filler) | 6759–6897 |
| 41–51 | Part 4: Troubleshooting (all 12 scenarios) | 6898–7426 |
| 52–55 | Wrap-up (synthesize from all parts) | — |

4. **Check `maha-answers.md`** if the slide involves any of: impressions/plans, prescriptions, fee tickets, photos, referrals, or prior auth — Maha's answers are the final word.

---

## Illustration Strategy

Since you cannot capture live screenshots from EMA, create illustrations using these approaches:

### Option A: Descriptive Placeholder Images
Create slides with clearly labeled diagram boxes showing:
- Screen layout wireframes based on descriptions in the training guide
- Flow diagrams (arrows showing: Patient arrives → Waiting Room → Exam Room → Provider → Checkout)
- Annotated mockups of EMA interface elements

### Option B: Icon-Based Visual Slides
Use icons and visual metaphors:
- 📱 iPad icon for "open EMA"
- 🏥 Building icon for "Office Flow"  
- 📸 Camera icon for "Clinical Photography"
- 💊 Pill icon for "ePrescribing"
- 📋 Clipboard for "Fee Ticket"
- ⚠️ Warning triangle for troubleshooting slides

### Option C: Screenshot Placeholder Slides
For each slide that needs a real screenshot:
- Create a placeholder box labeled with the SS-ID (e.g., "SS-042: Virtual Exam Room with body map")
- Add a border that says "SCREENSHOT NEEDED — See capture checklist"
- Fill the rest of the slide with the bullet points and speaker notes

### Recommended: Hybrid Approach
- **Process slides** (login, rooming, end of day) → Flow diagrams with numbered steps
- **Feature slides** (Office Flow, Virtual Exam Room, Fee Ticket) → Wireframe mockups of the EMA screen based on guide descriptions
- **Troubleshooting slides** → Problem/Solution two-column layout
- **Visit-type slides** → Checklist-style visual with icons

---

## Critical Guardrails

These are NON-NEGOTIABLE constraints:

| Rule | Why |
|------|-----|
| **NO clinical decision guidance** | MAs do not diagnose. Never say "select this impression for acne." Say "select the impression the provider indicates." |
| **NO real patient data** | All examples use "Jane Doe, DOB 01/01/1980" or similar test data. HIPAA compliance. |
| **MAs CAN send prescriptions** | Do NOT show Rx as provider-only. Maha confirmed MAs send via ePrescribing. |
| **Prior auth is NOT in EMA** | Prior authorizations happen in Cover My Meds (separate system). Never reference prior auth as an EMA feature. |
| **Referrals = fax only** | MAs send referral faxes through EMA. They do NOT create referral plans (that's provider-only). |
| **iPad only** | Every screen, gesture, and interaction is on iPad. No desktop, no PocketEMA, no kiosk. |
| **Version v7.12.7** | Include version disclaimer. Screens may differ in newer versions. |
| **Zero experience audience** | Define every acronym first use. Explain what "impression" means, what "HPI" stands for, what a "fee ticket" is. |

---

## Practice-Specific Details (Use These Exactly)

| Detail | Value |
|--------|-------|
| Practice name | Innovative Dermatology |
| Location | Independence, TX |
| Parent company | Platinum Dermatology Partners |
| EMA filter name | "Interactive Derm Independence" |
| Practice URL | `pdptx.ema.md` |
| SSO URL | `sso.ema.md` |
| EMA version | 7.12.7 |
| Total exam rooms | 8 |
| Surgical rooms | Rooms 5 & 7 (surgeries and procedures) |
| General rooms | Rooms 1, 2, 3, 4, 6, 8 |
| Number of providers | 3 (treat as same preferences) |
| ModMed support phone | 561-235-7505 |
| Slide theme color | Purple |

---

## File Reading Priority

When building slides, read files in this order:

1. **`modmed-ema-slides-outline.md`** — ALWAYS FIRST. This is your blueprint.
2. **`screenshot-capture-checklist.md`** — For visual/illustration specs per slide.
3. **`modmed-ema-ma-training-guide.md`** — For deep context (read specific line ranges from the mapping table above, not the whole 7,426-line file).
4. **`maha-answers.md`** — For practice-specific verification.
5. **`research-notes.md`** — For EMA technical accuracy (button names, nav structure).
6. **`quick-reference-card.md`** — For summary/cheat-sheet slides only.

---

## Quick Start Checklist

- [ ] Read the Slide Style Guide at the top of `modmed-ema-slides-outline.md`
- [ ] Note Maha's existing 5 slides (Slides 1–5) — do NOT recreate these
- [ ] For each slide 6–55:
  - [ ] Read the slide spec from `modmed-ema-slides-outline.md`
  - [ ] Look up the SS-ID in `screenshot-capture-checklist.md` for illustration detail
  - [ ] If needed, read the corresponding section in the training guide (use line mapping)
  - [ ] Create the slide with: title, ≤3 bullets, illustration/placeholder, speaker notes
- [ ] Verify no clinical decisions, no real PHI, no provider-only features
- [ ] Verify purple theme, iPad-only context, zero-experience language
