"""
Método MPSI (Modified Preference Selection Index)
Referência: Gligorić et al. (2022)

O MPSI é usado principalmente para gerar pesos objetivos dos criterios.
"""

import pandas as pd
import numpy as np
from .base import MCDMMethod
from utils.normalizacao import normalizar_matriz


class MPSI(MCDMMethod):
    """
    Modified Preference Selection Index
    
    Calcula pesos objetivos baseados na variação dos dados normalizados.
    Quanto maior a variação em um criterio, maior sua importância.
    """
    
    def __init__(self, retornar_pesos_apenas: bool = True):
        """
        Parâmetros:
        -----------
        retornar_pesos_apenas : bool
            Se True, retorna apenas os pesos dos criterios
            Se False, também ordena as alternativas usando WSM simples
        """
        super().__init__("MPSI")
        self.retornar_pesos_apenas = retornar_pesos_apenas
        self.pesos = None
        self.variancia = None
    
    def calcular_pesos(self, matriz: pd.DataFrame, criterios_tipo: dict) -> np.ndarray:
        """
        Calcula pesos objetivos usando MPSI
        
        Passos (slides 104-105):
        1. Normalização
        2. Cálculo do valor médio (v_j) - Eq. 4
        3. Cálculo da variação de preferência (p_j) - Eq. 5
        4. Cálculo dos pesos (w_j) - Eq. 6
        """
        # Passo 1: Normalização
        matriz_norm = normalizar_matriz(matriz, criterios_tipo)
        
        n_alternativas, n_criterios = matriz_norm.shape
        
        # Passo 2: Valor médio (v_j) - Eq. 4
        v_j = matriz_norm.mean(axis=0).values
        
        # Passo 3: Variação de preferência (p_j) - Eq. 5
        p_j = np.zeros(n_criterios)
        for j in range(n_criterios):
            p_j[j] = np.sum((matriz_norm.iloc[:, j].values - v_j[j]) ** 2)
        
        # Passo 4: Pesos (w_j) - Eq. 6
        soma_pj = np.sum(p_j)
        if soma_pj > 0:
            pesos = p_j / soma_pj
        else:
            pesos = np.ones(n_criterios) / n_criterios
        
        self.pesos = pesos
        self.variancia = p_j
        
        return pesos
    
    def run(self, matriz: pd.DataFrame, criterios_tipo: dict, pesos: np.ndarray = None) -> pd.DataFrame:
        """
        Executa o MPSI
        
        Se retornar_pesos_apenas = True: retorna DataFrame com os pesos
        Se False: retorna ranking usando pesos calculados
        """
        pesos_calculados = self.calcular_pesos(matriz, criterios_tipo)
        
        if self.retornar_pesos_apenas:
            # Retorna apenas os pesos
            df_pesos = pd.DataFrame({
                'Criterio': matriz.columns,
                'Variacao_Preferencia': np.round(self.variancia, 6),
                'Peso': np.round(pesos_calculados, 6)
            })
            self.resultados = df_pesos
            return df_pesos
        else:
            # Usa WSM simples para ordenar
            matriz_norm = normalizar_matriz(matriz, criterios_tipo)
            scores = np.sum(matriz_norm.values * pesos_calculados, axis=1)
            
            ranking = pd.DataFrame({
                'Alternativa': matriz.index,
                'Pontuacao': np.round(scores, 4),
                'Ranking': scores.rank(ascending=False, method='min').astype(int)
            }).sort_values('Ranking').reset_index(drop=True)
            
            self.resultados = ranking
            return ranking