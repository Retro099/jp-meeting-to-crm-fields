# Changelog

## [1.1.0] - 2026-12-07

### Changed
- **Prompts (`crm_extractor/prompts.py`):** Added `(同)` → `合同会社` normalization, reinforced `前株/後株` placement, tightened `次アクション` modifier retention without inventing extra verbs, preserved `中` / `の` while stripping trailing `まで`/`までに` on `期限`, and updated `リスク` to extract all risks as comma-separated noun phrases.
- **Post-processing (`crm_extractor/extractor.py`):** Added deterministic, note-grounded `postprocess_fields()` to preserve company legal-form placement (`前株/後株`), strip trailing `まで`/`までに` on `期限`, and restore dropped trailing `中` when `<deadline>中` appears in the note.
- **Security (`crm_extractor/security.py`):** Stripped invisible characters inside `spotlight_note()`, added case-sensitive `ALL_CAPS_UNDERSCORE` and bare domain-path detection in `is_instruction_like()`, normalized `(同)` → `合同会社` in provenance matching, allowed English-to-Japanese deadline translation equivalence in `check_provenance()`, expanded `_NOTE_ONLY_PATTERNS` for `『...』`/field-assignment injections (`H001`), and stripped comma-merged injected segments in `drop_values_from_injected_lines()`.

## [Unreleased]

### Added
- Docs (2026-11-29): README.md / README.ja.md now link to the production service, [jp-meeting-extraction-service](https://github.com/Retro099/jp-meeting-extraction-service), which runs this extractor (v1.0.0) as a live API on AWS Lambda. No code or eval-data change.
- Docs (2026-11-10): replaced `docs/screenshot_en.png` and `docs/screenshot_ja.png` with current live-app screenshots, and added `docs/screenshot_security_en.png` (defenses on: an instruction-like line is ignored and the five fields stay as written). README LangGraph section now points at the finished Eval v2 results (2026-10-27) instead of saying the run is in progress.
- README.md / README.ja.md rewritten (2026-10-30): one-line purpose, status, measured results table (each number names its test), before/after, how a company could use it, limits, security test, how to run, tech stack; detailed sections kept below. Current attack figure: held-out 20 attacks, 30% → 8.3% (3 runs).
- Slow-model fallback (single-call path): `extract_with_fallback` gives the main model 25 s (`PRIMARY_TIMEOUT_S`); on a timeout only, retries once on `qwen/qwen3-235b-a22b-2507` (`FALLBACK_MODEL`, empty = off) through the same gateway. One click still counts as one run. App shows which model answered, a caution when the backup answered, and a note that a run can take up to a minute (JA/EN). `tests/test_fallback.py` (mocked client). Backup checked once on gold_30: exact match 60.0% (one run; main model 59.8% is a 3-run mean), ~₹0.26.
- Optional, experimental LangGraph agent (`crm_extractor/agent.py`): extract -> validate -> repair (max 2 retries, re-prompted with the validation errors) -> done. Reuses the shared prompt, message builders, JSON parsing and `security.validate_schema`. Results carry an `agent` block (`calls`, `repairs`, `errors`, `valid`).
- Off-by-default "LangGraph agent (experimental)" toggle in the Streamlit sidebar.
- `tests/test_agent.py`: mocked-LLM tests (valid first try, invalid then repaired, repaired on 2nd retry, invalid 3 times -> errors flagged, defenses on).
- `eval/safe_runner.py`: fail-safe runner for future paid batches. JSONL checkpoint after every call (key run|path|note|field) with resume; 402 / insufficient-balance / quota stops at once (exit 3); plain 429 gets one backoff retry then stops (exit 4); hard caps 2,000 calls, 400 calls/day (IST), ₹100 spend (exit 2); pre-batch `GET /api/credits` balance check that stops while a ₹20 buffer remains for the live demo (exit 5). `tests/test_safe_runner.py` (10 mocked tests).
- Eval v2 harness (`eval/eval_v2.py`, `eval/judge_v2_prompt.txt`): same-session comparison of the old path vs the agent on gold_30 (3 runs each, temperature 0), exact match + per-field judge (verdict + supported-by-note), repairs, tokens, ₹/note, p50/p95 latency, and held-out 20 attacks (defenses off/on, both paths, 3 runs). Queue order: extraction, attacks, judge. Runs through `safe_runner` with exact per-request call counting.
- `scripts/eval_v2_driver.sh`: detached driver that pauses at the 400/day cap until 00:05 IST and resumes from the checkpoint; writes STATUS.json on finish/stop; `--watchdog` mode for cron.
- `eval/report_v2.py`: checkpoint -> results tables + limits, and a 20-row judge spot-check sheet (seed 42). Numbers are not in the README yet.
- `safe_runner`: balance URL changed to `GET /api/credits` (the documented `/v1/credits` returns 404); daily cap is its own exit code (6) and accounts for the agent's worst case of 3 calls per item.
- `langgraph==1.2.16` pinned in `requirements.txt`.
- Eval v2 results (finished 2026-10-27): `eval/results_v2.md` and README section. Exact match 59.8% (single-call) vs 58.4% (agent); held-out attack success 30%→8.3% vs 30%→10% with defenses on; 0 repairs in 89 agent extractions; 1,320 calls, ~₹29.14 estimated. Finding: no gain from the agent path on this data.
- Eval v2 manual spot-check (2026-10-30): 20 random judge grades (seed 42) checked by hand; 20/20 agree on verdict, 20/20 on supported. Filled in `eval/spotcheck_v2.md`; README and `eval/results_v2.md` updated. Small sample.
- `eval/spotcheck_v2.md`: 20-row human spot-check sheet for the judge (seed 42).
- `safe_runner`: writes the exact API error (never the key) to `errors.log` on a stop.
- CI also runs on pushes to `feat/**`.

### Unchanged
- `extract_crm_data` stays the default path; prompt and frozen eval untouched. No new eval numbers yet (no API calls made).

## [1.0.0] - 2026-10
- First release (see GitHub release v1.0.0).
