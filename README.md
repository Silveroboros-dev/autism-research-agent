# Autism Intervention Research Agent

A web-based research assistant that tracks and classifies autism interventions with a strict evidence-and-availability lens. Uses Google Gemini with built-in web search grounding to provide current, cited information.

## Features

- **Evidence-based classification** into three categories:
  - **Category C** (Available/Near-available): FDA-approved, guideline-supported, or recruiting trials
  - **Category B** (Early-stage): Pilots, preprints, Phase 1/2 trials
  - **Category A** (Low-evidence): Supplements, biohacks, anecdotes

- **Live web search**: Gemini 3 Flash with Google Search grounding for real-time PubMed, ClinicalTrials.gov, and FDA searches

- **Structured summaries** for each intervention:
  - Mechanism (claimed vs evidenced)
  - Evidence quality rating
  - Safety signals and warnings
  - Regulatory status
  - Access pathways (specialists, trials, enrollment info)
  - Primary source citations

- **Anti-hype filtering**: Strong evidence weighted over weak; popular ≠ effective

## Quick Start

1. Clone the repository:
```bash
git clone https://github.com/yourusername/autism-research-agent.git
cd autism-research-agent
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment:
```bash
cp .env.example .env
# Edit .env and add your Gemini API key
```

4. Run the server:
```bash
python app.py
```

5. Open http://localhost:5000

## Configuration

Create a `.env` file with:

```
GEMINI_API_KEY=your_gemini_api_key_here
```

Get a Gemini API key from [Google AI Studio](https://aistudio.google.com/).

## Pre-populated Interventions

The database includes research on:

| Intervention | Category | Evidence | Notes |
|-------------|----------|----------|-------|
| Risperidone | C1 | High | FDA-approved for irritability only |
| Aripiprazole | C1 | High | FDA-approved for irritability only |
| Leucovorin (CFD) | C1 | Low | For cerebral folate deficiency subset |
| FMT | B | Low | Largest RCT (2024) showed no benefit over placebo |
| Bumetanide | B | Moderate | Phase III trials failed; development discontinued |
| Probiotics | A | Low | Very small effect size (SMD = -0.05) |

## Project Structure

```
autism_research/
├── app.py                 # Flask backend with Gemini integration
├── requirements.txt       # Python dependencies
├── .env.example          # Environment template
├── templates/
│   └── index.html        # Web GUI
├── data/
│   ├── interventions.json # Intervention database
│   └── changelog.json     # Change tracking
└── reports/              # Generated reports
```

## API Endpoints

- `GET /` - Web interface
- `POST /api/chat` - Chat with research agent (uses Gemini + web search)
- `GET /api/interventions` - List all interventions
- `GET /api/interventions?category=C1` - Filter by category
- `GET /api/interventions/<id>` - Get specific intervention
- `POST /api/interventions` - Add new intervention
- `PUT /api/interventions/<id>` - Update intervention
- `GET /api/search?q=<query>` - Search interventions
- `GET /api/stats` - Get summary statistics
- `GET /api/changelog` - Get recent changes

## Classification Criteria

### Category C1 (Available Now)
- FDA/EMA/Swissmedic approved
- In clinical guidelines (AAP, AACAP, NICE)
- Established off-label use with RCT support

### Category C2 (Near-Available)
- Phase 3 trials with positive interim results
- Actively recruiting trials
- Expanded access programs

### Category B (Early-Stage)
- Small pilots (n<30)
- Open-label studies
- Preprints, Phase 1/2 trials
- Animal studies with promising signals

### Category A (Low-Evidence)
- Supplements without RCT support
- Influencer protocols
- Anecdotes, mechanistic-only claims

## Evidence Quality Scale

- **Very Low**: Mechanistic only, animal studies, case reports
- **Low**: Small observational, open-label pilots
- **Moderate**: Single RCT, consistent observational data
- **High**: Multiple RCTs, meta-analyses, guideline-supported

## Disclaimer

This tool is for informational purposes only and does not constitute medical advice. All clinical decisions should be made in consultation with qualified healthcare providers.

## License

MIT
