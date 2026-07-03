from datetime import datetime
from typing import List

# Optional import of FPDF to prevent compilation issues
try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False

if FPDF_AVAILABLE:
    class ProspectIQPDF(FPDF):
        """Custom PDF layout class for ProspectIQ reports."""
        
        def header(self):
            # Draw header block
            self.set_fill_color(26, 26, 46)  # Dark Blue #1A1A2E
            self.rect(0, 0, 210, 20, 'F')
            
            self.set_text_color(255, 255, 255)
            self.set_font("Helvetica", style="B", size=10)
            self.cell(0, -10, "PROSPECTIQ SALES INTELLIGENCE REPORT", ln=1, align="L")
            
        def footer(self):
            self.set_y(-15)
            self.set_text_color(150, 150, 150)
            self.set_font("Helvetica", size=8)
            self.cell(0, 10, f"Page {self.page_no()} of {{nb}} | Generated on {datetime.now().strftime('%Y-%m-%d')}", align="R")

def generate_pdf_report(run, prospects: List) -> bytes:
    """Compiles run summary and lead cards into a formatted PDF stream."""
    if not FPDF_AVAILABLE:
        print("[WARNING] fpdf package is not installed. Returning simulated PDF bytes content.")
        return b"%PDF-1.4 Mock ProspectIQ PDF Sourced Leads Report Bytes"
        
    pdf = ProspectIQPDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Title Block
    pdf.set_text_color(26, 26, 46)
    pdf.set_font("Helvetica", style="B", size=18)
    pdf.ln(15)
    pdf.cell(0, 10, "Executive Discovery Report", ln=1)
    
    pdf.set_text_color(100, 100, 100)
    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 6, f"Run ID: #{run.id} | Target ICP Config ID: {run.icp_config_id}", ln=1)
    pdf.ln(5)
    
    # Run stats grid
    pdf.set_fill_color(248, 249, 250)
    pdf.set_text_color(50, 50, 50)
    pdf.set_font("Helvetica", style="B", size=11)
    pdf.cell(0, 8, "  Discovery Performance Summary", ln=1, fill=True)
    
    pdf.set_font("Helvetica", size=9)
    pdf.cell(95, 6, f"  Total Sourced Companies: {run.companies_found}", border="B")
    pdf.cell(95, 6, f"Total Sourced Contacts: {run.contacts_found}", border="B", ln=1)
    pdf.cell(95, 6, f"  Approved Prospects: {run.prospects_approved}", border="B")
    pdf.cell(95, 6, f"Job Run Status: {run.status.upper()}", border="B", ln=1)
    pdf.ln(10)
    
    # Loop over prospects and draw card blocks
    pdf.set_font("Helvetica", style="B", size=13)
    pdf.set_text_color(26, 26, 46)
    pdf.cell(0, 8, "Approved B2B SaaS Leads Deck", ln=1)
    pdf.ln(2)
    
    for idx, p in enumerate(prospects, 1):
        comp = p.company
        cont = p.contact
        
        # Check if we need to add page to prevent overflowing footers
        if pdf.get_y() > 220:
            pdf.add_page()
            pdf.ln(15)
            
        pdf.set_fill_color(240, 240, 245)
        pdf.set_font("Helvetica", style="B", size=11)
        pdf.set_text_color(99, 102, 241) # Indigo #6366F1
        comp_name = comp.name if comp else "Unknown SaaS"
        score = comp.icp_score if comp else 0
        pdf.cell(0, 8, f"  {idx}. {comp_name}  (Match Score: {score}%)", ln=1, fill=True)
        
        pdf.set_font("Helvetica", size=9)
        pdf.set_text_color(60, 60, 60)
        
        # Details grid
        pdf.cell(95, 6, f"  Website: {comp.website if comp else 'N/A'}")
        pdf.cell(95, 6, f"Seniority: {cont.seniority if cont else 'Manager'}", ln=1)
        
        pdf.cell(95, 6, f"  Sectors: {comp.industry if comp else 'N/A'}")
        pdf.cell(95, 6, f"HQ Location: {comp.hq_location if comp else 'N/A'}", ln=1)
        
        pdf.cell(95, 6, f"  Contact: {cont.full_name if cont else 'N/A'} ({cont.job_title if cont else 'N/A'})")
        pdf.cell(95, 6, f"Verified Email: {cont.email if cont else 'N/A'}", ln=1)
        
        pdf.set_font("Helvetica", style="B", size=9)
        pdf.cell(0, 6, "  Outreach Advice & Executive Summary:", ln=1)
        
        pdf.set_font("Helvetica", style="I", size=8.5)
        summary = p.executive_summary if p.executive_summary else "N/A"
        angle = p.outreach_angle if p.outreach_angle else "N/A"
        
        # Multi_cell to handle text wrapping
        pdf.multi_cell(0, 4.5, f"  Summary: {summary}\n  Angle: {angle}", border="L")
        
        pdf.ln(5)
        
    return bytes(pdf.output())
