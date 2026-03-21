from fpdf import FPDF

def generate_product_report():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=14)
    pdf.cell(0, 10, "EBooster Titan-X Technical Report", ln=True)

    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 8,
    """
    Product: EBooster Titan-X
    Category: Corporate Rugged Smart Device
    Material: Titanium + Shock Rubber
    Design: Reinforced corners, embedded display
    Manufacturing: ODM Contract Assembly
    Target cost: USD 180 - 300
    """)

    pdf.output("outputs/Product_Report.pdf")
    print("Product report generated.")

if __name__ == "__main__":
    generate_product_report()
