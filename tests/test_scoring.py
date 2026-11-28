"""Tests for the scoring formulas (all data here is made up for the test)."""
from app import scoring


def resp(rid, grid, promise=None):
    return {"id": rid, "grid": grid, "promise_true": promise}


def test_bayesian_average_pulls_small_samples_to_the_mean():
    # 8 reviews averaging 90, all-college average 60, m = 10 -> (8*90 + 10*60) / 18 = 73.3
    assert round(scoring.bayesian(90, 8, 60), 1) == 73.3
    # 80 reviews at 80 stays close to 80
    assert round(scoring.bayesian(80, 80, 60), 1) == 77.8


def test_response_score_and_low_detail_weight():
    r = resp("R1", {"placements": "good", "hostel": "bad", "food": None}, promise="partly")
    assert scoring.response_score(r) == 50          # (100 + 0 + 50) / 3
    mean, n = scoring.raw_student_mean([r, resp("R2", {"placements": "good"})], {"R1": 0})
    assert n == 1.5 and round(mean, 1) == 83.3       # (50*0.5 + 100*1) / 1.5


def test_claim_check_rules():
    official = {"btech_median_salary_lpa": 6.0, "median_year": 2025}
    assert scoring.check_claim({"metric": "median_package", "value": 6.2, "year": 2025}, official) == "matches"
    assert scoring.check_claim({"metric": "median_package", "value": 6.8, "year": 2025}, official) == "partly_matches"
    assert scoring.check_claim({"metric": "median_package", "value": 9.0, "year": 2025}, official) == "contradicts"
    assert scoring.check_claim({"metric": "median_package", "value": 6.0, "year": 2023}, official) == "not_comparable"
    assert scoring.check_claim({"metric": "average_package", "value": 7.0}, official) == "not_comparable"
    assert scoring.check_claim({"metric": "highest_package", "value": 50}, official) == "no_official_record"


def test_missing_pillars_are_reweighted_and_tiers_by_points():
    assert scoring.weighted_average([(80, 0.25), (None, 0.25), (60, 0.5)]) == 200 / 3
    assert [scoring.tier_for(s) for s in (80, 79, 65, 50, 49)] == ["Tier 1", "Tier 2", "Tier 2", "Tier 3", "Tier 4"]
    assert scoring.confidence_for(4, 30) == "High"
    assert scoring.confidence_for(2, 12) == "Medium"
    assert scoring.confidence_for(2, 5) == "Low"


def test_infra_pillar_and_nirf_bands():
    college = {"official": {"naac_grade": "A+", "nirf_engineering_band": "151-200", "nba_accredited": None}}
    # NAAC 90 (0.4) + NIRF 65 (0.2), NBA and student rows missing -> (36 + 13) / 0.6
    assert round(scoring.pillar_infra(college, None)) == 82
    # With a student rating of 50: (36 + 13 + 0.2 * 50) / 0.8 = 73.75
    assert round(scoring.pillar_infra(college, 50), 2) == 73.75
    assert scoring.nirf_points("51-100") == 100


def test_fit_affordability_and_package():
    assert scoring.affordability(100000, 100000) == 100
    assert scoring.affordability(125000, 100000) == 50
    assert scoring.affordability(160000, 100000) == 0
    assert scoring.package_fit(5, 10) == 50
    assert scoring.package_fit(None, 10) is None


def test_score_all_end_to_end():
    colleges = [{"slug": "a", "official": {}}, {"slug": "b", "official": {}}]
    by_college = {"a": [resp("R1", {"placements": "good"})] * 3, "b": [resp("R2", {"placements": "bad"})]}
    results = scoring.score_all(colleges, by_college, {})
    # Only the student pillar has data. C = (100 + 0) / 2 = 50.
    assert results["a"]["pillars_available"] == 1
    assert results["a"]["pillars"]["students"] == 62     # (3*100 + 10*50) / 13 = 61.5
    assert results["b"]["pillars"]["students"] == 45     # (1*0 + 10*50) / 11 = 45.5 -> 45 (round half to even)
    assert results["a"]["score"] == 62 and results["a"]["tier"] == "Tier 3"
    assert results["a"]["confidence"] == "Low"


def test_parse_claim():
    from app.main import parse_claim
    assert parse_claim("95% placement in 2025") == {"text": "95% placement in 2025", "metric": "placement_rate", "value": 95.0, "year": 2025}
    assert parse_claim("Highest package 1.6 crore")["value"] == 160.0
    assert parse_claim("Median package 6.5 LPA")["metric"] == "median_package"
