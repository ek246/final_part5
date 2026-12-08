# 📎 Quick Links

https://hub.docker.com/repository/docker/edocidss22/final_part4/general
## Run the application locally

From the project folder containing `main.py` and `docker-compose.yml`, run:

```bash
source venv/bin/activate
docker compose up -d db
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/fastapi_db"
export JWT_SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python -m app.database_init
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Keep the terminal open. Open the [login page](http://127.0.0.1:8000/login). If you need an account, [register](http://127.0.0.1:8000/register) first. After logging in, select **Calculation history** to browse or view saved calculations. Select **Modify calculation history** to add, edit, or delete them.
## Testing
Run Docker and open Bash in the project folder that has 'main' and 'docker-compose.yml'.
## Setting up for the first time
Create the virtual environment, activate it, install dependencies, and install Chromium for Playwright.
```bash
python3.12 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install --with-deps chromium
```
Start PostgreSQL. Once it is started, make the integration test database and initialize the application tables used by the browser tests.
```bash
docker compose up -d db
docker compose exec db createdb -U postgres fastapi_test_db
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/fastapi_db"
python -m app.database_init
```

### Run the full test suite

```bash
source venv/bin/activate
docker compose up -d db
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/fastapi_db"
export TEST_DATABASE_URL="postgresql://postgres:postgres@localhost:5432/fastapi_test_db"
python -m pytest
```

### Run only the Playwright tests

After setting the database URLs above, run:

```bash
python -m pytest tests/e2e/ -v
```

The Playwright fixture starts and stops FastAPI on port `8000` and supplies a test JWT signing key. If you started Uvicorn manually on port `8000`, stop it before running the Playwright tests.

## Documentation

documentation folder containing screenshots is included. It contains:

- Collection of screenshots of successful GitHub Actions, Playwright E2E Tests and Frontend application tests:
[Collection of required screenshots](documentation/Module_14_screenshots.docx)
