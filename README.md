# Tross LinkedIn API

<p align="center">

**A reverse-engineered, asynchronous LinkedIn profile API built with FastAPI**

[![Python](https://img.shields.io/badge/Python-3.x-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Async-009688.svg)](https://fastapi.tiangolo.com/)
[![Pydantic](https://img.shields.io/badge/Pydantic-Validated-E92063.svg)](https://docs.pydantic.dev/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://www.docker.com/)
[![API](https://img.shields.io/badge/API-REST-orange.svg)](#api)

</p>

---

## Overview

**Tross LinkedIn API** is an asynchronous backend service that accepts a LinkedIn profile URL and transforms LinkedIn's internal Voyager profile response into a clean, structured API response.

The project was built to explore a real-world backend engineering problem:

> **How can an application consume a complex, undocumented upstream API and expose a clean, predictable interface to its own clients?**

The service handles the complete request flow:

```text
LinkedIn Profile URL
        │
        ▼
   URL Validation
        │
        ▼
 Vanity Name Extraction
        │
        ▼
 Voyager API Request
        │
        ▼
 Authenticated Session
        │
        ▼
 Dash API Response
        │
        ▼
 Response Parsing
        │
        ▼
 Pydantic Validation
        │
        ▼
 Structured JSON API
```

The result is a lightweight service that demonstrates practical backend concepts including asynchronous I/O, HTTP clients, authentication state, CSRF handling, API integration, validation, error handling, configuration management, and containerization.

---

## Why This Project?

Modern backend systems rarely exist in isolation.

Applications frequently need to consume external services whose:

* response structures are complex
* APIs may not be officially documented
* authentication depends on session state
* failures need to be handled explicitly
* data must be normalized before being exposed to clients

This project focuses on those engineering challenges.

Rather than simply returning a raw upstream response, Tross LinkedIn API introduces an application-level contract between the external service and the API consumer.

```text
External System
      │
      │ Complex / unstable response
      ▼
┌───────────────────────┐
│  Integration Layer    │
│                       │
│ • Authentication      │
│ • Request construction│
│ • Error handling      │
│ • Response parsing    │
└───────────┬───────────┘
            │
            │ Normalized data
            ▼
┌───────────────────────┐
│   Application Schema   │
│       Pydantic         │
└───────────┬───────────┘
            │
            ▼
       API Consumer
```

This separation makes the API easier to consume and gives the application control over the data contract.

---

# Features

## ⚡ Asynchronous API

Built with **FastAPI** and asynchronous Python.

The upstream LinkedIn request is performed using an asynchronous HTTP session, allowing the API to perform I/O without blocking the server execution flow.

---

## 🔎 LinkedIn Profile URL Parsing

The API accepts a normal LinkedIn profile URL:

```text
https://www.linkedin.com/in/example/
```

and extracts the profile's vanity identifier:

```text
example
```

That identifier is then used to construct the upstream profile request.

Invalid LinkedIn profile URLs are rejected with a clear HTTP error.

---

## 🌐 Voyager API Integration

The service communicates directly with LinkedIn's internal Voyager Dash profile endpoint.

The integration layer is responsible for:

* constructing the Voyager request
* providing required headers
* generating the CSRF token
* supplying authenticated session cookies
* making the request asynchronously
* handling redirects
* handling non-success responses
* parsing the returned JSON

This is deliberately isolated from the FastAPI route.

---

## 🔐 Session-Based Authentication

The project uses authenticated LinkedIn session cookies supplied through environment variables.

Sensitive credentials are intentionally kept outside the source code.

Supported configuration includes:

```text
LINKEDIN_LI_AT
LINKEDIN_JSESSIONID
LINKEDIN_BCOOKIE
LINKEDIN_BSCOOKIE
```

This keeps authentication configuration separate from application logic.

---

## 🛡️ CSRF Token Handling

The service derives the CSRF token from the configured `JSESSIONID` value before making the Voyager request.

This demonstrates handling authentication mechanisms that involve both session state and request-level security tokens.

---

## 🧩 Structured Response Model

Instead of returning LinkedIn's internal response format directly, the API exposes a normalized `ProfileResponse` model.

Current schema:

```json
{
  "name": "Example User",
  "headline": "Software Engineer",
  "location": "Bengaluru, India",
  "about": "Backend engineer interested in scalable systems.",
  "experience": [],
  "education": [],
  "skills": [],
  "certifications": [],
  "languages": []
}
```

The schema is designed to provide a stable contract for clients even though the upstream response is considerably more complex.

---

## ✅ Pydantic Validation

The API uses Pydantic to explicitly define its response contract.

Current model:

```python
class ProfileResponse(BaseModel):
    name: str
    headline: Optional[str] = None
    location: Optional[str] = None
    about: Optional[str] = None
    experience: List[dict] = []
    education: List[dict] = []
    skills: List[str] = []
    certifications: List[dict] = []
    languages: List[str] = []
```

This provides type validation and makes the expected API response explicit.

---

## 🚨 Explicit Error Handling

The service handles multiple failure scenarios.

### Invalid LinkedIn URL

```text
400 Bad Request
```

Returned when the provided URL cannot be interpreted as a LinkedIn profile URL.

### Authentication Redirect

```text
401 Unauthorized
```

If LinkedIn redirects the request toward login, the API reports that the configured session is no longer valid.

### Upstream Errors

Non-successful responses from the upstream Voyager endpoint are surfaced as HTTP errors rather than silently returning invalid data.

---

## 🐳 Docker Ready

The repository includes a Dockerfile so the service can be run consistently across environments.

Example:

```bash
docker build -t tross-linkedin-api .
```

Then:

```bash
docker run --env-file .env -p 8000:8000 tross-linkedin-api
```

---

# Architecture

The project follows a lightweight separation of responsibilities.

```text
                         ┌─────────────────┐
                         │      Client     │
                         └────────┬────────┘
                                  │
                                  │ GET /api/profile
                                  ▼
                         ┌─────────────────┐
                         │    FastAPI      │
                         │   API Layer     │
                         └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │ LinkedIn Service│
                         │ / Scraper Layer │
                         └────────┬────────┘
                                  │
                    ┌─────────────┼─────────────┐
                    │             │             │
                    ▼             ▼             ▼
               URL Parsing   Authentication   Headers
                    │             │             │
                    └─────────────┼─────────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │ Voyager API     │
                         └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │ JSON Response   │
                         └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │ Response Parser │
                         └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │    Pydantic     │
                         │     Schema      │
                         └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │ Structured JSON │
                         └─────────────────┘
```

---

# Project Structure

```text
tross-linkedin-api/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── main.py
│   ├── schemas.py
│   └── scraper.py
│
├── .gitignore
├── Dockerfile
├── README.md
└── requirements.txt
```

### `app/main.py`

Application entry point.

Responsibilities:

* initialize FastAPI
* expose the `/api/profile` endpoint
* define the response model
* delegate LinkedIn retrieval to the integration layer

---

### `app/scraper.py`

Core LinkedIn integration layer.

Responsibilities:

* validate profile URLs
* extract vanity names
* construct Voyager requests
* prepare request headers
* prepare authenticated cookies
* derive the CSRF token
* perform asynchronous requests
* handle redirects
* handle upstream errors
* parse the response

---

### `app/schemas.py`

Defines the API's Pydantic response contract.

The schema currently represents:

* profile identity
* headline
* location
* about section
* experience
* education
* skills
* certifications
* languages

---

### `app/config.py`

Responsible for application configuration and environment-based credentials.

---

# Tech Stack

| Technology        | Role                                      |
| ----------------- | ----------------------------------------- |
| **Python**        | Core programming language                 |
| **FastAPI**       | Async REST API framework                  |
| **Pydantic**      | Data validation and API schemas           |
| **curl_cffi**     | Async HTTP client / browser impersonation |
| **Uvicorn**       | ASGI application server                   |
| **python-dotenv** | Environment configuration                 |
| **Docker**        | Containerization                          |

---

# API

## `GET /api/profile`

Retrieves structured information for a LinkedIn profile.

### Query Parameter

| Parameter | Type   | Required | Description          |
| --------- | ------ | -------: | -------------------- |
| `url`     | string |      Yes | LinkedIn profile URL |

---

## Request

```bash
curl "http://localhost:8000/api/profile?url=https://www.linkedin.com/in/example/"
```

---

## Response

```json
{
  "name": "Example User",
  "headline": "Software Engineer",
  "location": "Bengaluru, India",
  "about": "Software engineer focused on backend systems.",
  "experience": [],
  "education": [],
  "skills": [],
  "certifications": [],
  "languages": []
}
```

The populated fields depend on the information exposed in the upstream Voyager response and the current parser implementation.

---

# Interactive API Documentation

Because the service uses FastAPI, interactive API documentation is available automatically.

After starting the server:

### Swagger UI

```text
http://localhost:8000/docs
```

### OpenAPI Schema

```text
http://localhost:8000/openapi.json
```

Swagger UI can be used to test the endpoint directly from the browser.

---

# Getting Started

## Prerequisites

Make sure the following are installed:

* Python 3.x
* pip
* Git

Docker is optional.

---

## 1. Clone the Repository

```bash
git clone https://github.com/Alegan55/tross-linkedin-api.git
cd tross-linkedin-api
```

---

## 2. Create a Virtual Environment

### Linux / macOS

```bash
python -m venv .venv
source .venv/bin/activate
```

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Configuration

Create a `.env` file in the project root:

```env
LINKEDIN_LI_AT=your_li_at_cookie
LINKEDIN_JSESSIONID=your_jsessionid
LINKEDIN_BCOOKIE=your_bcookie
LINKEDIN_BSCOOKIE=your_bscookie
```

### Important

These values represent authenticated session information.

**Never commit real session cookies to GitHub.**

A production deployment should use a secure secret-management system.

---

# Running Locally

Start the FastAPI application:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://localhost:8000
```

Open:

```text
http://localhost:8000/docs
```

to interact with the API through Swagger UI.

---

# Running with Docker

Build the image:

```bash
docker build -t tross-linkedin-api .
```

Run the container:

```bash
docker run --env-file .env -p 8000:8000 tross-linkedin-api
```

The API will be available at:

```text
http://localhost:8000
```

---

# Request Lifecycle

A request follows the following path:

```text
1. Client sends LinkedIn URL
              │
              ▼
2. FastAPI receives request
              │
              ▼
3. Profile URL is validated
              │
              ▼
4. Vanity name is extracted
              │
              ▼
5. Voyager endpoint is constructed
              │
              ▼
6. Authentication/session data is attached
              │
              ▼
7. Async HTTP request is performed
              │
              ▼
8. Redirect/error status is checked
              │
              ▼
9. Voyager JSON is parsed
              │
              ▼
10. Profile information is normalized
              │
              ▼
11. Pydantic validates response
              │
              ▼
12. Client receives structured JSON
```

This pipeline keeps external API concerns inside the integration layer while keeping the FastAPI route intentionally small.

---

# Engineering Decisions

## Why FastAPI?

FastAPI was chosen because the service is primarily I/O-bound.

It provides:

* asynchronous endpoint support
* automatic OpenAPI documentation
* request/response validation
* type hints
* clean route definitions
* low framework overhead

---

## Why Asynchronous HTTP?

The API depends on an external network request.

The expensive portion of the request lifecycle is therefore I/O rather than CPU computation.

Using an asynchronous HTTP client allows the server to avoid blocking while waiting for the upstream response.

---

## Why `curl_cffi`?

The upstream system is browser-oriented.

`curl_cffi` provides a lower-level HTTP client with browser impersonation capabilities, allowing the request layer to more closely resemble a modern browser request.

---

## Why Pydantic?

The upstream response format should not become the API's public contract.

Pydantic allows the application to define its own schema:

```text
LinkedIn Internal Response
          ↓
     Application Parser
          ↓
   Pydantic Model
          ↓
   Stable API Contract
```

This creates a boundary between the external system and the application's consumers.

---

## Why Environment Variables?

Authentication information should never be hardcoded.

Environment variables allow the same application code to run with different configurations across:

* local development
* Docker
* CI/CD
* staging
* production

without changing the source code.

---

# Error Handling

The service deliberately handles failures at the integration boundary.

## Invalid Input

Example:

```text
/api/profile?url=https://example.com/user
```

Response:

```text
400 Bad Request
```

---

## Expired Session

If LinkedIn redirects the request to its authentication flow:

```text
401 Unauthorized
```

The client is informed that the configured session needs to be refreshed.

---

## Upstream Failure

If the Voyager endpoint returns a non-success status code, the API does not pretend that the operation succeeded.

Instead, the upstream status is converted into an HTTP error.

This makes failures easier to diagnose.

---

# Security

This application handles authenticated session cookies.

Treat these values as sensitive:

```text
LINKEDIN_LI_AT
LINKEDIN_JSESSIONID
LINKEDIN_BCOOKIE
LINKEDIN_BSCOOKIE
```

### Security practices

* Keep credentials in environment variables.
* Never commit `.env`.
* Never print session cookies in logs.
* Never expose authentication headers in screenshots.
* Rotate compromised credentials immediately.
* Use a dedicated secrets manager in production.

---

# Responsible Use

This project interacts with LinkedIn's internal web infrastructure and authenticated session state.

It should be used responsibly and only where the user has appropriate authorization.

Users are responsible for complying with:

* applicable laws
* privacy requirements
* LinkedIn's terms and policies
* organizational security policies
* restrictions applicable to collected data

Do not use this project to collect, expose, or distribute personal information without appropriate authorization.

---

# Limitations

This project intentionally works with an **internal Voyager endpoint**, rather than a stable public LinkedIn API.

That introduces several limitations.

### Internal API Changes

LinkedIn may change internal endpoints, parameters, headers, or response structures without notice.

### Session Expiration

Authenticated session cookies can expire or become invalid.

### Upstream Availability

The service depends on the availability and behavior of LinkedIn's upstream infrastructure.

### Parser Maintenance

Changes to the upstream JSON structure may require updates to the parser.

These limitations are inherent to integrating with an undocumented internal API.

---

# Current Data Model

The application-level response model currently supports:

```text
Profile
├── name
├── headline
├── location
├── about
├── experience[]
├── education[]
├── skills[]
├── certifications[]
└── languages[]
```

The current parser extracts the core profile identity and summary information from the Voyager response.

The remaining collections are represented in the schema so that the API contract can evolve without changing its overall response shape.

---

# Future Engineering Roadmap

The project can be extended toward a more production-oriented architecture.

## Data Extraction

* [ ] Parse experience entities
* [ ] Parse education entities
* [ ] Extract skills
* [ ] Extract certifications
* [ ] Extract languages
* [ ] Add richer profile metadata

## Reliability

* [ ] Add configurable request timeouts
* [ ] Add controlled retry policies
* [ ] Add structured error types
* [ ] Add upstream response validation
* [ ] Add graceful handling for schema changes

## Testing

* [ ] Unit tests for URL parsing
* [ ] Unit tests for CSRF token generation
* [ ] Parser tests using mocked Voyager responses
* [ ] API endpoint tests
* [ ] Error-path tests
* [ ] Integration test suite

## Observability

* [ ] Structured logging
* [ ] Request correlation IDs
* [ ] Metrics
* [ ] Health checks
* [ ] Readiness checks
* [ ] Latency monitoring

## Performance

* [ ] Response caching
* [ ] Connection reuse
* [ ] Rate limiting
* [ ] Configurable concurrency
* [ ] Upstream request optimization

## DevOps

* [ ] GitHub Actions CI
* [ ] Automated linting
* [ ] Automated testing
* [ ] Docker image validation
* [ ] Deployment pipeline

---

# Testing Strategy

A robust version of the service should use multiple testing layers.

## Unit Tests

Test isolated components such as:

```text
URL → Vanity Name
```

```text
JSESSIONID → CSRF Token
```

```text
Voyager JSON → ProfileResponse
```

These tests can run without contacting LinkedIn.

---

## Integration Tests

The FastAPI application can be tested against mocked upstream responses.

```text
Test Client
     │
     ▼
FastAPI
     │
     ▼
LinkedIn Integration Layer
     │
     ▼
Mock Voyager Response
     │
     ▼
Parser
     │
     ▼
Pydantic Model
```

Mocking the upstream service keeps the test suite deterministic and prevents tests from depending on live authenticated sessions.

---

# Production Considerations

If this service were taken from a prototype toward production, several additional components would be appropriate:

```text
                    ┌───────────────┐
                    │ Load Balancer │
                    └───────┬───────┘
                            │
                            ▼
                  ┌──────────────────┐
                  │   FastAPI App    │
                  └────────┬─────────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
              ▼            ▼            ▼
           Cache       Metrics       Logging
              │
              ▼
        Upstream Service
```

Important production concerns would include:

* secret management
* rate limiting
* caching
* observability
* failure isolation
* request timeouts
* controlled retries
* deployment health checks
* automated testing
* CI/CD

---

# What This Project Demonstrates

Although the service is intentionally small, it demonstrates several backend engineering concepts that transfer directly to larger systems.

### Backend Development

* REST API design
* asynchronous request handling
* service-layer separation
* schema-driven development

### Networking

* HTTP request construction
* headers
* cookies
* redirects
* upstream status handling
* browser-like requests

### Authentication

* session-based authentication
* CSRF token handling
* secure configuration

### Data Engineering

* parsing nested JSON
* transforming external data
* normalizing schemas
* validating structured responses

### Reliability

* explicit failure handling
* upstream dependency management
* input validation

### DevOps

* environment-based configuration
* Docker
* reproducible local execution

---

# Example Architecture Decision

One of the central design decisions is to avoid coupling the API route directly to LinkedIn's response format.

Instead of:

```text
FastAPI
   │
   └── Raw LinkedIn JSON
```

the project uses:

```text
FastAPI
   │
   ▼
Integration Layer
   │
   ▼
Parser
   │
   ▼
Pydantic Schema
   │
   ▼
API Response
```

This means the external system can change internally without necessarily forcing API consumers to understand those internal changes.

That separation is an important principle in building maintainable integrations.

---

# Development Philosophy

The project follows a simple principle:

> **Keep external-system complexity at the boundary.**

The API should expose what clients need rather than forcing them to understand how an upstream service works internally.

This leads to three clear responsibilities:

```text
API Layer
    ↓
What clients interact with

Integration Layer
    ↓
How the external service is accessed

Schema Layer
    ↓
What the application promises to return
```

This separation keeps the codebase easier to extend and reason about.

---

# Project Status

**Status: Experimental / Research Project**

The core API integration is functional.

The project is intentionally lightweight and focuses on demonstrating the engineering involved in building an asynchronous API around an authenticated, undocumented upstream service.

Future work is focused on:

* richer profile extraction
* stronger automated testing
* improved reliability
* observability
* caching
* CI/CD
* production hardening

---

# Author

## Shamik Bhattacharjee

Software Engineer focused on:

* Backend Development
* APIs
* Systems Engineering
* Data Structures & Algorithms
* Python
* C++
* Building practical software systems

---

# Acknowledgements

Built with:

* [FastAPI](https://fastapi.tiangolo.com/)
* [Pydantic](https://docs.pydantic.dev/)
* [curl_cffi](https://github.com/lexiforest/curl_cffi)
* [Uvicorn](https://www.uvicorn.org/)
* [Docker](https://www.docker.com/)

---

# License

A license should be added to the repository before distributing the project as open-source software.

---

<p align="center">

**Built with Python • FastAPI • Async I/O**

</p>
