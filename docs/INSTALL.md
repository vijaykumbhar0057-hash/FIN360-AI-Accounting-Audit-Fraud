# Installation and deployment
1. Close the FIN360 launcher and Power BI Desktop. Download the complete ZIP to Downloads. For a first installation, run in CMD:

```
python -m zipfile -e "%USERPROFILE%\Downloads\FIN360_Module8_Final_Complete_Project.zip" "C:\FIN360_AI" && call "C:\FIN360_AI\FIN360_Module8_Final\START_FIN360_M8.bat"
```

If there is already a Module 8 folder with edits, back it up and do not extract over it. If filename differs, use `dir "%USERPROFILE%\Downloads\*Module8*"` and the exact name. For repeat runs after first extraction use only `call "C:\FIN360_AI\FIN360_Module8_Final\START_FIN360_M8.bat"`. This regenerates the default analytical CSVs and SQLite output, not user-edited PBIP or GitHub files. The Excel verifier checks the packaged input hashes and cached results; it does not run Microsoft Excel. Rebuild with the authoring dependency if assumptions change. Changing workbook inputs alone does not repost journals.

2. The main installer runs the model, tests, SQL, cached workbook verification, creates the native PBIP and registers Module 8 via `FIN360_Launcher/modules.local.json`. Existing catalog entries are backed up and preserved. If the modern launcher is absent or there is a custom Module 8 entry, registration is skipped. The original launcher executable and desktop shortcut are untouched. Open `OPEN_DASHBOARD.bat` independently if needed.
3. Power BI opens automatically when Windows associates `.pbip` with Desktop. Otherwise use:
```
start "" "C:\FIN360_AI\FIN360_PowerBI_Module8\FIN360_Module8_Accounting_Audit.pbip"
```
Refresh, inspect all 10 pages, save as `C:\FIN360_AI\FIN360_Module8_Final\FIN360_Module8_Accounting_Audit.pbix`, export `FIN360_Module8_Accounting_Audit.pdf`. Check that charts and cards have values and the validation page shows zero failures. Exported tables may scroll. Do not publish until visually verified. Upload PDF to chat for genuine screenshots. No native Power BI execution was possible in Linux.
4. Open FIN360 AI desktop shortcut, verify Module 8 dashboard, Excel, PBIX and guide. Existing launcher serves Modules 1–3 via its original controls; new modules use registered file shortcuts.
5. The source-only portfolio is at `C:\FIN360_AI\GitHub_Portfolio\FIN360-AI-Accounting-Audit-Fraud`. Create empty private repository of that name; use Git `init -b main`, `add .`, `status --short`, `--no-pager diff --cached --stat`, `commit`, `remote add origin`, `push -u origin main` in that folder only. Check privacy, data licences and all commit history before public release. Never publish tokens, raw customer/payment data, or user caches. Existing repository files are retained on repeat installation. Public profile allows only six pins; link all modules in README. Use `docs/PROFILE_MODULE8_SECTION.md`.

## Optional public research — not required for default installer
UCI Audit Data: Hooda, N. (2018), DOI 10.24432/C5930Q, CC BY 4.0. Official page https://archive.ics.uci.edu/dataset/475/audit+data . Metadata says 777 instances; actual parsed count may differ. Firm-level risk classification, not proven fraud. To attempt download:
```
cd /d C:\FIN360_AI\FIN360_Module8_Final
python public_audit_research.py --download
```
If download fails, get official ZIP or `audit_risk.csv` from UCI and use `python public_audit_research.py --file "%USERPROFILE%\Downloads\audit_risk.csv"`. It uses a small declared feature whitelist rather than aggregate audit risk scores and reports missing cases and split sizes. Source label may be constructed from audit observations, so this is retrospective and may contain contemporaneous information. Output `output/public_audit_research.json`. No claim of verified genuine results until run. No automatic merge into ledger/Power BI.

ULB/Worldline credit-card benchmark: original September 2013 transactions, 284,807 rows / 492 labelled frauds per OpenML metadata. Official dataset documentation https://www.openml.org/search?id=1597&type=data and original https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud . Obtain original CSV with `Time`, `V1`–`V28`, `Amount`, `Class` (some mirrors omit Time; rejected). Check access and redistribution terms. Execute:
```
python public_card_research.py --file "%USERPROFILE%\Downloads\creditcard.csv"
```
Chronological split with equal-time boundary handling; training and threshold calibration use normal labels only and capped deterministic samples, entire holdout evaluated. This research is separate from corporate accounting. SHA-256 records bytes but does not certify source authenticity. No raw files distributed. Both scripts were tested with explicitly synthetic schema fixtures only, not genuine UCI/ULB data. Output JSON reports results if run on user-supplied data. No automatic publication.
