# Smart BioSample AI — Sprint 1 Implementation

This project implements the Sprint 1 backlog derived from the uploaded sprint document and the project epics.

## Implemented Sprint 1 scope

- **US-01** Upload CSV / Excel / DOCX files
- **US-02** OCR scan pipeline for image forms
- **US-04** Data standardization after import
- **US-05** Notification trigger for pending validations
- **US-06** Error detection on uploaded files
- **US-11** One-click approve/reject for samples

## Not included in Sprint 1

The following epics are intentionally left for later sprints because they were not selected in the provided Sprint 1 backlog:
- Duplicate/conflict detection
- Batch validation workflow
- Categorization as an advanced module
- Secure backup strategy
- Version history
- Rejection comment feedback loop beyond the basic field

## Tech stack

- Backend: FastAPI + SQLModel + SQLite
- Frontend: HTML + CSS + Vanilla JavaScript
- OCR: pytesseract with a fallback demo mode when the local Tesseract binary is not installed

## Project structure

- `backend/` API and services
- `frontend/` lightweight UI

## Run backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Run frontend

Open `frontend/index.html` in a browser.

## Notes about OCR

`pytesseract` requires the Tesseract OCR engine to be installed on the machine. If it is missing, the project still runs and returns a demo OCR payload so Sprint 1 can still be demonstrated.

## Example supported input columns

For CSV / Excel / DOCX key-value content, use these fields when possible:

- `sample_code`
- `sample_type`
- `source`
- `collection_date`
- `value`
- `unit`

## Example CSV row

```csv
sample_code,sample_type,source,collection_date,value,unit
S-001,Blood,Clinic A,2025-04-08,12.5,mg
```

## Minimal acceptance mapping to sprint backlog

- Upload endpoint: `POST /upload/`
- List samples: `GET /samples/`
- Status validation: `PATCH /samples/{id}/status`
- Notification logging: `notification.log`

## Suggested next sprint extensions

- Duplicate and conflict detection during import
- Batch processing for large files
- Categories by type, source, and date
- Version history and audit trail
- Authentication and role-based access
