# API Key Authentication

A FastAPI-based API key authentication system using Python, SQLite, and environment variables. This project demonstrates secure API key validation, constant-time comparison, SHA-256 hashing, protected API endpoints, multiple-user authentication, and per-user request tracking.

## Project Overview

This project implements header-based API authentication using the `x-api-key` HTTP request header.

Two users are registered using API keys configured in environment variables. Incoming API keys are validated, hashed using SHA-256, matched against stored database hashes, and tracked using a per-user request counter.

### Authentication Behavior

| Scenario | HTTP Status | Description |
|---|---:|---|
| Missing API key | 401 | API key is required |
| Invalid API key | 403 | API key is incorrect |
| Valid API key | 200 | Authentication successful |
| Public health check | 200 | No API key required |

## Features

- API key authentication using the `x-api-key` header.
- FastAPI dependency-based authentication.
- Constant-time API key comparison using `secrets.compare_digest()`.
- UTF-8 byte comparison to safely handle non-ASCII input during API key validation.
- HTTP 401 response for missing API keys.
- HTTP 403 response for invalid API keys.
- SHA-256 hashing before database storage and lookup.
- SQLite database with two registered users.
- Per-user authenticated request counter.
- Public `/health` endpoint.
- Protected `/chat` endpoint.
- Protected `/chat/profile` endpoint.
- Pydantic request and response models.
- Environment-based secret management using `python-dotenv`.
- Automated tests using pytest and FastAPI TestClient.
- Specific pytest warning filter for the known Starlette/AnyIO deprecation warning.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.14 | Programming language |
| FastAPI | REST API framework |
| Uvicorn | ASGI application server |
| SQLite | User and API key hash storage |
| Pydantic | Request and response validation |
| python-dotenv | Environment configuration |
| pytest | Automated testing |
| HTTPX | API test client |
| hashlib | SHA-256 API key hashing |
| secrets | Constant-time API key comparison |

## Project Structure

```text
API Key Authentication/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── auth.py
│   ├── database.py
│   └── models.py
│
├── data/
│   └── api_keys.db
│
├── screenshots/
│   ├── 01_swagger_documentation.png
│   ├── 02_health_check_200.png
│   ├── 03_missing_key_401.png
│   ├── 04_invalid_key_403.png
│   ├── 05_valid_key_200.png
│   ├── 06_request_counter.png
│   └── 07_pytest_results.png
│
├── tests/
│   ├── __init__.py
│   └── test_auth.py
│
├── .env
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

**Note:** The actual `.env` file and SQLite database are excluded from Git using `.gitignore`. They are created locally when configuring and running the project.

## Installation and Setup

### 1. Clone the repository

```powershell
git clone https://github.com/kalyanasundar66/Week5_Day4_SecondHalf-Task-1-API-Key-Authentication.git

cd Week5_Day4_SecondHalf-Task-1-API-Key-Authentication
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root.

```dotenv
API_KEY_USER_1=replace-with-a-strong-random-key
API_KEY_USER_2=replace-with-another-strong-random-key

DATABASE_PATH=data/api_keys.db
```

The application uses two development users:

| Username | Environment Variable |
|---|---|
| arun | API_KEY_USER_1 |
| kumar | API_KEY_USER_2 |

Generate strong random API keys locally:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32)); print(secrets.token_urlsafe(32))"
```

Copy the generated values into your local `.env` file.

**Security:** Never commit `.env` or expose actual API keys in screenshots, source code, logs, or public repositories.

The `.env.example` file contains placeholder configuration values.

## Database Design

SQLite stores registered users and their hashed API keys.

### Users Table

| Column | Data Type | Description |
|---|---|---|
| id | INTEGER | Primary key |
| username | TEXT | Unique username |
| api_key_hash | TEXT | SHA-256 API key hash |
| request_count | INTEGER | Authenticated request count |

### Database Operations

- `initialize_database()` creates the users table.
- `find_user_by_key_hash()` looks up registered users using the API key hash.
- `increment_request_count()` increments authenticated requests.
- `get_request_count()` retrieves a user's request count.

Original API keys are not stored in SQLite.

## Authentication Implementation

The `verify_api_key` dependency performs these operations:

1. Reads the `x-api-key` HTTP header.
2. Returns HTTP 401 if the key is missing.
3. Loads configured API keys from environment variables.
4. Encodes incoming and configured keys as UTF-8 bytes.
5. Uses `secrets.compare_digest()` for constant-time comparison.
6. Returns HTTP 403 if the key is invalid.
7. Generates a SHA-256 hash of a valid key.
8. Looks up the corresponding user in SQLite.
9. Increments the user's request counter.
10. Returns authenticated user information.

### Authentication Flow

```text
              Client Request
                   |
                   v
            Read x-api-key Header
                   |
                   v
           Is API Key Present?
               /         \
             No           Yes
             |             |
             v             v
          HTTP 401    Compare with
                      Configured Keys
                          |
                          v
                     Is Key Valid?
                      /       \
                    No         Yes
                    |           |
                    v           v
                 HTTP 403   Generate SHA-256
                               Hash
                                |
                                v
                          Lookup User in
                             SQLite
                                |
                                v
                        Increment Request
                             Counter
                                |
                                v
                       Return Authenticated
                             Response
                                |
                                v
                             HTTP 200
```

## API Endpoints

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| GET | `/health` | Public | Application health check |
| POST | `/chat` | Required | Authenticated chat request |
| GET | `/chat/profile` | Required | Authenticated user profile and request count |

## Running the Application

Start the FastAPI server:

```powershell
uvicorn app.main:app --reload
```

Application URL:

```text
http://127.0.0.1:8000
```

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

ReDoc documentation:

```text
http://127.0.0.1:8000/redoc
```

## API Testing

### 1. Public Health Check

Request:

```http
GET /health
```

Expected response:

```json
{
  "status": "healthy"
}
```

HTTP Status: `200 OK`

No API key is required.

### 2. Missing API Key

Request:

```http
POST /chat
Content-Type: application/json
```

Request body:

```json
{
  "message": "Hello, API authentication!"
}
```

Expected response:

```json
{
  "detail": "API key is missing"
}
```

HTTP Status: `401 Unauthorized`

### 3. Invalid API Key

Request header:

```http
x-api-key: wrong-api-key
```

Expected response:

```json
{
  "detail": "Invalid API key"
}
```

HTTP Status: `403 Forbidden`

### 4. Valid API Key

Request header:

```http
x-api-key: YOUR_VALID_API_KEY
```

Request body:

```json
{
  "message": "Hello, API authentication!"
}
```

Example response for User 1:

```json
{
  "username": "arun",
  "message": "Hello, API authentication!",
  "response": "Hello arun, your API key authentication was successful!"
}
```

HTTP Status: `200 OK`

### 5. User Profile and Request Counter

Request:

```http
GET /chat/profile
x-api-key: YOUR_VALID_API_KEY
```

Example response:

```json
{
  "username": "arun",
  "request_count": 2
}
```

The request counter increases after each successfully authenticated request to a protected endpoint.

### 6. Non-ASCII API Key Handling

The authentication comparison encodes both values as UTF-8 bytes before calling `secrets.compare_digest()`.

This avoids the `TypeError` that can occur when comparing non-ASCII Python strings directly.

The regression test verifies that an invalid non-ASCII API key is rejected with HTTP `403 Forbidden`.

## Automated Testing

Run the complete test suite:

```powershell
python -m pytest -v
```

Run test discovery:

```powershell
python -m pytest --collect-only -v
```

### Test Cases

| Test | Expected Result |
|---|---|
| `test_health_is_public` | HTTP 200 |
| `test_missing_api_key_returns_401` | HTTP 401 |
| `test_invalid_api_key_returns_403` | HTTP 403 |
| `test_valid_api_key_returns_200` | HTTP 200 |
| `test_second_user_authentication` | HTTP 200 |
| `test_request_counter_increments` | Counter increases by one |
| `test_non_ascii_api_key_returns_403` | HTTP 403 |

### Verified Test Results

Latest test execution:

```text
tests/test_auth.py::test_health_is_public PASSED
tests/test_auth.py::test_missing_api_key_returns_401 PASSED
tests/test_auth.py::test_invalid_api_key_returns_403 PASSED
tests/test_auth.py::test_valid_api_key_returns_200 PASSED
tests/test_auth.py::test_second_user_authentication PASSED
tests/test_auth.py::test_request_counter_increments PASSED
tests/test_auth.py::test_non_ascii_api_key_returns_403 PASSED

======================== 7 passed in 1.73s ========================
```

**Final verified result: 7 passed, 0 failed.**

### Pytest Warning Configuration

The project includes `pytest.ini`:

```ini
[pytest]
filterwarnings =
    ignore:The anyio.abc.BlockingPortal alias is deprecated, use anyio.from_thread.BlockingPortal instead.:DeprecationWarning:starlette.testclient
```

This filters the specific Starlette TestClient deprecation warning. It does not upgrade or change the underlying dependencies and does not suppress unrelated warnings.

## Screenshots

The `screenshots/` directory contains evidence of the following:

1. Swagger API documentation.
2. Public health check returning HTTP 200.
3. Missing API key returning HTTP 401.
4. Invalid API key returning HTTP 403.
5. Valid API key returning HTTP 200.
6. Per-user request counter verification.
7. Automated pytest results showing seven passing tests.

Sensitive API key values should remain completely redacted in all published screenshots.

## Security Considerations

- Store API keys in environment variables.
- Never commit `.env` files or plaintext API keys.
- Store API key hashes instead of original API keys.
- Use `secrets.compare_digest()` for constant-time comparison.
- Encode comparison values consistently as UTF-8 bytes.
- Use HTTPS when deploying outside localhost.
- Generate strong, random API keys.
- Rotate exposed or compromised keys.
- Implement API key revocation and expiration for production.
- Consider rate limiting and authentication audit logging.
- Protect database files and backups.

**Production note:** SHA-256 is used here to demonstrate hashed API key storage. A production implementation can use keyed HMAC-SHA-256, securely managed server-side secrets, key identifiers, and rotation support.

## Learning Outcomes

Through this project, the following concepts were implemented and tested:

- API key authentication.
- FastAPI dependency injection.
- HTTP authentication and authorization status codes.
- Constant-time comparison.
- UTF-8 byte encoding.
- SHA-256 hashing.
- Environment-based secret management.
- SQLite database operations.
- Multiple-user authentication.
- Per-user request tracking.
- Automated testing with FastAPI TestClient and pytest.
- Regression testing for non-ASCII input.
- Pytest warning configuration.

## Future Improvements

- API key expiration.
- API key rotation and revocation.
- User registration and management.
- Per-user rate limiting.
- Authentication audit logging.
- Role-based access control.
- Docker deployment.
- Production database integration.

## Author

**Kalyana Sundar**

GitHub: [@kalyanasundar66](https://github.com/kalyanasundar66)

## License

This project is intended for educational and learning purposes.