# Finance Controls & Audit Automation Dashboard

An automated control-testing pipeline designed to replace manual spot-checks. This project simulates a full year of corporate financial operations and builds an automated rule-based compliance engine to flag transactions violating core internal controls.

---

## 👥 Metadata
*   **Author:** Lavanya Kunche
*   **Tools:** Python (`pandas`, `numpy`, `openpyxl`), Microsoft Excel (Formula-driven reporting, Conditional Formatting, Dashboards)
*   **Relevance:** Built to demonstrate advanced competency in financial governance, risk controls, audit automation, and business process optimization within regulated corporate environments.

---

## 📋 Overview
Manual sampling for audit and controls testing is inefficient and fails to scale. This project simulates a year of financial transactions (**2,000+ records across 6 departments and 8 vendors**) and builds an automated testing pipeline. Instead of relying on manual spot-checks, the system evaluates *every single transaction* against four foundational corporate finance controls.

### 🛡️ Controls Automated
*   **Segregation of Duties (SoD):** Flags transactions where the exact same individual both requested and approved a payment lifecycle.
*   **Approval Threshold Breaches:** Flags transactions that exceed a department’s designated maximum signing authority limit.
*   **Duplicate Payments:** Flags identical transactions (same vendor + same amount) processed twice within a rolling 3-day window.
*   **Weekend / Off-Cycle Postings:** Flags transactions recorded outside standard business operating days.

---

## 📂 Project Architecture & Files

```text
project-finance-audit/
├── data/
│   ├── finance_transactions_2025.csv    # Raw transaction data input (2,095 records)
│   └── finance_transactions_flagged.csv # Cleaned output appended with binary violation flags
├── dashboard/
│   └── Finance_Audit_Dashboard.xlsx     # 4-tab analytical workbook (detailed below)
├── audit_checks.py                      # Automation script executing the 4 rule-based control tests
├── generate_data.py                     # Synthetic data engine with realistic, intentionally seeded violations
└── build_dashboard.py                   # Python script automating Excel layout and formula injection
```

### 📊 Excel Dashboard Architecture (`Finance_Audit_Dashboard.xlsx`)
1.  **`Transactions`:** The entire master dataset formatted as a native Excel Table with dynamic conditional formatting on flagged rows.
2.  **`Department Summary`:** Financial overview calculating flag rates, total value-at-risk, and violation breakdowns per department utilizing strict `COUNTIFS` and `SUMIFS` matrices.
3.  **`Violation Summary`:** Aggregated summary tables computing frequency counts and percentage distribution shares per control type.
4.  **`Dashboard`:** Executive view containing high-level KPI cards and interactive charts (e.g., Flag Rate by Department, Violation Mix, and Value-at-Risk breakdowns).

---

## 📈 Key Audit Findings

*   **Automation Justification:** **36.9% of all transactions** triggered at least one internal control flag. Catching this volume via manual sampling is operationally impossible, proving the absolute necessity of automated workflows.
*   **Departmental Risk Hotspots:** The HR department exhibited the highest overall flag rate (**47%**) and the highest Value-at-Risk (**₹1.49 Crores**), despite having the lowest approval threshold limits. This indicates a strong need for tighter monitoring or threshold re-evaluation.
*   **Volume Drivers:** Weekend and off-cycle postings were the most frequent violation types. While not inherently fraudulent, they represent an essential first-pass audit filter that warrants investigation when correlated with other risk vectors.
*   **High-Severity Vulnerabilities:** Segregation-of-Duties (SoD) violations were rarer (**82 transactions**) but carry outsized systemic risk because they represent a direct bypass of core corporate governance framework boundaries.

---

## 🚀 Execution & Reproduction

Follow these steps to spin up the data engine, execute the compliance audits, and generate the final Excel dashboard output.

### 1. Environment Setup
```bash
pip install pandas openpyxl numpy
```

### 2. Run the Compliance Pipeline
```bash
# Step 1: Generate the raw transaction history dataset
python generate_data.py

# Step 2: Execute automated compliance and control logic checks
python audit_checks.py

# Step 3: Programmatically compile the final Excel dashboard workbook
python build_dashboard.py
```

---

## 🧠 Core Competencies Demonstrated

*   **Rule-Based Compliance Automation:** Transitioning legacy, manual auditing techniques into deterministic software-driven scripts.
*   **Control & Audit Logic Design:** Architecting multi-variable boundary logic (rolling time windows, multi-column condition matching).
*   **Advanced Analytics Engineering:** Mapping programmatic data processing (`pandas`) cleanly into analytical spreadsheet objects (`openpyxl`).
*   **Dynamic Financial Reporting:** Designing production-grade Excel frameworks using resilient formulas (`SUMIFS`, `COUNTIFS`) and structural hierarchy to communicate financial exposure cleanly to stakeholders.
