
# API Key Authentication

A secure API key authentication system built using **FastAPI, Python, and SQLite**. This project demonstrates API key validation, constant-time comparison, SHA-256 hashing, protected API routes, user registration, and per-user request counting.

## Project Overview

This project implements header-based API authentication using the `x-api-key` request header.

Two users are registered using API keys configured in environment variables. The application validates incoming API keys, hashes them using SHA-256, looks up the corresponding user in SQLite, and tracks authenticated requests.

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
- Secure constant-time key comparison using `secrets.compare_digest()`.
- HTTP 401 response for missing keys.
- HTTP 403 response for invalid keys.
- SHA-256 hashing before database storage and lookup.
- SQLite database with two registered users.
- Per-user authenticated request counter.
- Public `/health` endpoint.
- Protected `/chat` endpoint.
- Protected `/chat/profile` endpoint.
- Pydantic request and response models.
- Automated tests using pytest and FastAPI TestClient.
- Environment variable management using python-dotenv.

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
| secrets | Constant-time key comparison |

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
├── requirements.txt
└── README.md
```

**Note:** The SQLite database and actual `.env` file are excluded from Git.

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
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root.

```env
API_KEY_USER_1=replace-with-user-one-secret
API_KEY_USER_2=replace-with-user-two-secret

DATABASE_PATH=data/api_keys.db
```

The project uses two development users:

| Username | Environment Variable |
|---|---|
| arun | API_KEY_USER_1 |
| kumar | API_KEY_USER_2 |

Use strong, randomly generated API keys. Never commit `.env` to GitHub.

The `.env.example` file provides placeholder values for configuration.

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
- `find_user_by_key_hash()` looks up registered users.
- `increment_request_count()` increments authenticated requests.
- `get_request_count()` retrieves a user's request count.

Original API keys are not stored in SQLite.

## Authentication Implementation

The `verify_api_key` dependency performs the following operations:

1. Reads the `x-api-key` HTTP header.
2. Returns HTTP 401 if the key is missing.
3. Loads configured API keys from `.env`.
4. Uses `secrets.compare_digest()` to compare the incoming key against configured keys.
5. Returns HTTP 403 if the key is invalid.
6. Generates a SHA-256 hash of a valid key.
7. Looks up the corresponding user in SQLite.
8. Increments the user's request counter.
9. Returns the authenticated user information.

### Authentication Flow

```text
Client Request
      |
      v
Read x-api-key Header
      |
      v
Is API Key Present?
      |
   No |-----> HTTP 401
      |
     Yes
      |
      v
Compare with .env Keys
      |
      v
Is API Key Valid?
      |
   No |-----> HTTP 403
      |
     Yes
      |
      v
Generate SHA-256 Hash
      |
      v
Lookup User in SQLite
      |
      v
Increment Request Counter
      |
      v
Return Authenticated Response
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

Expected response:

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

## Automated Testing

Run all tests:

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
| Public health check | HTTP 200 |
| Missing API key | HTTP 401 |
| Invalid API key | HTTP 403 |
| Valid API key for User 1 | HTTP 200 |
| Valid API key for User 2 | HTTP 200 |
| Request counter increments | Counter increases by one |

### Verified Test Results

**6 tests passed, 1 warning.**

The warning is a dependency deprecation warning and did not affect test execution.

See the `screenshots/07_pytest_results.png` evidence file for the test output.

## Screenshots

The `screenshots/` directory contains evidence of:

1. Swagger API documentation.
2. Public health check returning HTTP 200.
3. Missing API key returning HTTP 401.
4. Invalid API key returning HTTP 403.
5. Valid API key returning HTTP 200.
6. Per-user request counter verification.
7. Automated pytest results.

## Security Considerations

- Keep API keys in environment variables.
- Never commit `.env` files or original API keys.
- Store API key hashes instead of plaintext API keys.
- Use `secrets.compare_digest()` for constant-time comparison.
- Use HTTPS when deploying outside localhost.
- Use strong, randomly generated API keys.
- Implement API key rotation and revocation for production.
- Consider rate limiting and access auditing.
- Protect database files and backups.

**Production note:** SHA-256 is used here to demonstrate hashed API key storage. A production system may use keyed HMAC-SHA-256, with a securely stored server-side secret, together with key identifiers and rotation support.

## Learning Outcomes

Through this project, the following concepts were implemented and tested:

- API key authentication.
- FastAPI dependency injection.
- HTTP authentication and authorization status codes.
- Constant-time comparison.
- SHA-256 hashing.
- Environment-based secret management.
- SQLite database operations.
- Multiple user authentication.
- Per-user request tracking.
- FastAPI TestClient and pytest.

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
