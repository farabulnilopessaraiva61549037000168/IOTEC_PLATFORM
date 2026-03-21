from docx import Document
from datetime import datetime

def generate_report(engine):

    doc = Document()

    doc.add_heading("Relatório Estratégico Internacional",0)

    doc.add_paragraph(f"Data: {datetime.now()}")

    doc.add_heading("Perfis de Países", level=1)

    for p in engine.country_profiles():

        doc.add_paragraph(
            f'{p["name"]} - {p["region"]} - prioridade {p["priority"]}'
        )

    doc.add_heading("Relações Bilaterais", level=1)

    for r in engine.bilateral_matrix():

        doc.add_paragraph(r)

    file = f"output/report_{datetime.now().timestamp()}.docx"

    doc.save(file)

    return file