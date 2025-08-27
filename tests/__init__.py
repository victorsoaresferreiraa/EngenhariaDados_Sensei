"""
🧪 Módulo de Testes
==================

Testes automatizados para o sistema de monitoramento de preços corporativo.
Implementa testes unitários e de integração seguindo padrões corporativos.
"""

import os
import sys
import pytest
from pathlib import Path

# Adiciona o diretório src ao path para importações
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

# Configurações de teste
TEST_DATABASE_URL = "sqlite:///:memory:"
TEST_LOG_LEVEL = "DEBUG"

__version__ = "1.0.0"
__test_suite__ = "Monitor de Preços Corporativo"
