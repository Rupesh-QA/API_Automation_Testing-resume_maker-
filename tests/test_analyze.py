"""TC_API_018–024  |  Module: Resume Analysis"""
import pytest
from conftest import api

VALID = {
    "personal": {"name": "John Doe", "email": "john@example.com",
                 "mobile": "+919876543210", "designation": "Software Engineer"},
    "summary": "Experienced developer",
    "skills": {"Languages": ["Java", "Python"]},
    "education": [{"institution": "MIT", "degree": "B.Tech"}],
    "work_experience": [{"company": "Google", "position": "Developer"}]
}

def test_TC_API_018_mobile_too_long(shiva_token):
    r = api("POST", "/recommendation/analyze", token=shiva_token,
            body={**VALID, "personal": {**VALID["personal"], "mobile": "+919067819522222270"}})
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 400, f"Expected 400, got {r.status_code}: {r.text}"

def test_TC_API_019_analyze_valid(shiva_token):
    r = api("POST", "/recommendation/analyze", token=shiva_token, body=VALID)
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"

def test_TC_API_020_missing_skills(shiva_token):
    r = api("POST", "/recommendation/analyze", token=shiva_token,
            body={"personal": {"name": "John", "email": "john@example.com"},
                  "summary": "", "skills": {}, "education": [], "work_experience": []})
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 400, f"Expected 400, got {r.status_code}: {r.text}"

def test_TC_API_021_empty_payload(shiva_token):
    r = api("POST", "/recommendation/analyze", token=shiva_token, body={})
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 400, f"Expected 400, got {r.status_code}: {r.text}"

def test_TC_API_022_no_auth():
    r = api("POST", "/recommendation/analyze",
            body={"personal": {"name": "John"}, "skills": {"Languages": ["Java"]}})
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 401, f"Expected 401, got {r.status_code}: {r.text}"

def test_TC_API_023_incomplete_data(shiva_token):
    r = api("POST", "/recommendation/analyze", token=shiva_token,
            body={"personal": {}})
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 400, f"Expected 400, got {r.status_code}: {r.text}"

def test_TC_API_024_invalid_email(shiva_token):
    r = api("POST", "/recommendation/analyze", token=shiva_token,
            body={**VALID, "personal": {**VALID["personal"], "email": "not-an-email"}})
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 400, f"Expected 400, got {r.status_code}: {r.text}"
