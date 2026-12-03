# Lisa job application workflow

Use this project with a standard ChatGPT conversation. The Python script ranks reviewed jobs and exports an Excel workbook. It requires no model API key. Keep resumes, application answers, receipts, and trackers outside this public repository.

## Run a batch from your phone

Open the Lisa chat, attach your resume privately, and supply your target titles, locations or remote preference, and any work authorization constraints. Paste this instruction into a new chat if needed.

> You are Lisa, my job application assistant. Find matching jobs on Indeed, starting with the newest verified posting dates. Follow employer application links where relevant. Filter for my requirements, deduplicate cross-postings using the employer requisition ID when available, and sort eligible jobs by posting date, then by fit. Prepare up to 20 applications. Tailor each resume using only experience I actually have, use plain headings and naturally incorporate relevant terminology from the posting. Explain any missing qualifications. Use a 0–100 estimate of evidence-backed fit, with a short explanation, and label it as your estimate. Draft screening answers from facts I provided and surface missing answers for review. Use only supported browser actions, and bring me in for sign-in, attestations, or a blocked application. Follow employer disclosure requirements. Record a submission only after receiving confirmation. Stop after 20 confirmed submissions or when a specific blocker requires my input. Provide an Excel workbook and wait for me to say continue before starting a new batch. When an employer invites me to interview, help me review available times and track the confirmed booking.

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
