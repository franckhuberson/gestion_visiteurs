"""
Module d'exportation des données vers Excel
SIGB-CI
"""
import os
import logging
from datetime import datetime
import pandas as pd

logger = logging.getLogger(__name__)


class Exporter:
    """Classe pour exporter les données en Excel"""
    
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
                data.to_excel(filename, index=False) # type: ignore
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
    def export_demandes_to_excel(demandes, filename=None, titre=None):
        """
        Exporte les demandes vers Excel avec titre personnalisé
        
        Colonnes exportées (9 colonnes):
        - Client (Nom + Prénom)
        - Email
        - Téléphone
        - Profession
        - Pièce d'identité (nom du fichier image)
        - Type de demande
        - Description
        - Statut
        - Date
        """
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill
            from openpyxl.utils.dataframe import dataframe_to_rows
            
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"demandes_export_{timestamp}.xlsx"
            
            wb = Workbook()
            ws = wb.active
            assert ws is not None
            ws.title = "Demandes"
            
            row = 1
            
            # Définir les colonnes (9 colonnes)
            nb_cols = 9
            col_letters = [chr(ord('A') + i) for i in range(nb_cols)]
            
            if titre:
                assert ws is not None
                ws.merge_cells(f'A{row}:{col_letters[-1]}{row}')
                cell = ws.cell(row=row, column=1, value=titre)
                cell.font = Font(size=16, bold=True, color="0F172A")
                cell.alignment = Alignment(horizontal='center', vertical='center')
                row += 1
                
                date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
                ws.merge_cells(f'A{row}:{col_letters[-1]}{row}')
                cell = ws.cell(row=row, column=1, value=f"Exporté le {date_str}")
                cell.font = Font(size=10, color="64748B")
                cell.alignment = Alignment(horizontal='right', vertical='center')
                row += 1
                
                row += 1
            
            if isinstance(demandes, list) and len(demandes) > 0 and isinstance(demandes[0], dict):
                headers = list(demandes[0].keys())
                
                # En-têtes
                for col, header in enumerate(headers, 1):
                    cell = ws.cell(row=row, column=col, value=header)
                    cell.font = Font(bold=True, color="FFFFFF", size=11)
                    cell.fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                
                data_start_row = row
                row += 1
                
                # Données
                for item in demandes:
                    for col, header in enumerate(headers, 1):
                        value = item.get(header, '')
                        ws.cell(row=row, column=col, value=str(value) if value is not None else '')
                    row += 1
                
                # Ajuster la largeur des colonnes
                for col in range(1, len(headers) + 1):
                    max_length = 0
                    for r in range(data_start_row, row):
                        cell_value = ws.cell(row=r, column=col).value
                        if cell_value:
                            max_length = max(max_length, len(str(cell_value)))
                    adjusted_width = min(max(max_length + 4, 12), 50)
                    column_letter = ws.cell(row=data_start_row, column=col).column_letter # type: ignore
                    ws.column_dimensions[column_letter].width = adjusted_width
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


exporter = Exporter()