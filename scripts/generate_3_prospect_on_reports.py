import os
import sys
import json
from playwright.sync_api import sync_playwright

output_dir = r"C:\Users\jonat\Desktop\Oportunidades"
os.makedirs(output_dir, exist_ok=True)

# -------------------------------------------------------------
# Base CSS Style for Prospect-ON Executive Documents (A4)
# -------------------------------------------------------------
CSS_STYLE = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

@page {
    size: A4 portrait;
    margin: 18mm 16mm 18mm 16mm;
    @bottom-right {
        content: counter(page);
    }
}

* {
    box-sizing: border-box;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
}

body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    font-size: 9.5pt;
    line-height: 1.5;
    color: #1e293b;
    background-color: #ffffff;
    margin: 0;
    padding: 0;
}

/* Header Component */
.header-container {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2.5px solid #0f172a;
    padding-bottom: 12px;
    margin-bottom: 20px;
}

.brand-wrapper {
    display: flex;
    align-items: center;
    gap: 12px;
}

.brand-logo-icon {
    width: 44px;
    height: 44px;
    background: linear-gradient(135deg, #0f172a 0%, #2563eb 100%);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ffffff;
    font-weight: 800;
    font-size: 20px;
    letter-spacing: -0.5px;
    box-shadow: 0 4px 6px -1px rgba(15, 23, 42, 0.2);
}

.brand-text-col {
    display: flex;
    flex-direction: column;
}

.brand-title {
    font-size: 19pt;
    font-weight: 800;
    color: #0f172a;
    letter-spacing: -0.5px;
    line-height: 1.1;
}

.brand-title span {
    color: #2563eb;
}

.brand-sub {
    font-size: 7.5pt;
    font-weight: 600;
    text-transform: uppercase;
    color: #64748b;
    letter-spacing: 1px;
}

.doc-badge-col {
    text-align: right;
}

.doc-type-badge {
    background-color: #0f172a;
    color: #ffffff;
    font-size: 7.5pt;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    display: inline-block;
    margin-bottom: 4px;
}

.doc-ref {
    font-size: 7.5pt;
    color: #64748b;
    font-family: 'JetBrains Mono', monospace;
}

/* Document Title Bar */
.doc-title-block {
    background: #f8fafc;
    border-left: 5px solid #2563eb;
    border-right: 1px solid #e2e8f0;
    border-top: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
    padding: 14px 16px;
    border-radius: 0 6px 6px 0;
    margin-bottom: 20px;
}

.doc-title-block h1 {
    margin: 0 0 6px 0;
    font-size: 15pt;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.25;
}

.doc-title-block p {
    margin: 0;
    font-size: 8.5pt;
    color: #475569;
    line-height: 1.4;
}

/* Metric Cards */
.metrics-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-bottom: 20px;
}

.metric-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 10px 12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
}

.metric-card.highlight {
    background: #eff6ff;
    border-color: #bfdbfe;
}

.metric-card.danger {
    background: #fef2f2;
    border-color: #fecaca;
}

.metric-card.success {
    background: #f0fdf4;
    border-color: #bbf7d0;
}

.metric-label {
    font-size: 7pt;
    font-weight: 700;
    text-transform: uppercase;
    color: #64748b;
    letter-spacing: 0.5px;
    margin-bottom: 4px;
}

.metric-val {
    font-size: 13pt;
    font-weight: 800;
    color: #0f172a;
    font-family: 'JetBrains Mono', monospace;
}

.metric-val.danger-text {
    color: #b91c1c;
}

.metric-val.success-text {
    color: #15803d;
}

.metric-val.blue-text {
    color: #1d4ed8;
}

.metric-desc {
    font-size: 7pt;
    color: #64748b;
    margin-top: 3px;
}

/* Headings */
h2 {
    font-size: 11pt;
    font-weight: 700;
    color: #0f172a;
    border-bottom: 1.5px solid #e2e8f0;
    padding-bottom: 5px;
    margin: 20px 0 10px 0;
    display: flex;
    align-items: center;
    gap: 8px;
}

h2 .section-num {
    background: #0f172a;
    color: #fff;
    font-size: 7.5pt;
    font-weight: 800;
    padding: 2px 7px;
    border-radius: 3px;
}

h3 {
    font-size: 9.5pt;
    font-weight: 700;
    color: #1e293b;
    margin: 14px 0 6px 0;
}

p {
    margin: 0 0 10px 0;
    text-align: justify;
}

/* Callout Alert Boxes */
.alert-box {
    padding: 10px 14px;
    border-radius: 6px;
    margin: 14px 0;
    font-size: 8.5pt;
    line-height: 1.45;
}

.alert-danger {
    background-color: #fef2f2;
    border-left: 4px solid #ef4444;
    color: #991b1b;
}

.alert-warning {
    background-color: #fffbeb;
    border-left: 4px solid #f59e0b;
    color: #92400e;
}

.alert-info {
    background-color: #eff6ff;
    border-left: 4px solid #3b82f6;
    color: #1e40af;
}

.alert-success {
    background-color: #f0fdf4;
    border-left: 4px solid #10b981;
    color: #065f46;
}

/* Tables */
table {
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0 16px 0;
    font-size: 8pt;
}

th {
    background-color: #0f172a;
    color: #ffffff;
    font-weight: 600;
    text-align: left;
    padding: 7px 9px;
    letter-spacing: 0.3px;
}

td {
    padding: 6px 9px;
    border-bottom: 1px solid #e2e8f0;
    vertical-align: middle;
}

tr:nth-child(even) td {
    background-color: #f8fafc;
}

.num-cell {
    text-align: right;
    font-family: 'JetBrains Mono', monospace;
    font-size: 8pt;
}

.bold-row td {
    font-weight: 700;
    background-color: #f1f5f9 !important;
    border-top: 1.5px solid #cbd5e1;
    border-bottom: 1.5px solid #94a3b8;
}

/* Cards & Lists */
.card-item {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 10px 12px;
    margin-bottom: 10px;
    page-break-inside: avoid;
}

.card-item-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 6px;
}

.card-item-title {
    font-weight: 700;
    color: #0f172a;
    font-size: 9.5pt;
}

.card-tag {
    font-size: 7pt;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 3px;
    background: #e2e8f0;
    color: #334155;
}

.card-tag.blue { background: #dbeafe; color: #1e40af; }
.card-tag.green { background: #dcfce7; color: #15803d; }
.card-tag.amber { background: #fef3c7; color: #b45309; }
.card-tag.red { background: #fee2e2; color: #b91c1c; }

/* Grid 2 Columns */
.grid-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin: 10px 0;
}

/* Page Break Utility */
.page-break {
    page-break-before: always;
    padding-top: 10px;
}

/* Footer note */
.footer-note {
    font-size: 7.5pt;
    color: #94a3b8;
    border-top: 1px solid #e2e8f0;
    padding-top: 8px;
    margin-top: 25px;
    display: flex;
    justify-content: space-between;
}
"""

print("Base CSS configured successfully.")
