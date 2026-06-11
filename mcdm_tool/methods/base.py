"""
Classe base abstrata para todos os métodos MCDM
"""

from abc import ABC, abstractmethod
import pandas as pd
import numpy as np


class MCDMMethod(ABC):
    """Classe base abstrata para todos os métodos MCDM"""
    
    def __init__(self, nome: str):
        self.nome = nome
        self.resultados = None
        self.ranking = None
    
    @abstractmethod
    def run(self, matriz: pd.DataFrame, criterios_tipo: dict, pesos: np.ndarray = None) -> pd.DataFrame:
        """Executa o método MCDM"""
        pass
    
    def _validar_entradas(self, matriz: pd.DataFrame, criterios_tipo: dict, pesos: np.ndarray = None):
        """Validações básicas de entrada"""
        n_criterios = matriz.shape[1]
        
        if len(criterios_tipo) != n_criterios:
            raise ValueError(
                f"Número de critérios na matriz ({n_criterios}) "
                f"não coincide com criterios_tipo ({len(criterios_tipo)})"
            )
        
        for col in matriz.columns:
            if col not in criterios_tipo:
                raise ValueError(f"Critério '{col}' não encontrado em criterios_tipo")
        
        if pesos is not None:
            if len(pesos) != n_criterios:
                raise ValueError(
                    f"Número de pesos ({len(pesos)}) não coincide "
                    f"com número de critérios ({n_criterios})"
                )
            # CORREÇÃO: Verificar se a soma é aproximadamente 1
            if not np.isclose(sum(pesos), 1.0, atol=1e-6):
                print(f"Aviso: Soma dos pesos = {sum(pesos):.4f}. Normalizando...")
                pesos = pesos / np.sum(pesos)
        
        return pesos