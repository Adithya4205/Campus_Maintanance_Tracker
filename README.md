# Campus Maintenance Tracker

A beginner-friendly REST API built with Python, Flask, and MySQL. It follows the supplied use case:
create maintenance requests, list/filter requests, and update request status.

## Requirements

- Python 3.9 or newer
- MySQL Server running locally
- VS Code
- Postman (for testing)

## 1. Open the project

Open the `Campus_Maintenance` folder in VS Code.

## 2. Create and activate a virtual environment (Mac/Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 3. Create the MySQL database and table

Open MySQL Workbench, connect to your local MySQL server, open `schema.sql`, and execute it.
It creates the `campus_maintenance` database and `maintenance_requests` table.

## 4. Configure your MySQL credentials

Copy `.env.example` to a new file named `.env` in this folder. Edit `.env` and enter your
actual MySQL username and password. Do not share or commit `.env`.

Example for a local root account:

```text
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_actual_password
DB_NAME=campus_maintenance
```

If your MySQL root account has no password, leave `DB_PASSWORD=` empty.

## 5. Run the API

Make sure MySQL Server is running and your virtual environment is activated.

```bash
python app.py
```

The API will be available at `http://127.0.0.1:5000`.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/requests` | Create a complaint; status is automatically `open` |
| GET | `/requests` | Get all complaints |
| GET | `/requests?status=open` | Filter by `open`, `in_progress`, or `resolved` |
| PATCH | `/requests/<request_id>/status` | Update only the status |

### Create a complaint

POST `http://127.0.0.1:5000/requests`

Body (raw JSON):

```json
{
  "location": "Block B, Room 204",
  "description": "Ceiling fan is not working"
}
```

Expected status: `201 Created`.

### List all complaints

GET `http://127.0.0.1:5000/requests`

Expected status: `200 OK`.

### Filter complaints

GET `http://127.0.0.1:5000/requests?status=open`

Valid status values: `open`, `in_progress`, `resolved`. If there are no matching records,
the response is an empty JSON array `[]`.

### Update a complaint

PATCH `http://127.0.0.1:5000/requests/1/status`

Body (raw JSON):

```json
{
  "status": "in_progress"
}
```

Replace `1` with an ID that exists in your database. To complete the repair, send
`"status": "resolved"`.

## Validation and response codes

- `200`: successful GET or PATCH
- `201`: complaint created
- `400`: invalid JSON, missing/blank fields, non-text fields, overlong fields, or invalid status
- `404`: PATCH refers to a request ID that does not exist
- `500`: database operation failed (for example, MySQL is stopped or credentials are incorrect)

`location` must be text, non-blank, and at most 100 characters.
`description` must be text, non-blank, and at most 255 characters.
New requests always start with status `open`.

## Suggested Postman test sequence

1. POST the sample complaint above twice. Both should return `201` and different IDs.
2. GET `/requests`; both records should appear.
3. PATCH the first ID to `in_progress`, then to `resolved`.
4. GET `/requests?status=open`; the second request should appear, while the resolved first request should not.
5. POST a blank description; expect `400`.
6. PATCH a valid ID with `{"status":"done"}`; expect `400`.
7. PATCH a non-existent ID with `{"status":"resolved"}`; expect `404`.
8. Restart Flask and GET `/requests`; saved records should still be present.

## Project structure

```text
Campus_Maintenance/
├── app.py
├── schema.sql
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Troubleshooting

- **Can't connect to MySQL:** Start MySQL Server and check `DB_HOST`, `DB_PORT`, and credentials in `.env`.
- **Access denied:** Confirm the MySQL username/password are correct.
- **Unknown database:** Execute `schema.sql` in MySQL Workbench.
- **Module not found:** Activate `.venv` and run `python -m pip install -r requirements.txt`.
