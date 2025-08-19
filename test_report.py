#!/usr/bin/env python3
"""
Teste simples para verificar geração de PDF
"""

import os
from datetime import datetime

def test_pdf():
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        
        file_path = 'test_report.pdf'
        doc = SimpleDocTemplate(file_path, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        story.append(Paragraph('Teste PDF - Kira', styles['Title']))
        story.append(Paragraph('Este é um teste simples', styles['Normal']))
        
        doc.build(story)
        print(f"PDF criado: {file_path}")
        print(f"Tamanho: {os.path.getsize(file_path)} bytes")
        
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    test_pdf()