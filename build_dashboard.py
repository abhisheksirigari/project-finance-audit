import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import CellIsRule

df = pd.read_csv('data/finance_transactions_flagged.csv', parse_dates=['TxnDate'])

wb = Workbook()
HEADER_FILL = PatternFill('solid', start_color='7A1F2B')
HEADER_FONT = Font(name='Arial', bold=True, color='FFFFFF', size=11)
TITLE_FONT = Font(name='Arial', bold=True, size=16, color='7A1F2B')

# ---------------- Sheet 1: Raw Data ----------------
ws = wb.active
ws.title = 'Transactions'
cols = ['TransactionID', 'TxnDate', 'Department', 'Vendor', 'Requester', 'Approver', 'Amount',
        'PaymentMethod', 'InvoiceNo', 'PONumber', 'SoD_Violation', 'Threshold_Breach',
        'Duplicate_Payment', 'Weekend_Posting', 'Flagged']
ws.append(cols)
for c in range(1, len(cols) + 1):
    cell = ws.cell(row=1, column=c)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL

for row in df[cols].itertuples(index=False):
    row = list(row)
    row[1] = row[1].strftime('%Y-%m-%d')
    ws.append(row)

for c in range(1, len(cols) + 1):
    ws.column_dimensions[get_column_letter(c)].width = 15
ws.freeze_panes = 'A2'
n_rows = len(df) + 1
tab = Table(displayName="Transactions", ref=f"A1:{get_column_letter(len(cols))}{n_rows}")
tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium11", showRowStripes=True)
ws.add_table(tab)

# conditional formatting: highlight flagged rows amount column red-ish handled via column O True/False
red_fill = PatternFill('solid', start_color='F8CBAD')
ws.conditional_formatting.add(f'O2:O{n_rows}', CellIsRule(operator='equal', formula=['TRUE'], fill=red_fill))

# ---------------- Sheet 2: Department Summary (formulas) ----------------
ws_dept = wb.create_sheet('Department Summary')
depts = sorted(df['Department'].unique())
ws_dept.append(['Department', 'Total Txns', 'Flagged Txns', 'Flag Rate %', 'Value at Risk', 'SoD', 'Threshold', 'Duplicate', 'Weekend'])
for c in range(1, 10):
    cell = ws_dept.cell(row=1, column=c)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL

for i, d in enumerate(depts, start=2):
    ws_dept.cell(row=i, column=1, value=d)
    ws_dept.cell(row=i, column=2, value=f'=COUNTIF(Transactions!C2:C{n_rows},A{i})')
    ws_dept.cell(row=i, column=3, value=f'=COUNTIFS(Transactions!C2:C{n_rows},A{i},Transactions!O2:O{n_rows},TRUE)')
    ws_dept.cell(row=i, column=4, value=f'=IF(B{i}=0,0,C{i}/B{i})')
    ws_dept.cell(row=i, column=5, value=f'=SUMIFS(Transactions!G2:G{n_rows},Transactions!C2:C{n_rows},A{i},Transactions!O2:O{n_rows},TRUE)')
    ws_dept.cell(row=i, column=6, value=f'=COUNTIFS(Transactions!C2:C{n_rows},A{i},Transactions!K2:K{n_rows},TRUE)')
    ws_dept.cell(row=i, column=7, value=f'=COUNTIFS(Transactions!C2:C{n_rows},A{i},Transactions!L2:L{n_rows},TRUE)')
    ws_dept.cell(row=i, column=8, value=f'=COUNTIFS(Transactions!C2:C{n_rows},A{i},Transactions!M2:M{n_rows},TRUE)')
    ws_dept.cell(row=i, column=9, value=f'=COUNTIFS(Transactions!C2:C{n_rows},A{i},Transactions!N2:N{n_rows},TRUE)')
    ws_dept.cell(row=i, column=4).number_format = '0.0%'
    ws_dept.cell(row=i, column=5).number_format = '#,##0'

dept_last = 1 + len(depts)
for c in range(1, 10):
    ws_dept.column_dimensions[get_column_letter(c)].width = 15

# ---------------- Sheet 3: Violation Type Summary ----------------
ws_v = wb.create_sheet('Violation Summary')
viol_types = ['SoD_Violation', 'Threshold_Breach', 'Duplicate_Payment', 'Weekend_Posting']
viol_labels = ['Segregation of Duties', 'Threshold Breach', 'Duplicate Payment', 'Weekend Posting']
viol_cols = {'SoD_Violation': 'K', 'Threshold_Breach': 'L', 'Duplicate_Payment': 'M', 'Weekend_Posting': 'N'}
ws_v.append(['Violation Type', 'Count', '% of Total Txns'])
for c in range(1, 4):
    cell = ws_v.cell(row=1, column=c)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL

for i, (vt, label) in enumerate(zip(viol_types, viol_labels), start=2):
    col = viol_cols[vt]
    ws_v.cell(row=i, column=1, value=label)
    ws_v.cell(row=i, column=2, value=f'=COUNTIF(Transactions!{col}2:{col}{n_rows},TRUE)')
    ws_v.cell(row=i, column=3, value=f'=B{i}/{n_rows-1}')
    ws_v.cell(row=i, column=3).number_format = '0.0%'

viol_last = 1 + len(viol_types)
for c in range(1, 4):
    ws_v.column_dimensions[get_column_letter(c)].width = 22

# ---------------- Sheet 4: Dashboard ----------------
ws_dash = wb.create_sheet('Dashboard')
ws_dash.sheet_view.showGridLines = False
ws_dash['B2'] = 'Finance Controls & Audit Automation Dashboard — FY2025'
ws_dash['B2'].font = TITLE_FONT
ws_dash['B3'] = 'Prepared by Lavanya Kunche | Data Analyst Portfolio Project'
ws_dash['B3'].font = Font(name='Arial', italic=True, size=10, color='808080')

kpis = [
    ('Total Transactions', f'=COUNTA(Transactions!A2:A{n_rows})', '#,##0'),
    ('Flagged Transactions', f'=COUNTIF(Transactions!O2:O{n_rows},TRUE)', '#,##0'),
    ('Overall Flag Rate', f'=COUNTIF(Transactions!O2:O{n_rows},TRUE)/COUNTA(Transactions!A2:A{n_rows})', '0.0%'),
    ('Total Value at Risk', f"=SUMIF(Transactions!O2:O{n_rows},TRUE,Transactions!G2:G{n_rows})", '#,##0'),
]
for i, (label, formula, fmt) in enumerate(kpis):
    col = 2 + i * 2
    letter = get_column_letter(col)
    ws_dash.merge_cells(f'{letter}5:{get_column_letter(col+1)}5')
    c1 = ws_dash[f'{letter}5']
    c1.value = label
    c1.font = Font(name='Arial', size=10, color='FFFFFF', bold=True)
    c1.fill = PatternFill('solid', start_color='9E2A3C')
    c1.alignment = Alignment(horizontal='center')
    ws_dash.merge_cells(f'{letter}6:{get_column_letter(col+1)}6')
    c2 = ws_dash[f'{letter}6']
    c2.value = formula
    c2.number_format = fmt
    c2.font = Font(name='Arial', size=14, bold=True, color='7A1F2B')
    c2.alignment = Alignment(horizontal='center')
    c2.fill = PatternFill('solid', start_color='F2DCDC')

bar1 = BarChart()
bar1.title = 'Flag Rate by Department'
bar1.y_axis.title = '% Flagged'
data1 = Reference(ws_dept, min_col=4, min_row=1, max_row=dept_last)
cats1 = Reference(ws_dept, min_col=1, min_row=2, max_row=dept_last)
bar1.add_data(data1, titles_from_data=True)
bar1.set_categories(cats1)
bar1.height = 8
bar1.width = 16
ws_dash.add_chart(bar1, 'B9')

pie1 = PieChart()
pie1.title = 'Violations by Type'
pdata = Reference(ws_v, min_col=2, min_row=1, max_row=viol_last)
pcats = Reference(ws_v, min_col=1, min_row=2, max_row=viol_last)
pie1.add_data(pdata, titles_from_data=True)
pie1.set_categories(pcats)
pie1.height = 8
pie1.width = 12
ws_dash.add_chart(pie1, 'L9')

bar2 = BarChart()
bar2.title = 'Value at Risk by Department (₹)'
data2 = Reference(ws_dept, min_col=5, min_row=1, max_row=dept_last)
cats2 = Reference(ws_dept, min_col=1, min_row=2, max_row=dept_last)
bar2.add_data(data2, titles_from_data=True)
bar2.set_categories(cats2)
bar2.height = 8
bar2.width = 16
ws_dash.add_chart(bar2, 'B26')

ws_dash.column_dimensions['A'].width = 2
for c in range(2, 20):
    ws_dash.column_dimensions[get_column_letter(c)].width = 11

wb.save('dashboard/Finance_Audit_Dashboard.xlsx')
print('saved')
