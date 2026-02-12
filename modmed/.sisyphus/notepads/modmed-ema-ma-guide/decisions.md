## 2026-02-11 Architectural Decisions

### Content Structure
- Markdown guide is source of truth → Slides derived from it
- 4 parts: Day in Life, Feature-by-Feature, Visit Types, Troubleshooting
- Screenshot placeholders with [SCREENSHOT: description] format for Maha to fill

### Scope Boundaries
- iPad only (no Desktop, PocketEMA, Kiosk)
- MA tasks only (no provider-only features)
- Fee ticket code marking is IN scope (MA task, confirmed by Maha)
- Prior auth is OUT of scope (done in Cover My Meds, not EMA)
- Referral faxing is IN scope; referral plan creation is OUT (provider-only)

### Tone
- Target: brand-new MAs with ZERO healthcare experience
- Must define all medical terminology
- Must explain clinical concepts, not just EMA navigation
- Welcoming, patient, encouraging tone

## Task 6: Troubleshooting Section Architecture (Feb 11, 2026)

### Format Decision: Quick Fix → What Happened → Detailed Steps → Pro Tip

**Rationale:**
- **Quick Fix** — For experienced MAs who just need a reminder
- **What Happened** — Explains the scenario in plain language for zero-experience audience
- **Detailed Steps** — Numbered, actionable instructions (no prose paragraphs)
- **Pro Tip** — Practical wisdom that prevents future issues

This format serves both quick reference AND comprehensive learning.

### Screenshot Strategy: 2 Per Scenario

**Rationale:**
- 1st screenshot: Shows the problem or starting point
- 2nd screenshot: Shows the solution or key UI element
- 24 screenshots across 12 scenarios = manageable for Task 7
- Avoids screenshot overload while providing visual reference

### Tone Decision: Empathetic, Not Condescending

**Examples:**
- ❌ "Obviously, you should check the patient name"
- ✅ "Make it a habit to say out loud: 'I'm charting for [Patient Name]'"
- ❌ "Don't be stupid and enter data in the wrong chart"
- ✅ "This is a serious issue because entering data in the wrong chart violates patient privacy laws (HIPAA)"

**Rationale:** Zero-experience MAs are learning healthcare AND EMA simultaneously. Empathy builds confidence.

### Practice-Specific Details Included

- 8 exam rooms (Rooms 5 & 7 are surgical)
- pdptx.ema.md (main login), sso.ema.md (SSO)
- Maha's update workaround (switch to different EMA app)
- Cover My Meds for prior authorizations (mentioned but not detailed)

### What Was NOT Included (Out of Scope)

- IT hardware repair (e.g., iPad factory reset, screen replacement)
- Network infrastructure troubleshooting (router resets, firewall issues)
- Cover My Meds workflow (separate system, not EMA)
- Billing system errors (front desk responsibility)

