"""
💾 Data Loader - Camada de Carregamento de Dados
===============================================

Componente responsável pelo carregamento dos dados transformados no Data Warehouse.
Implementa estratégias de inserção otimizadas e controle transacional.
"""

import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import text

from ..database.connection import DatabaseManager
from ..database.models import Product, PriceHistory, DataQualityLog, ETLJob
from ..monitoring.logger import get_logger
from ..config.settings import get_settings


class DataLoader:
    """
    💾 Carregador de Dados Corporativo
    
    Responsável por:
    - Inserção eficiente de dados em lote
    - Controle transacional
    - Deduplicação de registros
    - Atualização de metadados
    - Logging de operações
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        🚀 Inicializa o loader
        """
        self.db_manager = db_manager
        self.logger = get_logger(self.__class__.__name__)
        self.settings = get_settings()
        
        # 📊 Métricas de carregamento
        self.loading_stats = {
            'records_inserted': 0,
            'records_updated': 0,
            'records_skipped': 0,
            'batch_operations': 0,
            'total_processing_time': 0
        }
        
        self.logger.info("💾 DataLoader inicializado com sucesso")
    
    def load_price_data(self, df: pd.DataFrame, etl_job_id: Optional[int] = None) -> Dict[str, Any]:
        """
        🎯 Carrega dados de preço no data warehouse
        
        Args:
            df: DataFrame com dados transformados
            etl_job_id: ID do job ETL (opcional)
            
        Returns:
            Dict com estatísticas do carregamento
        """
        start_time = datetime.now()
        self.logger.info(f"💾 Iniciando carregamento de {len(df)} registros")
        
        if df.empty:
            self.logger.warning("⚠️ DataFrame vazio para carregamento")
            return {'success': False, 'message': 'Nenhum dado para carregar'}
        
        try:
            with self.db_manager.get_session() as session:
                # Filtra apenas registros válidos para carregamento
                valid_df = df[
                    (df['is_valid'] == True) & 
                    (df['extraction_success'] == True)
                ].copy()
                
                if valid_df.empty:
                    self.logger.warning("⚠️ Nenhum registro válido para carregamento")
                    return {
                        'success': False, 
                        'message': 'Nenhum registro válido encontrado',
                        'stats': self.loading_stats
                    }
                
                # Processa em batches para otimizar performance
                batch_size = self.settings.batch_size
                total_batches = len(valid_df) // batch_size + (1 if len(valid_df) % batch_size else 0)
                
                results = {
                    'inserted': 0,
                    'updated': 0,
                    'skipped': 0,
                    'errors': []
                }
                
                for i in range(total_batches):
                    start_idx = i * batch_size
                    end_idx = min((i + 1) * batch_size, len(valid_df))
                    batch_df = valid_df.iloc[start_idx:end_idx]
                    
                    self.logger.debug(f"💾 Processando batch {i+1}/{total_batches} ({len(batch_df)} registros)")
                    
                    batch_result = self._load_price_batch(session, batch_df, etl_job_id)
                    
                    results['inserted'] += batch_result['inserted']
                    results['updated'] += batch_result['updated']  
                    results['skipped'] += batch_result['skipped']
                    results['errors'].extend(batch_result['errors'])
                    
                    self.loading_stats['batch_operations'] += 1
                
                # Commit da transação
                session.commit()
                
                # Atualiza estatísticas gerais
                self.loading_stats['records_inserted'] += results['inserted']
                self.loading_stats['records_updated'] += results['updated']
                self.loading_stats['records_skipped'] += results['skipped']
                
                processing_time = (datetime.now() - start_time).total_seconds()
                self.loading_stats['total_processing_time'] += processing_time
                
                success_message = (
                    f"✅ Carregamento concluído: "
                    f"{results['inserted']} inseridos, "
                    f"{results['updated']} atualizados, "
                    f"{results['skipped']} ignorados"
                )
                
                self.logger.info(success_message)
                
                return {
                    'success': True,
                    'message': success_message,
                    'stats': results,
                    'processing_time': processing_time,
                    'loading_stats': self.loading_stats
                }
                
        except SQLAlchemyError as e:
            self.logger.error(f"❌ Erro de banco de dados no carregamento: {str(e)}")
            return {
                'success': False,
                'message': f'Erro de banco: {str(e)}',
                'stats': self.loading_stats
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro inesperado no carregamento: {str(e)}")
            return {
                'success': False,
                'message': f'Erro inesperado: {str(e)}',
                'stats': self.loading_stats
            }
    
    def _load_price_batch(self, session, batch_df: pd.DataFrame, etl_job_id: Optional[int]) -> Dict[str, Any]:
        """
        💾 Carrega um batch de dados de preço
        """
        results = {
            'inserted': 0,
            'updated': 0,
            'skipped': 0,
            'errors': []
        }
        
        for _, row in batch_df.iterrows():
            try:
                # Verifica se já existe registro similar (mesmo produto, mesmo minuto)
                existing_record = session.query(PriceHistory).filter(
                    PriceHistory.product_id == row['product_id'],
                    PriceHistory.timestamp >= row['extraction_timestamp'].replace(second=0, microsecond=0),
                    PriceHistory.timestamp < row['extraction_timestamp'].replace(second=0, microsecond=0) + pd.Timedelta(minutes=1)
                ).first()
                
                if existing_record:
                    # Atualiza registro existente se o preço mudou
                    if existing_record.current_price != row['current_price']:
                        existing_record.current_price = row['current_price']
                        existing_record.original_price = row.get('original_price')
                        existing_record.discount_percentage = row.get('discount_percentage')
                        existing_record.availability = row['availability']
                        existing_record.source_url = row['source_url']
                        existing_record.css_selector_used = row['css_selector_used']
                        existing_record.is_anomaly = row.get('has_anomaly', False)
                        existing_record.anomaly_details = row.get('anomaly_type', '')
                        existing_record.etl_job_id = etl_job_id
                        
                        results['updated'] += 1
                        self.logger.debug(f"🔄 Registro atualizado para produto {row['product_id']}")
                    else:
                        results['skipped'] += 1
                        self.logger.debug(f"⏭️ Registro ignorado (sem mudança) para produto {row['product_id']}")
                else:
                    # Insere novo registro
                    price_record = PriceHistory(
                        product_id=row['product_id'],
                        current_price=row['current_price'],
                        original_price=row.get('original_price'),
                        discount_percentage=row.get('discount_percentage'),
                        availability=row['availability'],
                        source_url=row['source_url'],
                        timestamp=row['extraction_timestamp'],
                        css_selector_used=row['css_selector_used'],
                        is_anomaly=row.get('has_anomaly', False),
                        anomaly_details=row.get('anomaly_type', ''),
                        etl_job_id=etl_job_id
                    )
                    
                    session.add(price_record)
                    results['inserted'] += 1
                    self.logger.debug(f"➕ Novo registro inserido para produto {row['product_id']}")
                    
            except Exception as e:
                error_msg = f"Erro ao processar produto {row.get('product_id', 'N/A')}: {str(e)}"
                results['errors'].append(error_msg)
                self.logger.error(f"❌ {error_msg}")
        
        return results
    
    def load_data_quality_log(self, validation_results: Dict[str, Any], etl_job_id: Optional[int] = None) -> bool:
        """
        📊 Carrega log de qualidade de dados
        """
        try:
            with self.db_manager.get_session() as session:
                quality_log = DataQualityLog(
                    timestamp=datetime.now(),
                    validation_type='pipeline_validation',
                    passed_validations=validation_results.get('passed_validations', 0),
                    failed_validations=validation_results.get('failed_validations', 0),
                    overall_score=validation_results.get('overall_score', 0),
                    details=str(validation_results.get('validations', [])),
                    etl_job_id=etl_job_id
                )
                
                session.add(quality_log)
                session.commit()
                
                self.logger.info(f"✅ Log de qualidade registrado: {quality_log.overall_score:.1f}% de score")
                return True
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao salvar log de qualidade: {str(e)}")
            return False
    
    def create_etl_job(self, job_type: str, status: str = 'running') -> Optional[int]:
        """
        🔄 Cria registro de job ETL
        """
        try:
            with self.db_manager.get_session() as session:
                etl_job = ETLJob(
                    job_type=job_type,
                    status=status,
                    start_time=datetime.now()
                )
                
                session.add(etl_job)
                session.flush()  # Para obter o ID sem commit
                
                job_id = etl_job.id
                session.commit()
                
                self.logger.info(f"🔄 Job ETL criado: ID {job_id}, tipo '{job_type}'")
                return job_id
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar job ETL: {str(e)}")
            return None
    
    def update_etl_job(self, job_id: int, status: str, records_processed: int = 0, 
                      error_message: Optional[str] = None) -> bool:
        """
        🔄 Atualiza job ETL
        """
        try:
            with self.db_manager.get_session() as session:
                etl_job = session.query(ETLJob).filter(ETLJob.id == job_id).first()
                
                if not etl_job:
                    self.logger.error(f"❌ Job ETL {job_id} não encontrado")
                    return False
                
                etl_job.status = status
                etl_job.end_time = datetime.now()
                etl_job.records_processed = records_processed
                etl_job.error_message = error_message
                
                # Calcula duração
                if etl_job.start_time:
                    duration = etl_job.end_time - etl_job.start_time
                    etl_job.duration_seconds = int(duration.total_seconds())
                
                session.commit()
                
                self.logger.info(f"🔄 Job ETL {job_id} atualizado: {status}")
                return True
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao atualizar job ETL {job_id}: {str(e)}")
            return False
    
    def cleanup_old_data(self, days_to_keep: int = 30) -> int:
        """
        🧹 Remove dados antigos do warehouse
        """
        try:
            cutoff_date = datetime.now() - pd.Timedelta(days=days_to_keep)
            
            with self.db_manager.get_session() as session:
                # Remove registros de preço antigos
                deleted_prices = session.query(PriceHistory).filter(
                    PriceHistory.timestamp < cutoff_date
                ).delete()
                
                # Remove logs de qualidade antigos
                deleted_quality = session.query(DataQualityLog).filter(
                    DataQualityLog.timestamp < cutoff_date
                ).delete()
                
                # Remove jobs ETL antigos (mantém mais tempo para auditoria)
                job_cutoff = datetime.now() - pd.Timedelta(days=days_to_keep * 2)
                deleted_jobs = session.query(ETLJob).filter(
                    ETLJob.start_time < job_cutoff
                ).delete()
                
                session.commit()
                
                total_deleted = deleted_prices + deleted_quality + deleted_jobs
                
                self.logger.info(
                    f"🧹 Limpeza concluída: {deleted_prices} preços, "
                    f"{deleted_quality} logs de qualidade, {deleted_jobs} jobs removidos"
                )
                
                return total_deleted
                
        except Exception as e:
            self.logger.error(f"❌ Erro na limpeza de dados: {str(e)}")
            return 0
    
    def optimize_database(self) -> bool:
        """
        🔧 Otimiza o banco de dados
        """
        try:
            with self.db_manager.get_session() as session:
                # Para SQLite, executa VACUUM para otimizar
                if 'sqlite' in self.settings.database_url.lower():
                    session.execute(text("VACUUM"))
                    session.execute(text("ANALYZE"))
                    session.commit()
                    
                    self.logger.info("🔧 Banco SQLite otimizado (VACUUM + ANALYZE)")
                    return True
                
                # Para PostgreSQL, pode executar outras otimizações
                elif 'postgresql' in self.settings.database_url.lower():
                    session.execute(text("ANALYZE"))
                    session.commit()
                    
                    self.logger.info("🔧 Banco PostgreSQL analisado")
                    return True
                
                return True
                
        except Exception as e:
            self.logger.error(f"❌ Erro na otimização do banco: {str(e)}")
            return False
    
    def get_loading_stats(self) -> Dict[str, Any]:
        """
        📊 Retorna estatísticas de carregamento
        """
        stats = self.loading_stats.copy()
        
        # Calcula métricas derivadas
        total_records = stats['records_inserted'] + stats['records_updated'] + stats['records_skipped']
        
        if total_records > 0:
            stats['insert_rate'] = (stats['records_inserted'] / total_records) * 100
            stats['update_rate'] = (stats['records_updated'] / total_records) * 100
            stats['skip_rate'] = (stats['records_skipped'] / total_records) * 100
        else:
            stats['insert_rate'] = 0
            stats['update_rate'] = 0
            stats['skip_rate'] = 0
        
        if stats['total_processing_time'] > 0:
            stats['records_per_second'] = total_records / stats['total_processing_time']
        else:
            stats['records_per_second'] = 0
        
        return stats
    
    def reset_stats(self):
        """
        🔄 Reseta estatísticas de carregamento
        """
        self.loading_stats = {
            'records_inserted': 0,
            'records_updated': 0,
            'records_skipped': 0,
            'batch_operations': 0,
            'total_processing_time': 0
        }
        self.logger.info("📊 Estatísticas de carregamento resetadas")
