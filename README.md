## Overview
An end-to-end **n8n AI workflow automation** system using **Spotify** as a B2B case study to handle incoming enquiries from web forms and email parsers.

### Pipeline Flow
`Webhook` → `Normalize & Generate ID` → `OpenAI Agent` → `Score & Guardrails` → `Google Sheets CRM (Lookup / Update or Append)` → `Gmail (Auto-Send or Draft Gate)` → `Slack (Sales / Approval / Duplicate Alerts)`

### Key Features
- **AI Triage & Scoring:** Classifies product interest (Ads, Artists/Labels, Podcasters/Megaphone, Enterprise/API, Misrouted), urgency, buying intent, and a 1–100 lead score.
- **Duplicate Lead Detection:** Normalizes emails (including `+alias` tags) and increments `Duplicate_Count` on existing `Leads_Master` rows instead of creating duplicates.
- **Human-in-the-Loop Guardrails:** Flags high-budget (`>= $25k`), legal, press, or dispute enquiries to save a Gmail draft and route to `#spotify-manager-approvals`.
- **Automated Testing:** Includes a Pydroid 3 test suite covering 7 scenarios (routine, duplicate, budget gate, legal/press, podcaster, consumer misroute, and malformed input).

### Validation Notes
- Webhook test run: **7/7 (100%)** HTTP `200` intake responses (`1472.8 ms` average latency).
- Time-saved estimate: **~10.4 min/lead** (`72.5 min` across the 7-case batch). Final sign-off depends on verifying downstream `Leads_Master`, Gmail, and Slack executions.
