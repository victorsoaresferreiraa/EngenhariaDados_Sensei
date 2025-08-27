"""
🔄 ETL Pipeline - Orquestrador Principal
======================================

Componente central que orquestra todo o processo ETL.
Coordena Extract, Transform e Load com monitoramento e controle de qualidade.
"""

import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import traceback

from .extractor import DataExtractor
from .transformer import DataTransformer
from .loader import DataLoader
from ..database.connection import DatabaseManager
from ..monitoring.logger import get_logger
from ..config.settings import get_settings
from ..data_quality.validators import DataQualityValidator


class ETLPipeline:
    """
    🔄 Pipeline ETL Corporativo
    
    Orquestra o processo completo de ETL com:
    - Controle de fluxo e dependências
    - Monitoramento de performance
    - Tratamento de erros robusto
    - Logging detalhado para auditoria
    - Validação de qualidade em cada etapa
    """
    
    def __init__(self, db_manager: DatabaseManager, logger=None):
        """
        🚀 Inicializa o pipeline ETL
        """
        self.db_manager = db_manager
        self.logger = logger or get_logger(self.__class__.__name__)
        self.settings = get_settings()
        
        # Inicializa componentes do pipeline
        self.extractor = DataExtractor()
        self.transformer = DataTransformer()
        self.loader = DataLoader(db_manager)
        self.validator = DataQualityValidator()
        
        # 📊 Métricas do pipeline
        self.pipeline_stats = {
            'total_runs': 0,
            'successful_runs': 0,
            'failed_runs': 0,
            'total_records_processed': 0,
            'total_execution_time': 0,
            'last_run_time': None,
            'last_run_status': None
        }
        
        self.logger.info("🔄 ETL Pipeline inicializado com sucesso")
    
    def run_full_pipeline(self, product_filter: Optional[List[int]] = None) -> Dict[str, Any]:
        """
        🎯 Executa o pipeline ETL completo
        
        Args:
            product_filter: Lista de IDs de produtos específicos (opcional)
            
        Returns:
            Dict com resultado da execução
        """
        start_time = datetime.now()
        self.pipeline_stats['total_runs'] += 1
        
        # Cria job ETL para rastreamento
        etl_job_id = self.loader.create_etl_job('full_pipeline')
        
        if not etl_job_id:
            return {
                'success': False,
                'error': 'Falha ao criar job ETL',
                'execution_time': 0
            }
        
        self.logger.info(f"🚀 Iniciando execução completa do pipeline ETL (Job ID: {etl_job_id})")
        
        try:
            # 📊 Fase 1: Extract (Extração)
            self.logger.info("📊 FASE 1: Iniciando extração de dados")
            extraction_result = self._run_extraction_phase(product_filter)
            
            if not extraction_result['success']:
                self._handle_pipeline_failure(etl_job_id, 'extraction', extraction_result['error'])
                return extraction_result
            
            extracted_data = extraction_result['data']
            
            if not extracted_data:
                self.logger.warning("⚠️ Nenhum dado extraído, finalizando pipeline")
                self.loader.update_etl_job(etl_job_id, 'completed', 0)
                return {
                    'success': True,
                    'message': 'Pipeline executado com sucesso - nenhum dado extraído',
                    'records_processed': 0,
                    'execution_time': (datetime.now() - start_time).total_seconds()
                }
            
            # 🔄 Fase 2: Transform (Transformação)
            self.logger.info("🔄 FASE 2: Iniciando transformação de dados")
            transformation_result = self._run_transformation_phase(extracted_data)
            
            if not transformation_result['success']:
                self._handle_pipeline_failure(etl_job_id, 'transformation', transformation_result['error'])
                return transformation_result
            
            transformed_df = transformation_result['data']
            
            # 💾 Fase 3: Load (Carregamento)
            self.logger.info("💾 FASE 3: Iniciando carregamento de dados")
            loading_result = self._run_loading_phase(transformed_df, etl_job_id)
            
            if not loading_result['success']:
                self._handle_pipeline_failure(etl_job_id, 'loading', loading_result['message'])
                return loading_result
            
            # ✅ Fase 4: Validação Final
            self.logger.info("✅ FASE 4: Validação final de qualidade")
            validation_result = self._run_validation_phase(etl_job_id)
            
            # Salva log de qualidade independente do resultado
            self.loader.load_data_quality_log(validation_result, etl_job_id)
            
            # Finaliza job ETL com sucesso
            total_records = len(extracted_data)
            execution_time = (datetime.now() - start_time).total_seconds()
            
            self.loader.update_etl_job(etl_job_id, 'completed', total_records)
            
            # Atualiza estatísticas do pipeline
            self._update_pipeline_stats(True, total_records, execution_time)
            
            success_message = (
                f"✅ Pipeline ETL executado com sucesso! "
                f"Processados: {total_records} registros, "
                f"Carregados: {loading_result['stats']['inserted']} novos, "
                f"Atualizados: {loading_result['stats']['updated']}, "
                f"Tempo: {execution_time:.2f}s"
            )
            
            self.logger.info(success_message)
            
            return {
                'success': True,
                'message': success_message,
                'records_processed': total_records,
                'records_inserted': loading_result['stats']['inserted'],
                'records_updated': loading_result['stats']['updated'],
                'execution_time': execution_time,
                'data_quality_score': validation_result.get('overall_score', 0),
                'etl_job_id': etl_job_id,
                'extraction_stats': self.extractor.get_extraction_stats(),
                'transformation_summary': transformation_result.get('summary', {}),
                'loading_stats': loading_result.get('loading_stats', {}),
                'pipeline_stats': self.pipeline_stats
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro crítico no pipeline ETL: {str(e)}")
            self.logger.error(f"❌ Stack trace: {traceback.format_exc()}")
            
            self._handle_pipeline_failure(etl_job_id, 'critical_error', str(e))
            
            return {
                'success': False,
                'error': f'Erro crítico no pipeline: {str(e)}',
                'execution_time': (datetime.now() - start_time).total_seconds(),
                'etl_job_id': etl_job_id
            }
    
    def _run_extraction_phase(self, product_filter: Optional[List[int]] = None) -> Dict[str, Any]:
        """
        📊 Executa a fase de extração
        """
        try:
            # Busca produtos para monitoramento
            products = self.db_manager.get_active_products(product_filter)
            
            if not products:
                return {
                    'success': False,
                    'error': 'Nenhum produto ativo encontrado para monitoramento'
                }
            
            self.logger.info(f"📊 Extraindo dados de {len(products)} produtos")
            
            # Executa extração
            extracted_data = self.extractor.extract_multiple_products(products)
            
            # Verifica se houve pelo menos uma extração bem-sucedida
            successful_extractions = [data for data in extracted_data if data.extraction_success]
            
            if not successful_extractions:
                return {
                    'success': False,
                    'error': 'Nenhuma extração foi bem-sucedida'
                }
            
            self.logger.info(f"✅ Extração concluída: {len(successful_extractions)}/{len(extracted_data)} sucessos")
            
            return {
                'success': True,
                'data': extracted_data,
                'total_products': len(products),
                'successful_extractions': len(successful_extractions)
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro na fase de extração: {str(e)}")
            return {
                'success': False,
                'error': f'Erro na extração: {str(e)}'
            }
    
    def _run_transformation_phase(self, extracted_data: List) -> Dict[str, Any]:
        """
        🔄 Executa a fase de transformação
        """
        try:
            # Transforma dados extraídos
            transformed_df = self.transformer.transform_extracted_data(extracted_data)
            
            if transformed_df.empty:
                return {
                    'success': False,
                    'error': 'Nenhum dado válido após transformação'
                }
            
            # Gera resumo da transformação
            transformation_summary = self.transformer.get_transformation_summary(transformed_df)
            
            self.logger.info(
                f"✅ Transformação concluída: "
                f"{transformation_summary['valid_records']}/{transformation_summary['total_records']} válidos"
            )
            
            return {
                'success': True,
                'data': transformed_df,
                'summary': transformation_summary
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro na fase de transformação: {str(e)}")
            return {
                'success': False,
                'error': f'Erro na transformação: {str(e)}'
            }
    
    def _run_loading_phase(self, transformed_df, etl_job_id: int) -> Dict[str, Any]:
        """
        💾 Executa a fase de carregamento
        """
        try:
            # Carrega dados no data warehouse
            loading_result = self.loader.load_price_data(transformed_df, etl_job_id)
            
            return loading_result
            
        except Exception as e:
            self.logger.error(f"❌ Erro na fase de carregamento: {str(e)}")
            return {
                'success': False,
                'message': f'Erro no carregamento: {str(e)}'
            }
    
    def _run_validation_phase(self, etl_job_id: int) -> Dict[str, Any]:
        """
        ✅ Executa a fase de validação final
        """
        try:
            # Executa validação completa
            validation_result = self.validator.run_full_validation(self.db_manager)
            
            self.logger.info(f"✅ Validação concluída: {validation_result['overall_score']:.1f}% de qualidade")
            
            return validation_result
            
        except Exception as e:
            self.logger.error(f"❌ Erro na fase de validação: {str(e)}")
            return {
                'overall_score': 0,
                'passed_validations': 0,
                'failed_validations': 1,
                'validations': [{
                    'name': 'validation_phase_error',
                    'status': 'failed',
                    'message': f'Erro na validação: {str(e)}'
                }]
            }
    
    def _handle_pipeline_failure(self, etl_job_id: int, phase: str, error_message: str):
        """
        ❌ Trata falhas do pipeline
        """
        self.loader.update_etl_job(etl_job_id, 'failed', 0, f'{phase}: {error_message}')
        self._update_pipeline_stats(False, 0, 0)
        self.logger.error(f"❌ Pipeline falhou na fase {phase}: {error_message}")
    
    def _update_pipeline_stats(self, success: bool, records_processed: int, execution_time: float):
        """
        📊 Atualiza estatísticas do pipeline
        """
        if success:
            self.pipeline_stats['successful_runs'] += 1
        else:
            self.pipeline_stats['failed_runs'] += 1
        
        self.pipeline_stats['total_records_processed'] += records_processed
        self.pipeline_stats['total_execution_time'] += execution_time
        self.pipeline_stats['last_run_time'] = datetime.now()
        self.pipeline_stats['last_run_status'] = 'success' if success else 'failed'
    
    def extract_data(self, product_filter: Optional[List[int]] = None) -> List:
        """
        🔍 Executa apenas a extração de dados
        """
        self.logger.info("🔍 Executando apenas extração de dados")
        
        try:
            products = self.db_manager.get_active_products(product_filter)
            if not products:
                self.logger.warning("⚠️ Nenhum produto ativo encontrado")
                return []
            
            extracted_data = self.extractor.extract_multiple_products(products)
            
            successful_count = sum(1 for data in extracted_data if data.extraction_success)
            self.logger.info(f"✅ Extração concluída: {successful_count}/{len(extracted_data)} sucessos")
            
            return extracted_data
            
        except Exception as e:
            self.logger.error(f"❌ Erro na extração: {str(e)}")
            return []
    
    def get_pipeline_health(self) -> Dict[str, Any]:
        """
        🩺 Retorna saúde do pipeline
        """
        total_runs = self.pipeline_stats['total_runs']
        if total_runs == 0:
            success_rate = 100.0
        else:
            success_rate = (self.pipeline_stats['successful_runs'] / total_runs) * 100
        
        # Determina status da saúde
        if success_rate >= 95:
            health_status = 'excellent'
        elif success_rate >= 80:
            health_status = 'good'
        elif success_rate >= 60:
            health_status = 'fair'
        else:
            health_status = 'poor'
        
        return {
            'health_status': health_status,
            'success_rate': success_rate,
            'total_runs': total_runs,
            'successful_runs': self.pipeline_stats['successful_runs'],
            'failed_runs': self.pipeline_stats['failed_runs'],
            'last_run_time': self.pipeline_stats['last_run_time'],
            'last_run_status': self.pipeline_stats['last_run_status'],
            'average_execution_time': (
                self.pipeline_stats['total_execution_time'] / max(total_runs, 1)
            ),
            'total_records_processed': self.pipeline_stats['total_records_processed'],
            'component_stats': {
                'extractor': self.extractor.get_extraction_stats(),
                'transformer': self.transformer.transformation_stats,
                'loader': self.loader.get_loading_stats()
            }
        }
    
    def reset_pipeline_stats(self):
        """
        🔄 Reseta todas as estatísticas do pipeline
        """
        self.pipeline_stats = {
            'total_runs': 0,
            'successful_runs': 0,
            'failed_runs': 0,
            'total_records_processed': 0,
            'total_execution_time': 0,
            'last_run_time': None,
            'last_run_status': None
        }
        
        # Reseta estatísticas dos componentes
        self.extractor.reset_stats()
        self.transformer.reset_stats()
        self.loader.reset_stats()
        
        self.logger.info("🔄 Todas as estatísticas do pipeline foram resetadas")
