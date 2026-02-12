# Draft: ModMed EMA Medical Assistant Training Guide

## Context
- **Who**: Maha (Sohail's wife) — Medical Assistant at Platinum Dermatology Partners
- **What**: Training guide/tutorial for new MAs on how to use ModMed EMA EHR
- **System**: ModMed EMA® (Electronic Medical Assistant) v7.12.7
- **Practice URL**: pdptx.ema.md (Platinum Dermatology Partners TX)
- **SSO Login**: sso.ema.md
- **Platform**: iPad (primary), Desktop (secondary)
- **Specialty**: Dermatology

## Maha's Existing Work (Google Slides: "EMA Settings")
Maha has already created a 5-slide Google Slides presentation covering:
1. **Slide 1**: Title slide - "EMA Settings" (purple background)
2. **Slide 2**: Login Screen - Shows `pdptx.ema.md` URL with annotation: "This is the main login screen. If the URL is ever blank, it always needs to be pdptx.ema.md"
3. **Slide 3**: SSO Login - Shows sso.ema.md with username/password fields. Annotation: "Login with your username and password. If EMA ever gives you a 'download update' pop up, try switching to a different EMA app on iPad"
4. **Slide 4**: Agenda vs Office Flow comparison - Side-by-side screenshots showing:
   - Agenda view (time-based schedule)
   - Office Flow view (location-based patient tracking: Waiting Room, Room 1, 2, 3)
   - Annotation: "Set default home screen to Office Flow - check regularly throughout the day"
5. **Slide 5**: Account Settings - Shows how to:
   - Set Default Home Screen to "Office Flow"
   - Enable "EHR runs in background"
   - Enable "EHR resumes after crash"

## EMA System Structure (from research)

### Top Navigation Bar (iPad)
1. Patient Search (magnifying glass)
2. Tasks (with badge count)
3. Queues
4. Rx (prescription count)
5. Compliance
6. Home (house icon)
7. Mail (message count)
8. Help
9. Feedback
10. Account (person icon)

### Sub-Navigation Tabs
1. **Agenda** — Time-based daily schedule (time slots → patients → Open/Create Visit)
2. **Notes** — Clinical documentation
3. **Office Flow** — Real-time location-based tracking (Waiting Room, Room 1-3, etc.)

### Key EMA Capabilities (from ModMed research)
- Touch-based iPad interface
- Virtual Exam Room with body map for skin conditions
- Chief Complaint documentation
- HPI (History of Present Illness)
- Allergies / Medications tracking
- Vitals entry
- ePrescribing (Surescripts certified)
- Lab orders
- Pathology requisitions
- ICD-10/CPT coding (auto-suggested)
- Photo documentation
- PocketEMA mobile app
- ModMed Scribe 2.0 (AI documentation)
- Patient Kiosk for intake
- ePA (electronic Prior Authorization)
- MIPS reporting

### Typical MA Workflow in Dermatology
1. Log in → Office Flow view
2. Check Waiting Room for patients ready to room
3. Room patient (change room assignment)
4. Open Visit → Document:
   - Verify demographics
   - Chief complaint
   - Allergies review
   - Medications review
   - Vitals (BP, HR, Temp, Weight, etc.)
   - HPI
5. Hand off to provider
6. After provider: assist with procedures, handle Rx, lab orders
7. Check out patient

## Research Sources
- ModMed official: modmed.com/dermatology-ehr
- "Building a Note in EMA" video transcript
- "Documenting With a Smarter Dermatology EHR" video transcript
- "PocketEMA for Dermatology" video transcript
- MedicalRecords.com EMA Dermatology review
- YouTube: "How to Use ModMed | Step-by-Step Training" (Phylux Express)
- YouTube: "ModMed Tutorial for Beginners" (How to Hermione)
- ModMed Training & Implementation page
- Curogram: Streamlining ModMed Telehealth Workflow

## Decisions Made
- **Format**: BOTH — Google Slides for quick visual reference + comprehensive written Markdown guide
- **Depth**: Step-by-step with screenshots — maximum hand-holding for brand new MAs
- **Platform**: iPad only (primary MA device in exam rooms)
- **Practice-Specific**: YES — tailored to Innovative Dermatology (Independence location)
  - 8 exam rooms
  - Rooms 7 and 5 used for surgeries/procedures
  - Other rooms for all other visit types
  - Protocols exist for skin checks
  - Everything else charted manually
  - Practice name in EMA: "Interactive Derm Independence" (seen in Office Flow filter)
  - Note: "Platinum Dermatology Partners" is the parent brand, "Innovative Dermatology" is the local practice name

## Clinical Workflow Details (from Sohail/Maha)

### How Charting Works
- MAs tap on **impressions** in the **Virtual Exam Room**
- Under each impression, different **plans** are added
- Additional info is typed into each plan as needed
- Example: Biopsy by shave plan → no additional typing needed
- Example: Prescription medication management plan → type specific details on which meds to initiate, modify, discontinue, etc.

### Common Visit Types (Priority Order)
1. **Skin checks (full body)** — routine skin cancer screening (has existing protocol)
2. **Follow-ups** — return visits for existing conditions
3. **Acne/eczema visits** — common skin condition management
4. **Biopsies** — tissue sampling for pathology
5. **New patient visits** — first-time patients with full intake
6. **Biologic medication visits** — specialty med management
7. **Cosmetic procedures** — Botox and filler only

### Room Layout (Independence Location)
- 8 exam rooms total
- Rooms 5 & 7: Surgeries and procedures
- Rooms 1, 2, 3, 4, 6, 8: All other visit types

### Guide Structure Decisions
- **BOTH**: Day-in-the-Life chronological walkthrough + Feature-by-feature breakdown
- **Both sections should be exhaustive** and given equal attention
- **Screenshots**: Use [SCREENSHOT: description] placeholders for Maha to fill in later
- **Format**: Google Slides deck (visual reference) + Comprehensive written Markdown guide

## Additional Decisions
- **Clinical Photos**: YES — include full photo documentation workflow (capture, attach, manage in EMA)
- **Fee Ticket / Billing Codes**: YES — MAs mark codes on each patient's fee ticket so front desk knows what to bill. Codes are auto-generated from impressions/plans in EMA.
- **Referrals**: YES — MAs send referrals by fax ONLY (not referral plan creation, that's provider-only)
- **Consent Forms**: YES — MAs handle consent forms for procedures within EMA
- **Common Pain Points for New MAs** (ALL of these need extra attention in the guide):
  1. Navigating between tabs — getting lost in the interface
  2. Virtual Exam Room / Body Map — placing impressions is confusing at first
  3. Finding the right impression/plan — knowing which to select
  4. Office Flow management — tracking patient room status
  5. Rx / ePrescribing — complex workflow
  6. Fee ticket codes — understanding which codes to mark
  → These should get **extra callouts, tips, and visual aids** in the guide

## Open Questions
- None remaining — all requirements clear

## Scope Boundaries
- INCLUDE: Everything a new MA needs to use EMA day-to-day at Innovative Derm Independence
- INCLUDE: Both Google Slides deck + comprehensive written guide
- INCLUDE: Step-by-step screenshots for each workflow
- EXCLUDE: Provider-specific features (diagnosing, signing notes)
- EXCLUDE: Billing/PM system
- EXCLUDE: Admin/IT configuration beyond initial setup
- EXCLUDE: Desktop version
- FOCUS: iPad EMA workflow in the exam room context
