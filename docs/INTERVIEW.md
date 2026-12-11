# CV and interview preparation | Module 8
## CV project title
FIN360 AI — Accounting, Audit & Fraud Analytics (independent academic project)
- Reconciled synthetic double-entry journals, general ledger, trial balance and financial statements using Excel and Python.
- Analysed public NACL financial disclosures, earnings quality, cash conversion and working capital indicators.
- Evaluated procure-to-pay and order-to-cash controls, exception reporting, audit sampling and K-means anomaly screening.
- Integrated SQL and automated reconciliation controls, comparing synthetic model predictions with rule-based screening.
Add Power BI only after actual native report verification. Do not claim real fraud investigations, statutory audits, SAP experience from this project, or independently developed production AI.

## 60-second introduction
Good morning, and thank you for the opportunity. I am Vijay Kumbhar, pursuing MMS in Finance at Welingkar Institute of Management, with a B.Sc. (Hons.) Agriculture background. I have gained exposure to treasury and forex management through my internship. To strengthen my finance knowledge, I implemented the AI-assisted FIN360 platform, covering valuation, credit risk, portfolio analysis, treasury, FP&A, transaction advisory, wealth planning and accounting analytics. In the latest module, I analysed public agricultural-sector financial disclosures and reconciled a fictional company's accounting records, then compared rule-based controls with an anomaly detection model. I learned why balanced entries and automated checks are not substitutes for evidence. I am looking to apply these analytical skills and continue learning through practical finance work.

## Technical questions and cross-questions
1. What is double-entry accounting? Every transaction records equal debit and credit amounts. **Cross:** Can a balanced entry be wrong? Yes, wrong accounts or omitted transactions can leave balance intact.
2. What is a trial balance? An account-wise list of ending debit/credit balances. **Cross:** What if it does not balance? Check incomplete postings, transpositions and calculation errors; don't plug the difference.
3. What is a general ledger? Transactions grouped by account. **Cross:** What is a subledger? Detailed vendor/customer records supporting the control account.
4. How is credit purchase recorded? Debit inventory and credit payable. **Cross:** Payment? Debit payable, credit cash.
5. How is credit sale recorded? Debit receivable, credit revenue; record COGS separately if goods delivered. **Cross:** Collection? Debit cash, credit receivable, not new revenue.
6. What is accrual accounting? Record income/expense when earned/incurred, subject to recognition rules. **Cross:** Unpaid salary? Debit salary expense, credit salary payable.
7. Explain cash flow statement. Operating, investing and financing cash movements. **Cross:** Why is depreciation added back in indirect CFO? It is a noncash expense.
8. Why can profit rise while cash falls? Credit sales, inventory, timing and noncash items. **Cross:** NACL case? FY26 CFO negative 104.14 crore despite positive PAT 4.57 crore; seek evidence, not accuse fraud.
9. What is inventory NRV? Expected sale price less completion and selling costs. **Cross:** Why write down? Carrying value should not exceed recoverable NRV under applicable Ind AS 2.
10. Explain depreciation. Allocate depreciable cost over useful life. **Cross:** Example? 600,000/5 = 120,000 assuming zero residual and full year.
11. What is expected credit loss? Probability-weighted estimate of credit losses. **Cross:** Is 2% valid ECL? Only a teaching assumption, not a calibrated model.
12. Explain Ind AS 115. Recognise revenue when/as obligations are satisfied. **Cross:** Customer advance? Liability until performance; not immediate revenue.
13. What is internal audit? Independent assurance/advisory on risks and controls within governance. **Cross:** External audit? Independent financial statement opinion under applicable standards.
14. What is a three-way match? Compare PO, receipt and invoice before payment. **Cross:** Mismatch? Verify quantity, price, receipt and approved exceptions before payment.
15. What is segregation of duties? Separate incompatible responsibilities. **Cross:** Small team? Compensating review and access monitoring.
16. How do you identify duplicate invoices? Group by vendor and invoice reference and inspect repeats. **Cross:** Always fraud? No; correction, partial invoice or data entry can explain.
17. What is O2C? From customer order to billing, collection and reconciliation. **Cross:** Early invoice? Check delivery evidence and recognition timing.
18. What is receivable ageing? Time outstanding relative to due date. **Cross:** Is overdue amount a loss? No; review recoverability.
19. What is a forensic accounting indicator? Signal warranting investigation. **Cross:** Does negative cash flow establish fraud? No.
20. Explain Benford's Law. First digits of suitable data follow log10(1+1/d). **Cross:** Why not use all invoices? Bounded amounts and assigned numbers may not follow it. Our sample is bounded, so descriptive only.
21. What is K-means? Clustering around representative feature centres. **Cross:** What is anomaly score? Distance to nearest trained centre; not probability.
22. How did you avoid direct label leakage? Excluded labels/IDs as features; fit on early normal data, threshold on validation, final test untouched. **Cross:** Why 100% rules? Injection scenarios use similar rules; not external evidence.
23. Explain precision and recall. Precision is true positives among flags; recall is caught positives among all positives. **Cross:** Results? K-means 13 TP, 1 FP, 31 TN, zero FN; precision 92.86%, recall 100% on synthetic holdout.
24. Why not rely on accuracy? Most transactions may be normal; never-flag model can look good. **Cross:** What metrics? Precision, recall, F1, false positives and investigation burden.
25. What is random sampling? Equal-probability selection without replacement here. **Cross:** Risk targeted? Higher risk records selected for investigation, not representative for extrapolation.
26. How did you validate? Journal balance, TB, BS, subledger, cash reconciliation, automated tests and cached Excel comparisons. **Cross:** Audit assurance? None; checks verify implementation not source evidence or absence of fraud.
27. Why use real company data separately? To analyse reported earnings without pretending to possess private ledgers. **Cross:** Were you NACL auditor? No, independent academic research.
28. Why use public UCI/ULB datasets? Learn genuine benchmark methods and limitations. **Cross:** Results? Raw files weren't retrieved at build time; optional scripts must be run before making claims. UCI risk labels aren't adjudicated fraud and card data aren't ledgers.
29. How is Python linked to SQL and Power BI? Python writes validated CSV/SQLite; SQL queries tables; Power BI connects to CSVs with measures. **Cross:** Excel input change? Default workbook is fixed snapshot; changing cells does not repost journal entries.
30. What would you improve? Use controlled evidence, representative periods, real reconciliations, robust risk assessment, independently adjudicated labels and prospective validation; seek experienced audit supervision.

## HR questions
Why finance after agriculture? Agricultural businesses require working capital, cost controls, risk analysis and financial planning; my degree helps me understand operational context. Why hire you? I can explain the links between operational evidence and financial outcomes, and I have practised transparent analytical validation. What if you discover suspicious payment? Preserve evidence, avoid accusations, follow reporting/escalation procedure and confidentiality rules. What if a manager requests unsupported adjustment? Ask for evidence and applicable policy, document concern and escalate if necessary. What was your personal contribution? Explain that the workflow was AI-assisted, state what you installed, tested, verified and learned; demonstrate actual understanding. What is your limitation? This is research, not a real audit or production model. Be explicit about skills you have independently practised.
