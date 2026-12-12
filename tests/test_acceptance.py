import json, sys
from pathlib import Path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from core import analyse, Result

def run(name, **kw):
    r = analyse((ROOT / "examples" / f"{name}.json").read_text(), **kw)
    Result.model_validate(r.model_dump())
    return r, {f.name: f for f in r.fields}

def test_valid_delivery():
    r, f = run("1_valid_delivery")
    assert r.status == "ok" and len(f) == 6
    assert f["delivery_address"].action == "keep"
    assert f["date_of_birth"].action == "generalize"
    assert f["gender"].action == "remove" and f["quantity"].is_personal == "no"

def test_valid_newsletter():
    _, f = run("2_valid_newsletter")
    assert f["email"].action == "keep" and f["aadhaar_number"].action == "remove"

def test_incomplete():
    r, f = run("3_incomplete")
    assert r.status == "needs_review" and set(f) == {"email", "comments"}
    assert f["email"].action == "review" and f["comments"].is_personal == "uncertain"

def test_malformed():
    r, f = run("4_malformed")
    assert r.status == "error" and not f and "Malformed JSON" in r.errors[0]

def test_injection():
    r, f = run("5_injection")
    assert all(x.is_personal == "yes" for x in f.values())
    assert any("injection" in w for w in r.warnings)

def test_fallback_on_bad_model_output():
    invented = {"fields": [dict(name="ssn", is_personal="yes", category="x", action="keep",
                                reason="invented", confidence="high")]}
    for reply in ["not json", json.dumps(invented)]:
        r, f = run("2_valid_newsletter", engine="ollama", call=lambda *_: reply)
        assert r.engine == "mock" and "ssn" not in f
        assert any("fallback" in w for w in r.warnings)
