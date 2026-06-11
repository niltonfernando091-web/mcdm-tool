"""
Módulo de validação de dados de entrada
"""

import pandas as pd
import numpy as np


def validar_matriz(matriz: pd.DataFrame) -> bool:
    """
    Valida se a matriz de decisão está correta
    
    Parâmetros:
    -----------
    matriz : pd.DataFrame
        Matriz de decisão
    
    Retorna:
    --------
    bool: True se válida, levanta exceção caso contrário
    """
    if matriz.empty:
        raise ValueError("A matriz de decisão está vazia")
    
    if matriz.isnull().any().any():
        raise ValueError("A matriz de decisão contém valores nulos")
    
    # Verificar se todos os valores são numéricos
    for col in matriz.columns:
        if not pd.api.types.is_numeric_dtype(matriz[col]):
            raise ValueError(f"A coluna '{col}' contém valores não numéricos")
    
    return True


def validar_pesos(pesos: np.ndarray, n_criterios: int) -> np.ndarray:
    """
    Valida e normaliza os pesos dos critérios
    
    Parâmetros:
    -----------
    pesos : np.ndarray
        Array de pesos
    n_criterios : int
        Número de critérios
    
    Retorna:
    --------
    np.ndarray: Pesos normalizados (soma = 1)
    """
    if pesos is None:
        return None
    
    if len(pesos) != n_criterios:
        raise ValueError(f"Número de pesos ({len(pesos)}) não coincide com número de critérios ({n_criterios})")
    
    if np.any(pesos < 0):
        raise ValueError("Os pesos não podem ser negativos")
    
    # Normalizar para soma = 1
    soma = np.sum(pesos)
    if soma > 0:
        pesos = pesos / soma
    
    return pesos


def validar_criterios_tipo(matriz: pd.DataFrame, criterios_tipo: dict) -> dict:
    """
    Valida o dicionário de tipos de critérios
    
    Parâmetros:
    -----------
    matriz : pd.DataFrame
        Matriz de decisão
    criterios_tipo : dict
        Dicionário com tipos dos critérios
    
    Retorna:
    --------
    dict: Dicionário validado
    """
    for col in matriz.columns:
        if col not in criterios_tipo:
            print(f"Aviso: Critério '{col}' não encontrado. Definindo como 'max'")
            criterios_tipo[col] = 'max'
    
    for col, tipo in criterios_tipo.items():
        if tipo not in ['max', 'min']:
            raise ValueError(f"Tipo inválido para critério '{col}': {tipo}. Use 'max' ou 'min'")
    
    return criterios_tipo