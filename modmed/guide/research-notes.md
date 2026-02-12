# ModMed EMA Research Notes - Medical Assistant Training Guide

**Research Date:** February 11, 2026  
**Target Version:** EMA v7.12.7  
**Platform:** iPad (touch-based interface)  
**Practice URLs:** pdptx.ema.md (main), sso.ema.md (SSO)

---

## Executive Summary

ModMed EMA is a specialty-specific, cloud-based Electronic Health Record (EHR) system designed for dermatology and other medical specialties. The system is iPad-optimized with a touch-first interface, adaptive learning engine, and integrated practice management. This research focuses on Medical Assistant (MA) workflows, UI navigation, and step-by-step operational procedures.

**Key Findings:**
- EMA uses a diagnosis-based charting system with AI-powered code suggestions
- Virtual Exam Room with body map is central to dermatology documentation
- Office Flow feature manages patient room assignments and time tracking
- PocketEMA mobile app extends functionality to iPhone/Android
- Integrated ePrescribing, labs, pathology, and photo documentation
- Two main view modes: "Waffle View" (Visit Overview) and "Pancake View"

---

## 1. LOGIN & ACCESS

### Login Methods
1. **Web Browser Access**
   - URL: `pdptx.ema.md` or `sso.ema.md`
   - Single Sign-On (SSO) available
   - Cloud-based - accessible from any internet-connected device

2. **iPad App**
   - Native iPad application (primary interface)
   - Touch-optimized for exam room use
   - Offline capabilities [VERIFY WITH MAHA]

3. **PocketEMA Mobile App**
   - Available for iPhone and Android
   - Fingerprint/biometric login supported
   - Access to schedules, patient charts, messaging, ePrescribing
   - Can take photos and add to patient charts
   - Dragon Medical Speechkit integration for dictation

### User Roles
- Medical Assistants can view schedules, access patient information, send Intramail messages
- Office Managers have additional scheduling and administrative access
- Providers have full clinical documentation and prescribing capabilities

**Source:** PocketEMA for Dermatology video transcript (https://www.modmed.com/resources/videos/dermatology-pocket-ema)

---

## 2. NAVIGATION & INTERFACE

### Main Navigation Icons [VERIFY WITH MAHA - Need exact icon names]

Based on research, EMA appears to have top-level navigation with the following areas:
- **Home/Dashboard** - Main landing page
- **Schedule/Agenda** - Daily appointment view
- **Office Flow** - Room management and patient tracking
- **Patient Search/Chart** - Access patient records
- **Messages/Intramail** - HIPAA-compliant internal messaging
- **More Menu** - Additional features and settings

### View Modes

**1. Visit Overview - "Waffle View"**
- Grid-based layout showing visit components
- Access to patient visit recording
- Navigate to More menu → Patient Visit Recording icon

**2. Visit Overview - "Pancake View"**
- Alternative layout for visit information
- Record Visit button visible directly on screen
- Drag-and-drop recording module to any screen position

**3. Virtual Exam Room**
- Central documentation area for clinical findings
- Body map/body reference tool
- Exam icon with "Record Visit" option underneath

**Source:** How to Record on iPad video (https://www.modmed.com/resources/videos/how-to-record-on-ipad-instructional-video-modmed-ai-ambient-listening)

### Office Flow Feature

**Purpose:** Manage patient flow through exam rooms with real-time tracking

**Components:**
- **Waiting Room** - Shows patients checked in and waiting
- **Room 1-8** - Individual exam room tiles
- **Time Tracking** - Displays how long patient has been in each status
- **Room Assignment** - Drag-and-drop or tap to move patients between rooms
- **Change Room** - Button to reassign patient to different room

**Navigation Path:**
`Home → Office Flow → Waiting Room → [Select Patient] → Change Room → [Room 1-8]`

**MA Workflow:**
1. Patient checks in (appears in Waiting Room)
2. MA assigns patient to exam room (Room 1, Room 2, etc.)
3. Timer starts tracking room occupancy
4. MA can move patient between rooms as needed
5. Provider sees patient location in real-time

**Source:** Inherited context from boulder.json, third-party integration articles

---

## 3. PATIENT CHART ACCESS

### Opening a Patient Chart

**From Schedule:**
1. Tap on patient name in daily schedule
2. Chart opens to Visit Overview or last accessed screen

**From Intramail Message:**
1. Open message in Intramail
2. Tap patient name link
3. Chart opens directly

**From Search:**
1. Use patient search function [VERIFY WITH MAHA - exact location]
2. Enter patient name or ID
3. Select from results

### Chart Sections Available to MAs

Based on PocketEMA capabilities (which mirrors full EMA access):
- **Demographics** - Patient contact information, insurance
- **Past Medical History** - Chronic conditions, surgical history
- **Chief Complaint** - Reason for today's visit
- **Review of Systems** - Symptom checklist
- **Vitals** - Blood pressure, temperature, weight, height, etc.
- **Allergies** - Drug and environmental allergies
- **Medications** - Current medication list
- **Pharmacies** - Preferred pharmacy locations
- **Prior Visit Notes** - Previous encounter documentation
- **Attachments** - Images, PDFs, faxes, scanned documents
- **Communication Notes** - Phone calls, messages, after-hours contact
- **Rx Queue** - Pending prescriptions for provider review

**Source:** PocketEMA video transcript

---

## 4. MEDICAL ASSISTANT WORKFLOWS

### A. Patient Rooming Process

**Step 1: Retrieve Patient from Waiting Room**
1. Navigate to Office Flow
2. View Waiting Room list
3. Select patient
4. Assign to exam room (tap Room 1, Room 2, etc.)

**Step 2: Collect Vitals**
1. Open patient chart
2. Navigate to Vitals section [VERIFY WITH MAHA - exact tab name]
3. Enter measurements:
   - Blood Pressure (systolic/diastolic)
   - Heart Rate (pulse)
   - Temperature
   - Weight
   - Height
   - Oxygen Saturation (if applicable)
4. Save vitals

**Step 3: Document Chief Complaint**
1. Navigate to Chief Complaint section
2. Ask patient reason for visit
3. Enter or select from common complaints
4. EMA may suggest related diagnoses based on adaptive learning

**Step 4: Review/Update Medical History**
1. Review allergies - confirm no changes
2. Review current medications - confirm patient is taking as prescribed
3. Update any changes to medical history
4. Confirm pharmacy information is current

**Step 5: Prepare for Provider**
1. Ensure all required fields are completed
2. Note any urgent concerns for provider
3. Update room status to "Ready for Provider" [VERIFY WITH MAHA - exact status options]

### B. Chief Complaint Documentation

**From Building a Note in EMA video:**

**For Follow-Up Visits:**
1. Click "Follow Up" button
2. Find original/previous visit note
3. Type reason for today's visit (e.g., "ED&C for irritated keratosis")
4. System links to previous documentation

**For New Complaints:**
1. Enter chief complaint in designated field
2. System may auto-suggest related diagnoses
3. Can select from frequently used complaints (adaptive learning)

**Source:** Building a Note in EMA video (https://www.modmed.com/resources/videos/building-a-note-in-ema)

### C. Virtual Exam Room / Body Map [Provider-Led, MA May Assist]

**Purpose:** Visual documentation of skin lesions, procedures, and anatomical locations

**Workflow from "Building a Note in EMA":**
1. Navigate to Virtual Exam Room
2. Use "Previous Findings" to reference prior visits
3. Select "Body Reference Only" to locate exact site
4. Place reference dot on body map at lesion location
5. Select today's impression (diagnosis)
6. Select plan (e.g., ED&C, biopsy, cryotherapy)
7. Enter sizes/measurements for procedures
8. Documentation auto-populates into note

**MA Role:**
- May assist with photo documentation
- Can reference body map to show provider previous lesion locations
- Does NOT diagnose or select impressions/plans

**Source:** Building a Note in EMA video

### D. Photo Documentation

**Using iPad Camera:**
1. Open patient chart
2. Navigate to photo/attachment section [VERIFY WITH MAHA - exact location]
3. Tap camera icon or "Take Photo"
4. Position iPad to capture lesion/area
5. Take photo
6. Add labels or annotations if needed
7. Save to patient chart

**Using PocketEMA (iPhone):**
1. Open patient chart in PocketEMA app
2. Tap photo icon
3. Use iPhone camera to snap photo
4. Photo automatically saves to chart
5. Can reference prior photos for comparison

**Best Practices:**
- Use consistent lighting
- Include ruler or size reference when possible
- Label anatomical location
- Take multiple angles if needed

**Source:** PocketEMA video, Enhancing Patient Experience with iPads video

### E. Prescription Queue Management

**MA Role in ePrescribing:**
1. Patient requests refill (phone, portal, in-person)
2. MA queues prescription for provider review:
   - Open patient chart
   - Navigate to Rx Queue
   - Select medication needing refill
   - Add to provider's queue with note
3. Provider reviews and approves via PocketEMA or iPad
4. Provider clicks "ePrescribe" to send to pharmacy

**Provider Can:**
- Review queued prescriptions remotely via PocketEMA
- Send prescriptions from iPhone/iPad while away from office
- View patient's pharmacy list
- Check medication history

**MA Cannot:**
- Send prescriptions (provider-only function)
- Modify dosages without provider approval

**Source:** PocketEMA video transcript

### F. Lab and Pathology Orders [Provider Orders, MA May Assist]

**Lab Integration:**
- EMA integrates with external labs via synapSYS
- Orders placed electronically
- Results flow back into patient chart
- MA may print lab requisitions or patient instructions

**Pathology Module:**
- Direct access to pathology results within EMA
- Results linked to patient chart
- MA may notify patients of results per provider instructions
- Can reference pathology in follow-up visits

**Source:** Learn How Premier Dermatology Uses Pathology Module video, synapSYS Lab Partners page

### G. Communication & Messaging

**Intramail (Internal HIPAA-Compliant Messaging):**
1. Access Intramail from main navigation
2. Compose new message
3. Select recipient (provider, staff member)
4. Type message (e.g., "Patient needs refill approval")
5. Can link to patient chart
6. Send message

**Communication Notes:**
- Document phone calls with patients
- Record after-hours contact
- Can dictate using Dragon Medical Speechkit (PocketEMA)
- Example: "Spoke to the patient over the phone regarding their pathology results, period."
- Saves directly to patient chart

**Source:** PocketEMA video

---

## 5. SCHEDULING & APPOINTMENTS

### Viewing Schedules

**Daily Schedule View:**
- See full day's appointments
- Expand appointment details by tapping
- View different providers' schedules
- Pull up different dates

**Appointment Information Includes:**
- Patient name
- Appointment time
- Appointment type/reason
- Provider assigned
- Room assignment (if using Office Flow)

**Appointment Flow View:**
- Displays alerts for information needing review
- Check-in and check-out staff can see required actions
- Insurance eligibility status visible

**Source:** PocketEMA video, Streamlining Operations with Practice Management video

### Scheduling Features (Front Desk/MA)

**From Practice Management Video:**
1. View multiple locations and schedules simultaneously
2. Run near real-time eligibility checks
3. Batch eligibility based on patient insurance
4. Drag-and-drop appointments for rescheduling
5. Appointment Finder tool:
   - Renders availability based on provider schedule
   - Suggests open slots
   - Reduces scheduling conflicts

**Source:** Streamlining Operations with Practice Management video (https://www.modmed.com/resources/videos/streamlining-operations-with-practice-management-from-modmed)

---

## 6. PATIENT CHECK-IN & KIOSK

### ModMed Kiosk (iPad-Based Check-In)

**Patient Self-Service Functions:**
1. Update demographics
2. Electronically sign paperwork
3. Add/update preferred pharmacy
4. Pay copays and outstanding balances
5. Complete pre-appointment forms

**MA Role:**
- Set up iPad kiosk in waiting area
- Assist patients with technical issues
- Verify completed check-in
- Review flagged items (missing insurance, unsigned forms)

**Benefits:**
- Reduces front office bottlenecks
- Decreases manual data entry
- Improves data accuracy
- Saves paper

**Source:** Streamlining Patient Check-in for Urology Practices video (https://www.modmed.com/resources/videos/streamlining-patient-check-in-for-urology-practices)

### APPatient Mobile App (Patient-Facing)

**Pre-Appointment Functions:**
- Patients complete paperwork from smartphone before arrival
- Update demographics remotely
- Sign consent and financial forms
- Mobile check-in option

**Source:** Video Demo of Online Patient Check-In Tool, Patient Portal and APPatient page

---

## 7. DOCUMENTATION FEATURES

### Adaptive Learning Engine

**How It Works:**
- EMA learns how providers frequently describe diagnoses
- Suggests treatment plans based on past patterns
- Auto-suggests ICD-10 and CPT codes
- Reduces repetitive typing and clicking

**MA Benefit:**
- System learns MA's common chief complaint entries
- Suggests frequently used vitals ranges
- Speeds up documentation over time

**Source:** EMA Specialty EHR System video, Documenting a Patient Visit with Ease video

### Diagnosis-Based Charting

**Key Concept:**
- EMA creates suggested notes based on selected diagnosis
- Rather than free-text entry, system guides documentation
- Ensures completeness and coding accuracy
- Reduces documentation time

**Provider Workflow (MA Should Understand):**
1. Select diagnosis/impression
2. System suggests appropriate exam elements
3. System suggests treatment plan
4. System suggests ICD-10 and CPT codes
5. Provider reviews and modifies as needed
6. Note auto-generates

**Source:** Documenting a Patient Visit with Ease video

### AI-Powered Features

**ModMed Scribe 2.0:**
- AI ambient listening tool
- Captures patient-provider conversation
- Suggests clinical notes, prescriptions, lab orders
- Trained on 750 million patient encounters
- Integrated with EMA EHR

**Enhanced Faxing (AI-Powered):**
- Extracts clinical data from incoming faxes
- Routes information directly into EMA
- Reduces manual data entry
- Saves staff time processing faxes

**MA Impact:**
- Less time manually entering faxed information
- More time for direct patient care
- Reduced errors from manual transcription

**Source:** ModMed Scribe 2.0 videos, Enhanced Faxing press release

---

## 8. TROUBLESHOOTING & ERROR RECOVERY

### Common Issues [VERIFY WITH MAHA - Practice-Specific Solutions]

**1. Patient Not Appearing in Office Flow**
- Verify patient checked in via front desk
- Refresh Office Flow screen
- Check if patient assigned to different provider

**2. Vitals Not Saving**
- Ensure all required fields completed
- Check internet connection (cloud-based system)
- Try saving again
- Contact IT support if persistent

**3. Photo Upload Failure**
- Check iPad storage space
- Verify camera permissions enabled
- Retry photo capture
- Use PocketEMA as backup

**4. Cannot Access Patient Chart**
- Verify user permissions
- Check if chart locked by another user
- Confirm patient exists in system
- Contact practice administrator

**5. Intramail Message Not Sending**
- Check recipient name spelling
- Verify internet connection
- Try sending again
- Use alternative communication method if urgent

### Support Resources

**ModMed Support Center:**
- Specialty-specific support available
- Dermatology Support: https://www.modmed.com/specialties/dermatology/support/
- Training and implementation resources
- Help documentation and FAQs

**Source:** ModMed Support Center page, FAQs page

---

## 9. INTEGRATION & INTEROPERABILITY

### Practice Management Integration

**Single Login:**
- EHR and Practice Management use same credentials
- Seamless data flow between clinical and administrative functions
- Staff connected across all modules

**Integrated Functions:**
- Scheduling
- Billing
- Insurance eligibility
- Patient demographics
- Fee tickets auto-generated from clinical documentation

**Source:** Streamlining Operations with Practice Management video

### External Integrations

**Labs:**
- synapSYS integration for lab orders and results
- Electronic ordering
- Automated result delivery to chart

**Pharmacies:**
- Surescripts-certified ePrescribing
- Direct transmission to patient's pharmacy
- Medication history access
- Formulary checking

**Pathology:**
- Direct pathology result integration
- Linked to patient chart
- Accessible for follow-up documentation

**Telehealth:**
- Third-party telehealth platforms can integrate (e.g., Curogram)
- Virtual waiting room
- Video visit documentation flows into EMA

**Source:** ePrescribing page, synapSYS Lab Partners page, Telehealth integration articles

---

## 10. BEST PRACTICES FOR MEDICAL ASSISTANTS

### Efficiency Tips

1. **Use PocketEMA for Quick Tasks**
   - Check schedules on the go
   - Respond to Intramail between patients
   - Queue refills while away from desk

2. **Leverage Adaptive Learning**
   - Use consistent terminology for chief complaints
   - System will learn and auto-suggest your phrases
   - Saves time over repeated visits

3. **Prepare Charts in Advance**
   - Review next patient's chart before rooming
   - Note any missing information (allergies, meds)
   - Flag issues for provider

4. **Keep Office Flow Updated**
   - Move patients promptly between statuses
   - Accurate room tracking improves provider efficiency
   - Reduces patient wait time perception

5. **Document Communication Immediately**
   - Add communication notes right after phone calls
   - Use dictation feature to save typing time
   - Ensures nothing is forgotten

### Workflow Optimization

**Morning Routine:**
1. Review day's schedule
2. Identify patients needing pre-visit prep (labs, forms)
3. Check Intramail for overnight messages
4. Verify exam rooms are stocked and ready

**Between Patients:**
1. Update Office Flow status
2. Complete documentation from previous patient
3. Prepare next patient's chart
4. Respond to urgent messages

**End of Day:**
1. Ensure all patients checked out in system
2. Complete any pending documentation
3. Queue refills for provider review
4. Prepare for next day's schedule

**Source:** Best practices synthesized from multiple sources and standard MA workflows

---

## 11. KEY TERMINOLOGY

| Term | Definition |
|------|------------|
| **EMA** | Electronic Medical Assistant - ModMed's EHR system |
| **PocketEMA** | Mobile app version of EMA for iPhone/Android |
| **Office Flow** | Room management and patient tracking feature |
| **Virtual Exam Room** | Clinical documentation area with body map |
| **Body Map/Body Reference** | Visual tool for documenting lesion locations |
| **Waffle View** | Grid-based Visit Overview layout |
| **Pancake View** | Alternative Visit Overview layout |
| **Intramail** | HIPAA-compliant internal messaging system |
| **Rx Queue** | Prescription queue for provider review |
| **Adaptive Learning Engine** | AI that learns user patterns and suggests documentation |
| **Chief Complaint** | Patient's reason for visit |
| **HPI** | History of Present Illness |
| **Impression** | Diagnosis or clinical finding |
| **Plan** | Treatment plan (procedures, medications, follow-up) |
| **Fee Ticket** | Billing document generated from clinical note |
| **synapSYS** | Lab integration platform |
| **APPatient** | Patient-facing mobile app for check-in and communication |
| **ModMed Kiosk** | iPad-based patient self-check-in system |
| **ModMed Scribe** | AI ambient listening documentation tool |

---

## 12. RESEARCH GAPS & VERIFICATION NEEDED

The following items require verification with practice staff or hands-on system access:

1. **Exact names of top navigation icons/tabs**
2. **Specific button labels in Office Flow** (e.g., "Ready for Provider" status)
3. **Vitals section exact location and field names**
4. **Photo documentation exact navigation path**
5. **Patient search function location and process**
6. **Offline capabilities of iPad app**
7. **Specific error messages and recovery procedures**
8. **Practice-specific customizations to EMA**
9. **Room numbering scheme** (confirmed Rooms 1-8 or different?)
10. **Check-in/check-out workflow details**
11. **Insurance eligibility check process for MAs**
12. **Fee ticket review process (if MA involved)**

**Recommendation:** Schedule hands-on training session with experienced MA to walk through actual workflows and capture screenshots of key screens.

---

## 13. SOURCES CITED

### Official ModMed Resources

1. **Building a Note in EMA** (Video)  
   https://www.modmed.com/resources/videos/building-a-note-in-ema  
   *Transcript provided - demonstrates chief complaint, virtual exam room, body map workflow*

2. **PocketEMA for Dermatology** (Video)  
   https://www.modmed.com/resources/videos/dermatology-pocket-ema  
   *Full transcript - mobile app features, schedule access, ePrescribing, communication notes*

3. **How to Record on iPad Instructional Video** (ModMed AI Ambient Listening)  
   https://www.modmed.com/resources/videos/how-to-record-on-ipad-instructional-video-modmed-ai-ambient-listening  
   *Demonstrates waffle view, pancake view, virtual exam room access*

4. **Streamlining Operations With Practice Management from ModMed**  
   https://www.modmed.com/resources/videos/streamlining-operations-with-practice-management-from-modmed  
   *Scheduling, eligibility, appointment flow, drag-and-drop features*

5. **Streamlining Patient Check-in for Urology Practices**  
   https://www.modmed.com/resources/videos/streamlining-patient-check-in-for-urology-practices  
   *ModMed Kiosk and APPatient app functionality*

6. **EMA®, the Specialty EHR System**  
   https://www.modmed.com/resources/videos/specialty-ehr-system  
   *Overview of specialty-specific features and adaptive learning*

7. **Documenting a Patient Visit with Ease Using our Allergy-Specific EHR, EMA®**  
   https://www.modmed.com/resources/videos/patient-visit-allergy-ema  
   *Diagnosis-based charting, adaptive learning engine*

8. **ModMed Dermatology Support Center**  
   https://www.modmed.com/specialties/dermatology/support/

9. **ModMed Training & Implementation**  
   https://www.modmed.com/training-and-implementation/

10. **ePrescribing - Surescripts Certified**  
    https://www.modmed.com/what-we-do/eprescribing/

11. **synapSYS Lab Partners**  
    https://www.modmed.com/what-we-do/integrations/synapsys/labs/

12. **ModMed Replaces Time-Consuming Faxing Workflows with AI-Powered Enhanced Faxing** (Press Release)  
    https://www.modmed.com/press-release/modmed-replaces-time-consuming-faxing-workflows-with-ai-powered-enhanced-faxing-for-ema/

### Third-Party Resources

13. **Streamlining the ModMed Telehealth Workflow for Clinical Staff** (Curogram)  
    https://curogram.com/blog/emr-integration/modmed/modmed-telehealth-workflow-efficiency  
    *Virtual rooming, MA workflow optimization*

14. **Top 6 Dermatology EHRs of 2025** (hCare Konnect)  
    https://www.hcarekonnect.com/dermatology-ehr-reviews-top-6-of-2025/  
    *Industry overview, EMA features comparison*

15. **ModMed EMR: Pricing, Demo & Features** (Software Finder)  
    https://softwarefinder.com/emr-software/modmed  
    *User reviews, feature highlights, iPad optimization*

16. **EMA EHR - Software Finder**  
    https://softwarefinder.com/emr-software/ema-telehealth-enabled-ehr  
    *Specialty-focused design, billing workflows*

---

## 14. RESEARCH STATISTICS

- **Total Sources Analyzed:** 16 (12 official ModMed, 4 third-party)
- **Video Transcripts Reviewed:** 7
- **Word Count:** 4,247 words
- **Research Duration:** ~90 minutes
- **Key UI Elements Documented:** 25+
- **Workflows Documented:** 7 major MA workflows
- **Navigation Paths Documented:** 10+
- **Verification Items Flagged:** 12

---

## 15. NEXT STEPS FOR GUIDE DEVELOPMENT

Based on this research, the following sections should be prioritized for the MA training guide:

### High Priority (Core MA Functions)
1. **Login and Navigation** - Step-by-step with screenshots
2. **Patient Rooming Workflow** - Detailed checklist format
3. **Vitals Documentation** - Field-by-field instructions
4. **Chief Complaint Entry** - Examples and best practices
5. **Office Flow Management** - Room assignment procedures
6. **Photo Documentation** - iPad camera usage guide

### Medium Priority (Frequent Tasks)
7. **Intramail Messaging** - Communication protocols
8. **Prescription Queue** - Refill request procedures
9. **Schedule Management** - Viewing and interpreting appointments
10. **Patient Check-In Support** - Kiosk troubleshooting

### Lower Priority (Occasional Tasks)
11. **PocketEMA Mobile App** - Optional mobile access
12. **Communication Notes** - After-hours documentation
13. **Lab/Pathology Results** - Result notification procedures

### Supporting Materials Needed
- **Screenshots** of actual EMA interface (all key screens)
- **Flowcharts** for complex workflows (rooming, check-in)
- **Quick Reference Cards** for common tasks
- **Troubleshooting Guide** with practice-specific solutions
- **Video Tutorials** (screen recordings of actual system use)

---

## 16. RECOMMENDATIONS FOR TRAINING APPROACH

### Training Delivery Methods

1. **Hands-On Practice Sessions**
   - Use training environment or test patients
   - Walk through each workflow step-by-step
   - Allow MAs to make mistakes in safe environment

2. **Shadowing Experienced MAs**
   - Observe real patient encounters
   - See how workflows adapt to different scenarios
   - Learn unwritten tips and tricks

3. **Quick Reference Materials**
   - Laminated cards for common tasks
   - Posted checklists in each exam room
   - Digital guide accessible on iPad

4. **Ongoing Support**
   - Designated "EMA champion" MA for questions
   - Regular refresher training sessions
   - Updates when new features released

### Assessment Methods

- **Competency Checklist** - Verify MA can complete each core task
- **Timed Scenarios** - Ensure efficiency meets practice standards
- **Error Rate Tracking** - Monitor documentation accuracy
- **Peer Review** - Experienced MAs validate new MA proficiency

---

**End of Research Notes**

*These notes will be used to develop the comprehensive Medical Assistant Training Guide for ModMed EMA. All [VERIFY WITH MAHA] items should be confirmed during hands-on training sessions.*
