import json
from fpdf import FPDF

def generate_rfq():
    with open("database/suppliers.json") as f:
        suppliers = json.load(f)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Request For Quotation (RFQ)", ln=True)

    for s in suppliers:
        pdf.cell(0, 10, f"Supplier: {s['name']} | Contact: {s['contact']}", ln=True)

    pdf.output("outputs/RFQ.pdf")
    print("RFQ generated: outputs/RFQ.pdf")

if __name__ == "__main__":
    generate_rfq()
