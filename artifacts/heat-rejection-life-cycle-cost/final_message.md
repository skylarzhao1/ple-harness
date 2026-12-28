Round-trip audit completed on the actual files on disk.

- Re-ran `/tmp/create.py` successfully with exit code 0.
- Python syntax check passed.
- Confirmed all required output files exist, are non-empty, and output contains no stray scratch files, `.keep`, `__pycache__`, or `.pyc` files.
- `submission.zip` integrity passed with exactly 8 expected entries.
- ZIP contents byte-match the corresponding deliverables on disk.
- All three workbooks passed `audit_artifact` with zero formula errors and all five required sheets.
- All three DXF schedules, the constraint register, design basis, ZIP, and generator script passed artifact checks.
- Independent structural checks passed:
  - 48 required schedule fields per plant.
  - Three closed cell polylines per DXF.
  - 180 off-design rows per workbook.
  - Off-design hours total exactly 8,760 hours for each plant.
  - All required numeric cells populated and finite.