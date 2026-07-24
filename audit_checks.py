"""
Finance Controls & Audit Automation
Author: Lavanya Kunche

Runs automated control checks on transaction data — the kind of rule-based
audit automation used to reduce manual sampling in finance operations.

Checks implemented:
1. Segregation of Duties (SoD) violations — requester == approver
2. Approval threshold breaches — amount exceeds department's approval limit
3. Duplicate payments — same vendor + same amount within a 3-day window
4. Weekend/off-cycle postings — transactions posted on Sat/Sun
5. Risk scoring by department based on violation density
"""

import pandas as pd

APPROVAL_LIMITS = {'Finance': 500000, 'Procurement': 300000, 'IT': 200000,
                    'Marketing': 150000, 'Operations': 250000, 'HR': 100000}

df = pd.read_csv('data/finance_transactions_2025.csv', parse_dates=['TxnDate'])

# 1. Segregation of Duties
df['SoD_Violation'] = df['Requester'] == df['Approver']

# 2. Threshold breach
df['Threshold_Breach'] = df.apply(lambda r: r['Amount'] > APPROVAL_LIMITS[r['Department']], axis=1)

# 3. Duplicate payments (same vendor+amount within 3 days)
df = df.sort_values(['Vendor', 'Amount', 'TxnDate'])
df['PrevDate'] = df.groupby(['Vendor', 'Amount'])['TxnDate'].shift(1)
df['Duplicate_Payment'] = ((df['TxnDate'] - df['PrevDate']).dt.days <= 3) & df['PrevDate'].notna()

# 4. Weekend posting
df['Weekend_Posting'] = df['TxnDate'].dt.weekday >= 5

df['Flagged'] = df[['SoD_Violation', 'Threshold_Breach', 'Duplicate_Payment', 'Weekend_Posting']].any(axis=1)

df = df.sort_values('TransactionID')
df.to_csv('data/finance_transactions_flagged.csv', index=False)

print("=== Control Exception Summary ===")
print(f"Total transactions: {len(df)}")
print(f"Total flagged: {df['Flagged'].sum()} ({df['Flagged'].mean()*100:.1f}%)")
print(f"SoD violations: {df['SoD_Violation'].sum()}")
print(f"Threshold breaches: {df['Threshold_Breach'].sum()}")
print(f"Duplicate payments: {df['Duplicate_Payment'].sum()}")
print(f"Weekend postings: {df['Weekend_Posting'].sum()}")

print("\n=== Risk Score by Department (flagged % of dept transactions) ===")
risk = df.groupby('Department')['Flagged'].mean().sort_values(ascending=False) * 100
print(risk.round(1))

print("\n=== Value at Risk (sum of flagged transaction amounts) by Department ===")
var = df[df['Flagged']].groupby('Department')['Amount'].sum().sort_values(ascending=False)
print(var)
