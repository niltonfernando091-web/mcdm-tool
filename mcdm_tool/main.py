"""
Ferramenta MCDM - Fase 1
Métodos: WASPAS, MPSI, WISP
"""

import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Adicionar o diretório atual ao path
sys.path.append(str(Path(__file__).parent))

from methods import WASPAS, MPSI, WISP
from utils.exportador import exportar_resultados_completos


def carregar_dados(caminho_arquivo: str):
    """Carrega dados de um arquivo CSV ou Excel"""
    if caminho_arquivo.endswith('.csv'):
        df = pd.read_csv(caminho_arquivo, index_col=0)
    elif caminho_arquivo.endswith(('.xlsx', '.xls')):
        df = pd.read_excel(caminho_arquivo, index_col=0)
    else:
        raise ValueError("Formato não suportado. Use CSV ou Excel.")
    return df


def exemplo_celulares():
    """Exemplo dos slides com celulares"""
    
    dados = {
        'Custo': [3700, 2500, 4200],
        'Camera': [13, 12, 13],
        'Armazenamento': [64, 32, 32],
        'Bateria': [12, 20, 7]
    }
    
    matriz = pd.DataFrame(dados, index=['Samsung', 'Xiaomi', 'iPhone'])
    
    criterios_tipo = {
        'Custo': 'min',
        'Camera': 'max',
        'Armazenamento': 'max',
        'Bateria': 'max'
    }
    
    pesos = np.array([0.40, 0.15, 0.25, 0.20])
    
    resultados = {
        'metodos_utilizados': [],
        'matriz_original': matriz,
        'criterios': {
            'Criterio': list(criterios_tipo.keys()),
            'Tipo': list(criterios_tipo.values()),
            'Peso_Original': pesos
        }
    }
    
    print("\n" + "="*60)
    print("EXEMPLO: SELECAO DE CELULARES")
    print("="*60)
    print("\nMatriz de Decisao:")
    print(matriz)
    print(f"\nPesos: {pesos}")
    
    # WASPAS
    print("\n" + "-"*40)
    print("METODO WASPAS")
    print("-"*40)
    waspas = WASPAS(lambda_param=0.5)
    resultado_waspas = waspas.run(matriz, criterios_tipo, pesos)
    print(resultado_waspas[['Alternativa', 'Pontuacao_Final', 'Ranking']])
    resultados['WASPAS'] = resultado_waspas
    resultados['metodos_utilizados'].append('WASPAS')
    
    # Análise de sensibilidade
    sensibilidade = waspas.analise_sensibilidade(matriz, criterios_tipo, pesos)
    resultados['analise_sensibilidade'] = sensibilidade
    
    # MPSI
    print("\n" + "-"*40)
    print("METODO MPSI - GERACAO DE PESOS")
    print("-"*40)
    mpsi = MPSI(retornar_pesos_apenas=True)
    pesos_mpsi = mpsi.run(matriz, criterios_tipo)
    print(pesos_mpsi)
    resultados['MPSI_Pesos'] = pesos_mpsi
    resultados['metodos_utilizados'].append('MPSI')
    resultados['criterios']['Peso_MPSI'] = pesos_mpsi['Peso'].values
    
    # WISP
    print("\n" + "-"*40)
    print("METODO WISP")
    print("-"*40)
    wisp = WISP()
    resultado_wisp = wisp.run(matriz, criterios_tipo, pesos)
    print(resultado_wisp[['Alternativa', 'Pontuacao_Final', 'Ranking']])
    resultados['WISP'] = resultado_wisp
    resultados['metodos_utilizados'].append('WISP')
    
    return resultados


def exemplo_bicicletas():
    """Exemplo das bicicletas"""
    
    dados = {
        'Preco_Tabela': [782.99, 2306.61, 2443.35, 1120.49, 742.35],
        'Preco_Desconto': [446.44, 1301.72, 1408.24, 636.29, 415.83],
        'Vendas_Totais': [7507170.79, 14375689.58, 9386774.15, 3670267.22, 2126093.98],
        'Margem_Desconto': [42.98, 43.57, 42.36, 43.21, 43.99]
    }
    
    indices = ['Road-650', 'Mountain-200', 'Road-250', 'Road-550-W', 'Touring-3000']
    matriz = pd.DataFrame(dados, index=indices)
    
    criterios_tipo = {
        'Preco_Tabela': 'min',
        'Preco_Desconto': 'min',
        'Vendas_Totais': 'max',
        'Margem_Desconto': 'max'
    }
    
    pesos = np.array([0.31, 0.30, 0.34, 0.05])
    
    resultados = {
        'metodos_utilizados': [],
        'matriz_original': matriz,
        'criterios': {
            'Criterio': list(criterios_tipo.keys()),
            'Tipo': list(criterios_tipo.values()),
            'Peso_Original': pesos
        }
    }
    
    print("\n" + "="*60)
    print("EXEMPLO: SELECAO DE BICICLETAS")
    print("="*60)
    print("\nMatriz de Decisao:")
    print(matriz)
    print(f"\nPesos: {pesos}")
    
    # WASPAS
    print("\n" + "-"*40)
    print("METODO WASPAS")
    print("-"*40)
    waspas = WASPAS(lambda_param=0.5)
    resultado_waspas = waspas.run(matriz, criterios_tipo, pesos)
    print(resultado_waspas[['Alternativa', 'Pontuacao_Final', 'Ranking']])
    resultados['WASPAS'] = resultado_waspas
    resultados['metodos_utilizados'].append('WASPAS')
    
    # WISP
    print("\n" + "-"*40)
    print("METODO WISP")
    print("-"*40)
    wisp = WISP()
    resultado_wisp = wisp.run(matriz, criterios_tipo, pesos)
    print(resultado_wisp[['Alternativa', 'Pontuacao_Final', 'Ranking']])
    resultados['WISP'] = resultado_wisp
    resultados['metodos_utilizados'].append('WISP')
    
    return resultados


def menu_principal():
    """Menu interativo"""
    
    print("\n" + "="*60)
    print(" FERRAMENTA MCDM - SISTEMA DE DECISAO MULTICRITERIO ")
    print("="*60)
    print("\nMetodos disponiveis: WASPAS | MPSI | WISP")
    
    while True:
        print("\n" + "="*40)
        print("MENU PRINCIPAL")
        print("="*40)
        print("1 - Executar exemplo (Celulares)")
        print("2 - Executar exemplo (Bicicletas)")
        print("3 - Carregar meus proprios dados")
        print("4 - Sair")
        
        opcao = input("\nEscolha uma opcao (1-4): ")
        
        if opcao == '1':
            resultados = exemplo_celulares()
            
            exportar = input("\nDeseja exportar os resultados? (s/n): ")
            if exportar.lower() == 's':
                print("\nFormatos:")
                print("1 - Excel")
                print("2 - PDF")
                print("3 - Ambos")
                fmt = input("Escolha (1-3): ")
                
                formatos = []
                if fmt in ['1', '3']:
                    formatos.append('excel')
                if fmt in ['2', '3']:
                    formatos.append('pdf')
                
                if formatos:
                    exportar_resultados_completos(resultados, formatos)
            
            input("\nPressione Enter para continuar...")
            
        elif opcao == '2':
            resultados = exemplo_bicicletas()
            
            exportar = input("\nDeseja exportar os resultados? (s/n): ")
            if exportar.lower() == 's':
                print("\nFormatos:")
                print("1 - Excel")
                print("2 - PDF")
                print("3 - Ambos")
                fmt = input("Escolha (1-3): ")
                
                formatos = []
                if fmt in ['1', '3']:
                    formatos.append('excel')
                if fmt in ['2', '3']:
                    formatos.append('pdf')
                
                if formatos:
                    exportar_resultados_completos(resultados, formatos)
            
            input("\nPressione Enter para continuar...")
            
        elif opcao == '3':
            caminho = input("\nDigite o caminho do arquivo (CSV ou Excel): ")
            try:
                matriz = carregar_dados(caminho)
                print("\nMatriz carregada:")
                print(matriz)
                
                # Definir tipos
                print("\nPara cada criterio, digite 'max' (beneficio) ou 'min' (custo):")
                criterios_tipo = {}
                for col in matriz.columns:
                    while True:
                        tipo = input(f"  {col}: ").lower()
                        if tipo in ['max', 'min']:
                            criterios_tipo[col] = tipo
                            break
                        print("  Invalido! Digite 'max' ou 'min'")
                
                # Definir pesos
                usar_pesos = input("\nDeseja informar os pesos? (s/n): ")
                if usar_pesos.lower() == 's':
                    pesos = []
                    for col in matriz.columns:
                        peso = float(input(f"  Peso para {col}: "))
                        pesos.append(peso)
                    pesos = np.array(pesos)
                    pesos = pesos / sum(pesos)
                    print(f"Pesos normalizados: {pesos}")
                else:
                    print("Usando MPSI para calcular pesos automaticamente")
                    pesos = None
                
                # Executar
                resultados = {
                    'metodos_utilizados': [],
                    'matriz_original': matriz,
                    'criterios': {
                        'Criterio': list(criterios_tipo.keys()),
                        'Tipo': list(criterios_tipo.values())
                    }
                }
                
                # Calcular pesos se necessário
                if pesos is None:
                    mpsi = MPSI(retornar_pesos_apenas=True)
                    df_pesos = mpsi.run(matriz, criterios_tipo)
                    pesos = df_pesos['Peso'].values
                    resultados['criterios']['Peso_MPSI'] = pesos
                    print(f"\nPesos calculados pelo MPSI: {dict(zip(matriz.columns, pesos))}")
                
                resultados['criterios']['Peso_Utilizado'] = pesos
                
                # WASPAS
                print("\nExecutando WASPAS...")
                waspas = WASPAS(lambda_param=0.5)
                resultados['WASPAS'] = waspas.run(matriz, criterios_tipo, pesos)
                resultados['metodos_utilizados'].append('WASPAS')
                
                # WISP
                print("Executando WISP...")
                wisp = WISP()
                resultados['WISP'] = wisp.run(matriz, criterios_tipo, pesos)
                resultados['metodos_utilizados'].append('WISP')
                
                # Mostrar rankings
                print("\n--- RESULTADOS ---")
                print("\nWASPAS:")
                print(resultados['WASPAS'][['Alternativa', 'Pontuacao_Final', 'Ranking']])
                print("\nWISP:")
                print(resultados['WISP'][['Alternativa', 'Pontuacao_Final', 'Ranking']])
                
                # Exportar
                exportar = input("\nDeseja exportar os resultados? (s/n): ")
                if exportar.lower() == 's':
                    formatos = []
                    if input("  Exportar para Excel? (s/n): ").lower() == 's':
                        formatos.append('excel')
                    if input("  Exportar para PDF? (s/n): ").lower() == 's':
                        formatos.append('pdf')
                    
                    if formatos:
                        exportar_resultados_completos(resultados, formatos)
                
            except Exception as e:
                print(f"Erro: {e}")
            
            input("\nPressione Enter para continuar...")
            
        elif opcao == '4':
            print("\nObrigado por usar a ferramenta MCDM!")
            break
        
        else:
            print("Opcao invalida!")


if __name__ == "__main__":
    menu_principal()