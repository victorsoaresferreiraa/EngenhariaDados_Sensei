"""
📊 Calculadora de KPIs Corporativos
==================================

Calcula indicadores-chave de performance (KPIs) para dashboard executivo.
Implementa métricas de negócio seguindo padrões corporativos de BI.
"""

import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy import func

from ..database.connection import DatabaseManager
from ..monitoring.logger import get_logger
from ..config.settings import get_settings


class KPICalculator:
    """
    📊 Calculadora de KPIs Corporativa
    
    Calcula métricas de negócio essenciais:
    - Economia total gerada
    - Taxa de descoberta de ofertas
    - Qualidade dos dados
    - Performance do sistema
    - ROI do monitoramento
    - Tendências de mercado
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        🚀 Inicializa a calculadora de KPIs
        """
        self.db_manager = db_manager
        self.logger = get_logger(self.__class__.__name__)
        self.settings = get_settings()
        
        # 🎯 Configurações de cálculo
        self.calculation_config = {
            'savings_threshold': 0.05,  # 5% mínimo para considerar economia
            'deal_threshold': self.settings.alert_threshold_percentage,
            'quality_weight': 0.3,
            'performance_weight': 0.4,
            'business_weight': 0.3
        }
        
        self.logger.info("📊 KPICalculator inicializado")
    
    def calculate_total_savings(self, days: int = 30) -> float:
        """
        💰 Calcula economia total gerada no período
        
        Args:
            days: Período em dias para cálculo
            
        Returns:
            float: Economia total em R$
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            with self.db_manager.get_session() as session:
                from ..database.models import PriceHistory
                
                # Busca registros com desconto no período
                savings_records = session.query(
                    PriceHistory.original_price,
                    PriceHistory.current_price,
                    PriceHistory.discount_percentage
                ).filter(
                    PriceHistory.timestamp >= cutoff_date,
                    PriceHistory.original_price.isnot(None),
                    PriceHistory.discount_percentage > self.calculation_config['savings_threshold'] * 100
                ).all()
                
                total_savings = 0.0
                
                for record in savings_records:
                    if record.original_price and record.current_price:
                        savings = record.original_price - record.current_price
                        if savings > 0:
                            total_savings += savings
                
                self.logger.debug(f"💰 Economia total calculada: R$ {total_savings:.2f} ({len(savings_records)} registros)")
                return total_savings
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular economia total: {str(e)}")
            return 0.0
    
    def calculate_average_discount(self, days: int = 30) -> float:
        """
        📉 Calcula desconto médio no período
        
        Args:
            days: Período em dias
            
        Returns:
            float: Desconto médio em percentual
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            with self.db_manager.get_session() as session:
                from ..database.models import PriceHistory
                
                # Busca registros com desconto válido
                discounts = session.query(PriceHistory.discount_percentage).filter(
                    PriceHistory.timestamp >= cutoff_date,
                    PriceHistory.discount_percentage.isnot(None),
                    PriceHistory.discount_percentage > 0,
                    PriceHistory.discount_percentage <= 90  # Filtro de sanidade
                ).all()
                
                if not discounts:
                    return 0.0
                
                discount_values = [d[0] for d in discounts]
                average_discount = sum(discount_values) / len(discount_values)
                
                self.logger.debug(f"📉 Desconto médio calculado: {average_discount:.2f}% ({len(discounts)} registros)")
                return average_discount
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular desconto médio: {str(e)}")
            return 0.0
    
    def count_active_deals(self, days: int = 7) -> int:
        """
        🎯 Conta ofertas ativas (com desconto significativo)
        
        Args:
            days: Período em dias
            
        Returns:
            int: Número de ofertas ativas
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            with self.db_manager.get_session() as session:
                from ..database.models import PriceHistory, Product
                
                # Busca produtos com ofertas ativas
                active_deals = session.query(Product.id).distinct().join(PriceHistory).filter(
                    PriceHistory.timestamp >= cutoff_date,
                    PriceHistory.discount_percentage >= self.calculation_config['deal_threshold'],
                    Product.is_active == True
                ).count()
                
                self.logger.debug(f"🎯 Ofertas ativas encontradas: {active_deals}")
                return active_deals
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao contar ofertas ativas: {str(e)}")
            return 0
    
    def calculate_data_quality_score(self) -> float:
        """
        ✅ Calcula score de qualidade dos dados
        
        Returns:
            float: Score de 0-100
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import DataQualityLog
                
                # Busca último log de qualidade
                latest_quality = session.query(DataQualityLog.overall_score).filter(
                    DataQualityLog.validation_type == 'pipeline_validation'
                ).order_by(DataQualityLog.timestamp.desc()).first()
                
                if latest_quality:
                    score = latest_quality[0]
                    self.logger.debug(f"✅ Score de qualidade: {score:.1f}%")
                    return score
                
                # Se não há logs, calcula baseado em métricas básicas
                return self._calculate_basic_quality_score(session)
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular score de qualidade: {str(e)}")
            return 0.0
    
    def _calculate_basic_quality_score(self, session) -> float:
        """
        📊 Calcula score básico de qualidade
        """
        try:
            from ..database.models import Product, PriceHistory
            
            # Métricas básicas de qualidade
            total_products = session.query(Product).filter(Product.is_active == True).count()
            
            if total_products == 0:
                return 0.0
            
            # Produtos com URLs válidas
            valid_urls = session.query(Product).filter(
                Product.is_active == True,
                Product.url.like('http%')
            ).count()
            
            # Taxa de sucesso de extração (últimas 24h)
            yesterday = datetime.now() - timedelta(days=1)
            successful_extractions = session.query(PriceHistory).filter(
                PriceHistory.timestamp >= yesterday,
                PriceHistory.current_price > 0
            ).count()
            
            total_attempts = session.query(PriceHistory).filter(
                PriceHistory.timestamp >= yesterday
            ).count()
            
            # Calcula scores parciais
            url_score = (valid_urls / total_products) * 100 if total_products > 0 else 0
            extraction_score = (successful_extractions / total_attempts) * 100 if total_attempts > 0 else 50
            
            # Score combinado
            basic_score = (url_score + extraction_score) / 2
            
            self.logger.debug(f"📊 Score básico calculado: {basic_score:.1f}%")
            return basic_score
            
        except Exception as e:
            self.logger.error(f"❌ Erro no cálculo básico de qualidade: {str(e)}")
            return 0.0
    
    def get_savings_ranking(self, limit: int = 10) -> pd.DataFrame:
        """
        🏆 Retorna ranking de produtos por economia
        
        Args:
            limit: Número máximo de produtos
            
        Returns:
            pd.DataFrame: Ranking com economia por produto
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import Product, PriceHistory
                
                # Últimos 30 dias
                month_ago = datetime.now() - timedelta(days=30)
                
                # Query para calcular economia por produto
                savings_query = session.query(
                    Product.name.label('product_name'),
                    func.sum(PriceHistory.original_price - PriceHistory.current_price).label('total_savings'),
                    func.avg(PriceHistory.discount_percentage).label('avg_discount'),
                    func.count(PriceHistory.id).label('deal_count')
                ).join(Product).filter(
                    PriceHistory.timestamp >= month_ago,
                    PriceHistory.original_price.isnot(None),
                    PriceHistory.original_price > PriceHistory.current_price
                ).group_by(Product.name).order_by(
                    func.sum(PriceHistory.original_price - PriceHistory.current_price).desc()
                ).limit(limit)
                
                result = savings_query.all()
                
                if not result:
                    return pd.DataFrame()
                
                # Converte para DataFrame
                data = []
                for row in result:
                    data.append({
                        'product_name': row.product_name,
                        'savings_amount': float(row.total_savings or 0),
                        'avg_discount': float(row.avg_discount or 0),
                        'deal_count': int(row.deal_count or 0)
                    })
                
                df = pd.DataFrame(data)
                
                self.logger.debug(f"🏆 Ranking de economia gerado com {len(df)} produtos")
                return df
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao gerar ranking de economia: {str(e)}")
            return pd.DataFrame()
    
    def calculate_roi_metrics(self) -> Dict[str, float]:
        """
        💹 Calcula métricas de ROI do monitoramento
        
        Returns:
            Dict: Métricas de ROI
        """
        try:
            # Calcula economia dos últimos 30 dias
            total_savings = self.calculate_total_savings(30)
            
            # Estima custo operacional (simplificado)
            estimated_monthly_cost = 100.0  # R$ 100/mês (hipotético)
            
            # ROI = (Economia - Custo) / Custo * 100
            roi_percentage = ((total_savings - estimated_monthly_cost) / estimated_monthly_cost * 100) if estimated_monthly_cost > 0 else 0
            
            # Economia por produto monitorado
            active_products = self._get_active_products_count()
            savings_per_product = total_savings / active_products if active_products > 0 else 0
            
            # Payback period em dias
            daily_savings = total_savings / 30 if total_savings > 0 else 0
            payback_days = estimated_monthly_cost / daily_savings if daily_savings > 0 else 999
            
            roi_metrics = {
                'total_savings_30d': total_savings,
                'estimated_cost': estimated_monthly_cost,
                'roi_percentage': roi_percentage,
                'savings_per_product': savings_per_product,
                'payback_days': min(payback_days, 999),  # Cap para evitar valores extremos
                'break_even': roi_percentage > 0
            }
            
            self.logger.debug(f"💹 ROI calculado: {roi_percentage:.1f}%")
            return roi_metrics
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular ROI: {str(e)}")
            return {
                'total_savings_30d': 0.0,
                'estimated_cost': 100.0,
                'roi_percentage': 0.0,
                'savings_per_product': 0.0,
                'payback_days': 999,
                'break_even': False
            }
    
    def get_top_deals(self, limit: int = 10) -> pd.DataFrame:
        """
        🎯 Retorna as melhores ofertas (maiores descontos) ativas
        
        TUTORIAL: ANÁLISE DE DADOS COM PANDAS
        ====================================
        
        Esta função demonstra como:
        1. Fazer consultas complexas com JOINs
        2. Filtrar dados por critérios de negócio
        3. Ordenar por múltiplos campos
        4. Converter resultados SQL para DataFrame
        5. Aplicar transformações de dados
        
        Args:
            limit: Número máximo de ofertas a retornar
            
        Returns:
            pd.DataFrame: Top ofertas com detalhes de economia
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import Product, PriceHistory
                
                # Busca ofertas com maior desconto dos últimos 7 dias
                week_ago = datetime.now() - timedelta(days=7)
                
                top_deals_query = session.query(
                    Product.name.label('product_name'),
                    Product.url.label('product_url'),
                    PriceHistory.original_price,
                    PriceHistory.current_price,
                    PriceHistory.discount_percentage,
                    (PriceHistory.original_price - PriceHistory.current_price).label('savings_amount'),
                    PriceHistory.timestamp
                ).join(Product).filter(
                    PriceHistory.timestamp >= week_ago,
                    PriceHistory.discount_percentage >= self.calculation_config['deal_threshold'],
                    PriceHistory.original_price.isnot(None),
                    PriceHistory.current_price > 0,
                    Product.is_active == True
                ).order_by(
                    PriceHistory.discount_percentage.desc(),
                    (PriceHistory.original_price - PriceHistory.current_price).desc()
                ).limit(limit)
                
                result = top_deals_query.all()
                
                if not result:
                    self.logger.info("🎯 Nenhuma oferta encontrada no período")
                    return pd.DataFrame()
                
                # Converte resultado para DataFrame
                data = []
                for row in result:
                    data.append({
                        'product_name': row.product_name,
                        'product_url': row.product_url,
                        'original_price': float(row.original_price or 0),
                        'current_price': float(row.current_price or 0),
                        'discount_percentage': float(row.discount_percentage or 0),
                        'savings_amount': float(row.savings_amount or 0),
                        'timestamp': row.timestamp,
                        'deal_quality': self._classify_deal_quality(row.discount_percentage)
                    })
                
                df = pd.DataFrame(data)
                
                # Adiciona rank baseado em economia
                df['rank'] = range(1, len(df) + 1)
                
                self.logger.debug(f"🎯 Top {len(df)} ofertas carregadas")
                return df
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar top ofertas: {str(e)}")
            return pd.DataFrame()
    
    def _classify_deal_quality(self, discount_percentage: float) -> str:
        """
        🏷️ Classifica qualidade da oferta baseada no desconto
        
        TUTORIAL: LÓGICA CONDICIONAL E CLASSIFICAÇÃO
        ===========================================
        
        Args:
            discount_percentage: Percentual de desconto
            
        Returns:
            str: Classificação da oferta
        """
        if discount_percentage >= 50:
            return "⭐⭐⭐ Excelente"
        elif discount_percentage >= 30:
            return "⭐⭐ Muito Boa"
        elif discount_percentage >= 15:
            return "⭐ Boa"
        else:
            return "📝 Regular"
            return {
                'total_savings_30d': 0.0,
                'estimated_cost': 0.0,
                'roi_percentage': 0.0,
                'savings_per_product': 0.0,
                'payback_days': 999,
                'break_even': False
            }
    
    def get_market_trends(self) -> Dict[str, Any]:
        """
        📈 Analisa tendências de mercado
        
        Returns:
            Dict: Tendências identificadas
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import PriceHistory
                
                # Últimas 2 semanas vs 2 semanas anteriores
                now = datetime.now()
                recent_period = now - timedelta(days=14)
                older_period = now - timedelta(days=28)
                
                # Preços médios por período
                recent_avg = session.query(func.avg(PriceHistory.current_price)).filter(
                    PriceHistory.timestamp >= recent_period,
                    PriceHistory.current_price > 0
                ).scalar() or 0
                
                older_avg = session.query(func.avg(PriceHistory.current_price)).filter(
                    PriceHistory.timestamp >= older_period,
                    PriceHistory.timestamp < recent_period,
                    PriceHistory.current_price > 0
                ).scalar() or 0
                
                # Calcula tendência
                if older_avg > 0:
                    price_change_percent = ((recent_avg - older_avg) / older_avg) * 100
                else:
                    price_change_percent = 0
                
                # Contagem de ofertas por período
                recent_deals = session.query(PriceHistory).filter(
                    PriceHistory.timestamp >= recent_period,
                    PriceHistory.discount_percentage >= self.calculation_config['deal_threshold']
                ).count()
                
                older_deals = session.query(PriceHistory).filter(
                    PriceHistory.timestamp >= older_period,
                    PriceHistory.timestamp < recent_period,
                    PriceHistory.discount_percentage >= self.calculation_config['deal_threshold']
                ).count()
                
                # Tendência de ofertas
                deal_change = recent_deals - older_deals
                
                # Determina status da tendência
                if price_change_percent > 5:
                    price_trend = "Alta significativa"
                elif price_change_percent > 1:
                    price_trend = "Alta moderada"
                elif price_change_percent < -5:
                    price_trend = "Queda significativa"
                elif price_change_percent < -1:
                    price_trend = "Queda moderada"
                else:
                    price_trend = "Estável"
                
                trends = {
                    'price_trend': price_trend,
                    'price_change_percent': price_change_percent,
                    'recent_avg_price': recent_avg,
                    'older_avg_price': older_avg,
                    'recent_deals_count': recent_deals,
                    'older_deals_count': older_deals,
                    'deals_change': deal_change,
                    'market_sentiment': self._determine_market_sentiment(price_change_percent, deal_change)
                }
                
                self.logger.debug(f"📈 Tendências analisadas: {price_trend}")
                return trends
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao analisar tendências: {str(e)}")
            return {
                'price_trend': 'Indisponível',
                'price_change_percent': 0,
                'recent_avg_price': 0,
                'older_avg_price': 0,
                'recent_deals_count': 0,
                'older_deals_count': 0,
                'deals_change': 0,
                'market_sentiment': 'Neutro'
            }
    
    def _determine_market_sentiment(self, price_change: float, deal_change: int) -> str:
        """
        🎭 Determina sentiment do mercado
        """
        if price_change < -2 and deal_change > 0:
            return "Muito Favorável"  # Preços caindo e mais ofertas
        elif price_change < 0 or deal_change > 0:
            return "Favorável"
        elif price_change > 2 and deal_change < 0:
            return "Desfavorável"  # Preços subindo e menos ofertas
        else:
            return "Neutro"
    
    def _get_active_products_count(self) -> int:
        """
        📊 Conta produtos ativos
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import Product
                
                return session.query(Product).filter(Product.is_active == True).count()
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao contar produtos ativos: {str(e)}")
            return 0
    
    def get_comprehensive_kpi_dashboard(self) -> Dict[str, Any]:
        """
        📊 Retorna dashboard completo de KPIs
        
        Returns:
            Dict: Todos os KPIs organizados por categoria
        """
        try:
            self.logger.info("📊 Gerando dashboard completo de KPIs")
            
            # KPIs de Negócio
            business_kpis = {
                'total_savings_30d': self.calculate_total_savings(30),
                'average_discount': self.calculate_average_discount(30),
                'active_deals': self.count_active_deals(7),
                'active_products': self._get_active_products_count()
            }
            
            # KPIs de Qualidade
            quality_kpis = {
                'data_quality_score': self.calculate_data_quality_score(),
                'extraction_success_rate': self._calculate_extraction_success_rate(),
                'data_freshness_hours': self._calculate_data_freshness()
            }
            
            # KPIs de Performance
            performance_kpis = {
                'system_health': self._calculate_system_health(),
                'average_response_time': self._calculate_avg_response_time(),
                'uptime_percentage': self._calculate_uptime()
            }
            
            # ROI e Tendências
            roi_metrics = self.calculate_roi_metrics()
            market_trends = self.get_market_trends()
            
            dashboard = {
                'timestamp': datetime.now().isoformat(),
                'business_kpis': business_kpis,
                'quality_kpis': quality_kpis,
                'performance_kpis': performance_kpis,
                'roi_metrics': roi_metrics,
                'market_trends': market_trends,
                'summary': {
                    'total_kpis': len(business_kpis) + len(quality_kpis) + len(performance_kpis),
                    'health_status': self._get_overall_health_status(business_kpis, quality_kpis, performance_kpis),
                    'key_insights': self._generate_key_insights(business_kpis, quality_kpis, roi_metrics)
                }
            }
            
            self.logger.info("📊 Dashboard KPI gerado com sucesso")
            return dashboard
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao gerar dashboard KPI: {str(e)}")
            return {
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'business_kpis': {},
                'quality_kpis': {},
                'performance_kpis': {},
                'roi_metrics': {},
                'market_trends': {}
            }
    
    def _calculate_extraction_success_rate(self) -> float:
        """
        📊 Calcula taxa de sucesso de extração
        """
        try:
            yesterday = datetime.now() - timedelta(days=1)
            
            with self.db_manager.get_session() as session:
                from ..database.models import PriceHistory
                
                total = session.query(PriceHistory).filter(
                    PriceHistory.timestamp >= yesterday
                ).count()
                
                successful = session.query(PriceHistory).filter(
                    PriceHistory.timestamp >= yesterday,
                    PriceHistory.current_price > 0
                ).count()
                
                return (successful / total * 100) if total > 0 else 0
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular taxa de sucesso: {str(e)}")
            return 0.0
    
    def _calculate_data_freshness(self) -> float:
        """
        🕐 Calcula freshness dos dados em horas
        """
        try:
            with self.db_manager.get_session() as session:
                from ..database.models import PriceHistory
                
                latest = session.query(PriceHistory.timestamp).order_by(
                    PriceHistory.timestamp.desc()
                ).first()
                
                if latest:
                    delta = datetime.now() - latest[0]
                    return delta.total_seconds() / 3600
                
                return 999.0
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular freshness: {str(e)}")
            return 999.0
    
    def _calculate_system_health(self) -> float:
        """
        💚 Calcula saúde geral do sistema
        """
        try:
            # Combina múltiplos fatores para determinar saúde
            quality_score = self.calculate_data_quality_score()
            extraction_rate = self._calculate_extraction_success_rate()
            freshness_hours = self._calculate_data_freshness()
            
            # Score de freshness (melhor quando mais recente)
            freshness_score = max(0, 100 - (freshness_hours * 10))
            
            # Média ponderada
            health_score = (quality_score * 0.4 + extraction_rate * 0.4 + freshness_score * 0.2)
            
            return min(100, max(0, health_score))
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular saúde do sistema: {str(e)}")
            return 50.0
    
    def _calculate_avg_response_time(self) -> float:
        """
        ⏱️ Calcula tempo médio de resposta
        """
        # Implementação simplificada - em produção integraria com métricas reais
        return 250.0  # ms
    
    def _calculate_uptime(self) -> float:
        """
        🔋 Calcula uptime do sistema
        """
        # Implementação simplificada - em produção integraria com monitoramento real
        return 99.5  # %
    
    def _get_overall_health_status(self, business: Dict, quality: Dict, performance: Dict) -> str:
        """
        🏥 Determina status geral de saúde
        """
        try:
            # Calcula score médio
            scores = [
                quality.get('data_quality_score', 0),
                performance.get('system_health', 0),
                quality.get('extraction_success_rate', 0)
            ]
            
            avg_score = sum(scores) / len(scores) if scores else 0
            
            if avg_score >= 90:
                return "Excelente"
            elif avg_score >= 80:
                return "Bom"
            elif avg_score >= 70:
                return "Regular"
            else:
                return "Crítico"
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular status de saúde: {str(e)}")
            return "Indeterminado"
    
    def _generate_key_insights(self, business: Dict, quality: Dict, roi: Dict) -> List[str]:
        """
        💡 Gera insights-chave baseados nos KPIs
        """
        insights = []
        
        try:
            # Insight sobre economia
            savings = business.get('total_savings_30d', 0)
            if savings > 1000:
                insights.append(f"🎉 Excelente economia de R$ {savings:.2f} nos últimos 30 dias")
            elif savings > 100:
                insights.append(f"💰 Economia de R$ {savings:.2f} identificada no período")
            
            # Insight sobre qualidade
            quality_score = quality.get('data_quality_score', 0)
            if quality_score >= 90:
                insights.append("✅ Excelente qualidade dos dados mantida")
            elif quality_score < 70:
                insights.append("⚠️ Qualidade dos dados precisa de atenção")
            
            # Insight sobre ROI
            roi_pct = roi.get('roi_percentage', 0)
            if roi_pct > 100:
                insights.append(f"📈 ROI excepcional de {roi_pct:.1f}%")
            elif roi_pct > 0:
                insights.append(f"💹 ROI positivo de {roi_pct:.1f}%")
            
            # Insight sobre ofertas
            deals = business.get('active_deals', 0)
            if deals > 5:
                insights.append(f"🎯 {deals} ofertas ativas identificadas")
            
            if not insights:
                insights.append("📊 Sistema operando normalmente")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao gerar insights: {str(e)}")
            insights = ["📊 Insights temporariamente indisponíveis"]
        
        return insights[:5]  # Máximo 5 insights
