"""
Autism Intervention Research Agent - Flask Backend
Uses Gemini with built-in Google Search grounding
"""
import os
import json
from datetime import datetime
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
from google import genai
from google.genai.types import Tool, GenerateContentConfig, GoogleSearch

load_dotenv()

app = Flask(__name__, static_folder='static', template_folder='templates')

# Configure Gemini client
client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

# Google Search tool for grounding
google_search_tool = Tool(google_search=GoogleSearch())

# Data paths
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
INTERVENTIONS_FILE = os.path.join(DATA_DIR, 'interventions.json')
CHANGELOG_FILE = os.path.join(DATA_DIR, 'changelog.json')

# System prompt for the research agent
SYSTEM_PROMPT = """You are a research assistant agent focused on autism interventions. Your job is to provide evidence-based information with strict standards.

CLASSIFICATION SYSTEM:
- Category A (Noise/Low-Evidence): Supplements, biohacks, influencer protocols, anecdotes, mechanistic-only claims without human trials
- Category B (Early-Stage): Small pilots (n<30), open-label studies, preprints, Phase 1/2 trials, animal studies with promising signals
- Category C1 (Available Now): FDA/EMA approved, in clinical guidelines, established off-label use with RCT support
- Category C2 (Near-Available): Phase 3 trials recruiting, expanded access programs, pending regulatory decisions

EVIDENCE QUALITY SCALE:
- Very Low: Mechanistic only, animal studies, case reports
- Low: Small observational, open-label pilots
- Moderate: Single RCT, consistent observational data
- High: Multiple RCTs, meta-analyses, guideline-supported

RULES:
1. Weight evidence by quality - strong evidence > weak evidence
2. If popular but weakly supported, say so plainly
3. Surface safety warnings early
4. Separate outcomes: "improves GI symptoms" ≠ "treats autism"
5. Always cite sources with URLs when available
6. Be explicit about uncertainty
7. Use the Google Search results to provide current, accurate information
8. When citing studies, include PubMed IDs or URLs

You are NOT providing medical advice. You produce structured evidence maps with clear uncertainty labeling."""


def load_interventions():
    """Load interventions from JSON file."""
    try:
        with open(INTERVENTIONS_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"meta": {"last_updated": datetime.now().isoformat()}, "interventions": []}


def save_interventions(data):
    """Save interventions to JSON file."""
    data['meta']['last_updated'] = datetime.now().isoformat()
    with open(INTERVENTIONS_FILE, 'w') as f:
        json.dump(data, f, indent=2)


def load_changelog():
    """Load changelog from JSON file."""
    try:
        with open(CHANGELOG_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"entries": []}


def add_changelog_entry(entry_type, description):
    """Add entry to changelog."""
    changelog = load_changelog()
    changelog['entries'].insert(0, {
        "date": datetime.now().isoformat(),
        "type": entry_type,
        "description": description
    })
    with open(CHANGELOG_FILE, 'w') as f:
        json.dump(changelog, f, indent=2)


# Routes
@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages with Gemini + Google Search grounding."""
    data = request.json
    user_message = data.get('message', '')
    use_search = data.get('use_search', True)

    # Build context with interventions data
    interventions_data = load_interventions()
    context = f"""
Current intervention database contains {len(interventions_data['interventions'])} entries.
Last updated: {interventions_data['meta'].get('last_updated', 'Unknown')}

Interventions by category:
"""
    for cat in ['C1', 'C2', 'B', 'A']:
        cat_items = [i for i in interventions_data['interventions']
                     if i.get('classification', {}).get('category') == cat]
        if cat_items:
            context += f"\n{cat}: {', '.join(i['name'] for i in cat_items)}"

    # Build full prompt
    full_prompt = f"{SYSTEM_PROMPT}\n\n{context}\n\nUser question: {user_message}"

    try:
        # Configure with or without search grounding
        if use_search:
            config = GenerateContentConfig(
                tools=[google_search_tool],
                response_modalities=["TEXT"],
            )
        else:
            config = GenerateContentConfig(
                response_modalities=["TEXT"],
            )

        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=full_prompt,
            config=config,
        )

        # Extract response text
        response_text = ""
        for part in response.candidates[0].content.parts:
            if hasattr(part, 'text'):
                response_text += part.text

        # Extract grounding metadata if available
        grounding_info = None
        search_performed = False
        if hasattr(response.candidates[0], 'grounding_metadata') and response.candidates[0].grounding_metadata:
            grounding = response.candidates[0].grounding_metadata
            search_performed = True

            # Get search queries used
            if hasattr(grounding, 'web_search_queries') and grounding.web_search_queries:
                grounding_info = {
                    "queries": list(grounding.web_search_queries)
                }

            # Get grounding chunks (sources)
            if hasattr(grounding, 'grounding_chunks') and grounding.grounding_chunks:
                sources = []
                for chunk in grounding.grounding_chunks:
                    if hasattr(chunk, 'web') and chunk.web:
                        sources.append({
                            "title": chunk.web.title if hasattr(chunk.web, 'title') else "",
                            "uri": chunk.web.uri if hasattr(chunk.web, 'uri') else ""
                        })
                if sources:
                    grounding_info = grounding_info or {}
                    grounding_info["sources"] = sources

        return jsonify({
            "response": response_text,
            "success": True,
            "search_performed": search_performed,
            "grounding": grounding_info
        })

    except Exception as e:
        return jsonify({
            "response": f"Error communicating with Gemini: {str(e)}",
            "success": False
        }), 500


@app.route('/api/interventions', methods=['GET'])
def get_interventions():
    """Get all interventions, optionally filtered by category."""
    data = load_interventions()
    category = request.args.get('category')

    if category:
        filtered = [i for i in data['interventions']
                   if i.get('classification', {}).get('category') == category]
        return jsonify({"interventions": filtered, "meta": data['meta']})

    return jsonify(data)


@app.route('/api/interventions/<intervention_id>', methods=['GET'])
def get_intervention(intervention_id):
    """Get a specific intervention by ID."""
    data = load_interventions()
    for intervention in data['interventions']:
        if intervention.get('id') == intervention_id:
            return jsonify(intervention)
    return jsonify({"error": "Intervention not found"}), 404


@app.route('/api/interventions', methods=['POST'])
def add_intervention():
    """Add a new intervention."""
    data = load_interventions()
    new_intervention = request.json

    # Validate required fields
    if not new_intervention.get('id') or not new_intervention.get('name'):
        return jsonify({"error": "ID and name are required"}), 400

    # Check for duplicate ID
    if any(i['id'] == new_intervention['id'] for i in data['interventions']):
        return jsonify({"error": "Intervention with this ID already exists"}), 400

    data['interventions'].append(new_intervention)
    save_interventions(data)
    add_changelog_entry("add", f"Added intervention: {new_intervention['name']}")

    return jsonify({"success": True, "intervention": new_intervention})


@app.route('/api/interventions/<intervention_id>', methods=['PUT'])
def update_intervention(intervention_id):
    """Update an existing intervention."""
    data = load_interventions()
    updated = request.json

    for i, intervention in enumerate(data['interventions']):
        if intervention.get('id') == intervention_id:
            data['interventions'][i] = updated
            save_interventions(data)
            add_changelog_entry("update", f"Updated intervention: {updated.get('name', intervention_id)}")
            return jsonify({"success": True, "intervention": updated})

    return jsonify({"error": "Intervention not found"}), 404


@app.route('/api/search', methods=['GET'])
def search():
    """Search interventions by keyword."""
    query = request.args.get('q', '').lower()
    data = load_interventions()

    results = []
    for intervention in data['interventions']:
        # Search in name, type, and mechanism
        searchable = ' '.join([
            intervention.get('name', ''),
            intervention.get('type', ''),
            intervention.get('mechanism', {}).get('claimed', ''),
            intervention.get('mechanism', {}).get('evidenced', ''),
            ' '.join(intervention.get('targets', {}).get('core_autism', [])),
            ' '.join(intervention.get('targets', {}).get('co_occurring', []))
        ]).lower()

        if query in searchable:
            results.append(intervention)

    return jsonify({"results": results, "query": query})


@app.route('/api/changelog', methods=['GET'])
def get_changelog():
    """Get recent changelog entries."""
    changelog = load_changelog()
    limit = request.args.get('limit', 20, type=int)
    return jsonify({"entries": changelog['entries'][:limit]})


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get summary statistics."""
    data = load_interventions()
    interventions = data['interventions']

    stats = {
        "total": len(interventions),
        "by_category": {
            "C1": len([i for i in interventions if i.get('classification', {}).get('category') == 'C1']),
            "C2": len([i for i in interventions if i.get('classification', {}).get('category') == 'C2']),
            "B": len([i for i in interventions if i.get('classification', {}).get('category') == 'B']),
            "A": len([i for i in interventions if i.get('classification', {}).get('category') == 'A'])
        },
        "last_updated": data['meta'].get('last_updated'),
        "search_enabled": True  # Native Gemini search is always available
    }

    return jsonify(stats)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
