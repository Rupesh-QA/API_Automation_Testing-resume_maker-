"""
Script to add a 'Validation' sheet to the existing Excel workbook.
This sheet covers Response Schema Validation + Input Field Validation test cases.
"""
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

XLSX_PATH = "resume maker to pdf(Sheet1)(resume-maker-pdf) (1).xlsx"

# Define validation test cases
VALIDATION_TEST_CASES = [
    # --- Response Schema Validation ---
    {
        "id": "TC_VAL_001",
        "module": "Response Schema",
        "precondition": "API server should be running and accessible",
        "scenario": "Verify login response contains required fields (token, user object with id, name, email)",
        "method": "POST",
        "endpoint": "/api/login",
        "headers": "Content-Type: application/json",
        "payload": '{"email": "shivafalke11@gmail.com", "password": "5454321"}',
        "expected_status": "200 OK",
        "expected_response": 'Response body must contain: { "status": "success", "data": { "token": "<string>", "user": { "id": "<uuid>", "name": "<string>", "email": "<string>" } } }',
        "priority": "High",
    },
    {
        "id": "TC_VAL_002",
        "module": "Response Schema",
        "precondition": "API server should be running and accessible",
        "scenario": "Verify register response has correct structure with user data and 201 status",
        "method": "POST",
        "endpoint": "/api/register",
        "headers": "Content-Type: application/json",
        "payload": '{"name": "Val User", "email": "val_user_schema@gmail.com", "password": "Test@123", "userType": "USER"}',
        "expected_status": "201 Created",
        "expected_response": 'Response must contain: { "status": "success", "data": { "id": "<uuid>", "name": "<string>", "email": "<string>" } }',
        "priority": "High",
    },
    {
        "id": "TC_VAL_003",
        "module": "Response Schema",
        "precondition": "User logged in with valid token",
        "scenario": "Verify GET /resumes returns an array of resume objects with id, userId, createdAt fields",
        "method": "GET",
        "endpoint": "/api/resumes",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": "",
        "expected_status": "200 OK",
        "expected_response": '{ "status": "success", "data": [ { "id": "<uuid>", "userId": "<uuid>", "createdAt": "<ISO8601>" } ] }',
        "priority": "High",
    },
    {
        "id": "TC_VAL_004",
        "module": "Response Schema",
        "precondition": "User logged in with valid token, resume exists",
        "scenario": "Verify GET /resumes/{id} returns resume object with all expected fields",
        "method": "GET",
        "endpoint": "/api/resumes/{id}",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": "",
        "expected_status": "200 OK",
        "expected_response": 'Resume object must have: id (uuid), userId (uuid), personal (object), skills (object), education (array), work_experience (array)',
        "priority": "High",
    },
    {
        "id": "TC_VAL_005",
        "module": "Response Schema",
        "precondition": "User logged in with valid token",
        "scenario": "Verify analyze response contains recommendations array with score, suggestions, and improvements",
        "method": "POST",
        "endpoint": "/api/recommendation/analyze",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": '{"personal": {"name": "John Doe", "email": "john@example.com", "mobile": "+919876543210", "designation": "Software Engineer"}, "summary": "Experienced developer", "skills": {"Languages": ["Java", "Python"]}, "education": [{"institution": "MIT", "degree": "B.Tech"}], "work_experience": [{"company": "Google", "position": "Developer"}]}',
        "expected_status": "200 OK",
        "expected_response": 'Response must contain analysis data with recommendations object',
        "priority": "High",
    },
    {
        "id": "TC_VAL_006",
        "module": "Response Schema",
        "precondition": "User logged in with valid token",
        "scenario": "Verify error responses follow consistent schema: { status, message }",
        "method": "POST",
        "endpoint": "/api/resumes",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": "{}",
        "expected_status": "400 Bad Request",
        "expected_response": 'Error response must contain: { "status": "error" or "fail", "message": "<string>" }',
        "priority": "Medium",
    },
    {
        "id": "TC_VAL_007",
        "module": "Response Schema",
        "precondition": "API server should be running and accessible",
        "scenario": "Verify 401 response schema when accessing protected route without token",
        "method": "GET",
        "endpoint": "/api/resumes",
        "headers": "Content-Type: application/json",
        "payload": "",
        "expected_status": "401 Unauthorized",
        "expected_response": 'Response must contain: { "status": "error"/"fail", "message": "...unauthorized/authentication required..." }',
        "priority": "High",
    },
    {
        "id": "TC_VAL_008",
        "module": "Response Schema",
        "precondition": "User logged in with valid token",
        "scenario": "Verify token is a valid JWT format (header.payload.signature) in login response",
        "method": "POST",
        "endpoint": "/api/login",
        "headers": "Content-Type: application/json",
        "payload": '{"email": "shivafalke11@gmail.com", "password": "5454321"}',
        "expected_status": "200 OK",
        "expected_response": 'Token field must match JWT pattern: xxxxx.xxxxx.xxxxx (3 base64 segments separated by dots)',
        "priority": "High",
    },
    # --- Input Field Validation ---
    {
        "id": "TC_VAL_009",
        "module": "Input Validation",
        "precondition": "API server should be running and accessible",
        "scenario": "Register with empty name field",
        "method": "POST",
        "endpoint": "/api/register",
        "headers": "Content-Type: application/json",
        "payload": '{"name": "", "email": "empty_name@gmail.com", "password": "Test@123", "userType": "USER"}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Name is required",
        "priority": "High",
    },
    {
        "id": "TC_VAL_010",
        "module": "Input Validation",
        "precondition": "API server should be running and accessible",
        "scenario": "Register with invalid email format (missing @)",
        "method": "POST",
        "endpoint": "/api/register",
        "headers": "Content-Type: application/json",
        "payload": '{"name": "Test User", "email": "invalidemail.com", "password": "Test@123", "userType": "USER"}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Invalid email format",
        "priority": "High",
    },
    {
        "id": "TC_VAL_011",
        "module": "Input Validation",
        "precondition": "API server should be running and accessible",
        "scenario": "Register with very short password (less than 6 chars)",
        "method": "POST",
        "endpoint": "/api/register",
        "headers": "Content-Type: application/json",
        "payload": '{"name": "Test User", "email": "shortpwd@gmail.com", "password": "123", "userType": "USER"}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Password too short",
        "priority": "High",
    },
    {
        "id": "TC_VAL_012",
        "module": "Input Validation",
        "precondition": "API server should be running and accessible",
        "scenario": "Register with missing email field entirely",
        "method": "POST",
        "endpoint": "/api/register",
        "headers": "Content-Type: application/json",
        "payload": '{"name": "No Email User", "password": "Test@123", "userType": "USER"}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Email is required",
        "priority": "High",
    },
    {
        "id": "TC_VAL_013",
        "module": "Input Validation",
        "precondition": "API server should be running and accessible",
        "scenario": "Register with missing password field entirely",
        "method": "POST",
        "endpoint": "/api/register",
        "headers": "Content-Type: application/json",
        "payload": '{"name": "No Pwd User", "email": "nopwd@gmail.com", "userType": "USER"}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Password is required",
        "priority": "High",
    },
    {
        "id": "TC_VAL_014",
        "module": "Input Validation",
        "precondition": "API server should be running and accessible",
        "scenario": "Login with empty email field",
        "method": "POST",
        "endpoint": "/api/login",
        "headers": "Content-Type: application/json",
        "payload": '{"email": "", "password": "Test@123"}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Email is required",
        "priority": "High",
    },
    {
        "id": "TC_VAL_015",
        "module": "Input Validation",
        "precondition": "API server should be running and accessible",
        "scenario": "Login with empty password field",
        "method": "POST",
        "endpoint": "/api/login",
        "headers": "Content-Type: application/json",
        "payload": '{"email": "shivafalke11@gmail.com", "password": ""}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Password is required",
        "priority": "High",
    },
    {
        "id": "TC_VAL_016",
        "module": "Input Validation",
        "precondition": "User logged in with valid token",
        "scenario": "Analyze resume with name exceeding 100 characters",
        "method": "POST",
        "endpoint": "/api/recommendation/analyze",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": '{"personal": {"name": "' + 'A' * 150 + '", "email": "long@gmail.com", "mobile": "+919876543210"}, "summary": "Test", "skills": {"Languages": ["Java"]}, "education": [{"institution": "MIT", "degree": "B.Tech"}], "work_experience": [{"company": "Google", "position": "Dev"}]}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Name exceeds maximum length",
        "priority": "Medium",
    },
    {
        "id": "TC_VAL_017",
        "module": "Input Validation",
        "precondition": "User logged in with valid token",
        "scenario": "Analyze resume with mobile number having letters instead of digits",
        "method": "POST",
        "endpoint": "/api/recommendation/analyze",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": '{"personal": {"name": "John", "email": "john@example.com", "mobile": "abcdefghij", "designation": "Dev"}, "summary": "Test", "skills": {"Languages": ["Java"]}, "education": [{"institution": "MIT", "degree": "B.Tech"}], "work_experience": [{"company": "Google", "position": "Dev"}]}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Invalid mobile number format",
        "priority": "Medium",
    },
    {
        "id": "TC_VAL_018",
        "module": "Input Validation",
        "precondition": "User logged in with valid token",
        "scenario": "Analyze resume with SQL injection attempt in name field",
        "method": "POST",
        "endpoint": "/api/recommendation/analyze",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": '{"personal": {"name": "Robert\'; DROP TABLE users;--", "email": "sql@example.com", "mobile": "+919876543210"}, "summary": "Test", "skills": {"Languages": ["Java"]}, "education": [{"institution": "MIT", "degree": "B.Tech"}], "work_experience": [{"company": "Google", "position": "Dev"}]}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Invalid characters in name or input sanitized",
        "priority": "High",
    },
    {
        "id": "TC_VAL_019",
        "module": "Input Validation",
        "precondition": "User logged in with valid token",
        "scenario": "Analyze resume with XSS script in summary field",
        "method": "POST",
        "endpoint": "/api/recommendation/analyze",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": '{"personal": {"name": "John", "email": "xss@example.com", "mobile": "+919876543210"}, "summary": "<script>alert(1)</script>", "skills": {"Languages": ["Java"]}, "education": [{"institution": "MIT", "degree": "B.Tech"}], "work_experience": [{"company": "Google", "position": "Dev"}]}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Invalid input or script tags sanitized",
        "priority": "High",
    },
    {
        "id": "TC_VAL_020",
        "module": "Input Validation",
        "precondition": "User logged in with valid token",
        "scenario": "Analyze resume with empty education array and empty work_experience array",
        "method": "POST",
        "endpoint": "/api/recommendation/analyze",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": '{"personal": {"name": "John", "email": "john@example.com", "mobile": "+919876543210"}, "summary": "Developer", "skills": {"Languages": ["Java"]}, "education": [], "work_experience": []}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Education and work experience required",
        "priority": "Medium",
    },
    {
        "id": "TC_VAL_021",
        "module": "Input Validation",
        "precondition": "User logged in with valid token",
        "scenario": "Generate PDF with special characters in pdfName (e.g. ../../../etc/passwd)",
        "method": "POST",
        "endpoint": "/api/generate-pdf",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": '{"personal": {"name": "John", "email": "john@example.com", "mobile": "+919876543210", "designation": "Dev", "location": "NY", "gender": "Male"}, "summary": "Test", "skills": {"Languages": ["Java"]}, "education": [{"institution": "MIT", "degree": "B.Tech", "field": "CS", "graduation_year": "2025-05"}], "work_experience": [{"company": "Google", "position": "Dev", "duration": "2024-2025", "period_from": "2024-01", "period_to": "2025-01", "responsibilities": ["Dev"], "projects": []}], "projects": [], "pdfName": "../../../etc/passwd"}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Invalid PDF file name",
        "priority": "High",
    },
    {
        "id": "TC_VAL_022",
        "module": "Input Validation",
        "precondition": "API server should be running and accessible",
        "scenario": "Register with email having spaces",
        "method": "POST",
        "endpoint": "/api/register",
        "headers": "Content-Type: application/json",
        "payload": '{"name": "Space User", "email": "space user@gmail.com", "password": "Test@123", "userType": "USER"}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Invalid email format",
        "priority": "Medium",
    },
    {
        "id": "TC_VAL_023",
        "module": "Input Validation",
        "precondition": "User logged in with valid token",
        "scenario": "Analyze resume with invalid graduation_year format (text instead of date)",
        "method": "POST",
        "endpoint": "/api/recommendation/analyze",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": '{"personal": {"name": "John", "email": "john@example.com", "mobile": "+919876543210", "designation": "Dev"}, "summary": "Test", "skills": {"Languages": ["Java"]}, "education": [{"institution": "MIT", "degree": "B.Tech", "field": "CS", "graduation_year": "not-a-date"}], "work_experience": [{"company": "Google", "position": "Dev"}]}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Invalid date format for graduation_year",
        "priority": "Medium",
    },
    {
        "id": "TC_VAL_024",
        "module": "Input Validation",
        "precondition": "User logged in with valid token",
        "scenario": "Analyze resume with extremely large payload (oversized summary > 10000 chars)",
        "method": "POST",
        "endpoint": "/api/recommendation/analyze",
        "headers": "Content-Type: application/json\nAuthorization: Bearer {token}",
        "payload": '{"personal": {"name": "John", "email": "john@example.com", "mobile": "+919876543210"}, "summary": "' + 'X' * 10000 + '", "skills": {"Languages": ["Java"]}, "education": [{"institution": "MIT", "degree": "B.Tech"}], "work_experience": [{"company": "Google", "position": "Dev"}]}',
        "expected_status": "400 Bad Request",
        "expected_response": "Error: Payload too large or summary exceeds maximum length",
        "priority": "Medium",
    },
]


def add_validation_sheet():
    wb = openpyxl.load_workbook(XLSX_PATH)
    
    # Remove existing Validation sheet if it exists
    if "Validation" in wb.sheetnames:
        del wb["Validation"]
    
    ws = wb.create_sheet("Validation")
    
    # ── Styling ────────────────────────────────────────────────────────────
    title_font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    title_fill = PatternFill(start_color="2E4057", end_color="2E4057", fill_type="solid")
    
    meta_font = Font(name="Calibri", size=11, bold=True, color="333333")
    
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="4A90D9", end_color="4A90D9", fill_type="solid")
    
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )
    
    wrap_align = Alignment(wrap_text=True, vertical="top")
    center_align = Alignment(horizontal="center", vertical="top", wrap_text=True)
    
    # ── Title & Metadata (rows 1-7) ───────────────────────────────────────
    ws.merge_cells("A1:N1")
    title_cell = ws["A1"]
    title_cell.value = "API VALIDATION TEST CASES"
    title_cell.font = title_font
    title_cell.fill = title_fill
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30
    
    metadata = [
        "Project Name : Resume to PDF",
        "Module Name  : Validation (Response Schema + Input Field)",
        "Prepared By  : Rupesh Falke",
        "Date         : 13-Jun-2026",
    ]
    for i, text in enumerate(metadata, start=2):
        c = ws.cell(row=i, column=1, value=text)
        c.font = meta_font
    
    # ── Headers (row 8) ───────────────────────────────────────────────────
    headers = [
        "Test Case ID", "Module", "Precondition", "Scenario",
        "Method", "Endpoint", "Headers", "Request Payload",
        "Expected Status", "Expected Response", "Priority",
        "Actual Result", "Status", "Comments",
    ]
    
    for col_idx, h in enumerate(headers, start=1):
        c = ws.cell(row=8, column=col_idx, value=h)
        c.font = header_font
        c.fill = header_fill
        c.border = border
        c.alignment = center_align
    ws.row_dimensions[8].height = 25
    
    # ── Data rows ─────────────────────────────────────────────────────────
    # Alternating row colours
    light_fill = PatternFill(start_color="F0F4FA", end_color="F0F4FA", fill_type="solid")
    white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    
    for row_idx, tc in enumerate(VALIDATION_TEST_CASES, start=9):
        fill = light_fill if (row_idx % 2 == 1) else white_fill
        values = [
            tc["id"], tc["module"], tc["precondition"], tc["scenario"],
            tc["method"], tc["endpoint"], tc["headers"], tc["payload"],
            tc["expected_status"], tc["expected_response"], tc["priority"],
            "To be executed", "Not Executed", "",
        ]
        for col_idx, val in enumerate(values, start=1):
            c = ws.cell(row=row_idx, column=col_idx, value=val)
            c.border = border
            c.alignment = wrap_align
            c.fill = fill
    
    # ── Column widths ─────────────────────────────────────────────────────
    col_widths = {
        "A": 14, "B": 18, "C": 40, "D": 55,
        "E": 10, "F": 30, "G": 35, "H": 55,
        "I": 18, "J": 45, "K": 10,
        "L": 30, "M": 14, "N": 20,
    }
    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = width
    
    # Auto-filter
    ws.auto_filter.ref = f"A8:N{8 + len(VALIDATION_TEST_CASES)}"
    
    # Freeze panes
    ws.freeze_panes = "A9"
    
    wb.save(XLSX_PATH)
    print(f"[OK] 'Validation' sheet added to {XLSX_PATH} with {len(VALIDATION_TEST_CASES)} test cases.")


if __name__ == "__main__":
    add_validation_sheet()
