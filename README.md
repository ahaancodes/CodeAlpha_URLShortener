# Task 1: Simple URL Shortener

Flask + SQLite backend that shortens long URLs and redirects short codes to
the original URL.

## Setup
```bash
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000/

## API Endpoints
| Method | Endpoint              | Description                          |
|--------|------------------------|--------------------------------------|
| POST   | /api/shorten           | Body: `{"url": "..."}` → returns short code/url |
| GET    | /<short_code>           | Redirects to the original URL        |
| GET    | /api/urls              | List all shortened URLs              |
| GET    | /api/stats/<short_code> | Get details/click count for a code   |

## How it satisfies the task checklist
- ✅ Backend server using Flask
- ✅ API endpoint to accept long URLs and generate a unique short code
- ✅ Stores mapping in SQLite (`urls.db`, auto-created)
- ✅ Redirect route `/<short_code>` → original URL
- ✅ Optional basic frontend included (`templates/index.html`)

## GitHub submission
Create a repo named `CodeAlpha_URLShortener` and push this folder's contents.
