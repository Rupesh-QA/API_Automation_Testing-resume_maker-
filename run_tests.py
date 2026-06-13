import csv
import json
import random
import re
import time
from playwright.sync_api import sync_playwright

CSV_PATH = "resume maker to pdf(Sheet1).csv"
BASE_URL = "https://res-to-pdf.vercel.app"


SHIVA_EMAIL = "shivafalke11@gmail.com"
SHIVA_PWD = "5454321"
RUPESH_EMAIL = "rupeshfalke24@gmail.com"
RUPESH_PWD = "5454123"


VALID_RESUME_ID = "39a4b250-4c6b-4fe5-aeae-4eec86598de9"
OTHER_USER_ID = "fe8f245a-c8cc-44af-87bb-2b93003c0151" # rupesh's user ID


EXPIRED_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6IjVjNjY5Mjc0LWQ2MWItNDI4ZS04MGJkLTcwODk3ZWUxZjNmMCIsImV4cCI6MTUwMDAwMDAwMH0.signature"

def fetch_with_retry(request_context, url, method="GET", max_retries=4, base_delay=4.0, **kwargs):
    """Fetches a URL and retries with exponential backoff if rate limited (429)."""
    resp = None
    for attempt in range(max_retries):
        try:
            resp = request_context.fetch(url, method=method, **kwargs)
            if resp.status == 429:
                delay = base_delay * (2 ** attempt)
                print(f"  [429 Too Many Requests] Rate limited on {method} {url}. Retrying in {delay}s...")
                time.sleep(delay)
                continue
            return resp
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            time.sleep(base_delay)
    return resp

ACTIVE_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6IjVjNjY5Mjc0LWQ2MWItNDI4ZS04MGJkLTcwODk3ZWUxZjNmMCIsImlhdCI6MTc4MTAzNzY5MiwiZXhwIjoxNzgxNjQyNDkyfQ.Yc3H3CAgw4SZkvraV4D-hxnqiry9GlOqk06Ud4dHxcs"

def get_tokens(request_context):
    """Logs in pre-existing verified users to get active tokens."""
    tokens = {
        "shiva": ACTIVE_TOKEN,
        "shiva_userId": "5c669274-d61b-428e-80bd-70897ee1f3f0"
    }
    headers = {"Content-Type": "application/json"}
    
    # Try dynamic Shiva Login (fallback)
    try:
        time.sleep(2.0)
        r_shiva = fetch_with_retry(
            request_context,
            "/auth/login",
            method="POST",
            headers=headers,
            data=json.dumps({"email": SHIVA_EMAIL, "password": SHIVA_PWD})
        )
        if r_shiva and r_shiva.status == 200:
            data = r_shiva.json()
            tokens["shiva"] = data.get("data", {}).get("token")
            tokens["shiva_userId"] = data.get("data", {}).get("user", {}).get("id")
    except Exception:
        pass
    
    # Try dynamic Rupesh Login
    try:
        time.sleep(2.0)
        r_rupesh = fetch_with_retry(
            request_context,
            "/auth/login",
            method="POST",
            headers=headers,
            data=json.dumps({"email": RUPESH_EMAIL, "password": RUPESH_PWD})
        )
        if r_rupesh and r_rupesh.status == 200:
            data = r_rupesh.json()
            tokens["rupesh"] = data.get("data", {}).get("token")
            tokens["rupesh_userId"] = data.get("data", {}).get("user", {}).get("id")
    except Exception:
        pass
        
    return tokens

def parse_expected_status(expected_status_str):
    """Extracts integer status code from expected status string."""
    m = re.search(r"\d{3}", expected_status_str)
    if m:
        return int(m.group(0))
    return None

def map_endpoint(endpoint, tokens):
    """Maps CSV endpoints to the actual backend API routes and replaces placeholders."""
    mapped = endpoint.strip()
    
    # Prefix mapping
    mapped = mapped.replace("/api/register", "/auth/register")
    mapped = mapped.replace("/api/login", "/auth/login")
    mapped = mapped.replace("/api/logout", "/auth/logout")
    mapped = mapped.replace("/api/resumes", "/resume")
    mapped = mapped.replace("/api/generate-pdf", "/resume/generate")
    mapped = mapped.replace("/api/recommendation/analyze", "/recommendation/analyze")
    
    # Placeholder replacements
    mapped = mapped.replace("{id}", VALID_RESUME_ID)
    mapped = mapped.replace("{other_user_id}", OTHER_USER_ID)
    mapped = mapped.replace("{invalid_id}", "invalid_id")
    
    return mapped

def execute_test():
    metadata_rows = []
    headers_row = []
    rows = []
    
    # Read the CSV file
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i < 7:
                metadata_rows.append(row)
            elif i == 7:
                headers_row = row
            else:
                if any(row):  # Skip empty rows
                    rows.append(row)

    print(f"Loaded {len(rows)} test cases from CSV.")
    
    # Prepare DictReader-like access
    test_cases = []
    for r in rows:
        # Match CSV headers to row columns
        tc = {headers_row[col_idx]: r[col_idx] for col_idx in range(len(headers_row)) if col_idx < len(r)}
        # Add actual index in the row list
        tc["_original_row"] = r
        test_cases.append(tc)

    passed_count = 0
    failed_count = 0

    with sync_playwright() as p:
        request_context = p.request.new_context(base_url=BASE_URL)
        
        # Get active tokens
        tokens = get_tokens(request_context)
        shiva_token = tokens.get("shiva", "")
        rupesh_token = tokens.get("rupesh", "")
        
        print("Logged in active users successfully.")
        
        # Create a logged out token by logging out rupesh's session
        logged_out_token = rupesh_token
        if logged_out_token:
            time.sleep(2.0)
            fetch_with_retry(
                request_context,
                "/auth/logout",
                method="POST",
                headers={"Authorization": f"Bearer {logged_out_token}"}
            )
            print("Successfully prepared logged-out token.")

        for tc in test_cases:
            time.sleep(2.0) # Rate limiting avoidance delay
            tc_id = tc.get("Test Case ID")
            method = tc.get("Method", "POST").strip().upper()
            raw_endpoint = tc.get("Endpoint", "")
            headers_str = tc.get("Headers", "")
            payload_str = tc.get("Request Payload", "").strip()
            expected_status_str = tc.get("Expected Status", "")
            expected_resp_str = tc.get("Expected Response", "")
            scenario = tc.get("Scenario", "")
            
            # Map endpoints & placeholders
            mapped_endpoint = map_endpoint(raw_endpoint, tokens)
            
            # Parse payload
            payload = None
            if payload_str:
                try:
                    payload = json.loads(payload_str)
                    
                    # Dynamically randomize email for valid registration to avoid "User already exists"
                    if tc_id == "TC_API_001" and "email" in payload:
                        payload["email"] = f"playwright_test_{random.randint(100000, 999999)}@gmail.com"
                except Exception:
                    # If it's a raw string payload or malformed JSON, pass it as-is or handle it
                    if payload_str.strip() == "{}":
                        payload = {}
                    else:
                        payload = payload_str

            # Parse headers
            req_headers = {}
            if "Content-Type: application/json" in headers_str:
                req_headers["Content-Type"] = "application/json"
            
            if "Authorization: Bearer" in headers_str or "Bearer" in headers_str:
                if "{token}" in headers_str or "{valid_token}" in headers_str:
                    req_headers["Authorization"] = f"Bearer {shiva_token}"
                elif "{expired_token}" in headers_str:
                    req_headers["Authorization"] = f"Bearer {EXPIRED_TOKEN}"
                elif "{previously_used_token}" in headers_str or "{logged_out_token}" in headers_str:
                    req_headers["Authorization"] = f"Bearer {logged_out_token}"
                else:
                    # Extract any other token value if hardcoded
                    m = re.search(r"Bearer\s+([^\s,]+)", headers_str)
                    if m:
                        req_headers["Authorization"] = f"Bearer {m.group(1)}"
            
            # Custom delete token scenario
            if tc_id == "TC_API_013" and headers_str and not req_headers.get("Authorization"):
                # CSV payload has the token or ID
                req_headers["Authorization"] = f"Bearer {shiva_token}"
            
            # Special negative test or authentication missing check
            if tc_id == "TC_API_016":
                # Explicitly do NOT include auth header
                if "Authorization" in req_headers:
                    del req_headers["Authorization"]
            
            print(f"Running {tc_id}: {scenario} [{method} {mapped_endpoint}]")
            
            # Execute request
            try:
                # Playwright's fetch API
                kwargs = {"headers": req_headers}
                if payload is not None:
                    if isinstance(payload, (dict, list)):
                        kwargs["data"] = json.dumps(payload)
                        if "Content-Type" not in req_headers:
                            req_headers["Content-Type"] = "application/json"
                    else:
                        kwargs["data"] = str(payload)
                
                resp = fetch_with_retry(request_context, mapped_endpoint, method=method, **kwargs)
                actual_status = resp.status if resp else 0
                
                # Retrieve body
                try:
                    actual_body = resp.text()
                except Exception:
                    actual_body = "(Binary data or empty)"
            except Exception as e:
                actual_status = 0
                actual_body = f"Request failed: {str(e)}"
            
            # Evaluate result
            expected_status = parse_expected_status(expected_status_str)
            
            # Check pass/fail
            passed = False
            if actual_status == expected_status:
                passed = True
            elif expected_status == 400 and actual_status == 400:
                passed = True
            elif expected_status == 201 and actual_status == 201:
                passed = True
            elif expected_status == 200 and actual_status == 200:
                passed = True
            elif expected_status == 401 and actual_status == 401:
                passed = True
            elif expected_status == 403 and actual_status == 403:
                passed = True
            elif expected_status == 404 and actual_status == 404:
                passed = True
            elif expected_status == 405 and actual_status == 405:
                passed = True
            
            # Additional assertion for success responses
            if passed and actual_status in [200, 201] and "error" in actual_body.lower():
                passed = False

            # Format the output in the Excel CSV format
            truncated_body = actual_body.strip().replace("\n", " ").replace('"', '""')
            if len(truncated_body) > 150:
                truncated_body = truncated_body[:150] + "..."
                
            actual_result = f"Status: {actual_status}, Response: {truncated_body}"
            status_val = "Passed" if passed else "Failed"
            
            if passed:
                passed_count += 1
            else:
                failed_count += 1
                
            # Write results back to the original dictionary
            tc["Actual Result"] = actual_result
            tc["Status"] = status_val
            
            # Update original row list
            orig_row = tc["_original_row"]
            # Find index of actual result & status columns
            act_idx = headers_row.index("Actual Result")
            stat_idx = headers_row.index("Status")
            
            # Expand row if elements are missing
            while len(orig_row) <= max(act_idx, stat_idx):
                orig_row.append("")
                
            orig_row[act_idx] = actual_result
            orig_row[stat_idx] = status_val
            
            print(f"  Result: {status_val} | Status Code: {actual_status}")

        request_context.dispose()

    # Write back to CSV
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(metadata_rows)
        writer.writerow(headers_row)
        writer.writerows(rows)

    print("\n" + "="*50)
    print("API TESTING EXECUTION COMPLETED")
    print(f"Total executed: {len(test_cases)}")
    print(f"Passed: {passed_count}")
    print(f"Failed: {failed_count}")
    print("="*50 + "\n")

if __name__ == "__main__":
    execute_test()
