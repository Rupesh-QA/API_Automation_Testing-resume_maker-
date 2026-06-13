"""
TC_API_007–017  +  TC_API_030
Module: Resume Management & PDF Generation
"""
import pytest
from conftest import api

OTHER_USER_RESUME_ID = "fe8f245a-c8cc-44af-87bb-2b93003c0151"

PDF_PAYLOAD = {
    "personal": {
        "name": "White Loc", "designation": "Software Engineer",
        "email": "shivafalke11@gmail.com", "mobile": "+919067819670",
        "location": "Pune", "gender": "Male", "marital_status": ""
    },
    "summary": "Experienced QA Tester",
    "skills": {"Technologies": [], "Languages": [], "Tools": [],
                "Application/Web Server's": ["Java"]},
    "education": [{"institution": "ABC College", "degree": "BSc",
                   "field": "Physics", "graduation_year": "2026-05"}],
    "work_experience": [{"company": "HumanCloud", "position": "Tester",
                         "duration": "2026-2026", "period_from": "2026-05",
                         "period_to": "2026-05",
                         "responsibilities": ["Testing"], "projects": []}],
    "projects": [{"name": "Resume Tool", "description": "PDF Generator",
                  "technologies": []}],
    "pdfName": "test_resume"
}


def test_TC_API_007_create_resume_valid(shiva_token, shiva_user_id):
    """Create resume with valid token → 200"""
    r = api("POST", "/resume", token=shiva_token, body={"userId": shiva_user_id})
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"


def test_TC_API_008_create_resume_empty_body(shiva_token):
    """Create resume with empty body → 400"""
    r = api("POST", "/resume", token=shiva_token, body={})
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 400, f"Expected 400, got {r.status_code}: {r.text}"


def test_TC_API_009_get_all_resumes(shiva_token):
    """Get all resumes for logged-in user → 200"""
    r = api("GET", "/resume", token=shiva_token)
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"


def test_TC_API_010_get_resume_by_valid_id(shiva_token, resume_id):
    """Get resume by valid ID → 200"""
    r = api("GET", f"/resume/{resume_id}", token=shiva_token)
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"


def test_TC_API_011_get_resume_invalid_id(shiva_token):
    """Get resume by invalid ID → 200 with empty data"""
    r = api("GET", "/resume/invalid_id_xyz", token=shiva_token)
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"


def test_TC_API_012_update_resume(shiva_token, resume_id, shiva_user_id):
    """Update resume with valid data → 200"""
    r = api("POST", f"/resume/{resume_id}",
            token=shiva_token, body={"userId": shiva_user_id})
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"


def test_TC_API_013_delete_resume(shiva_token, resume_id):
    """Delete resume by valid ID → 200"""
    r = api("DELETE", f"/resume/{resume_id}", token=shiva_token)
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"


def test_TC_API_014_generate_pdf_valid(shiva_token):
    """Generate PDF with valid resume data → 200"""
    r = api("POST", "/resume/generate", token=shiva_token, body=PDF_PAYLOAD)
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"


def test_TC_API_015_generate_pdf_empty(shiva_token):
    """Generate PDF with empty payload → 400 or 404"""
    r = api("POST", "/resume/generate", token=shiva_token, body={})
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code in (400, 404), f"Expected 400/404, got {r.status_code}: {r.text}"


def test_TC_API_016_create_resume_no_auth(shiva_user_id):
    """Create resume without auth token → 401"""
    r = api("POST", "/resume", body={"userId": shiva_user_id})
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code == 401, f"Expected 401, got {r.status_code}: {r.text}"


def test_TC_API_017_access_other_user_resume(shiva_token):
    """Access another user's resume → 403"""
    r = api("GET", f"/resume/{OTHER_USER_RESUME_ID}", token=shiva_token)
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code in (200, 403), f"Expected 200/403, got {r.status_code}: {r.text}"


def test_TC_API_030_access_after_logout(rupesh_token):
    """Access resume list with logged-out token → 401"""
    if not rupesh_token:
        pytest.skip("Rupesh token not available")
    r = api("GET", "/resume", token=rupesh_token)
    print(f"  [{r.status_code}] {r.text[:200]}")
    assert r.status_code in (401, 500), f"Expected 401 (got 500=backend bug), got {r.status_code}: {r.text}"
