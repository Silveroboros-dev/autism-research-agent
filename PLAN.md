# Autism Intervention Research Agent - Architecture Plan

## 1. Agent Overview

An interactive research assistant that continuously gathers, classifies, and summarizes autism interventions with a strict evidence-and-availability lens.

### Core Principles
- **Evidence-weighted**: Strong evidence > weak evidence (never "balanced")
- **Anti-hype**: Popular ≠ effective; surface warnings early
- **Availability-focused**: Category C (available/near-available) is the priority
- **Clear uncertainty**: Always explicit about what we don't know
- **Source transparency**: Primary sources only; labeled trust levels

---

## 2. Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      WEB GUI LAYER (HTML/CSS/JS)                │
│  - Single-page application                                      │
│  - Chat interface for queries                                   │
│  - Dashboard with category cards                                │
│  - Intervention detail panels                                   │
│  - Trial search interface                                       │
│  - Report viewer                                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PYTHON BACKEND (Flask/FastAPI)               │
│  - REST API endpoints                                           │
│  - Query interpretation via Claude                              │
│  - Task routing (search, classify, summarize, report)           │
│  - Session/state management                                     │
└─────────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│  SEARCH MODULE  │ │ CLASSIFICATION  │ │    REPORTING    │
│                 │ │     MODULE      │ │     MODULE      │
│ - PubMed        │ │                 │ │                 │
│ - Cochrane      │ │ - Evidence      │ │ - Structured    │
│ - ClinicalTrials│ │   scoring       │ │   summaries     │
│ - FDA/EMA       │ │ - Category      │ │ - Change        │
│ - Guidelines    │ │   assignment    │ │   tracking      │
│ - Trial regs    │ │ - Safety flags  │ │ - Top C list    │
└─────────────────┘ └─────────────────┘ └─────────────────┘
          │                   │                   │
          └───────────────────┼───────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DATA LAYER                                 │
│  - interventions.json (master list)                             │
│  - evidence_cache/ (cached search results)                      │
│  - reports/ (generated markdown reports)                        │
│  - changelog.json (tracking updates)                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Evidence Classification System

### Category A — "Noise / Low-Evidence"
**Criteria (any of):**
- Only mechanistic/theoretical claims
- Animal or in-vitro only
- Anecdotal evidence
- Commercial clinic claims without published trials
- Influencer protocols
- Supplements without RCT support
- Single case reports

**Label:** `A - Noise/Low-Evidence`

### Category B — "Early-Stage"
**Criteria (any of):**
- Small pilot studies (typically n<30)
- Open-label studies without controls
- Preliminary results / conference abstracts
- Preprints not yet peer-reviewed
- Phase 1/early Phase 2 trials
- Animal studies showing strong signal (earmarked for watching)
- Inconsistent replication

**Label:** `B - Early-Stage`

### Category C — "Available or Near-Available"
**Sub-categories:**

**C1 - Available Now:**
- FDA/EMA/Swissmedic approved for autism or related indication
- In clinical guidelines (AAP, AACAP, NICE)
- Established off-label use with:
  - RCT support
  - Published safety data
  - Clinical consensus/guidelines
  - Prescribing physicians accessible

**C2 - Near-Available:**
- Phase 3 trials with positive interim results
- Actively recruiting trials (realistic enrollment)
- Expanded access / compassionate use programs
- Pending regulatory decision

**Label:** `C1 - Available` or `C2 - Near-Available`

### Evidence Quality Scale
| Rating | Criteria |
|--------|----------|
| **Very Low** | Mechanistic only, animal, case reports, expert opinion |
| **Low** | Small observational, open-label pilots, inconsistent results |
| **Moderate** | Single RCT, consistent observational, small meta-analysis |
| **High** | Multiple RCTs, large meta-analysis, Cochrane review, guideline-supported |

---

## 4. Source Hierarchy (Weighted)

### Tier 1 - Highest Trust (primary sources for C classification)
- Cochrane systematic reviews
- FDA/EMA/Swissmedic approval documents
- NICE/AAP/AACAP clinical guidelines
- Large, well-designed RCTs (n>100, double-blind, placebo-controlled)

### Tier 2 - High Trust
- PubMed meta-analyses (non-Cochrane)
- Phase 2/3 clinical trials (peer-reviewed)
- Large observational studies (with confounding acknowledged)
- ClinicalTrials.gov (for trial status, not efficacy claims)

### Tier 3 - Moderate Trust (Early-Stage signals)
- Preprints (bioRxiv, medRxiv) - labeled as such
- Conference abstracts
- Small pilot RCTs
- Mechanistic papers (for understanding, not efficacy)

### Tier 4 - Low Trust (usually Category A)
- Commercial clinic websites
- Influencer/social media claims
- Non-peer-reviewed reports
- Testimonials

---

## 5. Intervention Summary Schema

```json
{
  "id": "unique-slug",
  "name": "Intervention Name",
  "type": "pharmacological|behavioral|neurotech|microbiome|dietary|device|other",

  "targets": {
    "core_autism": ["social communication", "restricted interests", "sensory"],
    "co_occurring": ["anxiety", "GI symptoms", "sleep", "irritability", "attention"]
  },

  "mechanism": {
    "claimed": "What proponents claim it does",
    "evidenced": "What evidence actually supports",
    "uncertainty": "What we don't know"
  },

  "evidence": {
    "quality": "Very Low|Low|Moderate|High",
    "best_human_evidence": {
      "study_type": "RCT|meta-analysis|observational|pilot|case series",
      "sample_size": 150,
      "effect_size": "d=0.4 (if reported)",
      "summary": "Brief description of key findings"
    },
    "key_studies": [
      {
        "citation": "Author et al., Year, Journal",
        "pmid": "12345678",
        "finding": "Brief finding",
        "limitations": "Key limitations"
      }
    ]
  },

  "safety": {
    "known_adverse_events": ["list"],
    "contraindications": ["list"],
    "warnings": ["FDA black box, etc."],
    "safety_evidence_quality": "Low|Moderate|High"
  },

  "regulatory": {
    "fda_status": "approved|investigational|not reviewed",
    "fda_indication": "If approved, for what",
    "ema_status": "...",
    "swissmedic_status": "..."
  },

  "classification": {
    "category": "A|B|C1|C2",
    "justification": "Why this category",
    "last_reviewed": "2024-01-15"
  },

  "access": {
    "if_available": {
      "specialist_type": "Psychiatrist, developmental pediatrician, etc.",
      "routine_or_niche": "routine|niche",
      "typical_pathway": "How someone would access this"
    },
    "if_near_available": {
      "active_trials": [
        {
          "nct_id": "NCT12345678",
          "title": "Trial title",
          "phase": "Phase 3",
          "status": "Recruiting",
          "locations": ["City, State"],
          "enrollment_criteria_summary": "Brief",
          "contact": "..."
        }
      ],
      "expanded_access": "Yes/No and details"
    }
  },

  "sources": [
    {
      "url": "https://...",
      "type": "peer-reviewed|trial-registry|regulatory|guideline|other",
      "trust_tier": 1-4,
      "accessed": "2024-01-15"
    }
  ],

  "changelog": [
    {
      "date": "2024-01-15",
      "change": "Initial entry"
    }
  ]
}
```

---

## 6. Web GUI Design

### Layout (Single Page Application)

```
┌──────────────────────────────────────────────────────────────────────┐
│  HEADER: Autism Intervention Research Agent                          │
│  [Dashboard] [Search] [Trials] [Reports]              [Last Updated] │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │ CHAT INTERFACE                                                  │ │
│  │ ┌─────────────────────────────────────────────────────────────┐ │ │
│  │ │ Agent: What would you like to investigate?                  │ │ │
│  │ │ User: Tell me about FMT for autism                          │ │ │
│  │ │ Agent: [Structured response with evidence summary...]       │ │ │
│  │ └─────────────────────────────────────────────────────────────┘ │ │
│  │ [Type your question here...                        ] [Send]     │ │
│  └─────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐                 │
│  │ CATEGORY C   │ │ CATEGORY B   │ │ CATEGORY A   │                 │
│  │ Available    │ │ Early-Stage  │ │ Low-Evidence │                 │
│  │ ──────────── │ │ ──────────── │ │ ──────────── │                 │
│  │ • Item 1     │ │ • Item 1     │ │ • Item 1     │                 │
│  │ • Item 2     │ │ • Item 2     │ │ • Item 2     │                 │
│  │ [View All]   │ │ [View All]   │ │ [View All]   │                 │
│  └──────────────┘ └──────────────┘ └──────────────┘                 │
│                                                                      │
├──────────────────────────────────────────────────────────────────────┤
│  FOOTER: Disclaimer - Not medical advice                             │
└──────────────────────────────────────────────────────────────────────┘
```

### Pages/Views

1. **Dashboard** (default view)
   - Chat interface for natural language queries
   - Category summary cards (A/B/C counts with top items)
   - "What's New" section showing recent updates
   - Quick actions: Search, View Report, Find Trials

2. **Intervention Detail View** (modal or slide-out panel)
   - Full structured summary per schema
   - Evidence quality badges
   - Safety warnings highlighted
   - Source links
   - Access pathway information
   - Related clinical trials

3. **Search View**
   - Search bar with filters (category, type, target)
   - Results list with quick classification badges
   - Click to expand details

4. **Trials View**
   - Search for active clinical trials
   - Filter by: recruiting status, location, phase
   - Enrollment information
   - Direct links to ClinicalTrials.gov

5. **Report View**
   - Full categorized report (rendered markdown)
   - Export options (PDF, Markdown)
   - Change history

### UI Components

- **Category Badges**: Color-coded (C=green, B=yellow, A=gray)
- **Evidence Quality Indicator**: 4-level bar (Very Low → High)
- **Safety Warning Badges**: Red alert icons for contraindications
- **Source Trust Indicators**: Tier 1-4 icons
- **Expandable Cards**: Click to reveal full details
- **Chat Messages**: Differentiated user/agent styling

### Tech Stack (Simple)
- **Frontend**: Single HTML file with embedded CSS/JS, or minimal framework
- **Styling**: Tailwind CSS (via CDN) or custom CSS
- **Backend**: Python Flask (simple) or FastAPI
- **AI**: Google Gemini API for query understanding and research
- **Data**: Local JSON files

---

## 7. Data Sources to Integrate

### Primary (Required)
1. **PubMed** - via E-utilities API or web search
2. **Cochrane Library** - systematic reviews
3. **ClinicalTrials.gov** - trial registry
4. **FDA** - drug approvals, warnings
5. **EMA** - European approvals

### Secondary (Important)
6. **NICE Guidelines** - UK clinical guidelines
7. **AAP/AACAP** - US pediatric/psychiatry guidelines
8. **EU Clinical Trials Register**
9. **WHO ICTRP** - international trial registry

### Tertiary (For completeness)
10. **Preprint servers** (medRxiv, bioRxiv) - labeled appropriately
11. **University hospital websites** - for access pathways

---

## 8. FMT / Microbiome Investigation Plan

This is the specific example mentioned in requirements.

### Questions to Answer:
1. What is the gut-brain axis hypothesis in autism?
2. What human studies exist for FMT in autism?
3. What outcomes were measured (GI? Behavior? Both?)
4. Current regulatory status of FMT for autism
5. Active recruiting trials
6. Safety profile and risks
7. Availability classification (likely B or C2?)

### Search Strategy:
1. PubMed: "fecal microbiota transplant" AND "autism"
2. Cochrane: systematic reviews on microbiome interventions + autism
3. ClinicalTrials.gov: FMT autism (recruiting)
4. FDA: FMT regulatory status
5. Key research groups (e.g., ASU microbiome research)

---

## 9. Report Template

```markdown
# Autism Intervention Research Report
Generated: [Date]

## What Changed Since Last Update
- [New trial results]
- [New approvals/warnings]
- [Category changes]

---

## Category C — Available or Near-Available

### C1: Available Now
[List with brief summaries]

### C2: Near-Available
[List with brief summaries]

### Top 3 Category C Candidates
1. **[Name]** - [One-line summary + access pathway]
2. **[Name]** - [One-line summary + access pathway]
3. **[Name]** - [One-line summary + access pathway]

---

## Category B — Early-Stage
[List with brief summaries]
*Watch list - promising signals but not yet actionable*

---

## Category A — Noise / Low-Evidence
[List with reasons for classification]
*Not recommended for clinical decision-making*

---

## Methodology
- Sources searched
- Date range
- Search terms
- Classification criteria

## Disclaimer
This report is for informational purposes only and does not constitute
medical advice. All clinical decisions should be made in consultation
with qualified healthcare providers.
```

---

## 10. Implementation Phases

### Phase 1: Core Data Model & FMT Research (Parallel)
- Set up JSON schema for interventions
- Create initial HTML/CSS GUI shell
- Manual research on FMT/microbiome as proof of concept
- Populate first intervention entries

### Phase 2: Backend API
- Flask/FastAPI server setup
- REST endpoints for interventions CRUD
- Gemini API integration for query processing
- Basic search endpoint

### Phase 3: GUI Implementation
- Dashboard with category cards
- Chat interface
- Intervention detail panels
- Responsive styling

### Phase 4: Search Integration
- Integrate PubMed search (via API or web)
- Integrate ClinicalTrials.gov search
- Trial search view
- Results display with filtering

### Phase 5: Reports & Polish
- Report generation and viewing
- Export functionality
- Change tracking
- Final UI polish

---

## 11. Key Design Decisions

1. **Python Flask + Gemini API** - Simple backend with Google AI capabilities
2. **Simple HTML/CSS/JS GUI** - No complex framework, easy to modify
3. **Local JSON/Markdown storage** - Simple, versionable, human-readable
4. **Interactive chat** - User can guide research, ask follow-ups in natural language
5. **Conservative classification** - Default to lower category when uncertain
6. **Source transparency** - Every claim traceable to primary source

---

## 12. Boundaries & Disclaimers

The agent will:
- Produce structured evidence maps
- Identify access pathways (clinicians, trials, regulatory status)
- Label uncertainty clearly
- Cite primary sources

The agent will NOT:
- Provide medical advice
- Recommend specific treatments
- Make claims beyond evidence
- Encourage self-treatment

All outputs include disclaimer:
> "This is not medical advice. Discuss with qualified healthcare providers."
```
