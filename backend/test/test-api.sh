
#!/usr/bin/env bash

# ==================================================
# Cardiovascular XAI - Backend API Test Suite
# ==================================================

set -o pipefail

BASE_URL="${BASE_URL:-http://localhost:3000}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPORT_DIR="$SCRIPT_DIR/reports"

mkdir -p "$REPORT_DIR"

REPORT="$REPORT_DIR/api-test-report-$(date +%Y%m%d-%H%M%S).txt"

# Unique test account
TIMESTAMP="$(date +%s)-$$"
TEST_EMAIL="api_test_${TIMESTAMP}@example.com"
TEST_PASSWORD="TestPassword@12345"
TEST_NAME="API Test User"

TOKEN=""
PASS=0
FAIL=0
TOTAL=0
LAST_RESPONSE=""
LAST_STATUS=""

# ==================================================
# Dependency checks
# ==================================================

for command in curl python3; do
    if ! command -v "$command" >/dev/null 2>&1; then
        echo "ERROR: Required command '$command' is not installed."
        exit 1
    fi
done

# ==================================================
# Initialize report
# ==================================================

{
    echo "=================================================="
    echo "CARDIOVASCULAR XAI - BACKEND API TEST REPORT"
    echo "=================================================="
    echo "Date: $(date)"
    echo "Base URL: $BASE_URL"
    echo "Test Email: $TEST_EMAIL"
    echo ""
} > "$REPORT"

# ==================================================
# Server availability
# ==================================================

echo ""
echo "Checking backend availability..."

if ! curl -sS --max-time 3 "$BASE_URL/api/health" >/dev/null; then
    echo "ERROR: Backend is not responding at $BASE_URL"
    echo "Start your server using: npm run dev"
    echo "Report: $REPORT"
    exit 1
fi

echo "Backend is reachable."

# ==================================================
# API test helper
# ==================================================

test_api() {

    local description="$1"
    local expected="$2"
    local method="$3"
    local endpoint="$4"
    local body="${5:-}"
    local auth="${6:-}"

    local response_file
    local status
    local curl_exit
    local result="FAIL"

    response_file="$(mktemp)"

    local -a args
    args=(-sS --max-time 15 -X "$method")

    if [[ -n "$body" ]]; then
        args+=(-H "Content-Type: application/json" -d "$body")
    fi

    if [[ -n "$auth" ]]; then
        args+=(-H "Authorization: Bearer $auth")
    fi

    status=$(curl "${args[@]}" \
        -o "$response_file" \
        -w '%{http_code}' \
        "$BASE_URL$endpoint")
    curl_exit=$?

    response="$(cat "$response_file")"
    rm -f "$response_file"

    if [[ "$curl_exit" -ne 0 ]]; then
        status="CURL_ERROR_$curl_exit"
        response="Request failed: curl exit code $curl_exit"
    fi

    LAST_RESPONSE="$response"
    LAST_STATUS="$status"

    ((TOTAL++))

    if [[ "$status" == "$expected" ]]; then
        result="PASS"
        ((PASS++))
    else
        ((FAIL++))
    fi

    {
        echo "--------------------------------------------------"
        echo "TEST: $description"
        echo "REQUEST: $method $endpoint"
        echo "EXPECTED STATUS: $expected"
        echo "ACTUAL STATUS: $status"
        echo "RESULT: $result"
        echo "RESPONSE:"
        echo "$response"
        echo ""
    } >> "$REPORT"

    printf "[%s] %-42s Expected: %s | Actual: %s\n" \
        "$result" "$description" "$expected" "$status"
}

# ==================================================
# 1. Health checks
# ==================================================

echo ""
echo "1. Running health checks..."

test_api "Health endpoint" 200 GET "/api/health"
test_api "Status endpoint" 200 GET "/status"

# ==================================================
# 2. Unknown routes
# ==================================================

echo ""
echo "2. Running route tests..."

test_api "Unknown API route" 404 GET "/api/does-not-exist"
test_api "Unknown user route" 404 GET "/api/users/unknown"

# ==================================================
# 3. Authentication validation
# ==================================================

echo ""
echo "3. Running authentication validation..."

test_api "Registration with missing fields" 400 POST \
    "/api/auth/register" '{}'

test_api "Registration with invalid email" 400 POST \
    "/api/auth/register" \
    '{"name":"Invalid User","email":"invalid-email","password":"TestPassword@12345"}'

test_api "Login with missing fields" 400 POST \
    "/api/auth/login" '{}'

test_api "Login with nonexistent account" 401 POST \
    "/api/auth/login" \
    '{"email":"nonexistent@example.com","password":"WrongPassword@123"}'

test_api "Malformed JSON request" 400 POST \
    "/api/auth/register" '{"name":'

# ==================================================
# 4. Registration
# ==================================================

echo ""
echo "4. Running registration tests..."

test_api "Valid user registration" 201 POST \
    "/api/auth/register" \
    "{\"name\":\"$TEST_NAME\",\"email\":\"$TEST_EMAIL\",\"password\":\"$TEST_PASSWORD\"}"

REGISTER_STATUS="$LAST_STATUS"

test_api "Duplicate email registration" 409 POST \
    "/api/auth/register" \
    "{\"name\":\"$TEST_NAME\",\"email\":\"$TEST_EMAIL\",\"password\":\"$TEST_PASSWORD\"}"

# ==================================================
# 5. Login
# ==================================================

echo ""
echo "5. Running login tests..."

test_api "Login with incorrect password" 401 POST \
    "/api/auth/login" \
    "{\"email\":\"$TEST_EMAIL\",\"password\":\"WrongPassword@123\"}"

test_api "Login with valid credentials" 200 POST \
    "/api/auth/login" \
    "{\"email\":\"$TEST_EMAIL\",\"password\":\"$TEST_PASSWORD\"}"

# Extract JWT
if [[ "$LAST_STATUS" == "200" ]]; then

    TOKEN=$(python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
    token = data["data"]["token"]
    if isinstance(token, str) and token:
        print(token)
    else:
        sys.exit(1)
except (json.JSONDecodeError, KeyError, TypeError):
    sys.exit(1)
' <<< "$LAST_RESPONSE")

fi

if [[ -z "$TOKEN" ]]; then
    echo ""
    echo "ERROR: JWT extraction failed."
    echo "Authorization tests cannot continue."

    {
        echo "JWT EXTRACTION FAILED"
        echo "Authorization tests skipped."
    } >> "$REPORT"

    ((FAIL++))
    exit 1
fi

echo "JWT obtained successfully."

# ==================================================
# 6. Protected user routes
# ==================================================

echo ""
echo "6. Running authentication and authorization tests..."

test_api "Profile without token" 401 GET \
    "/api/users/profile"

test_api "Profile with invalid token" 401 GET \
    "/api/users/profile" "" "invalid.token.value"

test_api "Profile with valid token" 200 GET \
    "/api/users/profile" "" "$TOKEN"

test_api "Admin list with USER token" 403 GET \
    "/api/users/admin/users" "" "$TOKEN"

test_api "Admin details with USER token" 403 GET \
    "/api/users/admin/users/1" "" "$TOKEN"

# ==================================================
# 7. Profile updates
# ==================================================

echo ""
echo "7. Running profile update tests..."

test_api "Profile update without token" 401 PATCH \
    "/api/users/profile" \
    '{"name":"Updated User"}'

test_api "Profile update with valid token" 200 PATCH \
    "/api/users/profile" \
    '{"name":"Updated API Test User"}' "$TOKEN"

test_api "Profile update with empty body" 400 PATCH \
    "/api/users/profile" '{}' "$TOKEN"

# ==================================================
# 8. Account deletion
# ==================================================

echo ""
echo "8. Running account deletion tests..."

test_api "Account deletion without token" 401 DELETE \
    "/api/users/account"

test_api "Delete test account" 200 DELETE \
    "/api/users/account" "" "$TOKEN"

test_api "Access profile after deletion" 401 GET \
    "/api/users/profile" "" "$TOKEN"

# ==================================================
# 9. Final report
# ==================================================

{
    echo ""
    echo "=================================================="
    echo "FINAL TEST SUMMARY"
    echo "=================================================="
    echo "Total tests : $TOTAL"
    echo "Passed      : $PASS"
    echo "Failed      : $FAIL"
    echo "=================================================="
    echo "Completed: $(date)"
} >> "$REPORT"

echo ""
echo "=================================================="
echo "TEST EXECUTION COMPLETED"
echo "=================================================="
echo "Total tests : $TOTAL"
echo "Passed      : $PASS"
echo "Failed      : $FAIL"
echo ""
echo "Report saved to:"
echo "$REPORT"
echo ""

if [[ "$FAIL" -gt 0 ]]; then
    echo "Some tests failed. Inspect the report."
    exit 1
else
    echo "All HTTP status expectations passed!"
    exit 0
fi
