"""
Módulo de exportação de resultados
Suporta: Excel (múltiplas abas) e PDF
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os

# Tentar importar openpyxl para Excel
try:
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
    print("Aviso: openpyxl não instalado. Exportação para Excel pode ter formatação limitada.")

# Tentar importar matplotlib para gráficos (opcional)
try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

# Tentar importar reportlab para PDF
try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.enums import TA_CENTER
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    print("Aviso: reportlab não instalado. Exportação para PDF desabilitada.")


class ExportadorMCDM:
    """Classe para exportar resultados em Excel e PDF"""
    
    def __init__(self):
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.pasta_saida = "resultados"
        
        # Criar pasta de resultados se não existir
        if not os.path.exists(self.pasta_saida):
            os.makedirs(self.pasta_saida)
            print(f"📁 Pasta '{self.pasta_saida}' criada para os resultados")
        
    def exportar_excel(self, resultados: dict, nome_arquivo: str = None) -> str:
        """
        Exporta resultados para Excel com múltiplas abas
        """
        if nome_arquivo is None:
            nome_arquivo = f"resultados_mcdm_{self.timestamp}.xlsx"
        
        caminho_completo = os.path.join(self.pasta_saida, nome_arquivo)
        
        try:
            with pd.ExcelWriter(caminho_completo, engine='openpyxl') as writer:
                
                # ABA 1: Metadados
                metadados = pd.DataFrame({
                    'Informacao': ['Data da Analise', 'Ferramenta', 'Versao', 'Metodos Utilizados'],
                    'Valor': [
                        datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                        'MCDM Tool - Fase 1',
                        '1.0',
                        ', '.join(resultados.get('metodos_utilizados', []))
                    ]
                })
                metadados.to_excel(writer, sheet_name='Metadados', index=False)
                
                # ABA 2: Matriz de Decisão Original
                if 'matriz_original' in resultados:
                    resultados['matriz_original'].to_excel(writer, sheet_name='Matriz_Decisao')
                    print(f"   ✅ Aba 'Matriz_Decisao' criada")
                
                # ABA 3: Critérios e Pesos
                if 'criterios' in resultados:
                    df_criterios = pd.DataFrame(resultados['criterios'])
                    df_criterios.to_excel(writer, sheet_name='Criterios_Pesos', index=False)
                    print(f"   ✅ Aba 'Criterios_Pesos' criada")
                
                # ABAS: Resultados de cada método
                for metodo, dados in resultados.items():
                    if metodo in ['matriz_original', 'criterios', 'metodos_utilizados', 'configuracoes', 'analise_sensibilidade']:
                        continue
                        
                    if isinstance(dados, pd.DataFrame):
                        nome_aba = str(metodo)[:31]  # Excel limita a 31 caracteres
                        dados.to_excel(writer, sheet_name=nome_aba, index=False)
                        print(f"   ✅ Aba '{nome_aba}' criada")
                
                # ABA: Análise de Sensibilidade (se disponível)
                if 'analise_sensibilidade' in resultados:
                    resultados['analise_sensibilidade'].to_excel(writer, sheet_name='Sensibilidade')
                    print(f"   ✅ Aba 'Sensibilidade' criada")
            
            print(f"\n✅ Arquivo Excel salvo com sucesso!")
            print(f"   📁 Local: {caminho_completo}")
            return caminho_completo
            
        except Exception as e:
            print(f"❌ Erro ao salvar Excel: {e}")
            return None
    
    def exportar_pdf(self, resultados: dict, nome_arquivo: str = None) -> str:
        """
        Exporta resultados para PDF
        """
        if not REPORTLAB_AVAILABLE:
            print("❌ ReportLab não instalado. Execute: pip install reportlab")
            return None
        
        if nome_arquivo is None:
            nome_arquivo = f"resultados_mcdm_{self.timestamp}.pdf"
        
        caminho_completo = os.path.join(self.pasta_saida, nome_arquivo)
        
        try:
            # Criar documento
            doc = SimpleDocTemplate(caminho_completo, pagesize=A4,
                                   rightMargin=72, leftMargin=72,
                                   topMargin=72, bottomMargin=72)
            
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'],
                                         fontSize=18, textColor=colors.HexColor('#2E4053'),
                                         alignment=TA_CENTER, spaceAfter=20)
            heading_style = ParagraphStyle('CustomHeading', parent=styles['Heading2'],
                                           fontSize=14, textColor=colors.HexColor('#2874A6'),
                                           spaceAfter=10)
            normal_style = styles['Normal']
            
            conteudo = []
            
            # Título
            conteudo.append(Paragraph("Relatorio de Analise Multicriterio", title_style))
            conteudo.append(Paragraph(f"Gerado em: {datetime.now().strftime('%d/%m/%Y as %H:%M:%S')}", normal_style))
            conteudo.append(Spacer(1, 20))
            
            # Métodos utilizados
            conteudo.append(Paragraph("1. Metodos Utilizados", heading_style))
            for metodo in resultados.get('metodos_utilizados', []):
                conteudo.append(Paragraph(f"• {metodo}", normal_style))
            conteudo.append(Spacer(1, 15))
            
            # Matriz de Decisão
            if 'matriz_original' in resultados:
                conteudo.append(Paragraph("2. Matriz de Decisao", heading_style))
                df = resultados['matriz_original']
                dados_tabela = [df.columns.tolist()] + df.values.tolist()
                tabela = Table(dados_tabela)
                tabela.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2874A6')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ]))
                conteudo.append(tabela)
                conteudo.append(Spacer(1, 15))
            
            # Resultados
            for metodo, dados in resultados.items():
                if metodo in ['matriz_original', 'criterios', 'metodos_utilizados', 'configuracoes', 'analise_sensibilidade']:
                    continue
                if isinstance(dados, pd.DataFrame) and 'Ranking' in dados.columns:
                    conteudo.append(Paragraph(f"3. Resultado: {metodo}", heading_style))
                    dados_tabela = [dados.columns.tolist()] + dados.values.tolist()
                    tabela = Table(dados_tabela)
                    estilo = TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2874A6')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ])
                    # Destacar 1º lugar
                    for i, row in dados.iterrows():
                        if row['Ranking'] == 1:
                            estilo.add('BACKGROUND', (0, i+1), (-1, i+1), colors.HexColor('#FFC000'))
                    tabela.setStyle(estilo)
                    conteudo.append(tabela)
                    conteudo.append(Spacer(1, 15))
            
            # Gerar PDF
            doc.build(conteudo)
            print(f"\n✅ PDF salvo com sucesso!")
            print(f"   📁 Local: {caminho_completo}")
            return caminho_completo
            
        except Exception as e:
            print(f"❌ Erro ao salvar PDF: {e}")
            return None


def exportar_resultados_completos(resultados: dict, formatos: list = None) -> list:
    """
    Função principal para exportar resultados
    
    Parâmetros:
    -----------
    resultados : dict
        Dicionário com todos os resultados
    formatos : list
        Formatos desejados: ['excel', 'pdf']
    
    Retorna:
    --------
    list: Lista de arquivos gerados
    """
    if formatos is None:
        formatos = ['excel']
    
    print("\n" + "="*50)
    print("📥 INICIANDO EXPORTAÇÃO")
    print("="*50)
    
    exportador = ExportadorMCDM()
    arquivos_gerados = []
    
    if 'excel' in formatos:
        print("\n📊 Gerando arquivo Excel...")
        arquivo = exportador.exportar_excel(resultados)
        if arquivo:
            arquivos_gerados.append(arquivo)
    
    if 'pdf' in formatos:
        print("\n📄 Gerando arquivo PDF...")
        arquivo = exportador.exportar_pdf(resultados)
        if arquivo:
            arquivos_gerados.append(arquivo)
    
    print("\n" + "="*50)
    if arquivos_gerados:
        print(f"✅ Exportação concluída! {len(arquivos_gerados)} arquivo(s) gerado(s)")
        for arq in arquivos_gerados:
            print(f"   📁 {arq}")
    else:
        print("❌ Nenhum arquivo foi gerado. Verifique os erros acima.")
    print("="*50)
    
    return arquivos_gerados