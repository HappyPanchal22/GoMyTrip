# utils/pdf_generator.py
from fpdf import FPDF
import re

class ItineraryPDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 20)
        self.set_text_color(50, 50, 150) # Professional Blue
        self.cell(0, 15, 'GoMyTrip: AI Travel Agent', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128) # Grey
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def clean_text(text):
    """
    Removes emojis and special characters that break FPDF.
    """
    # 1. Replace specific markdown headers/bullets with clean text
    text = text.replace("### ", "").replace("## ", "")
    
    # 2. Encode to ASCII to strip emojis, then decode back
    # This turns "✈️ Feasibility" into "?? Feasibility", then we remove the ?
    text = text.encode('ascii', 'ignore').decode('ascii')
    return text.strip()

def generate_trip_pdf(trip_details: str):
    """
    Parses Markdown-like text and renders a styled PDF.
    """
    pdf = ItineraryPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Process line by line
    for line in trip_details.split('\n'):
        line = clean_text(line)
        if not line:
            pdf.ln(2) # Small gap for empty lines
            continue
            
        # --- 1. HEADERS (Trip Feasibility, etc.) ---
        # We detect headers if they were originally ### or if they are in the list of known sections
        if any(x in line for x in ["Trip Feasibility", "Transportation", "Stay Options", "Activities", "Budget Breakdown"]):
            pdf.ln(5)
            pdf.set_font("Arial", "B", 14)
            pdf.set_text_color(0, 0, 0) # Black
            pdf.set_fill_color(230, 230, 230) # Light Grey Background
            pdf.cell(0, 8, line, 0, 1, 'L', fill=True)
            pdf.ln(2)
            
        # --- 2. BULLET POINTS ---
        elif line.strip().startswith("*") or line.strip().startswith("-"):
            pdf.set_font("Arial", "", 11)
            pdf.set_text_color(50)
            
            # Clean the bullet char
            clean_line = line.strip().lstrip("*- ").strip()
            
            # Check for BOLD text inside the bullet (e.g., **Status:**)
            # Simple parser: Split by **
            parts = line.split("**")
            
            # Draw bullet
            pdf.set_x(15) # Indent
            pdf.write(8, chr(149) + " ") # Dot bullet
            
            # Loop through parts to bold the right ones
            for i, part in enumerate(parts):
                clean_part = part.replace("*", "").strip()
                if not clean_part: continue
                
                # Odd segments (1, 3, 5...) were inside **stars** -> Make BOLD
                if i % 2 == 1: 
                    pdf.set_font("Arial", "B", 11)
                    pdf.write(8, clean_part + " ")
                else:
                    pdf.set_font("Arial", "", 11)
                    pdf.write(8, clean_part + " ")
            pdf.ln()

        # --- 3. NORMAL TEXT ---
        else:
            pdf.set_font("Arial", "", 11)
            pdf.set_text_color(0)
            pdf.multi_cell(0, 6, line)
            
    return pdf.output(dest='S').encode('latin-1')