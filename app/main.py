"""CampusProof: web routes (Version 2).

Run:  .venv\\Scripts\\python.exe -m uvicorn app.main:app --reload
Then open http://127.0.0.1:8000

Each route gathers plain data (dicts and lists) from app/v2data.py, then hands
it to a Jinja2 template in app/templates. Routes never build HTML themselves.
"""
import re
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import ai, config, explain, insights, scoring, scoring_config, search, v2data
from app.formatting import register_filters

APP_DIR = Path(__file__).resolve().parent

app = FastAPI(title="CampusProof")
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")

templates = Jinja2Templates(directory=APP_DIR / "templates")
register_filters(templates.env)
templates.env.globals["config"] = config      # older M0 labels (verdicts, topics)
templates.env.globals["sc"] = scoring_config   # V2 weights, thresholds, topic names


def page(request, name, context, status_code=200):
    return templates.TemplateResponse(request, name, context, status_code=status_code)


def not_found(request):
    return page(request, "message.html", {
        "title": "We don't have this college yet",
        "text": "Only colleges from our survey and official data are listed.",
    }, status_code=404)


# ---------- Home: search first ---------------------------------------------------
@app.get("/")
def home(request: Request, q: str = ""):
    data = v2data.load()
    cards = [v2data.card_summary(c, data["results"][c["slug"]]) for c in data["colleges"]]
    cards.sort(key=lambda c: (c["score"] is None, -(c["score"] or 0)))
    return page(request, "home.html", {"cards": cards, "no_match": q.strip()})


def college_matches(query, limit=6):
    """Colleges whose name, city or any alias contains every word typed."""
    words = query.lower().split()
    if not words:
        return []
    found = []
    for college in v2data.load()["colleges"]:
        text = " ".join([college["name"], college.get("city") or "", *college.get("aliases", [])]).lower()
        if all(word in text for word in words):
            found.append(college)
    return found[:limit]


@app.get("/api/search")
def api_search(q: str = ""):
    """Suggestions for the search bar, as JSON (used by static/js/search.js)."""
    query = q.strip()[:120]
    results = v2data.load()["results"]
    return {
        "query": query,
        "looks_like_claim": search.looks_like_claim(query) if query else False,
        "results": [
            {
                "name": c["name"],
                "meta": " · ".join(x for x in [
                    c.get("city") or "",
                    f"Score {results[c['slug']]['score']}" if results[c["slug"]]["score"] is not None else "",
                    f"{results[c['slug']]['review_count']} reviews",
                ] if x),
                "url": f"/college/{c['slug']}",
                "data_origin": "SURVEY",
            }
            for c in college_matches(query)
        ],
    }


@app.get("/search")
def search_submit(q: str = ""):
    """Pressing Enter without JavaScript: claim -> Check a claim; else the best college match."""
    query = q.strip()[:120]
    if not query:
        return RedirectResponse("/", status_code=303)
    if search.looks_like_claim(query):
        return RedirectResponse(f"/check?q={quote(query)}", status_code=303)
    matches = college_matches(query)
    if matches:
        return RedirectResponse(f"/college/{matches[0]['slug']}", status_code=303)
    return RedirectResponse(f"/?q={quote(query)}", status_code=303)


# ---------- College page -----------------------------------------------------------
VERDICT_TEXT = {
    "matches": "Matches", "partly_matches": "Partly matches", "contradicts": "Does not match",
    "not_comparable": "Not directly comparable", "no_official_record": "No official record",
}
VERDICT_CHIP = {   # reuse the M0 chip colours
    "matches": "supported", "partly_matches": "partly_supported", "contradicts": "conflicting",
    "not_comparable": "unverified", "no_official_record": "unverified",
}


def official_tiles(college):
    """The five light official tiles. Missing values say 'Not added yet'."""
    o, sources = college.get("official", {}), college.get("sources", {})
    rate = scoring.official_placement_rate(o)
    fee = o.get("annual_tuition_btech_inr")
    median = o.get("btech_median_salary_lpa")
    rows = [
        ("Median package", f"₹{median:g} LPA" if median is not None else None, o.get("median_year"), "btech_median_salary_lpa"),
        ("Placed", f"{rate:.0f}%" if rate is not None else None, o.get("median_year"), "placed"),
        ("Yearly tuition", f"₹{fee / 100000:.2f} L".replace(".00 L", " L") if fee else None, None, "annual_tuition_btech_inr"),
        ("NAAC grade", o.get("naac_grade"), None, "naac_grade"),
        ("NIRF Engineering", o.get("nirf_engineering_band"), o.get("nirf_year"), "nirf_engineering_band"),
    ]
    return [{"label": label, "value": value, "year": year, "source": sources.get(key)} for label, value, year, key in rows]


@app.get("/college/{slug}")
def college_page(request: Request, slug: str):
    data = v2data.load()
    college = data["by_slug"].get(slug)
    if college is None:
        return not_found(request)
    result = data["results"][slug]
    kept = data["kept"].get(slug, [])
    filtered = data["filtered"].get(slug, [])
    claims = [
        {**claim, "verdict_key": v, "verdict_text": VERDICT_TEXT[v], "chip": VERDICT_CHIP[v]}
        for claim, v in zip(college.get("claims", []), result["claim_verdicts"])
    ]
    topics = [
        {"key": key, "name": scoring_config.TOPICS.get(key, (key.title(),))[0], **counts,
         "total": counts["good"] + counts["mixed"] + counts["bad"]}
        for key, counts in result["topics"].items()
    ]
    topics.sort(key=lambda t: -t["total"])
    return page(request, "college.html", {
        "college": college,
        "r": result,
        "tiles": official_tiles(college),
        "claims": claims,
        "topics": topics,
        "promise": v2data.promise_counts(kept),
        "internships": v2data.internship_counts(kept),
        "cost": v2data.cost_counts(kept),
        "reviews": v2data.review_cards(kept, data["detail"]),
        "filtered": [{"id": r["id"], "reason": scoring_config.FLAG_REASONS[r["excluded_reason"]],
                      "text": r["all_text"][:140]} for r in filtered],
        "low_detail": sum(1 for r in kept if data["detail"].get(r["id"]) == 0),
        "insights": insights.college_cards(kept, data["tags"], data["detail"]) if kept else None,
        "summary": explain.cached_summary(slug),
    })


# ---------- Insights dashboard (all colleges) --------------------------------------
@app.get("/insights")
def insights_page(request: Request):
    data = v2data.load()
    board = insights.dashboard(data["colleges"], data["kept"], data["filtered"], data["tags"])
    topic_bad = {}
    for slug, result in data["results"].items():
        for topic, counts in result["topics"].items():
            topic_bad[topic] = topic_bad.get(topic, 0) + counts["bad"]
    fallback = sorted(((scoring_config.TOPICS.get(k, (k,))[0], n) for k, n in topic_bad.items() if n), key=lambda x: -x[1])[:8]
    return page(request, "insights.html", {"b": board, "colleges": data["colleges"], "fallback": fallback,
                                           "fallback_max": fallback[0][1] if fallback else 1})


# ---------- Find my fit -------------------------------------------------------------
FIT_PHRASES = {
    "official": "claims and placements hold up",
    "students": "strong student reviews",
    "alumni": "alumni records back the claims",
    "infra": "good infrastructure and accreditation",
    "afford": "within budget",
}


def fit_reason(factors, sliders):
    """One line from the two factors that add most to this student's fit score."""
    ranked = sorted((k for k in factors if factors[k] is not None and sliders.get(k)),
                    key=lambda k: -(factors[k] * sliders[k]))
    reasons = [FIT_PHRASES[k] for k in ranked[:2] if factors[k] >= 60]
    if factors.get("afford") is not None and factors["afford"] < 100:
        reasons.append("above your budget")
    return (", ".join(reasons) or "no clear strength on what you chose").capitalize()


def to_number(text, default=0.0):
    """Form boxes can arrive empty or odd ('', 'abc', '1.5e3'): never crash, just treat as not set."""
    try:
        value = float(str(text).replace(",", "").strip())
    except ValueError:
        return default
    return value if 0 <= value < 1e12 else default     # rejects NaN, infinity and negatives


@app.get("/fit")
def fit_page(request: Request, official: str = "3", students: str = "3", alumni: str = "3", infra: str = "3",
             afford: str = "3", budget: str = "", expected: str = "", go: str = ""):
    raw = {"official": official, "students": students, "alumni": alumni, "infra": infra, "afford": afford}
    sliders = {k: int(max(0, min(5, to_number(v, 3)))) for k, v in raw.items()}
    budget = int(to_number(budget)) or 0
    expected = round(to_number(expected), 2) or 0
    go = bool(to_number(go))
    matches = []
    if go:
        data = v2data.load()
        for college in data["colleges"]:
            result = data["results"][college["slug"]]
            score, factors, _package = scoring.fit_score(result, college.get("official", {}), sliders,
                                                         budget or None, expected or None)
            matches.append({
                "college": college, "fit": score, "result": result, "reason": fit_reason(factors, sliders),
                "missing": [scoring_config.FIT_FACTORS[k] for k, v in factors.items() if v is None and sliders.get(k)],
            })
        matches.sort(key=lambda m: (m["fit"] is None, -(m["fit"] or 0)))
    return page(request, "fit.html", {"sliders": sliders, "budget": budget, "expected": expected,
                                      "matches": matches, "go": go})


# ---------- Ask CampusProof ------------------------------------------------------------
@app.get("/ask")
def ask_page(request: Request, q: str = ""):
    question = q.strip()[:300]
    answer, status = explain.ask(question) if question else (None, None)
    return page(request, "ask.html", {"question": question, "answer": answer, "status": status,
                                      "online": ai.available()})


# ---------- Screens still to come -------------------------------------------------
CLAIM_METRIC_WORDS = [   # first match wins
    ("highest_package", ("highest", "max", "top package")),
    ("average_package", ("average", "avg", "mean")),
    ("median_package", ("median",)),
    ("placement_rate", ("%", "percent", "placement rate", "placed")),
]


def parse_claim(text):
    """'95% placement in 2025' -> metric, value and year, using simple rules (no AI)."""
    lowered = text.lower()
    naac = re.search(r"naac\D{0,20}?\b(a\+\+|a\+|a|b\+\+|b\+|b|c)(?![a-z])", lowered)
    if naac:   # "NAAC A+ accredited" -> compare the grade itself
        return {"text": text, "metric": "naac_grade", "value": naac.group(1).upper(), "year": None}
    metric = next((m for m, words in CLAIM_METRIC_WORDS if any(w in lowered for w in words)), "other")
    year_match = re.search(r"\b(20\d\d)\b", text)
    without_year = re.sub(r"\b20\d\d\b", " ", text)
    number = re.search(r"\d+(?:\.\d+)?", without_year.replace(",", ""))
    value = float(number.group()) if number else None
    if value is not None and metric.endswith("package") and re.search(r"crore|\bcr\b", lowered):
        value *= 100   # 1.6 crore = 160 LPA
    return {"text": text, "metric": metric, "value": value, "year": int(year_match.group(1)) if year_match else None}


@app.get("/check")
def check_page(request: Request, q: str = "", college: str = ""):
    data = v2data.load()
    claim_text = q.strip()[:300]
    chosen = data["by_slug"].get(college)
    result = None
    if claim_text and chosen:
        claim = parse_claim(claim_text)
        verdict = scoring.check_claim(claim, chosen.get("official", {}))
        o = chosen.get("official", {})
        official_value = {"median_package": o.get("btech_median_salary_lpa"),
                          "placement_rate": scoring.official_placement_rate(o),
                          "naac_grade": o.get("naac_grade")}.get(claim["metric"])
        source = chosen.get("sources", {}).get("naac_grade") if claim["metric"] == "naac_grade" else None
        # What students of this college said about placements (counted from the survey grid).
        placements = data["results"][chosen["slug"]]["topics"].get("placements", {"good": 0, "mixed": 0, "bad": 0})
        result = {"claim": claim, "verdict_text": VERDICT_TEXT[verdict], "chip": VERDICT_CHIP[verdict],
                  "official_value": official_value, "official_year": o.get("median_year"),
                  "metric_name": claim["metric"].replace("_", " "), "source": source,
                  "students": placements, "students_total": sum(placements.values()),
                  "promise": v2data.promise_counts(data["kept"].get(chosen["slug"], []))}
    return page(request, "check.html", {"q": claim_text, "colleges": data["colleges"], "chosen": chosen,
                                        "result": result})


@app.get("/method")
def method_page(request: Request):
    return page(request, "method.html", {})
