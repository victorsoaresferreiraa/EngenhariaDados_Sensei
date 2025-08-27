"""
🗄️ Módulo de Banco de Dados
===========================

Gerenciamento do Data Warehouse com SQLAlchemy ORM.
Implementa padrões corporativos de acesso a dados.
"""

from .connection import DatabaseManager
from .models import Base, Product, PriceHistory, DataQualityLog, ETLJob

__all__ = ['DatabaseManager', 'Base', 'Product', 'PriceHistory', 'DataQualityLog', 'ETLJob']
