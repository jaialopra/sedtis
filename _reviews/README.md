# Review Workspace

This directory is the **only writable location** for an independent reviewing AI. The reviewer must
not modify anything outside `_reviews/`.

## Structure

```text
_reviews/
├── README.md
├── TEMPLATE/
│   ├── request.md
│   ├── findings.md
│   ├── coverage.md
│   └── questions.md
└── <reviewer>/
    └── <YYYY-MM-DD>_<module>/
        ├── request.md
        ├── findings.md
        ├── coverage.md
        └── questions.md
```

- `<reviewer>` is a short slug: `claude`, `chatgpt`, `qwen`, etc.
- `<module>` is the module ID or artifact slug: `ACP`, `TNA`, `architecture`.
- If a run directory exists, append `_02`, `_03`; never overwrite prior findings.
- The reviewer writes findings only. The author triages and edits the specification.

## How to start a review

1. Copy `TEMPLATE/request.md` to `_reviews/<reviewer>/<YYYY-MM-DD>_<module>/request.md`.
2. Fill in the module, artifact path, commit/hash, scope, and specific questions.
3. Give the reviewer `REVIEW_INSTRUCTIONS.md` and the request file.
4. The reviewer writes `findings.md`, `coverage.md`, and `questions.md` in that run directory.
5. The author triages findings and records the resolution; a re-review uses a new run directory.

## Read-only rule

The reviewer must not edit, format, rename, move, or delete anything outside its run directory. See
`REVIEW_INSTRUCTIONS.md` §2 for the exact allowed and forbidden operations.

## Evidence

Each run should record the reviewer model/version, date, artifact hash, commit, scope, commands run,
sources checked, and the gate. This is the audit trail for the review.
