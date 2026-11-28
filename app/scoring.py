"""The CampusProof Score: 4 pillars, Bayesian average, tiers by points, confidence apart.

Plain Python only. AI never sets or changes a score. Every number used here
comes from app/scoring_config.py, which the Method page shows as-is.
A pillar (or part of a pillar) with no data returns None and is left out;
the remaining weights are re-scaled so they still add up to 100%.
"""
from app import scoring_config as cfg


def weighted_average(parts):
    """parts = [(value or None, weight)]. Missing values are dropped and the rest re-weighted."""
    present = [(value, weight) for value, weight in parts if value is not None]
    total_weight = sum(weight for _value, weight in present)
    if not present or total_weight == 0:
        return None
    return sum(value * weight for value, weight in present) / total_weight


# ---------- Pillar 1: official data & claims ------------------------------------
OFFICIAL_FIELD_FOR_METRIC = {"median_package": ("btech_median_salary_lpa", "median_year")}


def official_placement_rate(official):
    placed, graduated = official.get("placed"), official.get("graduating_min_time")
    if placed is None or not graduated:
        return None
    return 100 * placed / graduated


def check_claim(claim, official):
    """Return one of: matches, partly_matches, contradicts, not_comparable, no_official_record.

    A verdict typed in colleges.json by the team wins. Otherwise: same metric, same
    year; within ±5% = matches, 5–15% = partly, more = contradicts.
    """
    if claim.get("verdict"):
        return claim["verdict"]
    metric, value = claim.get("metric"), claim.get("value")
    if value is None:
        return "no_official_record"
    if metric == "naac_grade":   # a grade is either the same or not
        official_grade = official.get("naac_grade")
        if not official_grade:
            return "no_official_record"
        return "matches" if str(value).upper() == str(official_grade).upper() else "contradicts"
    if metric == "median_package":
        official_value, official_year = official.get("btech_median_salary_lpa"), official.get("median_year")
    elif metric == "placement_rate":
        official_value, official_year = official_placement_rate(official), official.get("median_year")
    elif metric == "average_package":
        # NIRF publishes a median, not an average: the two can't be compared fairly.
        return "not_comparable" if official.get("btech_median_salary_lpa") is not None else "no_official_record"
    else:
        return "no_official_record"     # highest package, NIRF rank text, other: no official figure to compare
    if official_value is None:
        return "no_official_record"
    if claim.get("year") and official_year and str(claim["year"]) != str(official_year):
        return "not_comparable"
    gap = abs(value - official_value) / official_value if official_value else 1
    if gap <= cfg.CLAIM_MATCH_TOLERANCE:
        return "matches"
    if gap <= cfg.CLAIM_PARTLY_TOLERANCE:
        return "partly_matches"
    return "contradicts"


def pillar_official(college):
    official = college.get("official", {})
    verdicts = [check_claim(claim, official) for claim in college.get("claims", [])]
    claim_score = (sum(cfg.CLAIM_VERDICT_POINTS[v] for v in verdicts) / len(verdicts)) if verdicts else None
    disclosure = official.get("disclosure", {})
    known = [disclosure.get(key) for key in cfg.DISCLOSURE_ITEMS if disclosure.get(key) is not None]
    # Only items the team has actually checked count; a checked "false" lowers points.
    disclosure_score = 100 * sum(1 for v in known if v) / len(known) if known else None
    return weighted_average([(claim_score, cfg.P1_CLAIM_SHARE), (disclosure_score, cfg.P1_DISCLOSURE_SHARE)]), verdicts


# ---------- Pillar 2: student reviews ------------------------------------------
def response_score(response):
    """Average of the answered grid rows (Good 100 / Mixed 50 / Bad 0) and the promise answer."""
    points = [cfg.ANSWER_POINTS[v] for v in response["grid"].values() if v in cfg.ANSWER_POINTS]
    if response.get("promise_true") in cfg.PROMISE_POINTS:
        points.append(cfg.PROMISE_POINTS[response["promise_true"]])
    return sum(points) / len(points) if points else None


def response_weight(response, detail):
    """A vague review (detail 0) counts half; everything else counts fully."""
    return cfg.LOW_DETAIL_WEIGHT if detail.get(response["id"]) == 0 else 1.0


def raw_student_mean(responses, detail):
    """(weighted mean, effective review count) before the Bayesian step."""
    scored = [(response_score(r), response_weight(r, detail)) for r in responses]
    scored = [(s, w) for s, w in scored if s is not None]
    weight = sum(w for _s, w in scored)
    if not weight:
        return None, 0
    return sum(s * w for s, w in scored) / weight, weight


def bayesian(mean, n, prior_mean, m=cfg.BAYES_M):
    """(n × mean + m × C) / (n + m): few reviews stay close to the all-college average C."""
    if mean is None or n == 0:
        return None
    return (n * mean + m * prior_mean) / (n + m)


def topic_counts(responses):
    """{topic: {"good": n, "mixed": n, "bad": n}} from the survey grid ("Don't know" ignored)."""
    counts = {}
    for response in responses:
        for topic, answer in response["grid"].items():
            if answer:
                counts.setdefault(topic, {"good": 0, "mixed": 0, "bad": 0})[answer] += 1
    return counts


# ---------- Pillar 3: alumni proof ------------------------------------------------
def pillar_alumni(college):
    records = college.get("alumni", [])
    if len(records) < cfg.ALUMNI_MIN_RECORDS:
        return None
    headline = [c for c in college.get("claims", []) if c.get("metric") in ("highest_package", "average_package") and c.get("value")]
    backed = [any((r.get("package_lpa") or 0) >= c["value"] for r in records) for c in headline]
    claims_part = 100 * sum(backed) / len(backed) if backed else None
    role_known = [r["role_matches_degree"] for r in records if r.get("role_matches_degree") is not None]
    role_part = 100 * sum(role_known) / len(role_known) if role_known else None
    return weighted_average([(claims_part, 1), (role_part, 1)])


# ---------- Pillar 4: infrastructure & accreditation ------------------------------
def nirf_points(band):
    if not band:
        return None
    band = str(band).strip().lower()
    if band in ("unranked", "participated", "participates"):
        return cfg.NIRF_POINTS["unranked"]
    if band in ("not participating", "not_participating", "no"):
        return cfg.NIRF_POINTS["not_participating"]
    if band in cfg.NIRF_POINTS:
        return cfg.NIRF_POINTS[band]
    first = band.split("-")[0]
    if first.isdigit() and int(first) <= 100:
        return cfg.NIRF_POINTS["top_100"]
    return None


def student_infra_mean(responses):
    """(mean, number of students who rated labs / hostel / campus life) before the Bayesian step."""
    per_student = []
    for r in responses:
        points = [cfg.ANSWER_POINTS[r["grid"][t]] for t in cfg.STUDENT_INFRA_TOPICS if r["grid"].get(t) in cfg.ANSWER_POINTS]
        if points:
            per_student.append(sum(points) / len(points))
    if not per_student:
        return None, 0
    return sum(per_student) / len(per_student), len(per_student)


def pillar_infra(college, student_score):
    """student_score: the students' infrastructure rating, already Bayesian-smoothed (or None)."""
    official = college.get("official", {})
    naac = official.get("naac_grade")
    naac_score = cfg.NAAC_POINTS.get(naac) if naac else None
    nba = official.get("nba_accredited")
    nba_score = None if nba is None else (100 if nba else 0)
    parts = cfg.P4_PARTS
    return weighted_average([
        (naac_score, parts["naac"]),
        (nirf_points(official.get("nirf_engineering_band")), parts["nirf"]),
        (nba_score, parts["nba"]),
        (student_score, parts["student_infra"]),
    ])


# ---------- Combine ---------------------------------------------------------------
def tier_for(score):
    if score is None:
        return None
    return next(name for minimum, name in cfg.TIERS if score >= minimum)


def confidence_for(pillars_available, review_count):
    if pillars_available == 4 and review_count >= cfg.CONFIDENCE_HIGH_REVIEWS:
        return "High"
    if pillars_available >= cfg.CONFIDENCE_MEDIUM_PILLARS or review_count >= cfg.CONFIDENCE_MEDIUM_REVIEWS:
        return "Medium"
    return "Low"


def score_all(colleges, responses_by_college, detail):
    """Score every college. Returns {slug: result dict}."""
    raw = {c["slug"]: raw_student_mean(responses_by_college.get(c["slug"], []), detail) for c in colleges}
    means = [mean for mean, _n in raw.values() if mean is not None]
    prior = sum(means) / len(means) if means else None      # C: average across all colleges
    # The same Bayesian step for the students' infrastructure rating inside Pillar 4.
    infra_raw = {c["slug"]: student_infra_mean(responses_by_college.get(c["slug"], [])) for c in colleges}
    infra_means = [mean for mean, _n in infra_raw.values() if mean is not None]
    infra_prior = sum(infra_means) / len(infra_means) if infra_means else None

    results = {}
    for college in colleges:
        responses = responses_by_college.get(college["slug"], [])
        mean, n = raw[college["slug"]]
        infra_mean, infra_n = infra_raw[college["slug"]]
        official_score, verdicts = pillar_official(college)
        pillars = {
            "official": official_score,
            "students": bayesian(mean, n, prior),
            "alumni": pillar_alumni(college),
            "infra": pillar_infra(college, bayesian(infra_mean, infra_n, infra_prior)),
        }
        score = weighted_average([(pillars[k], cfg.PILLARS[k]["weight"]) for k in pillars])
        available = sum(1 for v in pillars.values() if v is not None)
        results[college["slug"]] = {
            "score": None if score is None else round(score),
            "tier": tier_for(None if score is None else round(score)),
            "pillars": {k: None if v is None else round(v) for k, v in pillars.items()},
            "pillars_available": available,
            "review_count": len(responses),
            "confidence": confidence_for(available, len(responses)),
            "raw_student_mean": None if mean is None else round(mean, 1),
            "claim_verdicts": verdicts,
            "topics": topic_counts(responses),
        }
    return results


# ---------- Find my fit -------------------------------------------------------------
def affordability(fee, budget):
    """100 if fee ≤ budget, falling in a straight line to 0 at 1.5 × budget."""
    if fee is None or not budget:
        return None
    if fee <= budget:
        return 100.0
    zero_at = cfg.AFFORD_ZERO_AT * budget
    return max(0.0, 100 * (zero_at - fee) / (zero_at - budget))


def package_fit(median, expected):
    if median is None or not expected:
        return None
    return 100.0 if median >= expected else 100 * median / expected


def fit_score(result, official, sliders, budget=None, expected=None):
    """Weighted sum with the student's own slider weights (0–5), re-scaled to add up to 1.

    The expected package is folded into "Placements & claims": that factor is the
    average of Pillar 1 and the package fit (when both exist).
    """
    package = package_fit(official.get("btech_median_salary_lpa"), expected)
    factors = {
        "official": weighted_average([(result["pillars"]["official"], 1), (package, 1)]),
        "students": result["pillars"]["students"],
        "alumni": result["pillars"]["alumni"],
        "infra": result["pillars"]["infra"],
        "afford": affordability(official.get("annual_tuition_btech_inr"), budget),
    }
    score = weighted_average([(factors[k], sliders.get(k, 0)) for k in factors])
    return (None if score is None else round(score)), factors, package
