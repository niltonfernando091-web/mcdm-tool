"""
Módulo de normalização de matrizes de decisão
"""

import pandas as pd
import numpy as np


def normalizar_matriz(matriz: pd.DataFrame, criterios_tipo: dict) -> pd.DataFrame:
    """
    Normaliza a matriz de decisão usando min-max
    
    Parâmetros:
    -----------
    matriz : pd.DataFrame
        Matriz original (alternativas x critérios)
    criterios_tipo : dict
        Dicionário: nome_criterio -> 'max' (benefício) ou 'min' (custo)
    
    Retorna:
    --------
    pd.DataFrame normalizada com valores entre 0 e 1
    """
    matriz_norm = matriz.copy()
    
    for coluna in matriz.columns:
        tipo = criterios_tipo.get(coluna, 'max')
        valores = matriz[coluna].values.astype(float)
        
        if tipo == 'max':  # Benefício
            max_val = np.max(valores)
            if max_val != 0:
                matriz_norm[coluna] = valores / max_val
            else:
                matriz_norm[coluna] = 0
        else:  # Custo
            min_val = np.min(valores)
            if min_val != 0:
                matriz_norm[coluna] = min_val / valores
            else:
                # Se min_val for zero, usar uma abordagem alternativa
                max_val = np.max(valores)
                if max_val != 0:
                    matriz_norm[coluna] = 1 - (valores / max_val)
                else:
                    matriz_norm[coluna] = 0
    
    return matriz_norm


def normalizar_vetorial(matriz: pd.DataFrame) -> pd.DataFrame:
    """
    Normalização vetorial (norma Euclidiana) - usada no MOORA (futuro)
    
    Parâmetros:
    -----------
    matriz : pd.DataFrame
        Matriz original (alternativas x critérios)
    
    Retorna:
    --------
    pd.DataFrame normalizada vetorialmente
    """
    matriz_norm = matriz.copy()
    for coluna in matriz.columns:
        norma = np.sqrt(np.sum(matriz[coluna] ** 2))
        if norma != 0:
            matriz_norm[coluna] = matriz[coluna] / norma
        else:
            matriz_norm[coluna] = 0
    return matriz_norm


def normalizar_soma(matriz: pd.DataFrame) -> pd.DataFrame:
    """
    Normalização pela soma (divide cada valor pela soma da coluna)
    
    Parâmetros:
    -----------
    matriz : pd.DataFrame
        Matriz original (alternativas x critérios)
    
    Retorna:
    --------
    pd.DataFrame normalizada pela soma
    """
    matriz_norm = matriz.copy()
    for coluna in matriz.columns:
        soma = np.sum(matriz[coluna].values)
        if soma != 0:
            matriz_norm[coluna] = matriz[coluna] / soma
        else:
            matriz_norm[coluna] = 0
    return matriz_norm