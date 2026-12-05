import os
import sys
from playwright.sync_api import sync_playwright

output_dir = r"C:\Users\jonat\Desktop\Oportunidades"
os.makedirs(output_dir, exist_ok=True)

# Shared CSS for Playwright PDF rendering
CSS_STYLE = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600;700&display=swap');

@page {
    size: A4 portrait;
    margin: 15mm 15mm 15mm 15mm;
    @bottom-right {
        content: counter(page) " / " counter(pages);
        font-family: 'Inter', sans-serif;
        font-size: 8pt;
        color: #94a3b8;
    }
}

* {
    box-sizing: border-box;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
}

body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    font-size: 9pt;
    line-height: 1.45;
    color: #1e293b;
    background: #ffffff;
    margin: 0;
    padding: 0;
}

/* Header */
.prospect-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2px solid #0f172a;
    padding-bottom: 10px;
    margin-bottom: 16px;
}

.brand-box {
    display: flex;
    align-items: center;
    gap: 12px;
}

.brand-icon {
    width: 40px;
    height: 40px;
    background: linear-gradient(135deg, #0f172a 0%, #1e40af 100%);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ffffff;
    font-weight: 900;
    font-size: 19px;
    letter-spacing: -0.5px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.15);
}

.brand-name {
    font-size: 18pt;
    font-weight: 900;
    color: #0f172a;
    letter-spacing: -0.5px;
    line-height: 1;
}

.brand-name span {
    color: #2563eb;
}

.brand-tagline {
    font-size: 7pt;
    font-weight: 700;
    text-transform: uppercase;
    color: #64748b;
    letter-spacing: 0.8px;
    margin-top: 2px;
}

.doc-info {
    text-align: right;
}

.doc-badge {
    background: #0f172a;
    color: #ffffff;
    font-size: 7pt;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    display: inline-block;
}

.doc-meta {
    font-size: 7pt;
    color: #64748b;
    margin-top: 3px;
    font-family: 'JetBrains Mono', monospace;
}

/* Title banner */
.title-banner {
    background: #f8fafc;
    border-left: 4px solid #2563eb;
    border-top: 1px solid #e2e8f0;
    border-right: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
    padding: 12px 14px;
    border-radius: 0 6px 6px 0;
    margin-bottom: 16px;
}

.title-banner h1 {
    font-size: 13pt;
    font-weight: 800;
    color: #0f172a;
    margin: 0 0 4px 0;
    line-height: 1.25;
}

.title-banner p {
    font-size: 8pt;
    color: #475569;
    margin: 0;
    line-height: 1.35;
}

/* Metric KPI Cards */
.kpi-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-bottom: 16px;
}

.kpi-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 8px 10px;
}

.kpi-card.alert-card {
    background: #fef2f2;
    border-color: #fecaca;
}

.kpi-card.blue-card {
    background: #eff6ff;
    border-color: #bfdbfe;
}

.kpi-card.green-card {
    background: #f0fdf4;
    border-color: #bbf7d0;
}

.kpi-title {
    font-size: 6.5pt;
    font-weight: 700;
    text-transform: uppercase;
    color: #64748b;
    letter-spacing: 0.5px;
    margin-bottom: 3px;
}

.kpi-value {
    font-size: 11.5pt;
    font-weight: 800;
    color: #0f172a;
    font-family: 'JetBrains Mono', monospace;
}

.kpi-sub {
    font-size: 6.8pt;
    color: #64748b;
    margin-top: 2px;
}

/* Section Headings */
h2 {
    font-size: 10pt;
    font-weight: 800;
    color: #0f172a;
    border-bottom: 1.5px solid #e2e8f0;
    padding-bottom: 4px;
    margin: 16px 0 8px 0;
    display: flex;
    align-items: center;
    gap: 6px;
}

h2 .num {
    background: #0f172a;
    color: #fff;
    font-size: 7pt;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 3px;
}

h3 {
    font-size: 8.5pt;
    font-weight: 700;
    color: #1e293b;
    margin: 10px 0 4px 0;
}

p {
    margin: 0 0 8px 0;
    text-align: justify;
}

/* Tables */
table {
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 12px 0;
    font-size: 7.8pt;
}

th {
    background: #0f172a;
    color: #ffffff;
    font-weight: 600;
    padding: 6px 8px;
    text-align: left;
    font-size: 7.5pt;
}

td {
    padding: 5px 8px;
    border-bottom: 1px solid #e2e8f0;
    vertical-align: middle;
}

tr:nth-child(even) td {
    background: #f8fafc;
}

.num-r {
    text-align: right;
    font-family: 'JetBrains Mono', monospace;
}

.row-total td {
    font-weight: 700;
    background: #f1f5f9 !important;
    border-top: 1.5px solid #cbd5e1;
    border-bottom: 1.5px solid #94a3b8;
}

/* Alerts */
.callout {
    padding: 8px 12px;
    border-radius: 5px;
    margin: 10px 0;
    font-size: 8pt;
    line-height: 1.4;
}

.callout-danger {
    background: #fef2f2;
    border-left: 3.5px solid #ef4444;
    color: #991b1b;
}

.callout-warning {
    background: #fffbeb;
    border-left: 3.5px solid #f59e0b;
    color: #92400e;
}

.callout-info {
    background: #eff6ff;
    border-left: 3.5px solid #3b82f6;
    color: #1e40af;
}

.callout-success {
    background: #f0fdf4;
    border-left: 3.5px solid #10b981;
    color: #065f46;
}

/* Card Boxes */
.feature-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 9px 11px;
    margin-bottom: 8px;
    page-break-inside: avoid;
}

.feature-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 4px;
}

.feature-title {
    font-weight: 700;
    color: #0f172a;
    font-size: 8.5pt;
}

.pill-tag {
    font-size: 6.5pt;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 3px;
    background: #e2e8f0;
    color: #334155;
    text-transform: uppercase;
}

.pill-blue { background: #dbeafe; color: #1e40af; }
.pill-green { background: #dcfce7; color: #15803d; }
.pill-amber { background: #fef3c7; color: #b45309; }
.pill-red { background: #fee2e2; color: #b91c1c; }

.two-col {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin: 8px 0;
}

.page-break {
    page-break-before: always;
    padding-top: 8px;
}

.footer-bar {
    font-size: 7pt;
    color: #94a3b8;
    border-top: 1px solid #e2e8f0;
    padding-top: 6px;
    margin-top: 16px;
    display: flex;
    justify-content: space-between;
}
"""

print("Writing files...")
