"""
Método WISP (Simple Weighted Sum Product Method)
Referência: Stanujkic et al. (2021)
"""

import pandas as pd
import numpy as np
from .base import MCDMMethod
from utils.normalizacao import normalizar_matriz


class WISP(MCDMMethod):
    """Simple Weighted Sum Product Method"""
    
    def __init__(self):
        super().__init__("WISP")
    
    def run(self, matriz: pd.DataFrame, criterios_tipo: dict, pesos: np.ndarray = None) -> pd.DataFrame:
        pesos = self._validar_entradas(matriz, criterios_tipo, pesos)
        if pesos is None:
            raise ValueError("WISP requer pesos dos critérios")
        
        matriz_norm = normalizar_matriz(matriz, criterios_tipo)
        n_alternativas = len(matriz)
        
        colunas = list(matriz.columns)
        idx_max = [colunas.index(c) for c in colunas if criterios_tipo.get(c) == 'max']
        idx_min = [colunas.index(c) for c in colunas if criterios_tipo.get(c) == 'min']
        w = pesos
        
        u_wsd = np.zeros(n_alternativas)
        u_wpd = np.zeros(n_alternativas)
        u_wsr = np.zeros(n_alternativas)
        u_wpr = np.zeros(n_alternativas)
        
        for i in range(n_alternativas):
            sum_max = np.sum(matriz_norm.iloc[i, idx_max].values * w[idx_max]) if idx_max else 0
            sum_min = np.sum(matriz_norm.iloc[i, idx_min].values * w[idx_min]) if idx_min else 0
            
            prod_max = np.prod(matriz_norm.iloc[i, idx_max].values ** w[idx_max]) if idx_max else 1
            prod_min = np.prod(matriz_norm.iloc[i, idx_min].values ** w[idx_min]) if idx_min else 1
            
            u_wsd[i] = sum_max - sum_min
            u_wpd[i] = prod_max - prod_min
            u_wsr[i] = sum_max / sum_min if sum_min != 0 else sum_max
            u_wpr[i] = prod_max / prod_min if prod_min != 0 else prod_max
        
        def rescale(values):
            min_val = np.min(values)
            max_val = np.max(values)
            if max_val == min_val:
                return np.zeros_like(values)
            return (values - min_val) / (max_val - min_val)
        
        u_wsd_norm = rescale(u_wsd)
        u_wpd_norm = rescale(u_wpd)
        u_wsr_norm = rescale(u_wsr)
        u_wpr_norm = rescale(u_wpr)
        
        scores = (u_wsd_norm + u_wpd_norm + u_wsr_norm + u_wpr_norm) / 4
        
        # CORREÇÃO: Converter scores para pandas Series antes de usar .rank()
        scores_series = pd.Series(scores)
        
        ranking = pd.DataFrame({
            'Alternativa': matriz.index,
            'U_WSD': np.round(u_wsd_norm, 4),
            'U_WPD': np.round(u_wpd_norm, 4),
            'U_WSR': np.round(u_wsr_norm, 4),
            'U_WPR': np.round(u_wpr_norm, 4),
            'Pontuacao_Final': np.round(scores, 4),
            'Ranking': scores_series.rank(ascending=False, method='min').astype(int)
        }).sort_values('Ranking').reset_index(drop=True)
        
        self.resultados = ranking
        return ranking