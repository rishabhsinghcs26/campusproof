"""CampusProof AI: web routes.

Run:  .venv\\Scripts\\python.exe -m uvicorn app.main:app --reload
Then open http://127.0.0.1:8000

Each route gathers plain data (dicts and lists), then hands it to a Jinja2
template in app/templates. Routes never build HTML themselves.

M0 note: data comes from app/sample_data.py (fictional colleges, all tagged
Sample). From M2 it comes from MySQL through app/db.py; templates stay the same.
"""
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import config, sample_data, search, voice
from app.formatting import register_filters

APP_DIR = Path(__file__).resolve().parent

app = FastAPI(title="CampusProof AI")
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")

templates = Jinja2Templates(directory=APP_DIR / "templates")
register_filters(templates.env)
templates.env.globals["config"] = config      # verdict labels, topics, thresholds


# ---------- Home (S1) ----------------------------------------------------------
@app.get("/")
def home(request: Request, q: str = ""):
    return templates.TemplateResponse(request, "home.html", {
        "featured": sample_data.featured_colleges(),
        "no_match": q.strip(),          # set when a search found nothing
    })


@app.get("/api/search")
def api_search(q: str = ""):
    """Suggestions for the search bar, as JSON (used by static/js/search.js)."""
    query = q.strip()
    matches = search.match_colleges(query, sample_data.all_colleges())
    return {
        "query": query,
        "looks_like_claim": search.looks_like_claim(query) if query else False,
        "results": [
            {
                "name": college["name"],
                "meta": f"{college['city']}, {college['state']} · {college['type'].title()}",
                "url": f"/college/{college['slug']}",
                "photo": college.get("photo"),
                "data_origin": college["data_origin"],
            }
            for college in matches
        ],
    }


@app.get("/search")
def search_submit(q: str = ""):
    """Pressing Enter without JavaScript: claim -> Check a claim; else the best college match."""
    query = q.strip()
    if not query:
        return RedirectResponse("/", status_code=303)
    if search.looks_like_claim(query):
        return RedirectResponse(f"/check?q={quote(query)}", status_code=303)
    matches = search.match_colleges(query, sample_data.all_colleges())
    if matches:
        return RedirectResponse(f"/college/{matches[0]['slug']}", status_code=303)
    return RedirectResponse(f"/?q={quote(query)}", status_code=303)


# ---------- College page (S2) ---------------------------------------------------
@app.get("/college/{slug}")
def college_page(request: Request, slug: str):
    college = sample_data.get_college(slug)
    if college is None:
        return templates.TemplateResponse(request, "message.html", {
            "title": "We don't have this college yet",
            "text": "Only colleges with official data are listed.",
        }, status_code=404)

    topics = [voice.prepare_topic(row) for row in college.get("voice_topics", [])]
    claims = [_add_student_words(claim) for claim in college.get("claims", [])]

    return templates.TemplateResponse(request, "college.html", {
        "college": college,
        "claims": claims,
        "topics": topics,
        "voice_totals": voice.totals(topics),
        "last_checked": sample_data.last_checked(),
    })


def _add_student_words(claim):
    """Give the claim card's 'Students say' column its topic name and stance words."""
    students = claim.get("students")
    if not students:
        return claim
    return {**claim, "students": {
        **students,
        "topic_name": config.TOPICS[students["topic"]]["name"],
        "words": voice.stance_words(students["topic"]),
    }}


# ---------- Screens built in later milestones -----------------------------------
COMING_LATER = {
    "check":  ("Check a claim", "Paste any college claim and see it beside official data. Built in milestone M3."),
    "decide": ("Help me decide", "Five quick questions, then two options with sourced reasons. Built in milestone M5."),
    "method": ("Sources & Method", "Where every kind of data comes from and how verdicts are decided. Built before the demo."),
}


@app.get("/check")
def check_page(request: Request, q: str = ""):
    title, text = COMING_LATER["check"]
    return templates.TemplateResponse(request, "message.html", {"title": title, "text": text, "query": q.strip()})


@app.get("/decide")
def decide_page(request: Request):
    title, text = COMING_LATER["decide"]
    return templates.TemplateResponse(request, "message.html", {"title": title, "text": text})


@app.get("/method")
def method_page(request: Request):
    title, text = COMING_LATER["method"]
    return templates.TemplateResponse(request, "message.html", {"title": title, "text": text})
