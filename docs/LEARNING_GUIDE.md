# Module 8 learning guide — from scratch

## Stage 1: Financial reporting and evidence
A balance sheet is a point-in-time view of assets, liabilities and equity; a profit and loss statement covers income and expenses over a period; cash flow explains cash movements. Scope must match (standalone versus consolidated, period and units). NACL Industries is a real agricultural-inputs company. Its FY26 annual report includes FY25 comparatives. Values below are in INR crore. This is a retrospective public-source case, not a client audit. See source register. All other accounting data comes from a fictional merchant.

| Item | FY25 | FY26 |
|---|---:|---:|
| Revenue | 1,234.52 | 1,584.46 |
| PAT | -92.13 | 4.57 |
| CFO | 468.98 | -104.14 |
| Receivables | 274.96 | 458.36 |
| Assets | 1,222.95 | 1,363.93 |

Example: FY26 PAT = PBT 9.57 − tax 5.00 = 4.57. FY26 assets 1,363.93 = liabilities 681.01 + equity 682.92. FY25 figures are the FY26 filing's comparative, not necessarily what was available at the FY25 date. A change in cash conversion is not a fraud finding. Study `Historical`, `Forensic`, `Sources`.

## Stage 2: Double-entry journal entries
Debit and credit describe sides of an account, not good and bad. Assets and expenses usually increase by debit; liabilities, equity and revenue usually increase by credit. Each entry has equal total debits and credits. The synthetic firm begins with INR 10,000,000 capital and buys equipment for 600,000. All amounts in this section are rupees, not crore.

| Event | Debit | Credit | Amount |
|---|---|---|---:|
| Capital received | Cash | Capital | 10,000,000 |
| Equipment paid | Equipment | Cash | 600,000 |
| Credit purchase | Inventory | Payables | 40,000 |
| Supplier partial payment | Payables | Cash | 28,000 |
| Credit sale | Receivables | Sales | 50,000 |
| Cost of sale | COGS | Inventory | 30,000 |
| Collect from customer | Cash | Receivables | 40,000 |

The last five rows are standalone teaching examples, not necessarily the first actual model transactions. After that purchase/payment, payable is 12,000; after the sale/collection, AR is 10,000. Revenue is 50,000, gross profit 20,000. Receiving 40,000 is not a second sale. Use `Journal` to trace a real model entry by `reference` and ID. Every model entry has two lines. Journal posting order is not chronological; the account ledger sorts by date and entry ID. Exception transactions are booked for the exercise; investigators must establish validity before adjustment.

## Stage 3: Ledger and trial balance
Ledger groups journal lines by account. Running debit balance = previous balance + debit − credit. Negative net debit balance normally represents a credit balance. Trial balance lists debit/credit movements and ending debit/credit columns. In Excel, `SUMIF(Journal!account, account, Journal!debit)` sums debit postings; subtract credit postings. Ending debit = MAX(net,0); ending credit = MAX(-net,0). The total ending debit must equal total ending credit. This cannot catch an omitted entry or an incorrect but balanced entry.

Model Cash: debit movements 17,099,804; credit movements 7,068,929; net 10,030,875. AR gross 8,812,257 − collections 7,049,804 = 1,762,453. Payable gross 7,269,906 − payments 5,088,929 = 2,180,977. Reconcile each to respective subledger; no offset of loss allowance in the gross AR tie-out.

## Stage 4: Financial statements and cash flow
Revenue 8,812,257 less cost of goods sold 6,077,422 = gross profit 2,734,835. Subtract salary 1,105,000, rent 300,000, depreciation 120,000, inventory impairment 15,000, loss allowance expense 35,249: profit before tax 1,159,586. Illustrative tax = 25% of positive PBT, rounded ties-to-even to 289,896 (not a tax return). PAT = 869,690.

Balance sheet assets: cash 10,030,875 + gross AR 1,762,453 − loss allowance 35,249 + inventory 1,177,484 + equipment 600,000 − accumulated depreciation 120,000 = 13,415,563. Liabilities 2,545,873 and equity 10,869,690 reconcile. Capital 10,000,000 + current-year PAT = equity (no dividends).

Direct CFO includes collections, supplier payments, paid salaries, rent, advances. CFO 630,875; CFI -600,000 (equipment); CFF 10,000,000 (capital); opening cash zero; closing cash 10,030,875. Indirect CFO: PAT + noncash depreciation + credit losses + inventory write-down − gross AR − pre-write-down inventory + AP + salary payable + tax payable + contract liability. With net AR/inventory, don't add back their provisions twice. All changes use zero opening balances. Compare `CashFlow` to `CashMovements`. No bank reconciliation against actual bank statements is claimed.

## Stage 5: Selected Ind AS concepts
Read ICAI 2025–26 compendium for authoritative wording. This is a simplified journal exercise, not a fully compliant set of financial statements. Ind AS 2 inventory: lower of cost and net realisable value (estimated sale proceeds less completion/selling costs). Assumed write-down 15,000: debit inventory impairment, credit inventory. Ind AS 16 PPE: depreciable amount = cost − residual value. 600,000 / 5 = 120,000 full-year straight-line depreciation (actual useful lives require evidence; component accounting omitted). Ind AS 109: simplified loss allowance on gross AR, 1,762,453 × 2% = 35,249 (rounded); actual ECL requires probability-weighted, reasonable and supportable information; flat rate is not calibrated. Ind AS 115: recognise revenue as a performance obligation is satisfied. Customer advance 50,000 is debit cash, credit contract liability, not revenue. Accrued salary 25,000 is debit salary, credit payable. Ind AS 12: simple current-tax provision; deferred taxes omitted. Ind AS 7: cash flow categories operating/investing/financing; noncash items excluded from direct cash movements. This merchant trades inputs, not living biological assets; Ind AS 41 not implemented. GST, full disclosure notes, deferred tax, leases and consolidation excluded.

## Stage 6: Risk-based internal audit
Internal audit examines whether risks and controls are managed, often by reviewing design and operating effectiveness. External financial audit provides an independent opinion under applicable standards. Define scope, process, risk, control, evidence, owner, testing method and remediation. Preventive control: approval before payment. Detective control: duplicate invoice report. Corrective control: investigate and correct an established error. Segregation of duties means separate authorisation, custody, recording and review. A flag is a request for evidence; no actual loss or wrongdoing is assumed. The control register status is REVIEW. Ask for actual approvals, bank references, access matrix and remediation sign-off.

## Stage 7: Procure to pay (P2P)
Purchase requisition → authorised purchase order (PO) → receipt/GRN → invoice → three-way match → approval → payment → reconciliation. For example PO and GRN 40,000, invoice 55,000; with tolerance 100, both mismatch checks flag. The model checks amounts (not quantities/unit prices), missing approval, duplicate vendor+invoice reference and creator/approver conflict. Duplicate identifier could represent legitimate correction; obtain evidence. 180 supplier invoices, 28 distinct flagged invoices, 36 P2P exception events (several checks can flag one invoice). Do not sum event amounts into a loss estimate. `P2P` has one row per invoice and `Exceptions` has one row per flag. SQL groups by vendor and invoice to spot repeats. P2P flags rely on synthetic evidence fields rather than actual documents.

## Stage 8: Order to cash (O2C)
Customer order → credit approval → delivery → invoice → receivable → cash collection → ageing and reconciliation. Credit sale 50,000; collect 40,000; outstanding 10,000. At 31 March, if payment was due 1 March, 30 days overdue. Overdue does not establish impairment. Invoice dated before delivery flags timing risk; all fictional deliveries are before year-end, so flag is a process review rather than assumed annual revenue misstatement. The model compares invoice amount against a per-invoice limit proxy (not total customer credit exposure). 180 sales invoices; 167 overdue open balances, 85 invoice-limit flags, 6 early-invoice flags. They can overlap. `O2C` open amount = invoice − collected. Actual collections would require matching invoices, credit notes and bank receipts.

## Stage 9: Forensic accounting indicators
Use reported disclosures to generate questions, not allegations. NACL FY26 revenue growth = 1,584.46 / 1,234.52 − 1 = 28.35%; receivables grew 66.70%. DSO proxy = closing receivables / annual revenue × 365; change = +24.29 days. It is not true DSO because credit sales and average balances are not used. Accrual proxy = (PAT − CFO) / average total assets = (4.57 − (-104.14))/((1,222.95+1,363.93)/2) = 8.40%. CFO − capex = -134.43 crore. Review collection patterns, revenue cut-off, impairment, changes in business mix and working capital; no full Beneish M-score is claimed because inputs and assumptions are not comprehensively verified. No auditor opinion is inferred.

## Stage 10: Benford's Law and anomaly detection
For a suitable naturally occurring population spanning orders of magnitude, first digit d has expected probability log10(1+1/d). Digit 1 = log10(2)=30.10%; digit 2 = log10(1.5)=17.61%. Expected count for digit 1 in 180 invoices = 54.19. Model amounts are bounded by generator, so do not use a formal significance threshold or infer fraud. Observed count / total = observed share; absolute gap = |observed − expected|; mean absolute deviation across 9 digits = 0.081565. Excel derives first digit using INT(amount/10^INT(LOG10(amount))). This example teaches mechanics, not evidentiary suitability.

K-means is unsupervised clustering; it learns representative centres in feature space. Model uses log invoice amount, relative PO and receipt discrepancies, missing approval, same-user and duplicate indicators. It never uses injected label or ID as feature. Train 90 clean synthetic early invoices; validation next 45 with known normal subset to set 95th percentile score threshold; final 45 untouched test invoices. Standardise using training mean and SD (minimum 0.05 to avoid division by zero). Distance is sqrt(sum of squared feature differences to nearest centre). Three clusters; iterate assignments and centre means. Threshold 0.550216. A toy example: standardised point (2,1) vs centre (0,0) has distance sqrt(5)=2.236. This is a score, not a probability.

| Method | TP | FP | TN | FN | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| K-means | 13 | 1 | 31 | 0 | 92.86% | 100% |
| Rules | 13 | 0 | 32 | 0 | 100% | 100% |
| Never flag | 0 | 0 | 32 | 13 | 0* | 0% |

Precision = TP/(TP+FP); recall = TP/(TP+FN); F1 harmonic mean. *No positive predictions: precision convention 0. K-means F1 = 96.30%. The rules are deliberately similar to the injected scenarios; the perfect rule result is expected, not independent external validation. Never-flag accuracy 71.11% illustrates why accuracy alone is insufficient. Real labels can be delayed or wrong. Test performance on genuine data, drift and investigation workload before operational use.

Optional research: UCI 475 (firm-level suspicious risk label) and ULB creditcard.csv (labelled card payments). The datasets are documented but could not be downloaded here. Run optional commands in INSTALL. Do not mix these labels with journal data; no genuine benchmark results are asserted. Neither model is production fraud prevention.

## Stage 11: Audit sampling and reporting
Population 180 supplier invoices. Draw 25 without replacement using fixed seed; 2 have flags. Risk-targeted sample ranks by number of flags and amount, selecting 25; all 25 have flags. Random selected value 1,077,342; targeted value 1,203,074. Targeted sample cannot estimate population exception rates because inclusion is not random. Even random flags are not confirmed deviations; sample size is illustrative rather than statistically justified for assurance. For actual audit define materiality, population, tolerable deviation, expected deviation, risk, sampling method, test evidence, findings and follow-up. No statistical extrapolation. Use `AuditSample`, `SampleSummary`, `Controls`; every sample remains REQUEST EVIDENCE.

## Stage 12: Integrated reporting, reproducibility and governance
`pipeline.py` produces CSVs, SQLite, offline HTML and checks; use `run_sql.py` for analytical queries. Excel master is formula-driven from fixed journal inputs; adjustments and ML data are default snapshots. Excel uses Python's ties-to-even convention for the default tax provision. Changing assumptions in Excel does not regenerate booked entries, Python inputs or Power BI. Use backup copies and regenerate through authoring code if needed. SQL uses explicit closed connections to avoid Windows file locks. `build_powerbi.py` builds native PBIP; DAX names prefixed M8 and checked against all column names. Refresh in Power BI Desktop; save PBIX; export actual PDF. All 960 checks are implementation checks (932 individual entry balances); 31 tests are separate code tests. No audit assurance. Optional public scripts output separate JSON; they do not automatically update the workbook/report.

### Five-minute demonstration
0:00–0:40 — Explain evidence categories and agricultural focus. 0:40–1:30 — Show a journal entry and its trial balance impact. 1:30–2:15 — Explain direct and indirect CFO reconciliation. 2:15–3:00 — Demonstrate P2P and O2C exceptions and evidence requests. 3:00–3:45 — Explain historical accrual proxy and Benford limitations. 3:45–4:30 — Compare ML and rule baseline; explain synthetic labels. 4:30–5:00 — Show 960 checks, source register, limitations, open review items.
