from fpdf import FPDF
import os

def create_pdf():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=15)
    
    # Title
    pdf.cell(200, 10, txt="Aero-Research Internal Knowledge Base", ln=True, align='C')
    pdf.ln(10)
    
    pdf.set_font("Arial", size=12)
    content = """
    Project Code: Titan
    Launch Date: 2026-10-15
    Description: Project Titan is a next-generation aerospace initiative focusing on 
    sustainable orbital transportation.
    Key Personnel: Dr. Aris Thorne (Lead Engineer), Maria Velez (Head of Propulsion).
    
    Budget Details:
    The total allocated budget for Project Titan is $450 Million.
    
    Secret Facility Location:
    The primary research facility for Titan is located in Svalbard, Norway.
    """
    
    for line in content.split('\n'):
        pdf.cell(200, 10, txt=line.strip(), ln=True, align='L')
        
    os.makedirs("data", exist_ok=True)
    pdf.output("data/sample_knowledge.pdf")
    print("Mock PDF created at data/sample_knowledge.pdf")

if __name__ == "__main__":
    create_pdf()
