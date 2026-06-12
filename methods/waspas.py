"""
Método WASPAS (Weighted Aggregated Sum Product Assessment)
Referência: Zavadskas et al. (2012)
"""

import pandas as pd
import numpy as np
from .base import MCDMMethod
from utils.normalizacao import normalizar_matriz


class WASPAS(MCDMMethod):
    """Weighted Aggregated Sum Product Assessment"""
    
    def __init__(self, lambda_param: float = 0.5):
        super().__init__("WASPAS")
        if not 0 <= lambda_param <= 1:
            raise ValueError("lambda_param deve estar entre 0 e 1")
        self.lambda_param = lambda_param
        self.wsm_scores = None
        self.wpm_scores = None
        
    def run(self, matriz: pd.DataFrame, criterios_tipo: dict, pesos: np.ndarray = None) -> pd.DataFrame:
        pesos = self._validar_entradas(matriz, criterios_tipo, pesos)
        if pesos is None:
            raise ValueError("WASPAS requer pesos dos critérios")
        
        matriz_norm = normalizar_matriz(matriz, criterios_tipo)
        
        self.wsm_scores = np.sum(matriz_norm.values * pesos, axis=1)
        
        with np.errstate(divide='ignore', invalid='ignore'):
            self.wpm_scores = np.prod(matriz_norm.values ** pesos, axis=1)
            self.wpm_scores = np.nan_to_num(self.wpm_scores, nan=0.0)
        
        scores = self.lambda_param * self.wsm_scores + (1 - self.lambda_param) * self.wpm_scores
        
        # CORREÇÃO: Converter scores para pandas Series antes de usar .rank()
        scores_series = pd.Series(scores)
        
        ranking = pd.DataFrame({
            'Alternativa': matriz.index,
            'Pontuacao_WSM': np.round(self.wsm_scores, 4),
            'Pontuacao_WPM': np.round(self.wpm_scores, 4),
            'Pontuacao_Final': np.round(scores, 4),
            'Ranking': scores_series.rank(ascending=False, method='min').astype(int)
        }).sort_values('Ranking').reset_index(drop=True)
        
        self.resultados = ranking
        return ranking
    
    def analise_sensibilidade(self, matriz: pd.DataFrame, criterios_tipo: dict, 
                              pesos: np.ndarray, valores_lambda: list = None) -> pd.DataFrame:
        if valores_lambda is None:
            valores_lambda = [0, 0.25, 0.5, 0.75, 1]
        
        resultados = {}
        for lam in valores_lambda:
            self.lambda_param = lam
            ranking = self.run(matriz, criterios_tipo, pesos)
            for _, row in ranking.iterrows():
                if lam not in resultados:
                    resultados[lam] = {}
                resultados[lam][row['Alternativa']] = row['Ranking']
        
        df_sensibilidade = pd.DataFrame(resultados).T
        df_sensibilidade.index.name = 'λ'
        # Ordenar colunas
        colunas_ordenadas = sorted(df_sensibilidade.columns)
        return df_sensibilidade[colunas_ordenadas]