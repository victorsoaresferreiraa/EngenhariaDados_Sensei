"""
✅ Validadores de Qualidade de Dados
===================================

Implementa validações automáticas para garantir qualidade e confiabilidade dos dados.
Segue padrões corporativos de Data Quality Management.
"""

import re
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from urllib.parse import urlparse
from dataclasses import dataclass

from sqlalchemy import func, text
from ..database.connection import DatabaseManager
from ..monitoring.logger import get_logger
from ..config.settings import get_settings


@dataclass
class ValidationRule:
    """
    📋 Regra de validação individual
    """
    name: str
    description: str
    validation_type: str  # 'completeness', 'accuracy', 'consistency', 'timeliness'
    severity: str  # 'low', 'medium', 'high', 'critical'
    threshold: float = 0.0
    

@dataclass
class ValidationResult:
    """
    📊 Resultado de uma validação
    """
    rule_name: str
    status: str  # 'passed', 'failed', 'warning'
    score: float  # 0-100
    message: str
    details: Dict[str, Any] = None
    suggestions: str = None


class DataQualityValidator:
    """
    ✅ Validador Corporativo de Qualidade de Dados
    
    Implementa validações automáticas seguindo frameworks de DQ:
    - Completeness (Completude)
    - Accuracy (Precisão)
    - Consistency (Consistência)
    - Timeliness (Pontualidade)
    - Validity (Validade)
    - Uniqueness (Unicidade)
    """
    
    def __init__(self):
        """
        🚀 Inicializa o validador
        """
        self.logger = get_logger(self.__class__.__name__)
        self.settings = get_settings()
        
        # Regras de validação configuráveis
        self.validation_rules = self._initialize_validation_rules()
        
        # Thresholds para alertas
        self.quality_thresholds = {
            'critical': 95.0,
            'warning': self.settings.data_quality_threshold,
            'acceptable': 70.0
        }
        
        self.logger.info("✅ DataQualityValidator inicializado com sucesso")
    
    def _initialize_validation_rules(self) -> List[ValidationRule]:
        """
        📋 Inicializa regras de validação padrão
        """
        return [
            # Completeness Rules
            ValidationRule(
                name="product_name_completeness",
                description="Verifica se todos os produtos têm nomes válidos",
                validation_type="completeness",
                severity="high",
                threshold=95.0
            ),
            ValidationRule(
                name="url_completeness",
                description="Verifica se todas as URLs estão preenchidas",
                validation_type="completeness", 
                severity="critical",
                threshold=100.0
            ),
            ValidationRule(
                name="price_completeness",
                description="Verifica se preços foram extraídos com sucesso",
                validation_type="completeness",
                severity="high",
                threshold=80.0
            ),
            
            # Accuracy Rules
            ValidationRule(
                name="url_format_accuracy",
                description="Verifica se URLs estão em formato válido",
                validation_type="accuracy",
                severity="high",
                threshold=100.0
            ),
            ValidationRule(
                name="price_range_accuracy",
                description="Verifica se preços estão em faixas razoáveis",
                validation_type="accuracy",
                severity="medium",
                threshold=90.0
            ),
            ValidationRule(
                name="discount_accuracy",
                description="Verifica se descontos são logicamente válidos",
                validation_type="accuracy",
                severity="medium",
                threshold=95.0
            ),
            
            # Timeliness Rules
            ValidationRule(
                name="data_freshness",
                description="Verifica se dados foram atualizados recentemente",
                validation_type="timeliness",
                severity="high",
                threshold=90.0
            ),
            
            # Consistency Rules
            ValidationRule(
                name="price_consistency",
                description="Verifica consistência de preços ao longo do tempo",
                validation_type="consistency",
                severity="medium",
                threshold=85.0
            ),
            
            # Uniqueness Rules
            ValidationRule(
                name="product_uniqueness",
                description="Verifica duplicatas de produtos",
                validation_type="uniqueness",
                severity="medium",
                threshold=98.0
            )
        ]
    
    def run_full_validation(self, db_manager: DatabaseManager) -> Dict[str, Any]:
        """
        🎯 Executa validação completa de qualidade
        
        Args:
            db_manager: Gerenciador de banco de dados
            
        Returns:
            Dict com resultado completo da validação
        """
        self.logger.info("🔍 Iniciando validação completa de qualidade de dados")
        
        validation_results = []
        start_time = datetime.now()
        
        try:
            # Executa cada regra de validação
            for rule in self.validation_rules:
                self.logger.debug(f"🔍 Executando validação: {rule.name}")
                
                try:
                    result = self._execute_validation_rule(rule, db_manager)
                    validation_results.append(result)
                    
                    self.logger.debug(
                        f"✅ Validação {rule.name}: {result.status} ({result.score:.1f}%)"
                    )
                    
                except Exception as e:
                    # Se uma validação falha, registra erro mas continua
                    error_result = ValidationResult(
                        rule_name=rule.name,
                        status='failed',
                        score=0.0,
                        message=f"Erro na validação: {str(e)}",
                        suggestions="Verificar logs do sistema para mais detalhes"
                    )
                    validation_results.append(error_result)
                    
                    self.logger.error(f"❌ Erro na validação {rule.name}: {str(e)}")
            
            # Calcula score geral e estatísticas
            overall_score = self._calculate_overall_score(validation_results)
            passed_count = len([r for r in validation_results if r.status == 'passed'])
            failed_count = len([r for r in validation_results if r.status == 'failed'])
            warning_count = len([r for r in validation_results if r.status == 'warning'])
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            # Determina status geral
            if overall_score >= self.quality_thresholds['critical']:
                overall_status = 'excellent'
            elif overall_score >= self.quality_thresholds['warning']:
                overall_status = 'good'
            elif overall_score >= self.quality_thresholds['acceptable']:
                overall_status = 'acceptable'
            else:
                overall_status = 'poor'
            
            # Monta relatório final
            validation_report = {
                'timestamp': start_time.isoformat(),
                'execution_time_seconds': execution_time,
                'overall_score': overall_score,
                'overall_status': overall_status,
                'passed_validations': passed_count,
                'failed_validations': failed_count,
                'warning_validations': warning_count,
                'total_validations': len(validation_results),
                'score_change': self._calculate_score_change(db_manager, overall_score),
                'validations': [
                    {
                        'name': r.rule_name,
                        'status': r.status,
                        'score': r.score,
                        'message': r.message,
                        'suggestions': r.suggestions,
                        'details': r.details
                    }
                    for r in validation_results
                ],
                'recommendations': self._generate_recommendations(validation_results),
                'quality_trends': self._analyze_quality_trends(db_manager)
            }
            
            self.logger.info(
                f"✅ Validação completa finalizada: {overall_score:.1f}% de qualidade "
                f"({passed_count} passed, {failed_count} failed, {warning_count} warnings)"
            )
            
            return validation_report
            
        except Exception as e:
            self.logger.error(f"❌ Erro crítico na validação de qualidade: {str(e)}")
            
            return {
                'timestamp': start_time.isoformat(),
                'overall_score': 0.0,
                'overall_status': 'error',
                'passed_validations': 0,
                'failed_validations': 1,
                'warning_validations': 0,
                'total_validations': 1,
                'score_change': 0.0,
                'validations': [{
                    'name': 'validation_system_error',
                    'status': 'failed',
                    'score': 0.0,
                    'message': f'Erro crítico no sistema de validação: {str(e)}',
                    'suggestions': 'Verificar logs do sistema e configurações'
                }],
                'error': str(e)
            }
    
    def _execute_validation_rule(self, rule: ValidationRule, db_manager: DatabaseManager) -> ValidationResult:
        """
        🔍 Executa uma regra de validação específica
        """
        if rule.name == "product_name_completeness":
            return self._validate_product_name_completeness(db_manager)
        elif rule.name == "url_completeness":
            return self._validate_url_completeness(db_manager)
        elif rule.name == "price_completeness":
            return self._validate_price_completeness(db_manager)
        elif rule.name == "url_format_accuracy":
            return self._validate_url_format_accuracy(db_manager)
        elif rule.name == "price_range_accuracy":
            return self._validate_price_range_accuracy(db_manager)
        elif rule.name == "discount_accuracy":
            return self._validate_discount_accuracy(db_manager)
        elif rule.name == "data_freshness":
            return self._validate_data_freshness(db_manager)
        elif rule.name == "price_consistency":
            return self._validate_price_consistency(db_manager)
        elif rule.name == "product_uniqueness":
            return self._validate_product_uniqueness(db_manager)
        else:
            return ValidationResult(
                rule_name=rule.name,
                status='failed',
                score=0.0,
                message=f"Regra de validação '{rule.name}' não implementada"
            )
    
    def _validate_product_name_completeness(self, db_manager: DatabaseManager) -> ValidationResult:
        """
        📝 Valida completude dos nomes de produtos
        """
        try:
            with db_manager.get_session() as session:
                from ..database.models import Product
                
                total_products = session.query(Product).filter(Product.is_active == True).count()
                
                if total_products == 0:
                    return ValidationResult(
                        rule_name="product_name_completeness",
                        status='warning',
                        score=100.0,
                        message="Nenhum produto ativo encontrado",
                        suggestions="Adicionar produtos para monitoramento"
                    )
                
                # Produtos com nomes válidos (não nulos, não vazios, com pelo menos 3 caracteres)
                valid_products = session.query(Product).filter(
                    Product.is_active == True,
                    Product.name.isnot(None),
                    Product.name != '',
                    func.length(Product.name) >= 3
                ).count()
                
                score = (valid_products / total_products) * 100
                
                if score >= 95:
                    status = 'passed'
                    message = f"Excelente: {valid_products}/{total_products} produtos com nomes válidos"
                elif score >= 80:
                    status = 'warning'
                    message = f"Atenção: {valid_products}/{total_products} produtos com nomes válidos"
                else:
                    status = 'failed'
                    message = f"Crítico: apenas {valid_products}/{total_products} produtos com nomes válidos"
                
                return ValidationResult(
                    rule_name="product_name_completeness",
                    status=status,
                    score=score,
                    message=message,
                    details={'total_products': total_products, 'valid_products': valid_products},
                    suggestions="Revisar produtos com nomes inválidos ou muito curtos" if score < 95 else None
                )
                
        except Exception as e:
            return self._create_error_result("product_name_completeness", str(e))
    
    def _validate_url_completeness(self, db_manager: DatabaseManager) -> ValidationResult:
        """
        🌐 Valida completude das URLs
        """
        try:
            with db_manager.get_session() as session:
                from ..database.models import Product
                
                total_products = session.query(Product).filter(Product.is_active == True).count()
                
                if total_products == 0:
                    return ValidationResult(
                        rule_name="url_completeness",
                        status='warning',
                        score=100.0,
                        message="Nenhum produto ativo encontrado"
                    )
                
                # Produtos com URLs válidas
                valid_urls = session.query(Product).filter(
                    Product.is_active == True,
                    Product.url.isnot(None),
                    Product.url != '',
                    Product.url.like('http%')
                ).count()
                
                score = (valid_urls / total_products) * 100
                
                if score == 100:
                    status = 'passed'
                    message = f"Perfeito: todas as {total_products} URLs estão preenchidas"
                elif score >= 90:
                    status = 'warning'
                    message = f"Atenção: {valid_urls}/{total_products} URLs válidas"
                else:
                    status = 'failed'
                    message = f"Crítico: apenas {valid_urls}/{total_products} URLs válidas"
                
                return ValidationResult(
                    rule_name="url_completeness",
                    status=status,
                    score=score,
                    message=message,
                    details={'total_products': total_products, 'valid_urls': valid_urls},
                    suggestions="Corrigir URLs inválidas ou em branco" if score < 100 else None
                )
                
        except Exception as e:
            return self._create_error_result("url_completeness", str(e))
    
    def _validate_price_completeness(self, db_manager: DatabaseManager) -> ValidationResult:
        """
        💰 Valida completude da extração de preços
        """
        try:
            with db_manager.get_session() as session:
                from ..database.models import PriceHistory
                
                # Últimas 24 horas
                yesterday = datetime.now() - timedelta(days=1)
                
                total_attempts = session.query(PriceHistory).filter(
                    PriceHistory.timestamp >= yesterday
                ).count()
                
                if total_attempts == 0:
                    return ValidationResult(
                        rule_name="price_completeness",
                        status='warning',
                        score=50.0,
                        message="Nenhuma tentativa de extração nas últimas 24h",
                        suggestions="Executar pipeline ETL para coletar dados"
                    )
                
                successful_extractions = session.query(PriceHistory).filter(
                    PriceHistory.timestamp >= yesterday,
                    PriceHistory.current_price > 0
                ).count()
                
                score = (successful_extractions / total_attempts) * 100
                
                if score >= 80:
                    status = 'passed'
                    message = f"Bom: {successful_extractions}/{total_attempts} extrações bem-sucedidas"
                elif score >= 60:
                    status = 'warning'
                    message = f"Atenção: {successful_extractions}/{total_attempts} extrações bem-sucedidas"
                else:
                    status = 'failed'
                    message = f"Crítico: apenas {successful_extractions}/{total_attempts} extrações bem-sucedidas"
                
                return ValidationResult(
                    rule_name="price_completeness",
                    status=status,
                    score=score,
                    message=message,
                    details={'total_attempts': total_attempts, 'successful': successful_extractions},
                    suggestions="Verificar seletores CSS e URLs dos produtos" if score < 80 else None
                )
                
        except Exception as e:
            return self._create_error_result("price_completeness", str(e))
    
    def _validate_url_format_accuracy(self, db_manager: DatabaseManager) -> ValidationResult:
        """
        🔗 Valida formato das URLs
        """
        try:
            with db_manager.get_session() as session:
                from ..database.models import Product
                
                products = session.query(Product).filter(Product.is_active == True).all()
                
                if not products:
                    return ValidationResult(
                        rule_name="url_format_accuracy",
                        status='warning',
                        score=100.0,
                        message="Nenhum produto para validar"
                    )
                
                valid_urls = 0
                invalid_details = []
                
                for product in products:
                    if self._is_valid_url(product.url):
                        valid_urls += 1
                    else:
                        invalid_details.append({
                            'product_id': product.id,
                            'product_name': product.name[:50],
                            'url': product.url
                        })
                
                score = (valid_urls / len(products)) * 100
                
                if score == 100:
                    status = 'passed'
                    message = f"Perfeito: todas as {len(products)} URLs são válidas"
                elif score >= 90:
                    status = 'warning'
                    message = f"Atenção: {valid_urls}/{len(products)} URLs válidas"
                else:
                    status = 'failed'
                    message = f"Crítico: apenas {valid_urls}/{len(products)} URLs válidas"
                
                return ValidationResult(
                    rule_name="url_format_accuracy",
                    status=status,
                    score=score,
                    message=message,
                    details={'total_products': len(products), 'valid_urls': valid_urls, 'invalid_urls': invalid_details[:5]},
                    suggestions="Corrigir URLs com formato inválido" if score < 100 else None
                )
                
        except Exception as e:
            return self._create_error_result("url_format_accuracy", str(e))
    
    def _validate_price_range_accuracy(self, db_manager: DatabaseManager) -> ValidationResult:
        """
        💵 Valida se preços estão em faixas razoáveis
        """
        try:
            with db_manager.get_session() as session:
                from ..database.models import PriceHistory
                
                # Últimas 24 horas
                yesterday = datetime.now() - timedelta(days=1)
                
                price_records = session.query(PriceHistory.current_price).filter(
                    PriceHistory.timestamp >= yesterday,
                    PriceHistory.current_price > 0
                ).all()
                
                if not price_records:
                    return ValidationResult(
                        rule_name="price_range_accuracy",
                        status='warning',
                        score=100.0,
                        message="Nenhum preço para validar"
                    )
                
                prices = [p[0] for p in price_records]
                
                # Define faixas razoáveis (R$ 1 a R$ 50.000)
                min_reasonable = 1.0
                max_reasonable = 50000.0
                
                valid_prices = len([p for p in prices if min_reasonable <= p <= max_reasonable])
                
                score = (valid_prices / len(prices)) * 100
                
                if score >= 90:
                    status = 'passed'
                    message = f"Bom: {valid_prices}/{len(prices)} preços em faixas razoáveis"
                elif score >= 70:
                    status = 'warning'  
                    message = f"Atenção: {valid_prices}/{len(prices)} preços em faixas razoáveis"
                else:
                    status = 'failed'
                    message = f"Crítico: apenas {valid_prices}/{len(prices)} preços em faixas razoáveis"
                
                return ValidationResult(
                    rule_name="price_range_accuracy",
                    status=status,
                    score=score,
                    message=message,
                    details={
                        'total_prices': len(prices),
                        'valid_prices': valid_prices,
                        'min_price': min(prices),
                        'max_price': max(prices),
                        'avg_price': sum(prices) / len(prices)
                    },
                    suggestions="Verificar produtos com preços suspeitos" if score < 90 else None
                )
                
        except Exception as e:
            return self._create_error_result("price_range_accuracy", str(e))
    
    def _validate_discount_accuracy(self, db_manager: DatabaseManager) -> ValidationResult:
        """
        🏷️ Valida lógica dos descontos
        """
        try:
            with db_manager.get_session() as session:
                from ..database.models import PriceHistory
                
                yesterday = datetime.now() - timedelta(days=1)
                
                records_with_discount = session.query(PriceHistory).filter(
                    PriceHistory.timestamp >= yesterday,
                    PriceHistory.discount_percentage.isnot(None),
                    PriceHistory.discount_percentage > 0
                ).all()
                
                if not records_with_discount:
                    return ValidationResult(
                        rule_name="discount_accuracy",
                        status='passed',
                        score=100.0,
                        message="Nenhum desconto para validar"
                    )
                
                valid_discounts = 0
                
                for record in records_with_discount:
                    # Valida se desconto é logicamente correto
                    if (0 < record.discount_percentage <= 90 and
                        record.original_price and
                        record.original_price > record.current_price):
                        valid_discounts += 1
                
                score = (valid_discounts / len(records_with_discount)) * 100
                
                if score >= 95:
                    status = 'passed'
                    message = f"Excelente: {valid_discounts}/{len(records_with_discount)} descontos válidos"
                elif score >= 80:
                    status = 'warning'
                    message = f"Atenção: {valid_discounts}/{len(records_with_discount)} descontos válidos"
                else:
                    status = 'failed'
                    message = f"Crítico: apenas {valid_discounts}/{len(records_with_discount)} descontos válidos"
                
                return ValidationResult(
                    rule_name="discount_accuracy",
                    status=status,
                    score=score,
                    message=message,
                    details={'total_discounts': len(records_with_discount), 'valid_discounts': valid_discounts},
                    suggestions="Revisar cálculo de descontos" if score < 95 else None
                )
                
        except Exception as e:
            return self._create_error_result("discount_accuracy", str(e))
    
    def _validate_data_freshness(self, db_manager: DatabaseManager) -> ValidationResult:
        """
        🕐 Valida atualização recente dos dados
        """
        try:
            with db_manager.get_session() as session:
                from ..database.models import PriceHistory
                
                latest_record = session.query(PriceHistory.timestamp).order_by(
                    PriceHistory.timestamp.desc()
                ).first()
                
                if not latest_record:
                    return ValidationResult(
                        rule_name="data_freshness",
                        status='failed',
                        score=0.0,
                        message="Nenhum dado encontrado",
                        suggestions="Executar pipeline ETL para coletar dados"
                    )
                
                hours_since_update = (datetime.now() - latest_record[0]).total_seconds() / 3600
                
                # Score baseado em horas desde última atualização
                if hours_since_update <= 2:
                    score = 100.0
                    status = 'passed'
                    message = f"Excelente: dados atualizados há {hours_since_update:.1f} horas"
                elif hours_since_update <= 6:
                    score = 90.0
                    status = 'passed'
                    message = f"Bom: dados atualizados há {hours_since_update:.1f} horas"
                elif hours_since_update <= 24:
                    score = 70.0
                    status = 'warning'
                    message = f"Atenção: dados atualizados há {hours_since_update:.1f} horas"
                else:
                    score = 30.0
                    status = 'failed'
                    message = f"Crítico: dados desatualizados há {hours_since_update:.1f} horas"
                
                return ValidationResult(
                    rule_name="data_freshness",
                    status=status,
                    score=score,
                    message=message,
                    details={'hours_since_update': hours_since_update, 'last_update': latest_record[0].isoformat()},
                    suggestions="Executar pipeline ETL para atualizar dados" if score < 90 else None
                )
                
        except Exception as e:
            return self._create_error_result("data_freshness", str(e))
    
    def _validate_price_consistency(self, db_manager: DatabaseManager) -> ValidationResult:
        """
        📊 Valida consistência de preços
        """
        try:
            with db_manager.get_session() as session:
                from ..database.models import PriceHistory, Product
                
                # Busca produtos com múltiplos registros de preço
                week_ago = datetime.now() - timedelta(days=7)
                
                products_with_history = session.query(Product.id, Product.name).join(PriceHistory).filter(
                    PriceHistory.timestamp >= week_ago
                ).group_by(Product.id, Product.name).having(
                    func.count(PriceHistory.id) >= 2
                ).all()
                
                if not products_with_history:
                    return ValidationResult(
                        rule_name="price_consistency",
                        status='warning',
                        score=100.0,
                        message="Histórico insuficiente para validar consistência"
                    )
                
                consistent_products = 0
                
                for product_id, product_name in products_with_history:
                    prices = session.query(PriceHistory.current_price).filter(
                        PriceHistory.product_id == product_id,
                        PriceHistory.timestamp >= week_ago,
                        PriceHistory.current_price > 0
                    ).all()
                    
                    if len(prices) >= 2:
                        price_values = [p[0] for p in prices]
                        
                        # Calcula coeficiente de variação
                        avg_price = sum(price_values) / len(price_values)
                        if avg_price > 0:
                            std_dev = (sum((p - avg_price) ** 2 for p in price_values) / len(price_values)) ** 0.5
                            cv = (std_dev / avg_price) * 100
                            
                            # Se CV <= 30%, considera consistente
                            if cv <= 30:
                                consistent_products += 1
                
                score = (consistent_products / len(products_with_history)) * 100
                
                if score >= 85:
                    status = 'passed'
                    message = f"Bom: {consistent_products}/{len(products_with_history)} produtos com preços consistentes"
                elif score >= 70:
                    status = 'warning'
                    message = f"Atenção: {consistent_products}/{len(products_with_history)} produtos com preços consistentes"
                else:
                    status = 'failed'
                    message = f"Crítico: apenas {consistent_products}/{len(products_with_history)} produtos consistentes"
                
                return ValidationResult(
                    rule_name="price_consistency",
                    status=status,
                    score=score,
                    message=message,
                    details={'total_products': len(products_with_history), 'consistent_products': consistent_products},
                    suggestions="Investigar produtos com variações extremas de preço" if score < 85 else None
                )
                
        except Exception as e:
            return self._create_error_result("price_consistency", str(e))
    
    def _validate_product_uniqueness(self, db_manager: DatabaseManager) -> ValidationResult:
        """
        🔍 Valida unicidade de produtos
        """
        try:
            with db_manager.get_session() as session:
                from ..database.models import Product
                
                # Busca produtos duplicados por nome
                total_products = session.query(Product).filter(Product.is_active == True).count()
                
                if total_products == 0:
                    return ValidationResult(
                        rule_name="product_uniqueness",
                        status='warning',
                        score=100.0,
                        message="Nenhum produto para validar"
                    )
                
                # Busca produtos com nomes duplicados (normalizado)
                duplicates = session.query(
                    func.lower(func.trim(Product.name)).label('normalized_name'),
                    func.count(Product.id).label('count')
                ).filter(
                    Product.is_active == True
                ).group_by(
                    func.lower(func.trim(Product.name))
                ).having(
                    func.count(Product.id) > 1
                ).all()
                
                duplicate_count = sum(dup.count - 1 for dup in duplicates)  # -1 porque um é original
                unique_products = total_products - duplicate_count
                
                score = (unique_products / total_products) * 100
                
                if score >= 98:
                    status = 'passed'
                    message = f"Excelente: {unique_products}/{total_products} produtos únicos"
                elif score >= 90:
                    status = 'warning'
                    message = f"Atenção: {duplicate_count} duplicatas encontradas"
                else:
                    status = 'failed'
                    message = f"Crítico: {duplicate_count} duplicatas encontradas"
                
                return ValidationResult(
                    rule_name="product_uniqueness",
                    status=status,
                    score=score,
                    message=message,
                    details={'total_products': total_products, 'unique_products': unique_products, 'duplicates': duplicate_count},
                    suggestions="Remover ou consolidar produtos duplicados" if score < 98 else None
                )
                
        except Exception as e:
            return self._create_error_result("product_uniqueness", str(e))
    
    def _is_valid_url(self, url: str) -> bool:
        """
        🔗 Verifica se URL tem formato válido
        """
        if not url:
            return False
        
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc]) and result.scheme in ('http', 'https')
        except:
            return False
    
    def _create_error_result(self, rule_name: str, error_message: str) -> ValidationResult:
        """
        ❌ Cria resultado de erro padronizado
        """
        return ValidationResult(
            rule_name=rule_name,
            status='failed',
            score=0.0,
            message=f"Erro na validação: {error_message}",
            suggestions="Verificar logs do sistema para mais detalhes"
        )
    
    def _calculate_overall_score(self, validation_results: List[ValidationResult]) -> float:
        """
        📊 Calcula score geral de qualidade
        """
        if not validation_results:
            return 0.0
        
        # Peso por severidade da regra
        weights = {'critical': 3.0, 'high': 2.0, 'medium': 1.5, 'low': 1.0}
        
        total_weighted_score = 0.0
        total_weight = 0.0
        
        for result in validation_results:
            # Busca regra correspondente para obter severidade
            rule = next((r for r in self.validation_rules if r.name == result.rule_name), None)
            weight = weights.get(rule.severity if rule else 'medium', 1.0)
            
            total_weighted_score += result.score * weight
            total_weight += weight
        
        return total_weighted_score / total_weight if total_weight > 0 else 0.0
    
    def _calculate_score_change(self, db_manager: DatabaseManager, current_score: float) -> float:
        """
        📈 Calcula mudança no score comparado com validação anterior
        """
        try:
            with db_manager.get_session() as session:
                from ..database.models import DataQualityLog
                
                previous_log = session.query(DataQualityLog.overall_score).filter(
                    DataQualityLog.validation_type == 'pipeline_validation'
                ).order_by(DataQualityLog.timestamp.desc()).offset(1).first()
                
                if previous_log:
                    return current_score - previous_log[0]
                
                return 0.0
                
        except:
            return 0.0
    
    def _generate_recommendations(self, validation_results: List[ValidationResult]) -> List[str]:
        """
        💡 Gera recomendações baseadas nos resultados
        """
        recommendations = []
        
        failed_results = [r for r in validation_results if r.status == 'failed']
        warning_results = [r for r in validation_results if r.status == 'warning']
        
        if failed_results:
            recommendations.append("🚨 Ação Imediata Necessária:")
            for result in failed_results[:3]:  # Top 3 falhas
                if result.suggestions:
                    recommendations.append(f"  • {result.suggestions}")
        
        if warning_results:
            recommendations.append("⚠️ Melhorias Recomendadas:")
            for result in warning_results[:3]:  # Top 3 warnings
                if result.suggestions:
                    recommendations.append(f"  • {result.suggestions}")
        
        # Recomendações gerais
        overall_score = self._calculate_overall_score(validation_results)
        if overall_score < 80:
            recommendations.append("📋 Recomendações Gerais:")
            recommendations.append("  • Implementar monitoramento automático de qualidade")
            recommendations.append("  • Revisar configurações dos seletores CSS")
            recommendations.append("  • Estabelecer processo de revisão regular dos dados")
        
        return recommendations
    
    def _analyze_quality_trends(self, db_manager: DatabaseManager) -> Dict[str, Any]:
        """
        📈 Analisa tendências de qualidade
        """
        try:
            with db_manager.get_session() as session:
                from ..database.models import DataQualityLog
                
                # Últimos 7 logs de qualidade
                recent_logs = session.query(DataQualityLog).filter(
                    DataQualityLog.validation_type == 'pipeline_validation'
                ).order_by(DataQualityLog.timestamp.desc()).limit(7).all()
                
                if len(recent_logs) < 2:
                    return {'trend': 'insufficient_data', 'message': 'Dados insuficientes para análise de tendência'}
                
                scores = [log.overall_score for log in reversed(recent_logs)]
                
                # Calcula tendência simples
                if len(scores) >= 3:
                    recent_avg = sum(scores[-3:]) / 3
                    older_avg = sum(scores[:-3]) / max(len(scores) - 3, 1)
                    
                    if recent_avg > older_avg + 5:
                        trend = 'improving'
                        message = 'Qualidade dos dados está melhorando'
                    elif recent_avg < older_avg - 5:
                        trend = 'declining'
                        message = 'Qualidade dos dados está declinando'
                    else:
                        trend = 'stable'
                        message = 'Qualidade dos dados está estável'
                else:
                    trend = 'stable'
                    message = 'Tendência neutra'
                
                return {
                    'trend': trend,
                    'message': message,
                    'recent_scores': scores,
                    'average_score': sum(scores) / len(scores)
                }
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao analisar tendências: {str(e)}")
            return {'trend': 'error', 'message': 'Erro ao analisar tendências'}
