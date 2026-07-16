"""
Module d'exportation des données vers Excel et PDF
"""
import os
import logging
from datetime import datetime
import pandas as pd

logger = logging.getLogger(__name__)


class Exporter:
    """Classe pour exporter les données en Excel et PDF"""
    
    @staticmethod
    def to_excel(data, filename=None, sheet_name="Données"):
        """Exporte des données génériques vers Excel"""
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill
            from openpyxl.utils.dataframe import dataframe_to_rows
            
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"export_{timestamp}.xlsx"
            
            if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
                df = pd.DataFrame(data)
            elif hasattr(data, 'to_excel'):
                data.to_excel(filename, index=False)
                return filename
            elif isinstance(data, dict):
                df = pd.DataFrame([data])
            else:
                df = pd.DataFrame(data)
            
            df.to_excel(filename, sheet_name=sheet_name, index=False)
            logger.info(f"✅ Export Excel réussi: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"❌ Erreur export Excel: {e}")
            raise
    
    @staticmethod
    def to_pdf(data, filename=None):
        """Exporte des données génériques vers PDF"""
        try:
            from reportlab.lib.pagesizes import letter, landscape
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
            from reportlab.lib.units import inch
            
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"export_{timestamp}.pdf"
            
            doc = SimpleDocTemplate(filename, pagesize=landscape(letter))
            elements = []
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#0F172A'),
                alignment=1,
                spaceAfter=20
            )
            
            date_style = ParagraphStyle(
                'DateStyle',
                parent=styles['Normal'],
                fontSize=10,
                textColor=colors.HexColor('#64748B'),
                alignment=2,
                spaceAfter=20
            )
            
            title = Paragraph("Liste des demandes", title_style)
            elements.append(title)
            
            date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
            date_paragraph = Paragraph(f"Exporté le {date_str}", date_style)
            elements.append(date_paragraph)
            
            elements.append(Spacer(1, 0.2 * inch))
            
            if isinstance(data, list) and len(data) > 0:
                if isinstance(data[0], dict):
                    headers = list(data[0].keys())
                    table_data = [headers]
                    for row in data:
                        table_data.append([str(row.get(h, '')) for h in headers])
                else:
                    table_data = data
            elif hasattr(data, 'values'):
                table_data = [data.columns.tolist()] + data.values.tolist()
            else:
                table_data = [[str(data)]]
            
            table = Table(table_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4F46E5')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8FAFC')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E2E8F0')),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            elements.append(table)
            doc.build(elements)
            logger.info(f"✅ Export PDF réussi: {filename}")
            return filename
            
        except ImportError:
            logger.warning("⚠️ ReportLab non installé, export Excel à la place")
            return Exporter.to_excel(data, filename.replace('.pdf', '.xlsx') if filename else None)
        except Exception as e:
            logger.error(f"❌ Erreur export PDF: {e}")
            raise
    
    @staticmethod
    def export_demandes_to_excel(demandes, filename=None, titre=None):
        """Exporte les demandes vers Excel avec titre personnalisé"""
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
            from openpyxl.utils.dataframe import dataframe_to_rows
            
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"demandes_export_{timestamp}.xlsx"
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Demandes"
            
            row = 1
            max_cols = 8
            
            if titre:
                ws.merge_cells(f'A{row}:{chr(ord("A") + max_cols - 1)}{row}')
                cell = ws.cell(row=row, column=1, value=titre)
                cell.font = Font(size=16, bold=True, color="0F172A")
                cell.alignment = Alignment(horizontal='center', vertical='center')
                row += 1
                
                date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
                ws.merge_cells(f'A{row}:{chr(ord("A") + max_cols - 1)}{row}')
                cell = ws.cell(row=row, column=1, value=f"Exporté le {date_str}")
                cell.font = Font(size=10, color="64748B")
                cell.alignment = Alignment(horizontal='right', vertical='center')
                row += 1
                
                row += 1
            
            if isinstance(demandes, list) and len(demandes) > 0 and isinstance(demandes[0], dict):
                headers = list(demandes[0].keys())
                max_cols = len(headers)
                
                for col, header in enumerate(headers, 1):
                    cell = ws.cell(row=row, column=col, value=header)
                    cell.font = Font(bold=True, color="FFFFFF", size=11)
                    cell.fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                
                data_start_row = row
                row += 1
                
                for item in demandes:
                    for col, header in enumerate(headers, 1):
                        ws.cell(row=row, column=col, value=str(item.get(header, '')))
                    row += 1
                
                for col in range(1, len(headers) + 1):
                    max_length = 0
                    for r in range(data_start_row, row):
                        cell_value = ws.cell(row=r, column=col).value
                        if cell_value:
                            max_length = max(max_length, len(str(cell_value)))
                    column_letter = ws.cell(row=data_start_row, column=col).column_letter
                    ws.column_dimensions[column_letter].width = min(max_length + 4, 50)
            else:
                df = pd.DataFrame(demandes)
                for r in dataframe_to_rows(df, index=False, header=True):
                    ws.append(r)
            
            wb.save(filename)
            logger.info(f"✅ Export Excel réussi: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"❌ Erreur export Excel: {e}")
            raise
    
    @staticmethod
    def export_demandes_to_pdf(demandes, filename=None, titre=None):
        """Exporte les demandes vers PDF avec titre personnalisé"""
        try:
            from reportlab.lib.pagesizes import letter, landscape
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
            from reportlab.lib.units import inch
            
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"demandes_export_{timestamp}.pdf"
            
            doc = SimpleDocTemplate(filename, pagesize=landscape(letter))
            elements = []
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#0F172A'),
                alignment=1,
                spaceAfter=10
            )
            
            date_style = ParagraphStyle(
                'DateStyle',
                parent=styles['Normal'],
                fontSize=10,
                textColor=colors.HexColor('#64748B'),
                alignment=2,
                spaceAfter=20
            )
            
            if titre:
                title = Paragraph(titre, title_style)
            else:
                title = Paragraph("Liste des demandes", title_style)
            elements.append(title)
            
            date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
            date_paragraph = Paragraph(f"Exporté le {date_str}", date_style)
            elements.append(date_paragraph)
            
            elements.append(Spacer(1, 0.2 * inch))
            
            if isinstance(demandes, list) and len(demandes) > 0:
                if isinstance(demandes[0], dict):
                    headers = list(demandes[0].keys())
                    table_data = [headers]
                    for row in demandes:
                        table_data.append([str(row.get(h, '')) for h in headers])
                else:
                    table_data = demandes
            elif hasattr(demandes, 'values'):
                table_data = [demandes.columns.tolist()] + demandes.values.tolist()
            else:
                table_data = [[str(demandes)]]
            
            table = Table(table_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4F46E5')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8FAFC')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
                ('FONTSIZE', (0, 1), (-1, -1), 7),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ]))
            
            elements.append(table)
            doc.build(elements)
            logger.info(f"✅ Export PDF réussi: {filename}")
            return filename
            
        except ImportError:
            logger.warning("⚠️ ReportLab non installé, export Excel à la place")
            return Exporter.export_demandes_to_excel(demandes, filename.replace('.pdf', '.xlsx') if filename else None, titre)
        except Exception as e:
            logger.error(f"❌ Erreur export PDF: {e}")
            raise


exporter = Exporter()