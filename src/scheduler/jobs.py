"""
⏰ Sistema de Jobs Automáticos
=============================

Implementa agendamento de tarefas usando APScheduler.
Gerencia execução automática do pipeline ETL e manutenção do sistema.
"""

import threading
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from apscheduler.events import EVENT_JOB_EXECUTED, EVENT_JOB_ERROR, EVENT_JOB_MISSED
from apscheduler.executors.pool import ThreadPoolExecutor

from ..etl.pipeline import ETLPipeline
from ..monitoring.logger import get_logger, StructuredLogger
from ..config.settings import get_settings


class JobScheduler:
    """
    ⏰ Agendador de Jobs Corporativo
    
    Gerencia execução automática de:
    - Pipeline ETL principal
    - Validação de qualidade de dados
    - Limpeza de dados antigos
    - Backup automático
    - Coleta de métricas
    - Monitoramento de saúde
    """
    
    def __init__(self, etl_pipeline: ETLPipeline, logger=None):
        """
        🚀 Inicializa o agendador de jobs
        """
        self.etl_pipeline = etl_pipeline
        self.logger = logger or get_logger(self.__class__.__name__)
        self.structured_logger = StructuredLogger("scheduler")
        self.settings = get_settings()
        
        # Configurar scheduler
        self.scheduler = BackgroundScheduler(
            executors={
                'default': ThreadPoolExecutor(max_workers=3),
                'etl': ThreadPoolExecutor(max_workers=1)  # ETL exclusivo
            },
            job_defaults={
                'coalesce': True,  # Combina jobs perdidos
                'max_instances': 1,  # Previne sobreposição
                'misfire_grace_time': 300  # 5 minutos de tolerância
            }
        )
        
        # Adicionar listeners de eventos
        self.scheduler.add_listener(
            self._job_executed_listener,
            EVENT_JOB_EXECUTED
        )
        
        self.scheduler.add_listener(
            self._job_error_listener,
            EVENT_JOB_ERROR
        )
        
        self.scheduler.add_listener(
            self._job_missed_listener,
            EVENT_JOB_MISSED
        )
        
        # Estado do scheduler
        self.is_running = False
        self.jobs_configured = False
        
        # Estatísticas de execução
        self.execution_stats = {
            'total_jobs_executed': 0,
            'successful_jobs': 0,
            'failed_jobs': 0,
            'missed_jobs': 0,
            'last_execution': None,
            'etl_executions': 0,
            'maintenance_executions': 0
        }
        
        self.logger.info("⏰ JobScheduler inicializado")
    
    def start_scheduler(self):
        """
        🚀 Inicia o agendador com todos os jobs
        """
        try:
            if self.is_running:
                self.logger.warning("⚠️ Scheduler já está executando")
                return
            
            # Configurar jobs se ainda não foi feito
            if not self.jobs_configured:
                self._configure_default_jobs()
            
            # Iniciar scheduler
            self.scheduler.start()
            self.is_running = True
            
            # Log de jobs agendados
            jobs = self.scheduler.get_jobs()
            job_list = [f"{job.id} ({job.trigger})" for job in jobs]
            
            self.logger.info(f"🚀 Scheduler iniciado com {len(jobs)} jobs: {', '.join(job_list)}")
            self.structured_logger.log_event(
                "scheduler_started",
                f"Scheduler iniciado com {len(jobs)} jobs configurados",
                job_count=len(jobs),
                jobs=job_list
            )
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao iniciar scheduler: {str(e)}")
            raise
    
    def stop_scheduler(self):
        """
        ⏹️ Para o agendador
        """
        try:
            if not self.is_running:
                self.logger.warning("⚠️ Scheduler não está executando")
                return
            
            self.scheduler.shutdown(wait=True)
            self.is_running = False
            
            self.logger.info("⏹️ Scheduler parado com sucesso")
            self.structured_logger.log_event(
                "scheduler_stopped", 
                "Scheduler parado pelo usuário"
            )
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao parar scheduler: {str(e)}")
            raise
    
    def _configure_default_jobs(self):
        """
        ⚙️ Configura jobs padrão do sistema
        """
        try:
            # Job principal: Pipeline ETL a cada hora
            self.add_etl_job(
                job_id="etl_pipeline_hourly",
                interval_minutes=60,
                description="Pipeline ETL principal executado a cada hora"
            )
            
            # Job de validação: A cada 2 horas
            self.add_validation_job(
                job_id="data_quality_validation",
                interval_minutes=120,
                description="Validação de qualidade dos dados"
            )
            
            # Job de limpeza: Diariamente às 2:00
            self.add_maintenance_job(
                job_id="daily_cleanup",
                cron_expression="0 2 * * *",
                description="Limpeza diária de dados antigos"
            )
            
            # Job de métricas: A cada 15 minutos
            self.add_metrics_job(
                job_id="metrics_collection",
                interval_minutes=15,
                description="Coleta de métricas do sistema"
            )
            
            # Job de backup: Semanalmente aos domingos às 3:00
            self.add_backup_job(
                job_id="weekly_backup",
                cron_expression="0 3 * * 0",
                description="Backup semanal do banco de dados"
            )
            
            self.jobs_configured = True
            self.logger.info("⚙️ Jobs padrão configurados com sucesso")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao configurar jobs padrão: {str(e)}")
            raise
    
    def add_etl_job(self, job_id: str, interval_minutes: int = 60, 
                   product_filter: Optional[List[int]] = None,
                   description: str = "Job ETL personalizado"):
        """
        🔄 Adiciona job de pipeline ETL
        """
        try:
            self.scheduler.add_job(
                func=self._execute_etl_pipeline,
                trigger=IntervalTrigger(minutes=interval_minutes),
                id=job_id,
                name=description,
                executor='etl',
                kwargs={'product_filter': product_filter},
                replace_existing=True
            )
            
            self.logger.info(f"🔄 Job ETL adicionado: {job_id} (intervalo: {interval_minutes}min)")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao adicionar job ETL {job_id}: {str(e)}")
            raise
    
    def add_validation_job(self, job_id: str, interval_minutes: int = 120,
                          description: str = "Job de validação"):
        """
        ✅ Adiciona job de validação de qualidade
        """
        try:
            self.scheduler.add_job(
                func=self._execute_data_validation,
                trigger=IntervalTrigger(minutes=interval_minutes),
                id=job_id,
                name=description,
                replace_existing=True
            )
            
            self.logger.info(f"✅ Job de validação adicionado: {job_id}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao adicionar job de validação {job_id}: {str(e)}")
            raise
    
    def add_maintenance_job(self, job_id: str, cron_expression: str,
                           description: str = "Job de manutenção"):
        """
        🧹 Adiciona job de manutenção
        """
        try:
            self.scheduler.add_job(
                func=self._execute_maintenance,
                trigger=CronTrigger.from_crontab(cron_expression),
                id=job_id,
                name=description,
                replace_existing=True
            )
            
            self.logger.info(f"🧹 Job de manutenção adicionado: {job_id} ({cron_expression})")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao adicionar job de manutenção {job_id}: {str(e)}")
            raise
    
    def add_metrics_job(self, job_id: str, interval_minutes: int = 15,
                       description: str = "Job de coleta de métricas"):
        """
        📊 Adiciona job de coleta de métricas
        """
        try:
            self.scheduler.add_job(
                func=self._collect_system_metrics,
                trigger=IntervalTrigger(minutes=interval_minutes),
                id=job_id,
                name=description,
                replace_existing=True
            )
            
            self.logger.info(f"📊 Job de métricas adicionado: {job_id}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao adicionar job de métricas {job_id}: {str(e)}")
            raise
    
    def add_backup_job(self, job_id: str, cron_expression: str,
                      description: str = "Job de backup"):
        """
        💾 Adiciona job de backup
        """
        try:
            self.scheduler.add_job(
                func=self._execute_backup,
                trigger=CronTrigger.from_crontab(cron_expression),
                id=job_id,
                name=description,
                replace_existing=True
            )
            
            self.logger.info(f"💾 Job de backup adicionado: {job_id} ({cron_expression})")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao adicionar job de backup {job_id}: {str(e)}")
            raise
    
    def add_custom_job(self, job_id: str, func: Callable, trigger, 
                      description: str = "Job personalizado", **kwargs):
        """
        🔧 Adiciona job personalizado
        """
        try:
            self.scheduler.add_job(
                func=func,
                trigger=trigger,
                id=job_id,
                name=description,
                kwargs=kwargs,
                replace_existing=True
            )
            
            self.logger.info(f"🔧 Job personalizado adicionado: {job_id}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao adicionar job personalizado {job_id}: {str(e)}")
            raise
    
    def _execute_etl_pipeline(self, product_filter: Optional[List[int]] = None):
        """
        🔄 Executa pipeline ETL
        """
        try:
            self.logger.info("🔄 Iniciando execução automática do pipeline ETL")
            
            start_time = datetime.now()
            result = self.etl_pipeline.run_full_pipeline(product_filter)
            execution_time = (datetime.now() - start_time).total_seconds()
            
            if result['success']:
                self.execution_stats['successful_jobs'] += 1
                self.execution_stats['etl_executions'] += 1
                
                self.structured_logger.log_metric(
                    "etl_job_success",
                    1,
                    "count",
                    execution_time=execution_time,
                    records_processed=result.get('records_processed', 0)
                )
                
                self.logger.info(
                    f"✅ Pipeline ETL executado com sucesso: "
                    f"{result.get('records_processed', 0)} registros em {execution_time:.2f}s"
                )
            else:
                self.execution_stats['failed_jobs'] += 1
                
                self.structured_logger.log_error(
                    "etl_job_failed",
                    result.get('error', 'Erro desconhecido'),
                    execution_time=execution_time
                )
                
                self.logger.error(f"❌ Pipeline ETL falhou: {result.get('error', 'Erro desconhecido')}")
            
        except Exception as e:
            self.execution_stats['failed_jobs'] += 1
            self.logger.error(f"❌ Erro crítico na execução do pipeline ETL: {str(e)}")
    
    def _execute_data_validation(self):
        """
        ✅ Executa validação de qualidade dos dados
        """
        try:
            self.logger.info("✅ Iniciando validação automática de qualidade")
            
            from ..data_quality.validators import DataQualityValidator
            validator = DataQualityValidator()
            
            start_time = datetime.now()
            validation_result = validator.run_full_validation(self.etl_pipeline.db_manager)
            execution_time = (datetime.now() - start_time).total_seconds()
            
            quality_score = validation_result.get('overall_score', 0)
            
            self.structured_logger.log_metric(
                "data_quality_score",
                quality_score,
                "percent",
                execution_time=execution_time,
                validations_run=validation_result.get('total_validations', 0)
            )
            
            if quality_score >= self.settings.data_quality_threshold:
                self.execution_stats['successful_jobs'] += 1
                self.logger.info(f"✅ Validação concluída: {quality_score:.1f}% de qualidade")
            else:
                self.execution_stats['failed_jobs'] += 1
                self.logger.warning(f"⚠️ Qualidade abaixo do threshold: {quality_score:.1f}%")
            
        except Exception as e:
            self.execution_stats['failed_jobs'] += 1
            self.logger.error(f"❌ Erro na validação de qualidade: {str(e)}")
    
    def _execute_maintenance(self):
        """
        🧹 Executa tarefas de manutenção
        """
        try:
            self.logger.info("🧹 Iniciando manutenção automática do sistema")
            
            start_time = datetime.now()
            db_manager = self.etl_pipeline.db_manager
            
            # Limpeza de dados antigos
            deleted_records = db_manager.cleanup_old_data(days=30)
            
            # Otimização do banco
            db_manager.optimize_database()
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            self.execution_stats['successful_jobs'] += 1
            self.execution_stats['maintenance_executions'] += 1
            
            self.structured_logger.log_metric(
                "maintenance_job_success",
                1,
                "count",
                execution_time=execution_time,
                records_deleted=deleted_records
            )
            
            self.logger.info(
                f"✅ Manutenção concluída: {deleted_records} registros removidos "
                f"em {execution_time:.2f}s"
            )
            
        except Exception as e:
            self.execution_stats['failed_jobs'] += 1
            self.logger.error(f"❌ Erro na manutenção: {str(e)}")
    
    def _collect_system_metrics(self):
        """
        📊 Coleta métricas do sistema
        """
        try:
            self.logger.debug("📊 Coletando métricas do sistema")
            
            # Aqui integraria com sistema de métricas
            # Por enquanto, apenas registra que a coleta foi executada
            
            self.structured_logger.log_metric(
                "metrics_collection_success",
                1,
                "count",
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            self.logger.error(f"❌ Erro na coleta de métricas: {str(e)}")
    
    def _execute_backup(self):
        """
        💾 Executa backup do sistema
        """
        try:
            self.logger.info("💾 Iniciando backup automático")
            
            start_time = datetime.now()
            db_manager = self.etl_pipeline.db_manager
            
            backup_filename = db_manager.create_backup()
            execution_time = (datetime.now() - start_time).total_seconds()
            
            self.execution_stats['successful_jobs'] += 1
            
            self.structured_logger.log_event(
                "backup_completed",
                f"Backup criado: {backup_filename}",
                execution_time=execution_time,
                backup_file=backup_filename
            )
            
            self.logger.info(f"✅ Backup concluído: {backup_filename} em {execution_time:.2f}s")
            
        except Exception as e:
            self.execution_stats['failed_jobs'] += 1
            self.logger.error(f"❌ Erro no backup: {str(e)}")
    
    def _job_executed_listener(self, event):
        """
        👂 Listener para jobs executados com sucesso
        """
        self.execution_stats['total_jobs_executed'] += 1
        self.execution_stats['last_execution'] = datetime.now()
        
        self.logger.debug(f"✅ Job executado: {event.job_id}")
    
    def _job_error_listener(self, event):
        """
        👂 Listener para erros em jobs
        """
        self.execution_stats['total_jobs_executed'] += 1
        self.execution_stats['failed_jobs'] += 1
        
        self.logger.error(f"❌ Erro no job {event.job_id}: {event.exception}")
        
        self.structured_logger.log_error(
            "scheduled_job_error",
            f"Job {event.job_id} falhou: {str(event.exception)}",
            job_id=event.job_id,
            exception_type=type(event.exception).__name__
        )
    
    def _job_missed_listener(self, event):
        """
        👂 Listener para jobs perdidos
        """
        self.execution_stats['missed_jobs'] += 1
        
        self.logger.warning(f"⚠️ Job perdido: {event.job_id}")
        
        self.structured_logger.log_event(
            "scheduled_job_missed",
            f"Job {event.job_id} foi perdido",
            job_id=event.job_id
        )
    
    def get_jobs_status(self) -> List[Dict[str, Any]]:
        """
        📋 Retorna status de todos os jobs
        """
        try:
            jobs = self.scheduler.get_jobs()
            jobs_status = []
            
            for job in jobs:
                status = {
                    'id': job.id,
                    'name': job.name,
                    'next_run': job.next_run_time.isoformat() if job.next_run_time else None,
                    'trigger': str(job.trigger),
                    'executor': job.executor,
                    'max_instances': job.max_instances,
                    'pending': job.pending
                }
                jobs_status.append(status)
            
            return jobs_status
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao obter status dos jobs: {str(e)}")
            return []
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """
        📊 Retorna estatísticas de execução
        """
        stats = self.execution_stats.copy()
        
        # Calcula métricas derivadas
        total_jobs = stats['total_jobs_executed']
        if total_jobs > 0:
            stats['success_rate'] = (stats['successful_jobs'] / total_jobs) * 100
            stats['failure_rate'] = (stats['failed_jobs'] / total_jobs) * 100
            stats['miss_rate'] = (stats['missed_jobs'] / total_jobs) * 100
        else:
            stats['success_rate'] = 100.0
            stats['failure_rate'] = 0.0
            stats['miss_rate'] = 0.0
        
        stats['scheduler_running'] = self.is_running
        stats['jobs_configured'] = self.jobs_configured
        stats['active_jobs'] = len(self.scheduler.get_jobs()) if self.is_running else 0
        
        return stats
    
    def remove_job(self, job_id: str):
        """
        🗑️ Remove um job específico
        """
        try:
            self.scheduler.remove_job(job_id)
            self.logger.info(f"🗑️ Job removido: {job_id}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao remover job {job_id}: {str(e)}")
            raise
    
    def pause_job(self, job_id: str):
        """
        ⏸️ Pausa um job específico
        """
        try:
            self.scheduler.pause_job(job_id)
            self.logger.info(f"⏸️ Job pausado: {job_id}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao pausar job {job_id}: {str(e)}")
            raise
    
    def resume_job(self, job_id: str):
        """
        ▶️ Resume um job pausado
        """
        try:
            self.scheduler.resume_job(job_id)
            self.logger.info(f"▶️ Job resumido: {job_id}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao resumir job {job_id}: {str(e)}")
            raise
    
    def run_job_now(self, job_id: str):
        """
        🚀 Executa um job imediatamente
        """
        try:
            job = self.scheduler.get_job(job_id)
            if job:
                self.scheduler.modify_job(job_id, next_run_time=datetime.now())
                self.logger.info(f"🚀 Job agendado para execução imediata: {job_id}")
            else:
                self.logger.error(f"❌ Job não encontrado: {job_id}")
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao executar job {job_id}: {str(e)}")
            raise
