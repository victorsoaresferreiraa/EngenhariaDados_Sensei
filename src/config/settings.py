"""
⚙️ Configurações Centralizadas do Sistema
=========================================

Este módulo gerencia todas as configurações do sistema de forma centralizada,
seguindo as melhores práticas de desenvolvimento corporativo.
"""

"""
📚 GUIA EDUCACIONAL - IMPORTS E DEPENDÊNCIAS
============================================

Aqui você aprende sobre imports em Python e gerenciamento de dependências:

1. `import os` - Módulo built-in do Python para interação com sistema operacional
   - Permite criar diretórios, ler variáveis de ambiente, verificar arquivos
   - É padrão do Python, não precisa instalar

2. `from typing import Optional` - Sistema de tipagem do Python
   - Optional[str] significa "pode ser string ou None"
   - Ajuda IDEs e ferramentas a detectar erros antes da execução
   - Torna o código mais profissional e legível

3. `from pydantic_settings import BaseSettings` - Nova localização no Pydantic v2
   - BaseSettings mudou de 'pydantic' para 'pydantic-settings' 
   - Isso é gestão de mudanças em bibliotecas (breaking changes)
   - Sempre leia changelogs ao atualizar dependências!

4. `from pydantic import validator` - Decorador para validação
   - Permite criar regras customizadas de validação
   - Roda automaticamente quando dados são carregados
   - Essencial para validar configurações corporativas
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import validator


class Settings(BaseSettings):
    """
    🔧 Classe de configurações usando Pydantic
    
    Gerencia configurações com validação automática e suporte a variáveis de ambiente.
    Isso é uma prática corporativa essencial para diferentes ambientes (dev, staging, prod).
    """
    
    # 🗄️ Configurações do Banco de Dados
    database_url: str = "sqlite:///data/warehouse.db"
    
    # 📊 Configurações do ETL Pipeline
    extraction_interval: int = 3600  # segundos (1 hora)
    max_retries: int = 3
    timeout_seconds: int = 30
    batch_size: int = 100
    
    # 📋 Configurações de Logging
    log_level: str = "INFO"
    log_file_path: str = "logs/system.log"
    log_rotation: str = "1 week"
    log_retention: str = "1 month"
    
    # 🔍 Configurações de Monitoramento
    enable_monitoring: bool = True
    metrics_retention_days: int = 30
    health_check_interval: int = 300  # 5 minutos
    
    # ✅ Configurações de Qualidade de Dados
    data_quality_threshold: float = 80.0  # porcentagem mínima
    enable_auto_validation: bool = True
    validation_frequency: int = 3600  # 1 hora
    
    # 🚨 Configurações de Alertas
    enable_alerts: bool = True
    alert_threshold_percentage: float = 10.0  # desconto mínimo para alerta
    max_daily_alerts: int = 50
    
    # 🌐 Configurações de Web Scraping
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    request_delay: float = 1.0  # segundos entre requisições
    max_concurrent_requests: int = 5
    
    # 📁 Configurações de Diretórios
    data_directory: str = "data"
    logs_directory: str = "logs"
    backup_directory: str = "backups"
    
    @validator('database_url')
    def validate_database_url(cls, v):
        """
        🔍 Valida a URL do banco de dados
        Em ambiente corporativo, é essencial validar todas as configurações críticas
        """
        if not v or len(v.strip()) == 0:
            raise ValueError("Database URL não pode estar vazia")
        return v
    
    @validator('log_level')
    def validate_log_level(cls, v):
        """
        📋 Valida o nível de log
        """
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level deve ser um de: {valid_levels}")
        return v.upper()
    
    @validator('data_quality_threshold')
    def validate_quality_threshold(cls, v):
        """
        ✅ Valida o threshold de qualidade
        """
        if not 0 <= v <= 100:
            raise ValueError("Threshold de qualidade deve estar entre 0 e 100")
        return v
    
    def __init__(self, **kwargs):
        """
        🚀 Inicializa as configurações e cria diretórios necessários
        """
        super().__init__(**kwargs)
        self._create_directories()
    
    def _create_directories(self):
        """
        📁 Cria diretórios necessários se não existirem
        Prática corporativa essencial para deploy automático
        """
        directories = [
            self.data_directory,
            self.logs_directory,
            self.backup_directory
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def get_database_config(self) -> dict:
        """
        🗄️ Retorna configurações específicas do banco
        Útil para diferentes tipos de bancos (SQLite, PostgreSQL, etc.)
        """
        if self.database_url.startswith('sqlite'):
            return {
                'url': self.database_url,
                'echo': self.log_level == 'DEBUG',
                'pool_pre_ping': True
            }
        elif self.database_url.startswith('postgresql'):
            return {
                'url': self.database_url,
                'echo': self.log_level == 'DEBUG',
                'pool_size': 10,
                'max_overflow': 20,
                'pool_pre_ping': True,
                'pool_recycle': 3600
            }
        else:
            return {'url': self.database_url}
    
    def get_logging_config(self) -> dict:
        """
        📋 Retorna configurações de logging estruturado
        Essencial para ambiente corporativo e debugging
        """
        return {
            'level': self.log_level,
            'format': "{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
            'rotation': self.log_rotation,
            'retention': self.log_retention,
            'backtrace': True,
            'diagnose': True
        }
    
    def is_production(self) -> bool:
        """
        🏭 Verifica se está em ambiente de produção
        Usado para ativar/desativar funcionalidades específicas por ambiente
        """
        return os.getenv('ENVIRONMENT', 'development').lower() == 'production'
    
    def is_development(self) -> bool:
        """
        🛠️ Verifica se está em ambiente de desenvolvimento
        """
        return not self.is_production()
    
    class Config:
        """
        ⚙️ Configuração do Pydantic
        Define como a classe deve carregar variáveis de ambiente
        """
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        
        # Mapeamento de variáveis de ambiente
        fields = {
            'database_url': {'env': ['DATABASE_URL', 'DB_URL']},
            'log_level': {'env': ['LOG_LEVEL', 'LOGGING_LEVEL']},
            'extraction_interval': {'env': ['EXTRACTION_INTERVAL', 'ETL_INTERVAL']},
            'max_retries': {'env': ['MAX_RETRIES', 'RETRY_LIMIT']},
            'enable_monitoring': {'env': ['ENABLE_MONITORING', 'MONITORING']},
            'enable_alerts': {'env': ['ENABLE_ALERTS', 'ALERTS']}
        }


# 🌍 Instância global das configurações
# Em ambiente corporativo, isso facilita o acesso às configurações em todo o sistema
settings = Settings()

# 📋 Função helper para facilitar importação
def get_settings() -> Settings:
    """
    🔧 Retorna a instância global de configurações
    
    Usage:
        from src.config import get_settings
        settings = get_settings()
    """
    return settings
