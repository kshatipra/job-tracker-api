# Job tracker API

A small REST API to keep track of job applications: where you applied, when, and what happened. Built with FastAPI and SQLite.

## Run it

```
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs. FastAPI creates this page, and you can try every request there. The data is saved in `jobs.db`.

| Request | What it does |
|---|---|
| `POST /applications` | add an application |
| `GET /applications?status=interview` | list them, newest first, filter if you want |
| `GET /applications/1` | show one |
| `PATCH /applications/1` | change the status |
| `DELETE /applications/1` | delete one |
| `GET /stats` | how many are applied, interview, offer or rejected |

For example:

```
curl -X POST http://127.0.0.1:8000/applications \
  -H "Content-Type: application/json" \
  -d '{"company": "Example GmbH", "role": "Test Engineer"}'
```

## The code

- `app/main.py` has the addresses and the error codes
- `app/models.py` describes valid data. A wrong date or an unknown status is refused with code 422 before any other code runs.
- `app/database.py` has all the SQL

The SQL is written by hand, without an ORM. User input is always passed separately with `?`, so nobody can sneak SQL into a company name. There's a test that tries it.

Every test gets its own empty database: `pytest`

There is no login, so run it only on your own computer.
