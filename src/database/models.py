"""
🗄️ Modelos de Dados - Data Warehouse Schema
==========================================

📚 GUIA EDUCACIONAL - SQLALCHEMY ORM E DATA WAREHOUSE
===================================================

Este módulo implementa a espinha dorsal do nosso sistema: os DADOS!

🎯 **O QUE VOCÊ VAI APRENDER:**

1. **SQLAlchemy ORM**: Object-Relational Mapping (mapear tabelas para classes Python)
2. **Data Warehouse Design**: Modelagem dimensional para analytics
3. **Relacionamentos**: Como tabelas se conectam (Foreign Keys, relationships)
4. **Auditoria**: Campos created_at/updated_at para rastreabilidade
5. **Indexação**: Como otimizar consultas com índices
6. **Serialização**: Converter objetos Python para JSON (APIs)

🏗️ **ARQUITETURA DOS DADOS:**

- **Product**: Dimensão principal (produtos monitorados)
- **PriceHistory**: Fato central (histórico de preços ao longo do tempo)  
- **DataQualityLog**: Log de validações e métricas de qualidade
- **ETLJob**: Controle de execução do pipeline ETL

💡 **POR QUE USAR ORM?**
- Escreve SQL automaticamente
- Previne SQL Injection
- Facilita mudanças no schema
- Permite migrations automatizadas
- Torna código mais legível e mantível
"""

"""
📚 IMPORTS - ENTENDENDO CADA UM
==============================

1. **from sqlalchemy import Column, Integer, String, Float...**
   - Column: Define uma coluna na tabela
   - Integer: Números inteiros (1, 2, 3...)
   - String(500): Texto limitado a 500 caracteres
   - Float: Números decimais (99.90, 15.5...)
   - DateTime: Data e hora completas
   - Boolean: True/False (ativo/inativo)
   - Text: Texto longo (URLs, descrições...)
   - ForeignKey: Conecta tabelas (relacionamentos)

2. **from sqlalchemy.ext.declarative import declarative_base**
   - Base class para todos os modelos
   - Fornece funcionalidades básicas do ORM
   - Todos os modelos herdam desta base

3. **from sqlalchemy.orm import relationship**
   - Define relacionamentos entre tabelas
   - product.price_history = lista de preços do produto
   - Facilita navegação entre dados relacionados

4. **from sqlalchemy.sql import func**
   - Funções SQL como NOW(), COUNT(), SUM()
   - func.now() = timestamp atual automaticamente
   - Essencial para auditoria e cálculos
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional

# Base para todos os modelos
Base = declarative_base()


class Product(Base):
    """
    🏷️ Tabela de Produtos - Dimensão Principal
    
    Armazena informações dos produtos monitorados.
    Esta é uma tabela de dimensão no modelo dimensional.
    """
    __tablename__ = 'products'
    
    # Chave primária
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Informações básicas do produto
    name = Column(String(500), nullable=False, index=True)
    url = Column(Text, nullable=False)
    css_selector = Column(String(1000), nullable=False, default='.price, .valor, .preco')
    
    # Configurações de monitoramento
    target_price = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    
    # Metadados de auditoria
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(100), default='system')
    
    # Configurações adicionais
    monitoring_frequency = Column(Integer, default=3600)  # segundos
    max_price_threshold = Column(Float, nullable=True)
    min_price_threshold = Column(Float, nullable=True)
    
    # Relacionamentos
    price_history = relationship("PriceHistory", back_populates="product", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.name[:50]}...', active={self.is_active})>"
    
    def to_dict(self):
        """
        📄 Serialização para JSON/API
        ============================
        
        Converte o objeto SQLAlchemy para dicionário Python.
        Essencial para APIs REST e exportação de dados.
        
        🔧 **Tratamento de Datetime**:
        - .isoformat(): Converte datetime para string ISO (2024-01-15T10:30:00)
        - Padrão internacional, compatível com JavaScript/JSON
        - if created_at else None: Evita erro se campo for None
        
        💡 **Por que usar?**
        - APIs retornam JSON, não objetos Python
        - Dashboards precisam de dados serializáveis
        - Facilita cache e export de dados
        """
        return {
            'id': self.id,
            'name': self.name,
            'url': self.url,
            'css_selector': self.css_selector,
            'target_price': self.target_price,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at is not None else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at is not None else None,
            'monitoring_frequency': self.monitoring_frequency,
            'max_price_threshold': self.max_price_threshold,
            'min_price_threshold': self.min_price_threshold
        }


class PriceHistory(Base):
    """
    📊 Tabela de Histórico de Preços - Fato Principal
    
    Armazena o histórico completo de preços coletados.
    Esta é a tabela de fatos principal no modelo dimensional.
    """
    __tablename__ = 'price_history'
    
    # Chave primária
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Chave estrangeira para produto
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False, index=True)
    
    # Dados de preço
    current_price = Column(Float, nullable=False, index=True)
    original_price = Column(Float, nullable=True)
    discount_percentage = Column(Float, nullable=True)
    
    # Informações adicionais
    availability = Column(String(100), default='não informado')
    source_url = Column(Text)
    css_selector_used = Column(String(1000))
    
    # Timestamps
    timestamp = Column(DateTime, default=func.now(), nullable=False, index=True)
    extraction_date = Column(DateTime, default=func.now(), nullable=False, index=True)
    
    # Metadados de qualidade
    is_anomaly = Column(Boolean, default=False, index=True)
    anomaly_details = Column(Text)
    confidence_score = Column(Float, default=1.0)
    
    # Rastreamento de job ETL
    etl_job_id = Column(Integer, ForeignKey('etl_jobs.id'), nullable=True)
    
    # Relacionamentos
    product = relationship("Product", back_populates="price_history")
    etl_job = relationship("ETLJob", back_populates="price_records")
    
    def __repr__(self):
        return f"<PriceHistory(id={self.id}, product_id={self.product_id}, price={self.current_price}, timestamp={self.timestamp})>"
    
    def to_dict(self):
        """
        📊 Serialização do Histórico de Preços
        =====================================
        
        Converte dados de preço para formato JSON-compatível.
        Inclui tratamento especial para campos financeiros.
        """
        return {
            'id': self.id,
            'product_id': self.product_id,
            'current_price': float(self.current_price) if self.current_price is not None else None,
            'original_price': float(self.original_price) if self.original_price is not None else None,
            'discount_percentage': float(self.discount_percentage) if self.discount_percentage is not None else None,
            'availability': self.availability,
            'timestamp': self.timestamp.isoformat() if self.timestamp is not None else None,
            'is_anomaly': self.is_anomaly,
            'anomaly_details': self.anomaly_details,
            'confidence_score': float(self.confidence_score) if self.confidence_score is not None else None,
            'etl_job_id': self.etl_job_id
        }
    
    @property
    def savings_amount(self) -> Optional[float]:
        """
        💰 Cálculo de Economia
        ====================
        
        Property que calcula automaticamente o valor economizado.
        
        🎯 **Como funciona:**
        1. Verifica se existem both preços (original e atual)
        2. Calcula diferença apenas se original > atual
        3. Retorna valor formatado ou None
        
        💡 **@property decorator:**
        - Permite usar como atributo: savings = price.savings_amount
        - Calcula dinamicamente (sempre atualizado)
        - Não precisa parênteses: price.savings_amount (não price.savings_amount())
        """
        if (self.original_price is not None and 
            self.current_price is not None and 
            self.original_price > self.current_price):
            return round(float(self.original_price) - float(self.current_price), 2)
        return None


class DataQualityLog(Base):
    """
    ✅ Tabela de Logs de Qualidade de Dados
    
    Registra validações de qualidade e métricas de confiabilidade.
    Essencial para monitoramento da saúde dos dados.
    """
    __tablename__ = 'data_quality_logs'
    
    # Chave primária
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Informações da validação
    timestamp = Column(DateTime, default=func.now(), nullable=False, index=True)
    validation_type = Column(String(100), nullable=False, index=True)
    
    # Resultados da validação
    passed_validations = Column(Integer, default=0)
    failed_validations = Column(Integer, default=0)
    overall_score = Column(Float, nullable=False, index=True)
    
    # Detalhes das validações
    details = Column(Text)
    recommendations = Column(Text)
    
    # Rastreamento de job ETL
    etl_job_id = Column(Integer, ForeignKey('etl_jobs.id'), nullable=True)
    
    # Relacionamentos
    etl_job = relationship("ETLJob", back_populates="quality_logs")
    
    def __repr__(self):
        return f"<DataQualityLog(id={self.id}, type='{self.validation_type}', score={self.overall_score}, timestamp={self.timestamp})>"
    
    def to_dict(self):
        """Converte para dicionário para serialização"""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'validation_type': self.validation_type,
            'passed_validations': self.passed_validations,
            'failed_validations': self.failed_validations,
            'overall_score': self.overall_score,
            'details': self.details,
            'recommendations': self.recommendations,
            'etl_job_id': self.etl_job_id
        }


class ETLJob(Base):
    """
    🔄 Tabela de Jobs ETL
    
    Rastreia execuções do pipeline ETL para auditoria e monitoramento.
    Permite análise de performance e debugging.
    """
    __tablename__ = 'etl_jobs'
    
    # Chave primária
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Informações básicas do job
    job_type = Column(String(100), nullable=False, index=True)
    status = Column(String(50), nullable=False, index=True)  # running, completed, failed
    
    # Timestamps de execução
    start_time = Column(DateTime, default=func.now(), nullable=False, index=True)
    end_time = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    
    # Métricas de execução
    records_processed = Column(Integer, default=0)
    records_inserted = Column(Integer, default=0)
    records_updated = Column(Integer, default=0)
    records_failed = Column(Integer, default=0)
    
    # Informações de erro
    error_message = Column(Text, nullable=True)
    error_stack_trace = Column(Text, nullable=True)
    
    # Configurações utilizadas
    config_snapshot = Column(Text, nullable=True)
    
    # Relacionamentos
    price_records = relationship("PriceHistory", back_populates="etl_job")
    quality_logs = relationship("DataQualityLog", back_populates="etl_job")
    
    def __repr__(self):
        return f"<ETLJob(id={self.id}, type='{self.job_type}', status='{self.status}', start={self.start_time})>"
    
    def to_dict(self):
        """Converte para dicionário para serialização"""
        return {
            'id': self.id,
            'job_type': self.job_type,
            'status': self.status,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'duration_seconds': self.duration_seconds,
            'records_processed': self.records_processed,
            'records_inserted': self.records_inserted,
            'records_updated': self.records_updated,
            'records_failed': self.records_failed,
            'error_message': self.error_message
        }
    
    @property
    def is_running(self) -> bool:
        """Verifica se o job está em execução"""
        return self.status == 'running'
    
    @property
    def is_completed(self) -> bool:
        """Verifica se o job foi concluído com sucesso"""
        return self.status == 'completed'
    
    @property
    def is_failed(self) -> bool:
        """Verifica se o job falhou"""
        return self.status == 'failed'
    
    @property
    def success_rate(self) -> float:
        """Calcula taxa de sucesso do job"""
        if self.records_processed == 0:
            return 100.0
        
        successful_records = self.records_processed - self.records_failed
        return (successful_records / self.records_processed) * 100


class SystemMetric(Base):
    """
    📊 Tabela de Métricas do Sistema
    
    Armazena métricas de performance e saúde do sistema.
    Usado para monitoramento e alertas.
    """
    __tablename__ = 'system_metrics'
    
    # Chave primária
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Informações da métrica
    timestamp = Column(DateTime, default=func.now(), nullable=False, index=True)
    metric_name = Column(String(100), nullable=False, index=True)
    metric_value = Column(Float, nullable=False)
    metric_unit = Column(String(50), default='count')
    
    # Contexto da métrica
    component = Column(String(100), nullable=True, index=True)
    tags = Column(Text, nullable=True)  # JSON format
    
    # Metadados
    collection_method = Column(String(100), default='automatic')
    notes = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<SystemMetric(id={self.id}, name='{self.metric_name}', value={self.metric_value}, timestamp={self.timestamp})>"
    
    def to_dict(self):
        """Converte para dicionário para serialização"""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'metric_name': self.metric_name,
            'metric_value': self.metric_value,
            'metric_unit': self.metric_unit,
            'component': self.component,
            'tags': self.tags,
            'collection_method': self.collection_method,
            'notes': self.notes
        }


class Alert(Base):
    """
    🚨 Tabela de Alertas
    
    Registra alertas gerados pelo sistema.
    Permite rastreamento e follow-up de eventos importantes.
    """
    __tablename__ = 'alerts'
    
    # Chave primária
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Informações do alerta
    timestamp = Column(DateTime, default=func.now(), nullable=False, index=True)
    alert_type = Column(String(100), nullable=False, index=True)
    severity = Column(String(20), nullable=False, index=True)  # low, medium, high, critical
    
    # Conteúdo do alerta
    title = Column(String(500), nullable=False)
    message = Column(Text, nullable=False)
    
    # Contexto
    product_id = Column(Integer, ForeignKey('products.id'), nullable=True)
    etl_job_id = Column(Integer, ForeignKey('etl_jobs.id'), nullable=True)
    
    # Status do alerta
    status = Column(String(50), default='active', index=True)  # active, acknowledged, resolved
    acknowledged_at = Column(DateTime, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    
    # Dados adicionais
    alert_data = Column(Text, nullable=True)  # JSON format
    
    # Relacionamentos
    product = relationship("Product")
    etl_job = relationship("ETLJob")
    
    def __repr__(self):
        return f"<Alert(id={self.id}, type='{self.alert_type}', severity='{self.severity}', status='{self.status}')>"
    
    def to_dict(self):
        """Converte para dicionário para serialização"""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'alert_type': self.alert_type,
            'severity': self.severity,
            'title': self.title,
            'message': self.message,
            'product_id': self.product_id,
            'etl_job_id': self.etl_job_id,
            'status': self.status,
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'alert_data': self.alert_data
        }
    
    @property
    def is_active(self) -> bool:
        """Verifica se o alerta está ativo"""
        return self.status == 'active'
    
    @property
    def is_critical(self) -> bool:
        """Verifica se é um alerta crítico"""
        return self.severity == 'critical'
