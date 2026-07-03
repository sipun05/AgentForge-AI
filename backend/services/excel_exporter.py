import io
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, PieChart, Reference
from typing import List

def generate_excel_workbook(prospects: List) -> bytes:
    """Generates a professional multi-sheet Excel workbook from approved prospects."""
    wb = Workbook()
    
    # Define styles
    header_fill = PatternFill(start_color="1A1A2E", end_color="1A1A2E", fill_type="solid")
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    
    row_alt_fill = PatternFill(start_color="F8F9FA", end_color="F8F9FA", fill_type="solid")
    row_white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    
    font_regular = Font(name="Segoe UI", size=10, color="333333")
    font_bold = Font(name="Segoe UI", size=10, bold=True, color="333333")
    font_hyperlink = Font(name="Segoe UI", size=10, color="0000FF", underline="single")
    
    border_thin = Border(
        left=Side(style='thin', color='DDDDDD'),
        right=Side(style='thin', color='DDDDDD'),
        top=Side(style='thin', color='DDDDDD'),
        bottom=Side(style='thin', color='DDDDDD')
    )
    
    # --- Sheet 1: Prospects Overview ---
    ws1 = wb.active
    ws1.title = "Prospects Overview"
    ws1.views.sheetView[0].showGridLines = True
    
    headers1 = ["Rank", "Company", "Industry", "Employees", "HQ Location", "Funding Stage", "ICP Score", "Trigger Type", "Status"]
    ws1.append(headers1)
    
    # Style headers
    for col_num, header in enumerate(headers1, 1):
        cell = ws1.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border_thin
    
    # Populating rows
    for idx, p in enumerate(prospects, 1):
        comp = p.company
        row_values = [
            idx,
            comp.name if comp else "Unknown",
            comp.industry if comp else "SaaS",
            comp.employee_count if comp else 0,
            comp.hq_location if comp else "USA",
            comp.funding_stage if comp else "N/A",
            comp.icp_score if comp else 0,
            comp.trigger_type if comp else "News",
            p.status.upper()
        ]
        ws1.append(row_values)
        
        # Style rows and apply conditional formatting on ICP Score (col 7)
        row_num = idx + 1
        is_alt = (idx % 2 == 0)
        current_fill = row_alt_fill if is_alt else row_white_fill
        
        for col_num in range(1, len(headers1) + 1):
            cell = ws1.cell(row=row_num, column=col_num)
            cell.font = font_regular
            cell.fill = current_fill
            cell.border = border_thin
            cell.alignment = Alignment(vertical="center")
            
            # Align numbers center
            if col_num in [1, 4, 7, 9]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                
            # Hyperlink for Company Name (col 2)
            if col_num == 2 and comp and comp.website:
                cell.value = comp.name
                cell.hyperlink = comp.website
                cell.font = font_hyperlink
                
            # ICP Score conditional coloring (col 7)
            if col_num == 7:
                score = cell.value
                if score < 40:
                    cell.fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")  # soft red
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="991B1B")
                elif score <= 70:
                    cell.fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")  # soft yellow
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="92400E")
                else:
                    cell.fill = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid")  # soft green
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="065F46")
                    
    # Auto-fit columns, freeze row 1, add filters
    ws1.freeze_panes = "A2"
    ws1.auto_filter.ref = f"A1:I{len(prospects) + 1}"
    for col in ws1.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws1.column_dimensions[col_letter].width = max(max_len + 3, 12)
        
        
    # --- Sheet 2: Target Contacts ---
    ws2 = wb.create_sheet(title="Contacts")
    ws2.views.sheetView[0].showGridLines = True
    
    headers2 = ["Company", "Contact Name", "Title", "Seniority", "Email", "Phone", "LinkedIn Profile", "Last Activity"]
    ws2.append(headers2)
    
    for col_num, header in enumerate(headers2, 1):
        cell = ws2.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border_thin
        
    for idx, p in enumerate(prospects, 1):
        comp = p.company
        cont = p.contact
        row_values = [
            comp.name if comp else "Unknown",
            cont.full_name if cont else "Unknown",
            cont.job_title if cont else "N/A",
            cont.seniority if cont else "Manager",
            cont.email if cont else "N/A",
            cont.phone if cont else "N/A",
            cont.linkedin_url if cont else "N/A",
            "Sourced B2B lead"
        ]
        ws2.append(row_values)
        
        row_num = idx + 1
        is_alt = (idx % 2 == 0)
        current_fill = row_alt_fill if is_alt else row_white_fill
        
        for col_num in range(1, len(headers2) + 1):
            cell = ws2.cell(row=row_num, column=col_num)
            cell.font = font_regular
            cell.fill = current_fill
            cell.border = border_thin
            cell.alignment = Alignment(vertical="center")
            
            # Align phone/sen center
            if col_num in [4, 6]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                
            # Mailto link (col 5)
            if col_num == 5 and cont and cont.email and cont.email != "N/A":
                cell.hyperlink = f"mailto:{cont.email}"
                cell.font = font_hyperlink
                
            # LinkedIn URL (col 7)
            if col_num == 7 and cont and cont.linkedin_url and cont.linkedin_url != "N/A":
                url = cont.linkedin_url if cont.linkedin_url.startswith("http") else f"https://{cont.linkedin_url}"
                cell.hyperlink = url
                cell.font = font_hyperlink
                
            # Seniority coloring overrides (col 4)
            if col_num == 4 and cont and cont.seniority:
                sen = cont.seniority.lower()
                if "c-suite" in sen or "cxe" in sen:
                    cell.fill = PatternFill(start_color="F3E8FF", end_color="F3E8FF", fill_type="solid")  # soft purple
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="6B21A8")
                elif "vp" in sen or "vice" in sen:
                    cell.fill = PatternFill(start_color="DBEAFE", end_color="DBEAFE", fill_type="solid")  # soft blue
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="1E40AF")
                elif "director" in sen:
                    cell.fill = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid")  # soft green
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="065F46")
                else:
                    cell.fill = PatternFill(start_color="F3F4F6", end_color="F3F4F6", fill_type="solid")  # soft gray
                    cell.font = Font(name="Segoe UI", size=10, color="374151")
                    
    ws2.freeze_panes = "A2"
    ws2.auto_filter.ref = f"A1:H{len(prospects) + 1}"
    for col in ws2.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws2.column_dimensions[col_letter].width = max(max_len + 3, 12)
        
        
    # --- Sheet 3: Outreach Plan ---
    ws3 = wb.create_sheet(title="Outreach Plan")
    ws3.views.sheetView[0].showGridLines = True
    
    headers3 = ["Company", "Contact", "Next Best Action", "Subject Line", "Outreach Angle", "Priority"]
    ws3.append(headers3)
    
    for col_num, header in enumerate(headers3, 1):
        cell = ws3.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border_thin
        
    for idx, p in enumerate(prospects, 1):
        comp = p.company
        cont = p.contact
        
        nba_icon = "📧 Email"
        if p.next_best_action == "call":
            nba_icon = "📞 Call"
        elif p.next_best_action == "linkedin":
            nba_icon = "💼 LinkedIn"
            
        priority = "High" if comp and comp.icp_score > 80 else ("Medium" if comp and comp.icp_score > 60 else "Low")
        
        row_values = [
            comp.name if comp else "Unknown",
            cont.full_name if cont else "Unknown",
            nba_icon,
            p.suggested_subject_line if p.suggested_subject_line else "Outreach",
            p.outreach_angle if p.outreach_angle else "Personalized Pitch",
            priority
        ]
        ws3.append(row_values)
        
        row_num = idx + 1
        is_alt = (idx % 2 == 0)
        current_fill = row_alt_fill if is_alt else row_white_fill
        
        for col_num in range(1, len(headers3) + 1):
            cell = ws3.cell(row=row_num, column=col_num)
            cell.font = font_regular
            cell.fill = current_fill
            cell.border = border_thin
            cell.alignment = Alignment(vertical="center")
            
            if col_num in [3, 6]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                
            # Priority color (col 6)
            if col_num == 6:
                pri = cell.value
                if pri == "High":
                    cell.fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")  # soft red
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="B91C1C")
                elif pri == "Medium":
                    cell.fill = PatternFill(start_color="FFEDD5", end_color="FFEDD5", fill_type="solid")  # soft orange
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="C2410C")
                else:
                    cell.fill = PatternFill(start_color="F3F4F6", end_color="F3F4F6", fill_type="solid")  # soft gray
                    cell.font = Font(name="Segoe UI", size=10, color="4B5563")
                    
    ws3.freeze_panes = "A2"
    ws3.auto_filter.ref = f"A1:F{len(prospects) + 1}"
    for col in ws3.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws3.column_dimensions[col_letter].width = max(max_len + 3, 12)
        
        
    # --- Sheet 4: Analytics Summary ---
    ws4 = wb.create_sheet(title="Analytics")
    ws4.views.sheetView[0].showGridLines = True
    
    # Title Block
    ws4.cell(row=1, column=1, value="PROSPECTIQ EXECUTIVE METRICS SUMMARY").font = Font(name="Segoe UI", size=14, bold=True, color="1A1A2E")
    ws4.row_dimensions[1].height = 25
    
    # Create some summary statistics table on the left
    ws4.cell(row=3, column=1, value="Metric").font = Font(name="Segoe UI", size=10, bold=True)
    ws4.cell(row=3, column=2, value="Value").font = Font(name="Segoe UI", size=10, bold=True)
    
    metrics = [
        ("Total Leads Sourced", len(prospects)),
        ("Average ICP Score", sum([p.company.icp_score for p in prospects if p.company]) / len(prospects) if prospects else 0.0),
        ("High-Priority Leads (>80)", len([p for p in prospects if p.company and p.company.icp_score > 80])),
        ("Target Contacts Identified", len([p for p in prospects if p.contact]))
    ]
    
    for idx, (m_name, m_val) in enumerate(metrics, 4):
        ws4.cell(row=idx, column=1, value=m_name).border = border_thin
        ws4.cell(row=idx, column=2, value=m_val).border = border_thin
        ws4.cell(row=idx, column=2).alignment = Alignment(horizontal="right")
        ws4.cell(row=idx, column=1).font = font_regular
        ws4.cell(row=idx, column=2).font = font_bold
        
    # Add a mock chart representation in excel
    # (Since adding chart relies on references on the same sheet, we can map to Sheet 1 columns)
    try:
        # 1. Bar Chart (ICP Scores)
        chart = BarChart()
        chart.type = "col"
        chart.style = 10
        chart.title = "ICP Scores per Target Company"
        chart.y_axis.title = "ICP Score (%)"
        chart.x_axis.title = "Company"
        
        # References (Data is in Sheet 1, column G (ICP Score), rows 2 to len+1)
        data = Reference(ws1, min_col=7, min_row=1, max_row=len(prospects)+1)
        cats = Reference(ws1, min_col=2, min_row=2, max_row=len(prospects)+1)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        
        # Add to sheet 4
        ws4.add_chart(chart, "D3")
    except Exception:
        pass  # Gracefully ignore charts compilation if columns are empty
        
    ws4.column_dimensions['A'].width = 30
    ws4.column_dimensions['B'].width = 15
    
    # Save to buffer
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
