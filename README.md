# Lisa job application workflow

Lisa runs on demand inside a standard Codex chat with a Cloud Desktop.
Codex reads [AGENTS.md](AGENTS.md) when this repository is checked out. The
Python script ranks reviewed jobs and exports Excel without a model API key.

## Run in Codex Cloud

1. Start a Codex chat with this repository selected and a Cloud environment
   with browser tools available.
2. Open the Cloud Desktop in the chat's right panel if you want to watch.
   Sign in to Indeed and Overleaf in that desktop when needed.
3. In the chat, tell Lisa how many applications to submit, the roles and
   locations to search, and which resume to use. Share private inputs in the
   chat or private workspace. Keep them out of this public repository.
4. Use the same chat to review the receipt and Excel tracker or to request
   the next batch. From your phone, reopen that chat to request work and
   review the results.

Example: “Lisa, use Cloud Desktop to apply to one recent AI role matching my
resume and preferences. Update the Excel tracker after Indeed or the employer
confirms submission.”

GitHub stores the reusable workflow and exporter. The signed-in browser
session and any user interaction are handled in Codex Cloud.

## Export the tracker

In a Python environment with `openpyxl` installed, run:

```sh
python -m pip install openpyxl
python lisa.py jobs.json --output applications.xlsx
```

Use a private JSON array. Each entry needs `company`, `title`, `source_url`, `apply_url`, `fit`, and `status`. Include `posted_date` as `YYYY-MM-DD` when verified and a stable `job_key` for cross-posted roles. Status values are `ready`, `needs review`, `submitted`, `interview scheduled`, `closed`, and `skipped`. Record `submitted_at` with a time zone and a short `confirmation` reference when you receive a receipt. Add `interview_at` with a time zone when an interview is scheduled. `location` and `notes` are optional.

```json
[
  {
    "job_key": "example-employer:R001",
    "company": "Example Employer",
    "title": "Software Engineer",
    "location": "Remote",
    "posted_date": "2026-12-02",
    "source_url": "https://example.com/listing/R001",
    "apply_url": "https://example.com/careers/R001",
    "fit": 85,
    "status": "ready",
    "notes": "Evidence supports the core requirements."
  }
]
```

The workbook includes confirmed submissions, the next 20 ready jobs, and the full job list. The score measures fit against the public posting. Employer screening decisions and interview invitations are controlled by employers.
