import pandas as pd
import numpy as np

np.random.seed(7)

departments = ['Finance', 'Procurement', 'IT', 'Marketing', 'Operations', 'HR']
vendors = ['Alpha Supplies Ltd', 'Bright Logistics', 'Cognizant Services', 'Deccan Traders',
           'Everest Consulting', 'Falcon IT Solutions', 'Global Print Co', 'Horizon Facilities']
employees = {
    'Finance': ['R. Iyer', 'S. Menon', 'K. Das'],
    'Procurement': ['A. Sharma', 'P. Nair', 'V. Rao'],
    'IT': ['J. Thomas', 'M. Khan'],
    'Marketing': ['N. Gupta', 'D. Kapoor'],
    'Operations': ['S. Reddy', 'T. Verma'],
    'HR': ['L. Kunche', 'B. Singh'],
}
payment_methods = ['Bank Transfer', 'Corporate Card', 'Wire Transfer', 'Cheque']

approval_limits = {'Finance': 500000, 'Procurement': 300000, 'IT': 200000,
                    'Marketing': 150000, 'Operations': 250000, 'HR': 100000}

start_date = pd.Timestamp('2025-01-01')
end_date = pd.Timestamp('2025-12-31')
date_range = pd.date_range(start_date, end_date, freq='D')

rows = []
txn_id = 500000

for date in date_range:
    n_txns = np.random.poisson(6)
    for _ in range(n_txns):
        txn_id += 1
        dept = np.random.choice(departments)
        vendor = np.random.choice(vendors)
        requester = np.random.choice(employees[dept])
        approver_pool = [e for e in employees[dept] if e != requester] or employees[dept]
        approver = np.random.choice(approver_pool)
        amount = round(np.random.lognormal(mean=10.5, sigma=1.0), -2)
        amount = min(amount, 900000)
        payment = np.random.choice(payment_methods, p=[0.45, 0.25, 0.15, 0.15])
        invoice_no = f"INV-{np.random.randint(10000,99999)}"
        po_no = f"PO-{np.random.randint(10000,99999)}"

        # --- inject controlled anomalies ---
        sod_violation = False
        if np.random.random() < 0.04:
            approver = requester  # segregation of duties conflict
            sod_violation = True

        threshold_breach = amount > approval_limits[dept]
        weekend_posting = date.weekday() >= 5

        rows.append([txn_id, date.strftime('%Y-%m-%d'), dept, vendor, requester, approver,
                     amount, payment, invoice_no, po_no])

df = pd.DataFrame(rows, columns=[
    'TransactionID', 'TxnDate', 'Department', 'Vendor', 'Requester', 'Approver',
    'Amount', 'PaymentMethod', 'InvoiceNo', 'PONumber'
])

# Inject ~25 duplicate payments (same vendor, same amount, within 3 days)
dup_rows = df.sample(25, random_state=1).copy()
dup_rows['TransactionID'] = range(txn_id + 1, txn_id + 1 + len(dup_rows))
dup_rows['TxnDate'] = pd.to_datetime(dup_rows['TxnDate']) + pd.to_timedelta(np.random.randint(0, 3, len(dup_rows)), unit='D')
dup_rows['TxnDate'] = dup_rows['TxnDate'].dt.strftime('%Y-%m-%d')
df = pd.concat([df, dup_rows], ignore_index=True)

df = df.sort_values('TxnDate').reset_index(drop=True)
df.to_csv('data/finance_transactions_2025.csv', index=False)
print(df.shape)
print(f"Total value: {df['Amount'].sum():,.0f}")
