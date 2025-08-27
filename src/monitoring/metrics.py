"""
📊 Sistema de Métricas e Monitoramento
=====================================

Coleta, armazena e analisa métricas de sistema para monitoramento corporativo.
Implementa KPIs, alertas e dashboards de saúde do sistema.
"""

import time
import psutil
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
from collections import defaultdict, deque
import threading
import json

from ..database.connection import DatabaseManager
from ..database.models import SystemMetric, Alert
from .logger import get_logger, StructuredLogger


@dataclass
class MetricPoint:
    """
    📊 Ponto de métrica individual
    """
    timestamp: datetime
    value: float
    tags: Dict[str, str] = None


class MetricsCollector:
    """
    📊 Coletor de métricas em tempo real
    
    Coleta métricas de sistema, aplicação e negócio automaticamente
    """
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = get_logger(self.__class__.__name__)
        self.structured_logger = StructuredLogger("metrics")
        
        # Cache de métricas em memória
        self.metrics_cache = defaultdict(lambda: deque(maxlen=1000))
        self.collection_interval = 60  # segundos
        self.is_collecting = False
        self.collection_thread = None
        
        # Contadores em memória
        self.counters = defaultdict(int)
        self.timers = defaultdict(list)
        self.gauges = defaultdict(float)
        
        self.logger.info("📊 MetricsCollector inicializado")
    
    def start_collection(self):
        """
        🚀 Inicia coleta automática de métricas
        """
        if self.is_collecting:
            self.logger.warning("⚠️ Coleta de métricas já está ativa")
            return
        
        self.is_collecting = True
        self.collection_thread = threading.Thread(target=self._collection_loop, daemon=True)
        self.collection_thread.start()
        
        self.logger.info("🚀 Coleta automática de métricas iniciada")
    
    def stop_collection(self):
        """
        ⏹️ Para coleta automática de métricas
        """
        self.is_collecting = False
        if self.collection_thread:
            self.collection_thread.join(timeout=5)
        
        self.logger.info("⏹️ Coleta automática de métricas parada")
    
    def _collection_loop(self):
        """
        🔄 Loop principal de coleta
        """
        while self.is_collecting:
            try:
                self._collect_system_metrics()
                self._collect_application_metrics()
                self._persist_metrics_batch()
                
                time.sleep(self.collection_interval)
                
            except Exception as e:
                self.logger.error(f"❌ Erro na coleta de métricas: {str(e)}")
                time.sleep(30)  # Aguarda antes de tentar novamente
    
    def _collect_system_metrics(self):
        """
        🖥️ Coleta métricas do sistema operacional
        """
        try:
            now = datetime.now()
            
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            self._add_metric("system.cpu.usage_percent", cpu_percent, now)
            
            # Memória
            memory = psutil.virtual_memory()
            self._add_metric("system.memory.usage_percent", memory.percent, now)
            self._add_metric("system.memory.available_gb", memory.available / (1024**3), now)
            
            # Disco
            disk = psutil.disk_usage('/')
            self._add_metric("system.disk.usage_percent", disk.percent, now)
            self._add_metric("system.disk.free_gb", disk.free / (1024**3), now)
            
            # Rede (se disponível)
            try:
                net_io = psutil.net_io_counters()
                self._add_metric("system.network.bytes_sent", net_io.bytes_sent, now)
                self._add_metric("system.network.bytes_recv", net_io.bytes_recv, now)
            except:
                pass  # Nem sempre disponível
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao coletar métricas de sistema: {str(e)}")
    
    def _collect_application_metrics(self):
        """
        🏢 Coleta métricas da aplicação
        """
        try:
            now = datetime.now()
            
            # Métricas de banco de dados
            with self.db_manager.get_session() as session:
                from ..database.models import Product, PriceHistory, ETLJob
                
                # Contagem de registros
                products_count = session.query(Product).filter(Product.is_active == True).count()
                price_records_count = session.query(PriceHistory).count()
                
                self._add_metric("app.products.active_count", products_count, now)
                self._add_metric("app.price_records.total_count", price_records_count, now)
                
                # Métricas de jobs ETL (últimas 24h)
                yesterday = now - timedelta(days=1)
                recent_jobs = session.query(ETLJob).filter(
                    ETLJob.start_time >= yesterday
                ).all()
                
                successful_jobs = len([j for j in recent_jobs if j.status == 'completed'])
                failed_jobs = len([j for j in recent_jobs if j.status == 'failed'])
                
                self._add_metric("app.etl_jobs.success_24h", successful_jobs, now)
                self._add_metric("app.etl_jobs.failed_24h", failed_jobs, now)
                
                if recent_jobs:
                    avg_duration = sum(j.duration_seconds or 0 for j in recent_jobs if j.duration_seconds) / len(recent_jobs)
                    self._add_metric("app.etl_jobs.avg_duration_seconds", avg_duration, now)
                
                # Métricas de preços (últimas 24h)
                recent_prices = session.query(PriceHistory).filter(
                    PriceHistory.timestamp >= yesterday
                ).all()
                
                if recent_prices:
                    avg_price = sum(p.current_price for p in recent_prices) / len(recent_prices)
                    min_price = min(p.current_price for p in recent_prices)
                    max_price = max(p.current_price for p in recent_prices)
                    
                    self._add_metric("app.prices.avg_24h", avg_price, now)
                    self._add_metric("app.prices.min_24h", min_price, now)
                    self._add_metric("app.prices.max_24h", max_price, now)
                    
                    # Anomalias detectadas
                    anomalies = len([p for p in recent_prices if p.is_anomaly])
                    self._add_metric("app.prices.anomalies_24h", anomalies, now)
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao coletar métricas da aplicação: {str(e)}")
    
    def _add_metric(self, name: str, value: float, timestamp: datetime, tags: Dict[str, str] = None):
        """
        ➕ Adiciona métrica ao cache
        """
        metric_point = MetricPoint(timestamp, value, tags or {})
        self.metrics_cache[name].append(metric_point)
        
        # Atualiza gauge se aplicável
        if name.startswith(('system.', 'app.')):
            self.gauges[name] = value
    
    def _persist_metrics_batch(self):
        """
        💾 Persiste lote de métricas no banco
        """
        try:
            if not self.metrics_cache:
                return
            
            with self.db_manager.get_session() as session:
                metrics_to_save = []
                
                for metric_name, points in self.metrics_cache.items():
                    # Pega apenas os pontos mais recentes não salvos
                    for point in points:
                        metric = SystemMetric(
                            timestamp=point.timestamp,
                            metric_name=metric_name,
                            metric_value=point.value,
                            metric_unit=self._get_metric_unit(metric_name),
                            component=self._get_metric_component(metric_name),
                            tags=json.dumps(point.tags) if point.tags else None
                        )
                        metrics_to_save.append(metric)
                
                if metrics_to_save:
                    session.bulk_save_objects(metrics_to_save)
                    session.commit()
                    
                    self.logger.debug(f"💾 {len(metrics_to_save)} métricas persistidas")
            
            # Limpa cache após persistir
            self.metrics_cache.clear()
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao persistir métricas: {str(e)}")
    
    def _get_metric_unit(self, metric_name: str) -> str:
        """
        📏 Determina unidade da métrica baseada no nome
        """
        if 'percent' in metric_name:
            return 'percent'
        elif 'bytes' in metric_name or 'gb' in metric_name:
            return 'bytes'
        elif 'seconds' in metric_name or 'duration' in metric_name:
            return 'seconds'
        elif 'count' in metric_name:
            return 'count'
        else:
            return 'value'
    
    def _get_metric_component(self, metric_name: str) -> str:
        """
        🏷️ Determina componente da métrica baseado no nome
        """
        if metric_name.startswith('system.'):
            return 'system'
        elif metric_name.startswith('app.'):
            return 'application'
        elif metric_name.startswith('etl.'):
            return 'etl_pipeline'
        else:
            return 'unknown'


class SystemMetrics:
    """
    📊 Sistema de Métricas Corporativo
    
    Interface principal para monitoramento de métricas e saúde do sistema
    """
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = get_logger(self.__class__.__name__)
        self.collector = MetricsCollector(db_manager)
        
        # Cache de métricas calculadas
        self._metrics_cache = {}
        self._cache_expiry = {}
        self._cache_duration = 300  # 5 minutos
        
        self.logger.info("📊 SystemMetrics inicializado")
    
    def start_monitoring(self):
        """
        🚀 Inicia monitoramento completo
        """
        self.collector.start_collection()
        self.logger.info("🚀 Monitoramento de sistema iniciado")
    
    def stop_monitoring(self):
        """
        ⏹️ Para monitoramento
        """
        self.collector.stop_collection()
        self.logger.info("⏹️ Monitoramento de sistema parado")
    
    def get_system_health(self) -> float:
        """
        💚 Calcula score de saúde do sistema (0-100)
        """
        cache_key = "system_health"
        
        if self._is_cached(cache_key):
            return self._metrics_cache[cache_key]
        
        try:
            health_scores = []
            
            # Score de CPU (invertido - menos uso = melhor saúde)
            cpu_usage = self._get_latest_metric("system.cpu.usage_percent")
            if cpu_usage is not None:
                cpu_score = max(0, 100 - cpu_usage)
                health_scores.append(cpu_score)
            
            # Score de memória
            memory_usage = self._get_latest_metric("system.memory.usage_percent")
            if memory_usage is not None:
                memory_score = max(0, 100 - memory_usage)
                health_scores.append(memory_score)
            
            # Score de disco
            disk_usage = self._get_latest_metric("system.disk.usage_percent")
            if disk_usage is not None:
                disk_score = max(0, 100 - disk_usage)
                health_scores.append(disk_score)
            
            # Score de ETL (baseado em taxa de sucesso)
            etl_success_rate = self._calculate_etl_success_rate()
            if etl_success_rate is not None:
                health_scores.append(etl_success_rate)
            
            # Calcula média ponderada
            if health_scores:
                health_score = sum(health_scores) / len(health_scores)
            else:
                health_score = 50.0  # Score neutro se não há dados
            
            self._cache_metric(cache_key, health_score)
            return health_score
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular saúde do sistema: {str(e)}")
            return 50.0
    
    def get_pipeline_status(self) -> str:
        """
        🔄 Retorna status do pipeline ETL
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import ETLJob
                
                # Busca último job
                last_job = session.query(ETLJob).order_by(
                    ETLJob.start_time.desc()
                ).first()
                
                if not last_job:
                    return "Nunca executado"
                
                # Verifica se está executando
                if last_job.status == 'running':
                    return "Executando"
                elif last_job.status == 'completed':
                    return "Saudável"
                elif last_job.status == 'failed':
                    return "Com erro"
                else:
                    return "Desconhecido"
                    
        except Exception as e:
            self.logger.error(f"❌ Erro ao verificar status do pipeline: {str(e)}")
            return "Erro"
    
    def get_data_freshness(self) -> float:
        """
        🕐 Retorna há quantas horas os dados foram atualizados
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import PriceHistory
                
                last_record = session.query(PriceHistory.timestamp).order_by(
                    PriceHistory.timestamp.desc()
                ).first()
                
                if last_record:
                    delta = datetime.now() - last_record[0]
                    return delta.total_seconds() / 3600  # horas
                
                return 999.0  # Dados muito antigos
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao verificar freshness dos dados: {str(e)}")
            return 999.0
    
    def get_error_rate(self) -> float:
        """
        ⚠️ Calcula taxa de erro das últimas 24h
        """
        cache_key = "error_rate_24h"
        
        if self._is_cached(cache_key):
            return self._metrics_cache[cache_key]
        
        try:
            yesterday = datetime.now() - timedelta(days=1)
            
            with self.db_manager.get_session() as session:
                from ..database.models import ETLJob, PriceHistory
                
                # Jobs com erro nas últimas 24h
                total_jobs = session.query(ETLJob).filter(
                    ETLJob.start_time >= yesterday
                ).count()
                
                failed_jobs = session.query(ETLJob).filter(
                    ETLJob.start_time >= yesterday,
                    ETLJob.status == 'failed'
                ).count()
                
                if total_jobs == 0:
                    error_rate = 0.0
                else:
                    error_rate = (failed_jobs / total_jobs) * 100
                
                self._cache_metric(cache_key, error_rate)
                return error_rate
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular taxa de erro: {str(e)}")
            return 0.0
    
    def get_performance_history(self) -> Optional[Dict[str, List]]:
        """
        📈 Retorna histórico de performance
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import SystemMetric
                
                # Busca métricas de CPU das últimas 6 horas
                six_hours_ago = datetime.now() - timedelta(hours=6)
                
                cpu_metrics = session.query(
                    SystemMetric.timestamp,
                    SystemMetric.metric_value
                ).filter(
                    SystemMetric.metric_name == 'system.cpu.usage_percent',
                    SystemMetric.timestamp >= six_hours_ago
                ).order_by(SystemMetric.timestamp).all()
                
                if not cpu_metrics:
                    return None
                
                return {
                    'timestamps': [m.timestamp.strftime('%H:%M') for m in cpu_metrics],
                    'response_times': [m.metric_value for m in cpu_metrics]  # Proxy para response time
                }
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar histórico de performance: {str(e)}")
            return None
    
    def get_error_history(self) -> Optional[Dict[str, List]]:
        """
        📊 Retorna histórico de erros
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import ETLJob
                
                # Agrupa erros por hora nas últimas 24h
                yesterday = datetime.now() - timedelta(days=1)
                
                failed_jobs = session.query(ETLJob).filter(
                    ETLJob.start_time >= yesterday,
                    ETLJob.status == 'failed'
                ).all()
                
                if not failed_jobs:
                    return None
                
                # Agrupa por hora
                error_counts = defaultdict(int)
                for job in failed_jobs:
                    hour_key = job.start_time.strftime('%H:00')
                    error_counts[hour_key] += 1
                
                timestamps = sorted(error_counts.keys())
                counts = [error_counts[ts] for ts in timestamps]
                
                return {
                    'timestamps': timestamps,
                    'error_counts': counts
                }
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar histórico de erros: {str(e)}")
            return None
    
    def get_system_logs(self, level: str = "INFO", limit: int = 50) -> List[Dict[str, Any]]:
        """
        📜 Retorna logs do sistema
        """
        try:
            # Esta é uma implementação simplificada
            # Em produção, integraria com sistema de logs centralizado
            logs = []
            
            # Simula alguns logs baseados no estado atual
            now = datetime.now()
            
            if level in ["INFO", "DEBUG"]:
                logs.extend([
                    {
                        'timestamp': now.strftime('%Y-%m-%d %H:%M:%S'),
                        'level': 'INFO',
                        'message': 'Sistema de monitoramento ativo'
                    },
                    {
                        'timestamp': (now - timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S'),
                        'level': 'INFO',
                        'message': 'Coleta de métricas executada com sucesso'
                    }
                ])
            
            # Adiciona logs de warning se taxa de erro alta
            error_rate = self.get_error_rate()
            if error_rate > 10 and level in ["WARNING", "ERROR"]:
                logs.append({
                    'timestamp': (now - timedelta(minutes=10)).strftime('%Y-%m-%d %H:%M:%S'),
                    'level': 'WARNING',
                    'message': f'Taxa de erro elevada: {error_rate:.1f}%'
                })
            
            return logs[:limit]
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar logs: {str(e)}")
            return []
    
    def _get_latest_metric(self, metric_name: str) -> Optional[float]:
        """
        📊 Busca valor mais recente de uma métrica
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import SystemMetric
                
                latest = session.query(SystemMetric.metric_value).filter(
                    SystemMetric.metric_name == metric_name
                ).order_by(SystemMetric.timestamp.desc()).first()
                
                return latest[0] if latest else None
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar métrica {metric_name}: {str(e)}")
            return None
    
    def _calculate_etl_success_rate(self) -> Optional[float]:
        """
        📊 Calcula taxa de sucesso do ETL
        """
        try:
            yesterday = datetime.now() - timedelta(days=1)
            
            with self.db_manager.get_session() as session:
                from ..database.models import ETLJob
                
                total_jobs = session.query(ETLJob).filter(
                    ETLJob.start_time >= yesterday
                ).count()
                
                if total_jobs == 0:
                    return None
                
                successful_jobs = session.query(ETLJob).filter(
                    ETLJob.start_time >= yesterday,
                    ETLJob.status == 'completed'
                ).count()
                
                return (successful_jobs / total_jobs) * 100
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular taxa de sucesso ETL: {str(e)}")
            return None
    
    def _is_cached(self, key: str) -> bool:
        """
        🗄️ Verifica se métrica está em cache válido
        """
        if key not in self._metrics_cache:
            return False
        
        if key not in self._cache_expiry:
            return False
        
        return datetime.now() < self._cache_expiry[key]
    
    def _cache_metric(self, key: str, value: Any):
        """
        💾 Armazena métrica em cache
        """
        self._metrics_cache[key] = value
        self._cache_expiry[key] = datetime.now() + timedelta(seconds=self._cache_duration)
    
    def record_custom_metric(self, name: str, value: float, unit: str = "count", 
                           component: str = "custom", **tags):
        """
        📊 Registra métrica customizada
        """
        try:
            with self.db_manager.get_session() as session:
                metric = SystemMetric(
                    timestamp=datetime.now(),
                    metric_name=name,
                    metric_value=value,
                    metric_unit=unit,
                    component=component,
                    tags=json.dumps(tags) if tags else None
                )
                
                session.add(metric)
                session.commit()
                
                self.logger.debug(f"📊 Métrica customizada registrada: {name} = {value}")
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao registrar métrica customizada: {str(e)}")
    
    def get_business_metrics(self) -> Dict[str, Any]:
        """
        💼 Retorna métricas de negócio
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import Product, PriceHistory
                
                # Métricas básicas
                active_products = session.query(Product).filter(Product.is_active == True).count()
                total_records = session.query(PriceHistory).count()
                
                # Últimas 24h
                yesterday = datetime.now() - timedelta(days=1)
                recent_records = session.query(PriceHistory).filter(
                    PriceHistory.timestamp >= yesterday
                ).count()
                
                # Métricas de preço
                recent_prices = session.query(PriceHistory.current_price).filter(
                    PriceHistory.timestamp >= yesterday
                ).all()
                
                avg_price = 0
                if recent_prices:
                    prices = [p[0] for p in recent_prices]
                    avg_price = sum(prices) / len(prices)
                
                return {
                    'active_products': active_products,
                    'total_price_records': total_records,
                    'records_last_24h': recent_records,
                    'average_price_24h': round(avg_price, 2),
                    'data_collection_rate': round(recent_records / max(active_products, 1), 2)
                }
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular métricas de negócio: {str(e)}")
            return {}
