import os
import subprocess
import sys

# Ensure python-docx is installed
try:
    import docx
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.style import WD_STYLE_TYPE
except ImportError:
    print("Installing python-docx...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
    import docx
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.style import WD_STYLE_TYPE

def create_blueprint():
    # File paths
    base_dir = r"c:\Users\SubhashRemani\OneDrive - Ausnutria Middle East\WorkFiles\ANME\Antigravity\eCom Reco 1.1"
    docs_dir = os.path.join(base_dir, "docs")
    if not os.path.exists(docs_dir):
        os.makedirs(docs_dir)
    
    doc_path = os.path.join(docs_dir, "eCom_Reconciliation_Blueprint.docx")

    # Images
    img_dashboard = r"C:\Users\SubhashRemani\.gemini\antigravity\brain\f9957e4d-b320-461b-869c-19214395b0d6\dashboard_mockup_1772172785950.png"
    img_wizard = r"C:\Users\SubhashRemani\.gemini\antigravity\brain\f9957e4d-b320-461b-869c-19214395b0d6\wizard_mockup_1772172802068.png"
    img_errors = r"C:\Users\SubhashRemani\.gemini\antigravity\brain\f9957e4d-b320-461b-869c-19214395b0d6\shopify_errors_1772172819808.png"

    # Create Document
    doc = docx.Document()
    
    # Custom Styles
    styles = doc.styles
    h1_style = styles['Heading 1']
    h1_font = h1_style.font
    h1_font.name = 'Arial'
    h1_font.size = Pt(16)
    h1_font.bold = True
    h1_font.color.rgb = RGBColor(15, 118, 110) # Teal

    h2_style = styles['Heading 2']
    h2_font = h2_style.font
    h2_font.name = 'Arial'
    h2_font.size = Pt(14)
    h2_font.bold = True
    h2_font.color.rgb = RGBColor(20, 184, 166)

    # Title
    title = doc.add_heading('e-Commerce Reconciliation Solution Blueprint', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph('Version 1.0 (Reverse Engineered from Prototype)\n', style='Subtitle')

    # Introduction
    doc.add_heading('1. Executive Summary', level=1)
    doc.add_paragraph(
        "This document outlines the blueprint for the e-Commerce Reconciliation application, reverse-engineered from the current prototype. "
        "The solution bridges the gap between Shopify generic e-commerce payments (processed via Adyen) and the centralized SAP ERP system by providing an automated and user-friendly interface. "
        "While the original prototype leveraged JSON downloads for manual SAP importing, this blueprint defines the methodology for direct integration using the SAP Service Layer."
    )

    # Architecture
    doc.add_heading('2. System Architecture & Integration Workflow', level=1)
    doc.add_paragraph("The overall architecture covers three distinct data flows:")
    doc.add_paragraph("1. Shopify to Integration DB (BPA): Orders are actively synchronized to the ERP. Failures and pending statuses are logged in the integration database.", style='List Bullet')
    doc.add_paragraph("2. Adyen Payments to Reco App: Daily payment settlements provide gross debit, net credit, and specific settlement references per transaction.", style='List Bullet')
    doc.add_paragraph("3. SAP ERP to Reco App: Open GL entries representing sales mapping against respective customer/ledger accounts are fetched natively via SAP Service Layer.", style='List Bullet')

    doc.add_heading('2.1 SAP Service Layer Integration (Target State)', level=2)
    sl_par = doc.add_paragraph()
    sl_par.add_run("The future state deprecates JSON downloads. ").bold = True
    sl_par.add_run(
        "Instead, the backend (FastAPI) will authenticate securely with the SAP Service Layer. "
        "Journal Entries and Internal Reconciliations will be formulated as JSON payloads and dispatched directly via HTTP POST requests to the SAP Service Layer endpoints:"
    )
    doc.add_paragraph("- Post Journal Entries: POST /b1s/v1/JournalEntries", style='List Bullet')
    doc.add_paragraph("- Internal Reconciliation: POST /b1s/v1/InternalReconciliationsService_Add", style='List Bullet')
    
    # UI Screens
    doc.add_heading('3. User Interface Mockups & Logic', level=1)

    doc.add_heading('3.1 Primary Reconciliation Dashboard', level=2)
    doc.add_paragraph(
        "The application dashboard summarizes overall processing logic. "
        "It categorizes incoming data into Matched, Pending Payments (Shopify), SAP Integration Errors, and Pending SAP Reconciliation."
    )
    if os.path.exists(img_dashboard):
        doc.add_picture(img_dashboard, width=Inches(6.0))
        p = doc.add_paragraph('Figure 1: Main Reconciliation Dashboard')
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading('3.2 SAP Posting Wizard (Direct Integration)', level=2)
    doc.add_paragraph(
        "Reconciliation happens through a 3-step automated wizard. "
        "Step 1 identifies net sales. Step 2 isolates Adyen charges and posts them to the designated GL Account. "
        "Step 3 internally reconciles the sales invoices and the Adyen charge journal entry in SAP to close the open ledger."
    )
    if os.path.exists(img_wizard):
        doc.add_picture(img_wizard, width=Inches(6.0))
        p = doc.add_paragraph('Figure 2: Automated 3-Step SAP Posting Wizard')
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading('3.3 Integration Exceptions & Error Handling', level=2)
    doc.add_paragraph(
        "Errors resulting from Shopify data syncing issues (BPA) are logged and monitored. "
        "This allows the finance and IT teams to swiftly re-sync or manually adjust transactions that failed to propagate to SAP."
    )
    if os.path.exists(img_errors):
        doc.add_picture(img_errors, width=Inches(6.0))
        p = doc.add_paragraph('Figure 3: Shopify Integration and Error Monitoring')
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Data Map
    doc.add_heading('4. Target Data Mapping', level=1)
    table = doc.add_table(rows=1, cols=3)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'SAP Component'
    hdr_cells[1].text = 'Service Layer Object'
    hdr_cells[2].text = 'Mapping Strategy'
    
    row_cells = table.add_row().cells
    row_cells[0].text = 'Net Sales Record'
    row_cells[1].text = 'InternalReconciliation'
    row_cells[2].text = 'Match TransId/TransRowId to codCredit and codDebit elements'

    row_cells2 = table.add_row().cells
    row_cells2[0].text = 'Adyen Vendor Charges'
    row_cells2[1].text = 'JournalEntry (JDT1)'
    row_cells2[2].text = 'Debit: Charges GL Account. Credit: Adyen Vendor ShortName.'

    doc.add_paragraph("\nDocument automatically generated based on the prototype solution.")

    doc.save(doc_path)
    print(f"Blueprint successfully created at: {doc_path}")

if __name__ == "__main__":
    create_blueprint()
