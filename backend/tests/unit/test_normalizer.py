import json
from pathlib import Path
from trialscope.services.study_normalizer import normalize_study


def test_normalizes_nested_clinicaltrials_record():
    fixture = Path(__file__).parents[1] / "fixtures" / "clinicaltrials_search.json"
    payload = json.loads(fixture.read_text(encoding="utf-8"))
    study = normalize_study(payload["studies"][0])

    assert study is not None
    assert study.nct_id == "NCT01234567"
    assert study.status.value == "RECRUITING"
    assert study.conditions == ["Example Condition"]
    assert study.minimum_age == "18 Years"
    assert study.locations[0].country == "United States"
    assert str(study.source_url).endswith("/NCT01234567")


def test_skips_malformed_records():
    assert normalize_study({"unexpected": "shape"}) is None
