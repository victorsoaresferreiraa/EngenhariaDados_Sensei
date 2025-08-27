"""
🔌 Gerenciador de Conexão com Banco de Dados
===========================================

Implementa padrões corporativos para conexão e gerenciamento do Data Warehouse.
Suporte a múltiplos bancos de dados (SQLite, PostgreSQL) com pooling e transações.
"""

import os
import pandas as pd
from typing import Optional, List, Dict, Any, Union
from contextlib import contextmanager
from sqlalchemy import create_engine, text, inspect, func
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import StaticPool
from datetime import datetime, timedelta
import json

from .models import Base, Product, PriceHistory, DataQualityLog, ETLJob, SystemMetric, Alert
from ..monitoring.logger import get_logger
from ..config.settings import get_settings


class DatabaseManager:
    """
    🗄️ Gerenciador de Banco de Dados Corporativo
    
    Responsável por:
    - Conexões seguras com pool de conexões
    - Gerenciamento de sessões e transações
    - Operações CRUD otimizadas
    - Backup e restauração
    - Monitoramento de performance
    """
    
    def __init__(self, database_url: Optional[str] = None):
        """
        🚀 Inicializa o gerenciador de banco
        """
        self.logger = get_logger(self.__class__.__name__)
        self.settings = get_settings()
        
        # Usa URL fornecida ou das configurações
        self.database_url = database_url or self.settings.database_url
        
        # Configurações específicas por tipo de banco
        self.engine_config = self._get_engine_config()
        
        # Cria engine com configurações otimizadas
        self.engine = create_engine(
            self.database_url,
            **self.engine_config
        )
        
        # Session factory
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
        
        # Métricas de conexão
        self.connection_stats = {
            'total_connections': 0,
            'active_connections': 0,
            'failed_connections': 0,
            'total_queries': 0,
            'failed_queries': 0
        }
        
        self.logger.info(f"🗄️ DatabaseManager inicializado: {self._get_db_type()}")
    
    def _get_engine_config(self) -> Dict[str, Any]:
        """
        ⚙️ Retorna configurações otimizadas para o engine
        """
        config = {
            'echo': self.settings.log_level == 'DEBUG',
            'pool_pre_ping': True,
            'connect_args': {}
        }
        
        if 'sqlite' in self.database_url.lower():
            # Configurações para SQLite
            config.update({
                'poolclass': StaticPool,
                'connect_args': {
                    'check_same_thread': False,
                    'timeout': 30
                }
            })
        elif 'postgresql' in self.database_url.lower():
            # Configurações para PostgreSQL
            config.update({
                'pool_size': 10,
                'max_overflow': 20,
                'pool_recycle': 3600,
                'pool_timeout': 30
            })
        
        return config
    
    def _get_db_type(self) -> str:
        """
        🔍 Identifica o tipo de banco de dados
        """
        if 'sqlite' in self.database_url.lower():
            return 'SQLite'
        elif 'postgresql' in self.database_url.lower():
            return 'PostgreSQL'
        elif 'mysql' in self.database_url.lower():
            return 'MySQL'
        else:
            return 'Unknown'
    
    def create_tables(self):
        """
        🏗️ Cria todas as tabelas do schema
        """
        try:
            Base.metadata.create_all(bind=self.engine)
            self.logger.info("✅ Tabelas criadas/verificadas com sucesso")
            
            # Verifica se há dados de exemplo para inserir
            self._insert_sample_products_if_empty()
            
        except SQLAlchemyError as e:
            self.logger.error(f"❌ Erro ao criar tabelas: {str(e)}")
            raise
    
    def _insert_sample_products_if_empty(self):
        """
        📊 Insere produtos de exemplo se a tabela estiver vazia
        Apenas para demonstração e testes iniciais
        """
        try:
            with self.get_session() as session:
                product_count = session.query(Product).count()
                
                if product_count == 0:
                    self.logger.info("📊 Inserindo produtos de exemplo para demonstração")
                    
                    sample_products = [
                        {
                            'name': 'Smartphone Samsung Galaxy A54',
                            'url': 'https://www.example-store.com/smartphone-samsung-galaxy-a54',
                            'css_selector': '.price, .valor, .preco, [data-price]',
                            'target_price': 800.00,
                            'max_price_threshold': 1200.00,
                            'min_price_threshold': 600.00
                        },
                        {
                            'name': 'Notebook Dell Inspiron 15',
                            'url': 'https://www.example-store.com/notebook-dell-inspiron-15',
                            'css_selector': '.price, .valor, .preco, .price-value',
                            'target_price': 2500.00,
                            'max_price_threshold': 3000.00,
                            'min_price_threshold': 2000.00
                        },
                        {
                            'name': 'Fone de Ouvido Bluetooth JBL',
                            'url': 'https://www.example-store.com/fone-bluetooth-jbl',
                            'css_selector': '.price, .valor, .preco',
                            'target_price': 150.00,
                            'max_price_threshold': 250.00,
                            'min_price_threshold': 100.00
                        }
                    ]
                    
                    for product_data in sample_products:
                        product = Product(**product_data)
                        session.add(product)
                    
                    session.commit()
                    self.logger.info(f"✅ {len(sample_products)} produtos de exemplo inseridos")
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao inserir produtos de exemplo: {str(e)}")
    
    @contextmanager
    def get_session(self) -> Session:
        """
        🔐 Context manager para sessões de banco
        Garante que as sessões sejam sempre fechadas adequadamente
        """
        session = self.SessionLocal()
        self.connection_stats['total_connections'] += 1
        self.connection_stats['active_connections'] += 1
        
        try:
            yield session
        except SQLAlchemyError as e:
            session.rollback()
            self.connection_stats['failed_connections'] += 1
            self.logger.error(f"❌ Erro de banco de dados: {str(e)}")
            raise
        except Exception as e:
            session.rollback()
            self.connection_stats['failed_connections'] += 1
            self.logger.error(f"❌ Erro inesperado na sessão: {str(e)}")
            raise
        finally:
            session.close()
            self.connection_stats['active_connections'] -= 1
    
    def execute_custom_query(self, query: str) -> pd.DataFrame:
        """
        🔍 Executa consulta SQL personalizada e retorna DataFrame
        """
        try:
            self.connection_stats['total_queries'] += 1
            
            with self.engine.connect() as connection:
                result = pd.read_sql(query, connection)
                
            self.logger.debug(f"🔍 Consulta executada: {len(result)} registros retornados")
            return result
            
        except Exception as e:
            self.connection_stats['failed_queries'] += 1
            self.logger.error(f"❌ Erro ao executar consulta: {str(e)}")
            raise
    
    # ========== OPERAÇÕES DE PRODUTOS ==========
    
    def get_all_products(self) -> pd.DataFrame:
        """
        📋 Retorna todos os produtos cadastrados
        """
        try:
            with self.get_session() as session:
                products = session.query(Product).all()
                
                if not products:
                    return pd.DataFrame()
                
                data = [product.to_dict() for product in products]
                return pd.DataFrame(data)
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar produtos: {str(e)}")
            return pd.DataFrame()
    
    def get_active_products(self, product_filter: Optional[List[int]] = None) -> List[Dict[str, Any]]:
        """
        🎯 Retorna produtos ativos para monitoramento
        """
        try:
            with self.get_session() as session:
                query = session.query(Product).filter(Product.is_active == True)
                
                if product_filter:
                    query = query.filter(Product.id.in_(product_filter))
                
                products = query.all()
                
                return [
                    {
                        'id': p.id,
                        'name': p.name,
                        'url': p.url,
                        'css_selector': p.css_selector,
                        'target_price': p.target_price
                    }
                    for p in products
                ]
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar produtos ativos: {str(e)}")
            return []
    
    def get_product_names(self) -> List[str]:
        """
        📝 Retorna lista de nomes de produtos
        """
        try:
            with self.get_session() as session:
                names = session.query(Product.name).filter(Product.is_active == True).all()
                return [name[0] for name in names]
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar nomes de produtos: {str(e)}")
            return []
    
    def add_product(self, name: str, url: str, target_price: float = None, 
                   css_selector: str = '.price, .valor, .preco') -> Optional[int]:
        """
        ➕ Adiciona novo produto
        """
        try:
            with self.get_session() as session:
                product = Product(
                    name=name.strip(),
                    url=url.strip(),
                    css_selector=css_selector.strip(),
                    target_price=target_price,
                    is_active=True
                )
                
                session.add(product)
                session.flush()  # Para obter o ID
                product_id = product.id
                session.commit()
                
                self.logger.info(f"✅ Produto adicionado: '{name}' (ID: {product_id})")
                return product_id
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao adicionar produto: {str(e)}")
            return None
    
    def get_total_products(self) -> int:
        """
        📊 Retorna total de produtos cadastrados
        """
        try:
            with self.get_session() as session:
                return session.query(Product).filter(Product.is_active == True).count()
        except:
            return 0
    
    # ========== OPERAÇÕES DE HISTÓRICO DE PREÇOS ==========
    
    def get_price_history(self, start_date: datetime = None, end_date: datetime = None, 
                         product_name: str = None) -> pd.DataFrame:
        """
        📈 Retorna histórico de preços com filtros
        """
        try:
            with self.get_session() as session:
                query = session.query(
                    PriceHistory.id,
                    Product.name.label('product_name'),
                    PriceHistory.current_price,
                    PriceHistory.original_price,
                    PriceHistory.discount_percentage,
                    PriceHistory.availability,
                    PriceHistory.timestamp,
                    PriceHistory.is_anomaly
                ).join(Product)
                
                if start_date:
                    query = query.filter(PriceHistory.timestamp >= start_date)
                
                if end_date:
                    query = query.filter(PriceHistory.timestamp <= end_date)
                
                if product_name:
                    query = query.filter(Product.name.ilike(f'%{product_name}%'))
                
                query = query.order_by(PriceHistory.timestamp.desc())
                
                result = query.all()
                
                if not result:
                    return pd.DataFrame()
                
                data = []
                for row in result:
                    data.append({
                        'id': row.id,
                        'product_name': row.product_name,
                        'current_price': row.current_price,
                        'original_price': row.original_price,
                        'discount_percentage': row.discount_percentage,
                        'availability': row.availability,
                        'timestamp': row.timestamp,
                        'is_anomaly': row.is_anomaly
                    })
                
                return pd.DataFrame(data)
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar histórico de preços: {str(e)}")
            return pd.DataFrame()
    
    def get_price_trends(self, days: int = 30, limit: int = 10) -> pd.DataFrame:
        """
        📊 Retorna tendências de preço dos últimos N dias
        
        TUTORIAL: CONSULTAS AVANÇADAS COM SQLALCHEMY
        ============================================
        
        Esta função demonstra como fazer consultas SQL complexas usando SQLAlchemy ORM:
        
        CONCEITOS ENSINADOS:
        1. Filtros por data (datetime operations)
        2. JOINs entre tabelas relacionadas  
        3. Agrupamento e agregações (GROUP BY)
        4. Subqueries para otimização
        5. Ordenação múltipla (ORDER BY)
        6. Transformação em DataFrame
        
        Args:
            days: Número de dias para buscar dados históricos
            limit: Máximo de registros a retornar
            
        Returns:
            DataFrame com tendências de preço
        """
        try:
            with self.get_session() as session:
                # Calcula data de início (N dias atrás)
                start_date = datetime.now() - timedelta(days=days)
                
                # Query complexa com JOINs e filtros de data
                query = session.query(
                    Product.name.label('product_name'),
                    PriceHistory.current_price,
                    PriceHistory.timestamp,
                    PriceHistory.discount_percentage,
                    Product.url
                ).join(Product).filter(
                    PriceHistory.timestamp >= start_date
                ).order_by(
                    PriceHistory.timestamp.desc()
                ).limit(limit)
                
                result = query.all()
                
                if not result:
                    return pd.DataFrame()
                
                # Converte resultado em DataFrame
                data = []
                for row in result:
                    data.append({
                        'product_name': row.product_name,
                        'current_price': float(row.current_price) if row.current_price else 0.0,
                        'timestamp': row.timestamp,
                        'discount_percentage': float(row.discount_percentage) if row.discount_percentage else 0.0,
                        'url': row.url
                    })
                
                return pd.DataFrame(data)
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar tendências: {str(e)}")
            return pd.DataFrame()
    
    def get_total_price_records(self) -> int:
        """
        📊 Retorna total de registros de preço
        """
        try:
            with self.get_session() as session:
                return session.query(PriceHistory).count()
        except:
            return 0
    
    def get_last_update(self) -> Optional[str]:
        """
        🕒 Retorna timestamp da última atualização
        """
        try:
            with self.get_session() as session:
                last_record = session.query(PriceHistory.timestamp).order_by(
                    PriceHistory.timestamp.desc()
                ).first()
                
                if last_record:
                    return last_record[0].strftime('%d/%m/%Y %H:%M')
                return None
                
        except:
            return None
    
    # ========== OPERAÇÕES DE JOBS ETL ==========
    
    def get_recent_etl_jobs(self, limit: int = 10) -> pd.DataFrame:
        """
        🔄 Retorna jobs ETL recentes
        """
        try:
            with self.get_session() as session:
                jobs = session.query(ETLJob).order_by(
                    ETLJob.start_time.desc()
                ).limit(limit).all()
                
                if not jobs:
                    return pd.DataFrame()
                
                data = [job.to_dict() for job in jobs]
                return pd.DataFrame(data)
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar jobs ETL: {str(e)}")
            return pd.DataFrame()
    
    # ========== OPERAÇÕES DE QUALIDADE DE DADOS ==========
    
    def get_quality_logs(self, limit: int = 20) -> pd.DataFrame:
        """
        ✅ Retorna logs de qualidade de dados
        """
        try:
            with self.get_session() as session:
                logs = session.query(DataQualityLog).order_by(
                    DataQualityLog.timestamp.desc()
                ).limit(limit).all()
                
                if not logs:
                    return pd.DataFrame()
                
                data = [log.to_dict() for log in logs]
                return pd.DataFrame(data)
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar logs de qualidade: {str(e)}")
            return pd.DataFrame()
    
    def get_total_quality_logs(self) -> int:
        """
        📊 Retorna total de logs de qualidade
        """
        try:
            with self.get_session() as session:
                return session.query(DataQualityLog).count()
        except:
            return 0
    
    # ========== OPERAÇÕES DE ALERTAS ==========
    
    def get_recent_alerts(self, limit: int = 10) -> pd.DataFrame:
        """
        🚨 Retorna alertas recentes
        """
        try:
            with self.get_session() as session:
                query = session.query(
                    Alert.timestamp,
                    Alert.alert_type,
                    Alert.severity,
                    Alert.title,
                    Alert.message,
                    Alert.status,
                    Product.name.label('product_name')
                ).outerjoin(Product).filter(
                    Alert.status == 'active'
                ).order_by(Alert.timestamp.desc()).limit(limit)
                
                result = query.all()
                
                if not result:
                    return pd.DataFrame()
                
                data = []
                for row in result:
                    data.append({
                        'timestamp': row.timestamp.strftime('%d/%m/%Y %H:%M'),
                        'tipo': row.alert_type,
                        'severidade': row.severity,
                        'título': row.title,
                        'mensagem': row.message,
                        'produto': row.product_name or 'Sistema',
                        'status': row.status
                    })
                
                return pd.DataFrame(data)
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar alertas: {str(e)}")
            return pd.DataFrame()
    
    # ========== OPERAÇÕES DE MANUTENÇÃO ==========
    
    def cleanup_old_data(self, days: int = 30) -> int:
        """
        🧹 Remove dados antigos
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            total_deleted = 0
            
            with self.get_session() as session:
                # Remove registros de preço antigos
                deleted_prices = session.query(PriceHistory).filter(
                    PriceHistory.timestamp < cutoff_date
                ).delete()
                
                # Remove logs de qualidade antigos
                deleted_quality = session.query(DataQualityLog).filter(
                    DataQualityLog.timestamp < cutoff_date
                ).delete()
                
                # Remove jobs ETL antigos (mantém mais tempo)
                job_cutoff = datetime.now() - timedelta(days=days * 2)
                deleted_jobs = session.query(ETLJob).filter(
                    ETLJob.start_time < job_cutoff
                ).delete()
                
                # Remove alertas resolvidos antigos
                deleted_alerts = session.query(Alert).filter(
                    Alert.status == 'resolved',
                    Alert.timestamp < cutoff_date
                ).delete()
                
                session.commit()
                
                total_deleted = deleted_prices + deleted_quality + deleted_jobs + deleted_alerts
                
                self.logger.info(f"🧹 Limpeza concluída: {total_deleted} registros removidos")
                return total_deleted
                
        except Exception as e:
            self.logger.error(f"❌ Erro na limpeza: {str(e)}")
            return 0
    
    def optimize_database(self):
        """
        🔧 Otimiza o banco de dados
        """
        try:
            with self.engine.connect() as connection:
                if 'sqlite' in self.database_url.lower():
                    connection.execute(text("VACUUM"))
                    connection.execute(text("ANALYZE"))
                    connection.commit()
                elif 'postgresql' in self.database_url.lower():
                    connection.execute(text("ANALYZE"))
                    connection.commit()
                
            self.logger.info("🔧 Banco de dados otimizado")
            
        except Exception as e:
            self.logger.error(f"❌ Erro na otimização: {str(e)}")
            raise
    
    def create_backup(self) -> str:
        """
        💾 Cria backup do banco de dados
        """
        try:
            backup_dir = self.settings.backup_directory
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"backup_{timestamp}.db"
            backup_path = os.path.join(backup_dir, backup_filename)
            
            if 'sqlite' in self.database_url.lower():
                # Para SQLite, simplesmente copia o arquivo
                import shutil
                source_path = self.database_url.replace('sqlite:///', '')
                shutil.copy2(source_path, backup_path)
            else:
                # Para outros bancos, exporta dados
                self._export_database_data(backup_path)
            
            self.logger.info(f"💾 Backup criado: {backup_filename}")
            return backup_filename
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar backup: {str(e)}")
            raise
    
    def _export_database_data(self, backup_path: str):
        """
        📤 Exporta dados do banco para backup
        """
        # Implementação simplificada - em produção seria mais robusta
        with self.get_session() as session:
            # Exporta cada tabela
            tables_data = {}
            
            # Produtos
            products = session.query(Product).all()
            tables_data['products'] = [p.to_dict() for p in products]
            
            # Histórico de preços (últimos 30 dias)
            cutoff = datetime.now() - timedelta(days=30)
            price_history = session.query(PriceHistory).filter(
                PriceHistory.timestamp >= cutoff
            ).all()
            tables_data['price_history'] = [p.to_dict() for p in price_history]
            
            # Salva como JSON
            with open(backup_path, 'w', encoding='utf-8') as f:
                json.dump(tables_data, f, indent=2, default=str)
    
    def get_connection_stats(self) -> Dict[str, Any]:
        """
        📊 Retorna estatísticas de conexão
        """
        return self.connection_stats.copy()
    
    def health_check(self) -> Dict[str, Any]:
        """
        🩺 Verifica saúde do banco de dados
        """
        try:
            start_time = datetime.now()
            
            with self.get_session() as session:
                # Teste de conectividade
                session.execute(text("SELECT 1"))
                
                # Verifica tabelas
                inspector = inspect(self.engine)
                tables = inspector.get_table_names()
                
                # Estatísticas básicas
                product_count = session.query(Product).count()
                price_count = session.query(PriceHistory).count()
                
            response_time = (datetime.now() - start_time).total_seconds()
            
            return {
                'status': 'healthy',
                'database_type': self._get_db_type(),
                'response_time_seconds': response_time,
                'tables_count': len(tables),
                'products_count': product_count,
                'price_records_count': price_count,
                'connection_stats': self.connection_stats
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e),
                'connection_stats': self.connection_stats
            }
