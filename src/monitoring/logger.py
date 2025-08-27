"""
📋 Sistema de Logging Profissional
=================================

Implementa logging estruturado usando Loguru com padrões corporativos.
Suporte a múltiplos destinos, rotação de logs e filtragem por contexto.
"""

import sys
import os
from pathlib import Path
from typing import Optional, Dict, Any
from loguru import logger
from datetime import datetime

from ..config.settings import get_settings


class LoggerManager:
    """
    📋 Gerenciador de Logs Corporativo
    
    Centraliza configuração de logs seguindo padrões enterprise:
    - Logs estruturados em JSON
    - Rotação automática por tamanho/tempo
    - Múltiplos níveis e destinos
    - Correlação por request/job ID
    - Filtragem por componente
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.is_configured = False
        self._configure_logger()
    
    def _configure_logger(self):
        """
        ⚙️ Configura o logger com padrões corporativos
        """
        if self.is_configured:
            return
        
        # Remove handlers padrão do loguru
        logger.remove()
        
        # Configuração de formato estruturado
        log_format = (
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        )
        
        # Handler para console (desenvolvimento)
        if self.settings.is_development():
            logger.add(
                sys.stderr,
                format=log_format,
                level=self.settings.log_level,
                colorize=True,
                backtrace=True,
                diagnose=True
            )
        
        # Handler para arquivo (sempre ativo)
        log_file_path = os.path.join(self.settings.logs_directory, "system.log")
        logger.add(
            log_file_path,
            format=log_format,
            level=self.settings.log_level,
            rotation=self.settings.log_rotation,
            retention=self.settings.log_retention,
            compression="zip",
            backtrace=True,
            diagnose=True,
            enqueue=True  # Thread-safe
        )
        
        # Handler para logs de erro separados
        error_log_path = os.path.join(self.settings.logs_directory, "errors.log")
        logger.add(
            error_log_path,
            format=log_format,
            level="ERROR",
            rotation="10 MB",
            retention="1 month",
            compression="zip",
            backtrace=True,
            diagnose=True,
            enqueue=True
        )
        
        # Handler para logs de auditoria (produção)
        if self.settings.is_production():
            audit_log_path = os.path.join(self.settings.logs_directory, "audit.log")
            logger.add(
                audit_log_path,
                format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level} | {name}:{function}:{line} | {message}",
                level="INFO",
                rotation="1 day",
                retention="6 months",
                compression="zip",
                filter=lambda record: "audit" in record["extra"].get("tags", []),
                enqueue=True
            )
        
        # Configura contexto global
        logger.configure(
            extra={
                "app_name": "monitor_precos_corporativo",
                "environment": "production" if self.settings.is_production() else "development",
                "version": "1.0.0"
            }
        )
        
        self.is_configured = True
        logger.info("📋 Sistema de logging configurado com sucesso")
    
    def get_logger(self, name: str) -> logger:
        """
        🏷️ Retorna logger com contexto específico
        """
        return logger.bind(component=name)
    
    def create_job_logger(self, job_id: str, job_type: str) -> logger:
        """
        🔄 Cria logger específico para jobs ETL
        """
        return logger.bind(
            component="etl_job",
            job_id=job_id,
            job_type=job_type,
            tags=["etl", "job"]
        )
    
    def create_audit_logger(self) -> logger:
        """
        📊 Cria logger para auditoria
        """
        return logger.bind(
            component="audit",
            tags=["audit", "security"]
        )


# Instância global do gerenciador
_logger_manager = None


def setup_logger() -> logger:
    """
    🚀 Configura o sistema de logging
    
    Returns:
        logger: Logger principal configurado
    """
    global _logger_manager
    
    if _logger_manager is None:
        _logger_manager = LoggerManager()
    
    return _logger_manager.get_logger("system")


def get_logger(component_name: str) -> logger:
    """
    🔧 Obtém logger para componente específico
    
    Args:
        component_name: Nome do componente/módulo
        
    Returns:
        logger: Logger configurado para o componente
    """
    global _logger_manager
    
    if _logger_manager is None:
        _logger_manager = LoggerManager()
    
    return _logger_manager.get_logger(component_name)


def log_performance(func):
    """
    ⏱️ Decorator para logging de performance
    
    Usage:
        @log_performance
        def my_function():
            pass
    """
    def wrapper(*args, **kwargs):
        component_logger = get_logger(func.__module__)
        start_time = datetime.now()
        
        component_logger.info(f"🚀 Iniciando execução: {func.__name__}")
        
        try:
            result = func(*args, **kwargs)
            execution_time = (datetime.now() - start_time).total_seconds()
            
            component_logger.info(
                f"✅ Execução concluída: {func.__name__} em {execution_time:.3f}s"
            )
            
            return result
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            
            component_logger.error(
                f"❌ Execução falhou: {func.__name__} após {execution_time:.3f}s - {str(e)}"
            )
            
            raise
    
    return wrapper


def log_etl_operation(operation_type: str):
    """
    🔄 Decorator para logging de operações ETL
    
    Usage:
        @log_etl_operation("extraction")
        def extract_data():
            pass
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            etl_logger = get_logger("etl_pipeline")
            start_time = datetime.now()
            
            etl_logger.info(f"🔄 Iniciando operação ETL: {operation_type} - {func.__name__}")
            
            try:
                result = func(*args, **kwargs)
                execution_time = (datetime.now() - start_time).total_seconds()
                
                # Log estruturado para ETL
                etl_logger.bind(
                    operation_type=operation_type,
                    function_name=func.__name__,
                    execution_time=execution_time,
                    status="success"
                ).info(f"✅ Operação ETL concluída: {operation_type}")
                
                return result
                
            except Exception as e:
                execution_time = (datetime.now() - start_time).total_seconds()
                
                etl_logger.bind(
                    operation_type=operation_type,
                    function_name=func.__name__,
                    execution_time=execution_time,
                    status="failed",
                    error=str(e)
                ).error(f"❌ Operação ETL falhou: {operation_type}")
                
                raise
        
        return wrapper
    return decorator


def log_database_operation(operation: str):
    """
    🗄️ Decorator para logging de operações de banco
    
    Usage:
        @log_database_operation("query")
        def execute_query():
            pass
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            db_logger = get_logger("database")
            start_time = datetime.now()
            
            db_logger.debug(f"🗄️ Operação de banco: {operation} - {func.__name__}")
            
            try:
                result = func(*args, **kwargs)
                execution_time = (datetime.now() - start_time).total_seconds()
                
                if execution_time > 1.0:  # Log apenas operações lentas
                    db_logger.warning(
                        f"⚠️ Operação lenta de banco: {operation} - {execution_time:.3f}s"
                    )
                
                return result
                
            except Exception as e:
                execution_time = (datetime.now() - start_time).total_seconds()
                
                db_logger.error(
                    f"❌ Erro em operação de banco: {operation} - {str(e)} após {execution_time:.3f}s"
                )
                
                raise
        
        return wrapper
    return decorator


class StructuredLogger:
    """
    📊 Logger estruturado para métricas e eventos
    
    Facilita criação de logs estruturados para análise posterior
    """
    
    def __init__(self, component: str):
        self.logger = get_logger(component)
        self.component = component
    
    def log_metric(self, metric_name: str, value: float, unit: str = "count", **context):
        """
        📊 Log de métrica estruturada
        """
        self.logger.bind(
            metric_name=metric_name,
            metric_value=value,
            metric_unit=unit,
            timestamp=datetime.now().isoformat(),
            **context
        ).info(f"📊 Métrica: {metric_name} = {value} {unit}")
    
    def log_event(self, event_type: str, message: str, **context):
        """
        📝 Log de evento estruturado
        """
        self.logger.bind(
            event_type=event_type,
            timestamp=datetime.now().isoformat(),
            **context
        ).info(f"📝 Evento: {event_type} - {message}")
    
    def log_error(self, error_type: str, error_message: str, **context):
        """
        ❌ Log de erro estruturado
        """
        self.logger.bind(
            error_type=error_type,
            timestamp=datetime.now().isoformat(),
            **context
        ).error(f"❌ Erro: {error_type} - {error_message}")
    
    def log_performance_metric(self, operation: str, duration: float, **context):
        """
        ⏱️ Log de métrica de performance
        """
        self.logger.bind(
            operation=operation,
            duration_seconds=duration,
            timestamp=datetime.now().isoformat(),
            **context
        ).info(f"⏱️ Performance: {operation} executado em {duration:.3f}s")


def get_structured_logger(component: str) -> StructuredLogger:
    """
    🏷️ Retorna logger estruturado para componente
    """
    return StructuredLogger(component)


class LogContext:
    """
    🔗 Context manager para logs com contexto
    
    Usage:
        with LogContext("etl_job", job_id="123"):
            logger.info("Processando dados...")
    """
    
    def __init__(self, component: str, **context):
        self.component = component
        self.context = context
        self.logger = get_logger(component)
    
    def __enter__(self):
        # Adiciona contexto ao logger
        self.bound_logger = self.logger.bind(**self.context)
        return self.bound_logger
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.bound_logger.error(f"❌ Exceção no contexto {self.component}: {exc_val}")
        return False
