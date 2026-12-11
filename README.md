# FIN360 AI — Module 08 | Accounting, Audit & Fraud Analytics

Independent educational project: accounting close, internal controls, public-disclosure earnings quality, and anomaly screening. The fictional agricultural-inputs merchant has no relationship to NACL Industries. Neither a control flag nor a model prediction is a finding of fraud. No actual audit engagement or audit opinion is represented.

## Run on Windows
Extract the complete ZIP into `C:\FIN360_AI` (new Module 8 directory only). Run `START_FIN360_M8.bat`. Python 3.10+ standard library is sufficient. Close Power BI and the modern launcher first. A prebuilt Excel master is included. The optional workbook authoring script requires artifact_tool; normal execution does not. See `docs/INSTALL.md`.

## Architecture
```mermaid
flowchart TD
  A[Public NACL financial disclosures] --> B[Historical screening]
  C[Deterministic fictional transactions] --> D[Journal entries and ledger]
  D --> E[Trial balance and statements]
  C --> F[P2P and O2C control tests]
  F --> G[Benford and K-means holdout]
  F --> H[Audit samples and risk register]
  B --> I[Validated CSV and SQLite]
  E --> I
  G --> I
  H --> I
  I --> J[Offline dashboard and Power BI]
  D --> K[Formula-driven Excel master]
  L[Optional user-supplied public datasets] --> M[Separate research JSON]
```

## Results (default case)
- 932 balanced entries / 1,864 journal lines; 19 accounts.
- Synthetic revenue INR 8,812,257; PAT INR 869,690; assets INR 13,415,563; liabilities INR 2,545,873; equity INR 10,869,690. Closing cash INR 10,030,875. Direct and indirect CFO INR 630,875.
- 180 supplier and 180 sales invoices; 28 supplier invoices flagged. 294 exception events across cycles (not unique invoices or losses). Open balances reconciled to the ledger.
- Holdout: 45 synthetic invoices, 13 injected positives. K-means TP=13, FP=1, TN=31, FN=0; precision 92.86%, recall 100%. Rule baseline TP=13, FP=0, TN=32, FN=0. Synthetic labels are generated from the same sorts of control exceptions; high performance is not independent evidence of real fraud detection.
- Benford MAD 0.081565; bounded invoice amounts make the theoretical distribution unsuitable for a formal fraud inference.
- 960 checks (932 individual journal balance checks plus 28 other checks); 31 automated tests; 8,775 workbook formula cache comparisons. Power BI structural validation: 10 pages, 34 visuals, 20 tables and 27 measures. Native Power BI is not executable in the build environment.

## Sources and limitations
NACL FY26 annual report consolidated FY25 comparatives (printed pp. 228–231 and 285–286), inherited Module 6 extract; fresh spot checks of FY26 revenue and operating cash flow for both periods. Full PDF could not be reopened/rendered here. INR lakh divided by 100 yields crore. No inference of misconduct from negative CFO. Source links in `data/sources.csv` and `docs/SOURCE_REGISTER.csv`. ICAI 2025–26 Ind AS compendium is the reference for simplified examples, not an assurance of compliance. No GST, deferred tax, consolidation, financial instrument measurement or full statutory disclosures in the synthetic model. The optional public benchmarks are documented, not bundled or executed against genuine data in this build.

## Portfolio
The installer prepares a separate source-only folder under `GitHub_Portfolio`. Existing projects, Git metadata and custom launcher entries are preserved. No push or visibility change is made. The source-only folder needs full local input files for reproduction. For source licensing review and screenshots see `docs/INSTALL.md`.

## Public portfolio scope
Source-only research portfolio. Market data, input files, workbook, databases and outputs are deliberately omitted. Run the full local installation package for reproduction. Power BI refresh requires local analytical CSVs.

<!-- FIN360-M8-POWERBI-GALLERY:START -->
## Actual Power BI dashboards
Ten pages from the local Power BI Desktop PDF export. NACL historical disclosures are separate from the fictional merchant ledger. The control exceptions and ML labels are synthetic, not findings of fraud. The export reports 960 passing implementation checks and zero failures. Optional public benchmark results are not included in this export. Scrollable tables and long labels are clipped in places.

### 1. Historical reporting and earnings quality
![Historical reporting and earnings quality](docs/screenshots/powerbi-historical.png)

### 2. Synthetic accounting close
![Synthetic accounting close](docs/screenshots/powerbi-accounting-close.png)

### 3. Financial statements
![Financial statements](docs/screenshots/powerbi-statements.png)

### 4. Cash reconciliation and Ind AS
![Cash reconciliation and Ind AS](docs/screenshots/powerbi-cash-indas.png)

### 5. Procure-to-pay
![Procure-to-pay](docs/screenshots/powerbi-p2p.png)

### 6. Order-to-cash
![Order-to-cash](docs/screenshots/powerbi-o2c.png)

### 7. Forensic accounting and Benford
![Forensic accounting and Benford](docs/screenshots/powerbi-forensic-benford.png)

### 8. Machine-learning anomaly research
![Machine-learning anomaly research](docs/screenshots/powerbi-machine-learning.png)

### 9. Audit sampling and controls
![Audit sampling and controls](docs/screenshots/powerbi-audit-sampling.png)

### 10. Validation and provenance
![Validation and provenance](docs/screenshots/powerbi-validation.png)

<!-- FIN360-M8-POWERBI-GALLERY:END -->
