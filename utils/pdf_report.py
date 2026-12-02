import os
from fpdf import FPDF


def generate_prediction_report(prediction, output_path):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'Used Car Valuation Report', ln=True, align='C')
    pdf.ln(10)
    pdf.set_font('Arial', '', 12)
    for key, value in prediction.items():
        if value is None:
            continue
        pdf.cell(0, 8, f'{key}: {value}', ln=True)
    pdf.output(output_path)
    return output_path
