# Mulesoft Validator

Lightweight Python tool and API to detect and validate MuleSoft project artifacts (packaged ZIPs, Maven projects, and Mule XML flows).

This repository contains a small detection engine and an HTTP wrapper that makes it easy to run validations programmatically or from CI.

## Table of contents

- [Features](#features)
- [Repository layout](#repository-layout)
- [Requirements](#requirements)
- [Installation](#installation)
- [Run the API](#run-the-api)
- [API example](#api-example)
- [Testing](#testing)
- [Development notes](#development-notes)
- [Contributing](#contributing)
- [License](#license)


## Features

- Detects MuleSoft projects by inspecting project structure, `pom.xml`, `mule-artifact.json`, Mule XML namespaces and DataWeave files.
- Secure ZIP validation to prevent ZIP slip and nested archives.
- Small FastAPI wrapper (`app.py`) to expose the detection functionality over HTTP.


## Repository layout

- `app.py` — FastAPI application and endpoint that accepts ZIP uploads and runs detection
- `mulesoft_validator_api.py` — example/sample API from an earlier iteration (kept for reference)
- `detector.py` — core detection and heuristics (unit-tested)
- `zip_utils.py` — ZIP validation helpers and custom `ZipValidationError`
- `config.py` — configuration constants (overridable by environment variables)
- `requirements.txt` — minimal runtime dependencies
- `tests/` — unit tests (contains `tests/test_detector.py`)


## Requirements

- Python 3.8+ (project has been run with 3.12 in development)
- See `requirements.txt` for runtime packages. Primary dependencies:
	- fastapi
	- uvicorn[standard]


## Installation

1. Create and activate a virtual environment (PowerShell):

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```


## Run the API

Start the FastAPI app with Uvicorn (default host 127.0.0.1:8000):

```powershell
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

Open `http://127.0.0.1:8000/docs` to explore the API with the automatic Swagger UI.


## API example

Endpoint: POST `/api/detect/mulesoft`

This endpoint accepts a single ZIP file upload. Example (PowerShell):

```powershell
$file = Get-Item path\\to\\project.zip
Invoke-RestMethod -Uri http://127.0.0.1:8000/api/detect/mulesoft -Method Post -InFile $file -ContentType 'application/zip'
```

Successful response contains detection details such as `isMuleSoftProject`, `confidence`, `reasons`, and `metadata`.


## Testing

Run the unit tests (project root):

```powershell
.\\.venv\\Scripts\\Activate.ps1
python -m unittest discover -v
```

Current tests are under `tests/test_detector.py` and exercise the primary detection paths.


## Development notes

- `detector.py` uses only standard library modules; the FastAPI wrapper requires `fastapi` and `uvicorn`.
- The detection functions attempt to open files; you may see ResourceWarning traces during tests because some file openings are not using context managers — consider updating `detector.py` to use `with open(...)` to ensure files are closed.
- Configuration values are read from environment variables via `config.py`. For CI, set `MAX_ZIP_SIZE_MB`, `MAX_FILE_COUNT`, and `TEMP_BASE_DIR` if needed.


## Contributing

1. Fork the repository and create a feature branch.
2. Add tests for new behavior.
3. Open a pull request describing the change.




