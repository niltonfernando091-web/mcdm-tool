"""
MCDM Tool - Aplicação Web
Métodos: WASPAS, MPSI, WISP
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import io

# Importar os métodos
from methods import WASPAS, MPSI, WISP

# Configuração da página
st.set_page_config(
    page_title="MCDM Tool - Decisão Multicritério",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# FUNÇÃO DE EXPORTAÇÃO EXCEL
# ============================================

def gerar_excel_para_download(resultados: dict) -> bytes:
    """Gera arquivo Excel em memória para download"""
    
    output = io.BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        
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
        
        if 'matriz_original' in resultados:
            resultados['matriz_original'].to_excel(writer, sheet_name='Matriz_Decisao')
        
        if 'criterios' in resultados:
            df_criterios = pd.DataFrame(resultados['criterios'])
            df_criterios.to_excel(writer, sheet_name='Criterios_Pesos', index=False)
        
        for metodo, dados in resultados.items():
            if metodo in ['matriz_original', 'criterios', 'metodos_utilizados', 'configuracoes']:
                continue
            if isinstance(dados, pd.DataFrame):
                nome_aba = str(metodo)[:31]
                dados.to_excel(writer, sheet_name=nome_aba, index=False)
    
    return output.getvalue()


# ============================================
# FUNÇÃO DE EXPORTAÇÃO PDF (HTML)
# ============================================

def gerar_pdf_simples(resultados: dict) -> bytes:
    """Gera HTML para salvar como PDF (use Ctrl+P no navegador)"""
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Relatório MCDM</title>
        <style>
            @media print {{
                body {{ margin: 0; padding: 20px; }}
            }}
            body {{
                font-family: 'Segoe UI', Arial, sans-serif;
                margin: 40px;
                padding: 20px;
                background: white;
            }}
            h1 {{
                color: #2a5298;
                text-align: center;
                border-bottom: 3px solid #2a5298;
                padding-bottom: 10px;
            }}
            h2 {{
                color: #2874A6;
                border-left: 5px solid #2874A6;
                padding-left: 15px;
                margin-top: 30px;
            }}
            table {{
                border-collapse: collapse;
                width: 100%;
                margin: 20px 0;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 10px;
                text-align: center;
            }}
            th {{
                background-color: #2874A6;
                color: white;
            }}
            .ranking-1 {{
                background-color: #ffd700;
                font-weight: bold;
            }}
            .footer {{
                text-align: center;
                margin-top: 50px;
                color: gray;
                font-size: 12px;
            }}
        </style>
    </head>
    <body>
        <h1>📊 Relatório de Análise Multicritério</h1>
        <p style="text-align: center">Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}</p>
        
        <h2>Métodos Utilizados</h2>
        <ul>
    """
    
    for metodo in resultados.get('metodos_utilizados', []):
        html_content += f"<li><strong>{metodo}</strong></li>"
    
    html_content += "</ul>"
    
    if 'matriz_original' in resultados:
        html_content += "<h2>Matriz de Decisão</h2><tr><tr><th>Alternativa</th>"
        df = resultados['matriz_original']
        for col in df.columns:
            html_content += f"<th>{col}</th>"
        html_content += "</tr>"
        for idx, row in df.iterrows():
            html_content += f"<tr><td><strong>{idx}</strong></td>"
            for val in row:
                html_content += f"<td>{val}</td>"
            html_content += "</tr>"
        html_content += "</table>"
    
    for metodo, dados in resultados.items():
        if metodo in ['matriz_original', 'criterios', 'metodos_utilizados', 'configuracoes']:
            continue
        if isinstance(dados, pd.DataFrame) and 'Ranking' in dados.columns:
            html_content += f"<h2>Resultado: {metodo}</h2><table><tr><th>Alternativa</th><th>Pontuação</th><th>Ranking</th></tr>"
            for _, row in dados.iterrows():
                classe = "ranking-1" if row['Ranking'] == 1 else ""
                html_content += f"<tr class='{classe}'><td>{row['Alternativa']}</td><td>{row['Pontuacao_Final']:.4f}</td><td>{row['Ranking']}º</td></tr>"
            html_content += "</table>"
    
    html_content += """
        <div class="footer">
            <p>MCDM Tool - Gerado automaticamente</p>
            <p><em>Para salvar como PDF: Ctrl+P → Salvar como PDF</em></p>
        </div>
    </body>
    </html>
    """
    
    return html_content.encode('utf-8')


# ============================================
# ESTILO PERSONALIZADO (CSS)
# ============================================
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .method-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 5px solid #2a5298;
    }
    .result-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #28a745;
    }
    .ranking-1 {
        background-color: #ffd700;
        font-weight: bold;
        padding: 0.2rem 0.5rem;
        border-radius: 20px;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# CABEÇALHO
# ============================================
st.markdown("""
<div class="main-header">
    <h1>📊 MCDM Tool</h1>
    <p>Sistema de Apoio à Decisão Multicritério</p>
    <p>Métodos: WASPAS | MPSI | WISP</p>
</div>
""", unsafe_allow_html=True)

# ============================================
# BARRA LATERAL - ENTRADA DE DADOS
# ============================================
with st.sidebar:
    st.markdown("## 📂 Entrada de Dados")
    
    # Opção de entrada
    tipo_entrada = st.radio(
        "Escolha como deseja fornecer os dados:",
        ["📊 Usar Exemplo (Celulares)", "🚲 Usar Exemplo (Bicicletas)", "📁 Upload de Arquivo", "✏️ Inserir Manualmente"]
    )
    
    matriz = None
    criterios_tipo = {}
    pesos = None
    
    # Caso 1: Exemplo Celulares
    if tipo_entrada == "📊 Usar Exemplo (Celulares)":
        dados = {
            'Custo': [3700, 2500, 4200],
            'Camera': [13, 12, 13],
            'Armazenamento': [64, 32, 32],
            'Bateria': [12, 20, 7]
        }
        matriz = pd.DataFrame(dados, index=['Samsung', 'Xiaomi', 'iPhone'])
        criterios_tipo = {'Custo': 'min', 'Camera': 'max', 'Armazenamento': 'max', 'Bateria': 'max'}
        pesos = np.array([0.40, 0.15, 0.25, 0.20])
        st.success("✅ Exemplo de Celulares carregado!")
    
    # Caso 2: Exemplo Bicicletas
    elif tipo_entrada == "🚲 Usar Exemplo (Bicicletas)":
        dados = {
            'Preco_Tabela': [782.99, 2306.61, 2443.35, 1120.49, 742.35],
            'Preco_Desconto': [446.44, 1301.72, 1408.24, 636.29, 415.83],
            'Vendas_Totais': [7507170.79, 14375689.58, 9386774.15, 3670267.22, 2126093.98],
            'Margem_Desconto': [42.98, 43.57, 42.36, 43.21, 43.99]
        }
        indices = ['Road-650', 'Mountain-200', 'Road-250', 'Road-550-W', 'Touring-3000']
        matriz = pd.DataFrame(dados, index=indices)
        criterios_tipo = {'Preco_Tabela': 'min', 'Preco_Desconto': 'min', 'Vendas_Totais': 'max', 'Margem_Desconto': 'max'}
        pesos = np.array([0.31, 0.30, 0.34, 0.05])
        st.success("✅ Exemplo de Bicicletas carregado!")
    
    # Caso 3: Upload de Arquivo
    elif tipo_entrada == "📁 Upload de Arquivo":
        arquivo = st.file_uploader("Envie seu arquivo (CSV ou Excel)", type=['csv', 'xlsx', 'xls'])
        if arquivo:
            try:
                if arquivo.name.endswith('.csv'):
                    matriz = pd.read_csv(arquivo, index_col=0)
                else:
                    matriz = pd.read_excel(arquivo, index_col=0)
                st.success(f"✅ Arquivo carregado: {matriz.shape[0]} alternativas, {matriz.shape[1]} critérios")
            except Exception as e:
                st.error(f"Erro ao carregar: {e}")
    
    # Caso 4: Inserção Manual
    else:
        st.markdown("### Inserir Alternativas")
        num_alternativas = st.number_input("Número de alternativas", min_value=2, max_value=10, value=3, step=1)
        num_criterios = st.number_input("Número de critérios", min_value=2, max_value=10, value=3, step=1)
        
        st.markdown("### Nome das Alternativas")
        alternativas = []
        for i in range(int(num_alternativas)):
            nome = st.text_input(f"Alternativa {i+1}", value=f"Alt{i+1}", key=f"alt_{i}")
            alternativas.append(nome)
        
        st.markdown("### Nome dos Critérios")
        criterios = []
        for j in range(int(num_criterios)):
            nome = st.text_input(f"Critério {j+1}", value=f"C{j+1}", key=f"crit_{j}")
            criterios.append(nome)
        
        if alternativas and criterios:
            st.markdown("### Matriz de Decisão")
            dados = {}
            for j, crit in enumerate(criterios):
                valores = []
                for i, alt in enumerate(alternativas):
                    val = st.number_input(f"{alt} - {crit}", value=0.0, key=f"val_{i}_{j}", format="%.2f")
                    valores.append(val)
                dados[crit] = valores
            
            if any(any(v != 0 for v in dados[crit]) for crit in criterios):
                matriz = pd.DataFrame(dados, index=alternativas)
                
                st.markdown("### Tipos dos Critérios")
                for crit in criterios:
                    criterios_tipo[crit] = st.selectbox(f"{crit}", ['max', 'min'], key=f"tipo_{crit}")
                
                st.markdown("### Pesos dos Critérios")
                pesos = []
                for crit in criterios:
                    peso = st.number_input(f"Peso para {crit}", value=1.0, min_value=0.0, key=f"peso_{crit}", step=0.05)
                    pesos.append(peso)
                pesos = np.array(pesos) / sum(pesos) if sum(pesos) > 0 else np.ones(len(criterios)) / len(criterios)
    
    # Configurações dos métodos (APENAS SE TIVER MATRIZ)
    if matriz is not None:
        st.markdown("---")
        st.markdown("## ⚙️ Configurações")
        
        lambda_waspas = st.slider("λ (WASPAS)", min_value=0.0, max_value=1.0, value=0.5, step=0.05)
        
        metodos_selecionados = st.multiselect(
            "Selecione os métodos para executar:",
            ["WASPAS", "MPSI (Apenas Pesos)", "WISP"],
            default=["WASPAS", "WISP"]
        )

# ============================================
# ÁREA PRINCIPAL - EXECUÇÃO E RESULTADOS
# ============================================

if matriz is not None:
    
    # Exibir Matriz de Decisão
    with st.expander("📋 Matriz de Decisão", expanded=True):
        st.dataframe(matriz.style.highlight_max(axis=0, color='lightgreen').highlight_min(axis=0, color='lightcoral'))
        
        # Exibir tipos e pesos
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**📌 Tipos dos Critérios:**")
            for c, t in criterios_tipo.items():
                st.write(f"- {c}: {'🔺 Benefício (max)' if t == 'max' else '🔻 Custo (min)'}")
        with col2:
            if pesos is not None:
                st.markdown("**⚖️ Pesos dos Critérios:**")
                for c, p in zip(matriz.columns, pesos):
                    st.write(f"- {c}: {p:.4f}")
            else:
                st.info("ℹ️ Pesos serão calculados pelo MPSI")
    
    # Botão para executar
    if st.button("🚀 Executar Análise", type="primary", use_container_width=True):
        
        st.markdown("---")
        st.markdown("## 📊 Resultados da Análise")
        
        resultados = {
            'metodos_utilizados': [],
            'matriz_original': matriz,
            'criterios': {
                'Criterio': list(criterios_tipo.keys()),
                'Tipo': list(criterios_tipo.values())
            }
        }
        
        if pesos is not None:
            resultados['criterios']['Peso_Informado'] = pesos
        
        # Criar abas dinamicamente
        abas_lista = []
        if "WASPAS" in metodos_selecionados:
            abas_lista.append("🏆 WASPAS")
        if "MPSI (Apenas Pesos)" in metodos_selecionados:
            abas_lista.append("📊 MPSI")
        if "WISP" in metodos_selecionados:
            abas_lista.append("⭐ WISP")
        if len(abas_lista) > 1:
            abas_lista.append("📈 Comparação")
        
        tabs = st.tabs(abas_lista if abas_lista else ["Resultados"])
        
        tab_idx = 0
        
        # ===== WASPAS =====
        if "WASPAS" in metodos_selecionados:
            with tabs[tab_idx]:
                st.markdown("### Método WASPAS")
                st.markdown("*Combina os métodos WSM (Soma Ponderada) e WPM (Produto Ponderado)*")
                
                if pesos is None:
                    st.warning("WASPAS requer pesos. Usando pesos iguais (1/n)")
                    pesos_usar = np.ones(len(matriz.columns)) / len(matriz.columns)
                else:
                    pesos_usar = pesos
                
                waspas = WASPAS(lambda_param=lambda_waspas)
                resultado_waspas = waspas.run(matriz, criterios_tipo, pesos_usar)
                resultados['WASPAS'] = resultado_waspas
                resultados['metodos_utilizados'].append('WASPAS')
                
                # Exibir ranking com emojis
                col1, col2 = st.columns([1, 1.5])
                with col1:
                    st.markdown("#### Ranking Final")
                    for _, row in resultado_waspas.iterrows():
                        if row['Ranking'] == 1:
                            st.markdown(f"### 🥇 {row['Alternativa']} - {row['Pontuacao_Final']:.4f}")
                        elif row['Ranking'] == 2:
                            st.markdown(f"### 🥈 {row['Alternativa']} - {row['Pontuacao_Final']:.4f}")
                        elif row['Ranking'] == 3:
                            st.markdown(f"### 🥉 {row['Alternativa']} - {row['Pontuacao_Final']:.4f}")
                        else:
                            st.markdown(f"### {row['Ranking']}º {row['Alternativa']} - {row['Pontuacao_Final']:.4f}")
                
                with col2:
                    st.dataframe(resultado_waspas)
                
                # Gráfico
                st.markdown("#### Gráfico de Pontuação")
                st.bar_chart(resultado_waspas.set_index('Alternativa')['Pontuacao_Final'])
                
                # Análise de sensibilidade
                with st.expander("📈 Análise de Sensibilidade (λ)"):
                    sensibilidade = waspas.analise_sensibilidade(matriz, criterios_tipo, pesos_usar)
                    st.dataframe(sensibilidade)
                    st.line_chart(sensibilidade.T)
            
            tab_idx += 1
        
        # ===== MPSI =====
        if "MPSI (Apenas Pesos)" in metodos_selecionados:
            with tabs[tab_idx]:
                st.markdown("### Método MPSI - Pesos Objetivos")
                st.markdown("*O MPSI calcula pesos automaticamente baseado na variação dos dados*")
                
                mpsi = MPSI(retornar_pesos_apenas=True)
                pesos_mpsi = mpsi.run(matriz, criterios_tipo)
                resultados['MPSI_Pesos'] = pesos_mpsi
                resultados['metodos_utilizados'].append('MPSI')
                
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("#### Pesos Calculados")
                    for _, row in pesos_mpsi.iterrows():
                        st.progress(float(row['Peso']), text=f"{row['Criterio']}: {row['Peso']:.4f}")
                
                with col2:
                    st.dataframe(pesos_mpsi)
                
                # Gráfico de pesos
                st.markdown("#### Distribuição dos Pesos")
                st.bar_chart(pesos_mpsi.set_index('Criterio')['Peso'])
            
            tab_idx += 1
        
        # ===== WISP =====
        if "WISP" in metodos_selecionados:
            with tabs[tab_idx]:
                st.markdown("### Método WISP")
                st.markdown("*Simple Weighted Sum Product Method - Combina 4 medidas de utilidade*")
                
                if pesos is None:
                    st.warning("WISP requer pesos. Usando pesos iguais (1/n)")
                    pesos_usar = np.ones(len(matriz.columns)) / len(matriz.columns)
                else:
                    pesos_usar = pesos
                
                wisp = WISP()
                resultado_wisp = wisp.run(matriz, criterios_tipo, pesos_usar)
                resultados['WISP'] = resultado_wisp
                resultados['metodos_utilizados'].append('WISP')
                
                # Exibir ranking com emojis
                col1, col2 = st.columns([1, 1.5])
                with col1:
                    st.markdown("#### Ranking Final")
                    for _, row in resultado_wisp.iterrows():
                        if row['Ranking'] == 1:
                            st.markdown(f"### 🥇 {row['Alternativa']} - {row['Pontuacao_Final']:.4f}")
                        elif row['Ranking'] == 2:
                            st.markdown(f"### 🥈 {row['Alternativa']} - {row['Pontuacao_Final']:.4f}")
                        elif row['Ranking'] == 3:
                            st.markdown(f"### 🥉 {row['Alternativa']} - {row['Pontuacao_Final']:.4f}")
                        else:
                            st.markdown(f"### {row['Ranking']}º {row['Alternativa']} - {row['Pontuacao_Final']:.4f}")
                
                with col2:
                    st.dataframe(resultado_wisp)
                
                st.markdown("#### Gráfico de Pontuação")
                st.bar_chart(resultado_wisp.set_index('Alternativa')['Pontuacao_Final'])
            
            tab_idx += 1
        
        # ===== COMPARAÇÃO =====
        if len(metodos_selecionados) > 1 and "📈 Comparação" in abas_lista:
            with tabs[-1]:
                st.markdown("### Comparação entre Métodos")
                
                comparacao = pd.DataFrame()
                comparacao['Alternativa'] = matriz.index
                
                if 'WASPAS' in resultados:
                    comp_waspas = resultados['WASPAS'].set_index('Alternativa')['Ranking']
                    comparacao['WASPAS'] = comparacao['Alternativa'].map(comp_waspas)
                
                if 'WISP' in resultados:
                    comp_wisp = resultados['WISP'].set_index('Alternativa')['Ranking']
                    comparacao['WISP'] = comparacao['Alternativa'].map(comp_wisp)
                
                comparacao['Ranking_Médio'] = comparacao.iloc[:, 1:].mean(axis=1)
                comparacao = comparacao.sort_values('Ranking_Médio').reset_index(drop=True)
                
                st.dataframe(comparacao)
                st.bar_chart(comparacao.set_index('Alternativa').iloc[:, :-1])
        
        # ===== DOWNLOAD =====
        st.markdown("---")
        st.markdown("## 📥 Download dos Resultados")
        
        col1, col2 = st.columns(2)
        
        with col1:
            excel_bytes = gerar_excel_para_download(resultados)
            st.download_button(
                label="📊 Download Excel",
                data=excel_bytes,
                file_name=f"resultados_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        
        with col2:
            pdf_bytes = gerar_pdf_simples(resultados)
            st.download_button(
                label="📄 Download Relatório (HTML)",
                data=pdf_bytes,
                file_name=f"relatorio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                mime="text/html",
                use_container_width=True
            )
            st.caption("💡 Dica: Abra o arquivo HTML no navegador e use Ctrl+P para salvar como PDF")

else:
    st.info("👈 **Configure seus dados na barra lateral** para começar a análise!")

# ============================================
# RODAPÉ
# ============================================
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: gray; font-size: 12px;">
    <p>MCDM Tool - Métodos do Leste Europeu (WASPAS, MPSI, WISP)</p>
    <p>Desenvolvido com ❤️ usando Streamlit</p>
    </div>
    """,
    unsafe_allow_html=True
)