"""
🔄 Módulo ETL (Extract, Transform, Load)
=======================================

Pipeline completo de dados seguindo padrões corporativos de Data Engineering.

Componentes:
- Extractor: Coleta de dados de fontes externas
- Transformer: Limpeza e transformação dos dados  
- Loader: Carregamento no Data Warehouse
- Pipeline: Orquestração completa do processo
"""

from .extractor import DataExtractor
from .transformer import DataTransformer
from .loader import DataLoader
from .pipeline import ETLPipeline

__all__ = ['DataExtractor', 'DataTransformer', 'DataLoader', 'ETLPipeline']
