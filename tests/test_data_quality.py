"""
🧪 Testes de Qualidade de Dados
===============================

Testes unitários e de integração para o sistema de qualidade de dados.
Verifica funcionamento dos validadores e relatórios de conformidade.
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os

# Importações do sistema
from src.data_quality.validators import DataQualityValidator, ValidationRule, ValidationResult
from src.database.connection import DatabaseManager
from src.database.models import Product, PriceHistory, DataQualityLog
from src.config.settings import Settings


class TestValidationRule:
    """
    📋 Testes da classe ValidationRule
    """
    
    def test_validation_rule_creation(self):
        """Testa criação de regra de validação"""
        rule = ValidationRule(
            name="test_rule",
            description="Regra de teste",
            validation_type="completeness",
            severity="high",
            threshold=90.0
        )
        
        assert rule.name == "test_rule"
        assert rule.description == "Regra de teste"
        assert rule.validation_type == "completeness"
        assert rule.severity == "high"
        assert rule.threshold == 90.0


class TestValidationResult:
    """
    📊 Testes da classe ValidationResult
    """
    
    def test_validation_result_creation(self):
        """Testa criação de resultado de validação"""
        result = ValidationResult(
            rule_name="test_rule",
            status="passed",
            score=95.5,
            message="Validação passou com sucesso",
            details={'total': 100, 'valid': 95},
            suggestions="Nenhuma sugestão necessária"
        )
        
        assert result.rule_name == "test_rule"
        assert result.status == "passed"
        assert result.score == 95.5
        assert result.message == "Validação passou com sucesso"
        assert result.details['total'] == 100
        assert result.suggestions == "Nenhuma sugestão necessária"


class TestDataQualityValidator:
    """
    ✅ Testes do validador de qualidade de dados
    """
    
    @pytest.fixture
    def db_manager(self):
        """Fixture do gerenciador de banco em memória"""
        db_manager = DatabaseManager("sqlite:///:memory:")
        db_manager.create_tables()
        return db_manager
    
    @pytest.fixture
    def validator(self):
        """Fixture do validador"""
        return DataQualityValidator()
    
    @pytest.fixture
    def sample_products(self, db_manager):
        """Produtos de exemplo para testes"""
        with db_manager.get_session() as session:
            products = [
                Product(
                    name="Produto Válido",
                    url="https://example.com/produto-valido",
                    css_selector=".price",
                    is_active=True
                ),
                Product(
                    name="",  # Nome inválido
                    url="invalid-url",  # URL inválida
                    css_selector=".price",
                    is_active=True
                ),
                Product(
                    name="Produto Completo",
                    url="https://example.com/produto-completo",
                    css_selector=".price, .valor",
                    target_price=99.90,
                    is_active=True
                )
            ]
            
            for product in products:
                session.add(product)
            
            session.commit()
            return products
    
    @pytest.fixture
    def sample_price_history(self, db_manager, sample_products):
        """Histórico de preços de exemplo"""
        with db_manager.get_session() as session:
            now = datetime.now()
            
            price_records = [
                # Produto 1 - Dados válidos
                PriceHistory(
                    product_id=1,
                    current_price=89.90,
                    original_price=99.90,
                    discount_percentage=10.0,
                    availability="disponível",
                    timestamp=now - timedelta(hours=1),
                    source_url="https://example.com/produto-valido"
                ),
                PriceHistory(
                    product_id=1,
                    current_price=85.90,
                    original_price=99.90,
                    discount_percentage=14.0,
                    availability="disponível",
                    timestamp=now,
                    source_url="https://example.com/produto-valido"
                ),
                
                # Produto 2 - Dados com problemas
                PriceHistory(
                    product_id=2,
                    current_price=0.0,  # Preço inválido
                    original_price=None,
                    discount_percentage=None,
                    availability="erro na extração",
                    timestamp=now - timedelta(hours=2),
                    source_url="invalid-url"
                ),
                
                # Produto 3 - Preço suspeito (muito alto)
                PriceHistory(
                    product_id=3,
                    current_price=999999.99,  # Outlier
                    original_price=None,
                    discount_percentage=None,
                    availability="disponível",
                    timestamp=now - timedelta(minutes=30),
                    source_url="https://example.com/produto-completo"
                )
            ]
            
            for record in price_records:
                session.add(record)
            
            session.commit()
            return price_records
    
    def test_validator_initialization(self, validator):
        """Testa inicialização do validador"""
        assert validator is not None
        assert hasattr(validator, 'validation_rules')
        assert hasattr(validator, 'quality_thresholds')
        assert len(validator.validation_rules) > 0
        
        # Verifica se as regras básicas estão presentes
        rule_names = [rule.name for rule in validator.validation_rules]
        assert "product_name_completeness" in rule_names
        assert "url_completeness" in rule_names
        assert "price_completeness" in rule_names
    
    def test_validate_product_name_completeness_success(self, validator, db_manager, sample_products):
        """Testa validação de completude de nomes - caso de sucesso"""
        result = validator._validate_product_name_completeness(db_manager)
        
        assert isinstance(result, ValidationResult)
        assert result.rule_name == "product_name_completeness"
        # Com 2 produtos válidos de 3 total, score deve ser ~66%
        assert result.score < 100  # Não é 100% devido ao produto com nome vazio
        assert result.details['total_products'] == 3
        assert result.details['valid_products'] == 2
    
    def test_validate_url_completeness_with_invalid_urls(self, validator, db_manager, sample_products):
        """Testa validação de completude de URLs com URLs inválidas"""
        result = validator._validate_url_completeness(db_manager)
        
        assert isinstance(result, ValidationResult)
        assert result.rule_name == "url_completeness"
        # Score deve ser menor que 100% devido à URL inválida
        assert result.score < 100
        assert result.details['total_products'] == 3
        assert result.details['valid_urls'] == 2  # Apenas 2 URLs começam com http
    
    def test_validate_price_completeness(self, validator, db_manager, sample_price_history):
        """Testa validação de completude de preços"""
        result = validator._validate_price_completeness(db_manager)
        
        assert isinstance(result, ValidationResult)
        assert result.rule_name == "price_completeness"
        # Score deve refletir que nem todos os preços foram extraídos com sucesso
        assert result.details['total_attempts'] == 4
        assert result.details['successful'] == 3  # 3 registros com preço > 0
    
    def test_validate_url_format_accuracy(self, validator, db_manager, sample_products):
        """Testa validação de formato de URLs"""
        result = validator._validate_url_format_accuracy(db_manager)
        
        assert isinstance(result, ValidationResult)
        assert result.rule_name == "url_format_accuracy"
        assert result.details['total_products'] == 3
        assert result.details['valid_urls'] == 2  # 2 URLs válidas de 3
        assert len(result.details['invalid_urls']) == 1  # 1 URL inválida
    
    def test_validate_price_range_accuracy(self, validator, db_manager, sample_price_history):
        """Testa validação de faixas de preço"""
        result = validator._validate_price_range_accuracy(db_manager)
        
        assert isinstance(result, ValidationResult)
        assert result.rule_name == "price_range_accuracy"
        # Deve detectar o preço outlier (999999.99)
        assert result.details['total_prices'] == 3
        assert result.details['valid_prices'] == 2  # Apenas 2 preços em faixa razoável
    
    def test_validate_discount_accuracy(self, validator, db_manager, sample_price_history):
        """Testa validação de lógica de descontos"""
        result = validator._validate_discount_accuracy(db_manager)
        
        assert isinstance(result, ValidationResult)
        assert result.rule_name == "discount_accuracy"
        # Deve validar os 2 registros com desconto do produto 1
        assert result.details['total_discounts'] == 2
        assert result.details['valid_discounts'] == 2
    
    def test_validate_data_freshness(self, validator, db_manager, sample_price_history):
        """Testa validação de atualização dos dados"""
        result = validator._validate_data_freshness(db_manager)
        
        assert isinstance(result, ValidationResult)
        assert result.rule_name == "data_freshness"
        # Dados são recentes (criados no teste), então score deve ser alto
        assert result.score >= 90
        assert result.status in ['passed']
        assert 'hours_since_update' in result.details
    
    def test_validate_price_consistency(self, validator, db_manager, sample_price_history):
        """Testa validação de consistência de preços"""
        result = validator._validate_price_consistency(db_manager)
        
        assert isinstance(result, ValidationResult)
        assert result.rule_name == "price_consistency"
        # Pode não ter dados suficientes para validar consistência
        if result.details and 'total_products' in result.details:
            assert result.details['total_products'] >= 0
    
    def test_validate_product_uniqueness(self, validator, db_manager, sample_products):
        """Testa validação de unicidade de produtos"""
        result = validator._validate_product_uniqueness(db_manager)
        
        assert isinstance(result, ValidationResult)
        assert result.rule_name == "product_uniqueness"
        assert result.details['total_products'] == 3
        # Como não há duplicatas, score deve ser alto
        assert result.score >= 95
    
    def test_is_valid_url(self, validator):
        """Testa validação de formato de URL"""
        # URLs válidas
        assert validator._is_valid_url("https://example.com") is True
        assert validator._is_valid_url("http://test.com/path") is True
        
        # URLs inválidas
        assert validator._is_valid_url("invalid-url") is False
        assert validator._is_valid_url("ftp://example.com") is False
        assert validator._is_valid_url("") is False
        assert validator._is_valid_url(None) is False
    
    def test_create_error_result(self, validator):
        """Testa criação de resultado de erro"""
        result = validator._create_error_result("test_rule", "Erro de teste")
        
        assert isinstance(result, ValidationResult)
        assert result.rule_name == "test_rule"
        assert result.status == "failed"
        assert result.score == 0.0
        assert "Erro de teste" in result.message
        assert result.suggestions == "Verificar logs do sistema para mais detalhes"
    
    def test_calculate_overall_score(self, validator):
        """Testa cálculo de score geral"""
        # Cria resultados de teste
        results = [
            ValidationResult("rule1", "passed", 90.0, "Passou"),
            ValidationResult("rule2", "passed", 85.0, "Passou"),
            ValidationResult("rule3", "failed", 60.0, "Falhou")
        ]
        
        score = validator._calculate_overall_score(results)
        
        # Score deve ser uma média ponderada
        assert 60.0 <= score <= 90.0
        assert isinstance(score, float)
    
    def test_run_full_validation_with_data(self, validator, db_manager, sample_products, sample_price_history):
        """Testa execução completa de validação com dados"""
        result = validator.run_full_validation(db_manager)
        
        assert isinstance(result, dict)
        assert 'timestamp' in result
        assert 'overall_score' in result
        assert 'overall_status' in result
        assert 'passed_validations' in result
        assert 'failed_validations' in result
        assert 'validations' in result
        assert 'recommendations' in result
        
        # Verifica se todas as validações foram executadas
        assert len(result['validations']) == len(validator.validation_rules)
        
        # Score deve estar entre 0 e 100
        assert 0 <= result['overall_score'] <= 100
        
        # Status deve ser válido
        assert result['overall_status'] in ['excellent', 'good', 'acceptable', 'poor']
    
    def test_run_full_validation_empty_database(self, validator):
        """Testa validação com banco vazio"""
        empty_db = DatabaseManager("sqlite:///:memory:")
        empty_db.create_tables()
        
        result = validator.run_full_validation(empty_db)
        
        assert isinstance(result, dict)
        assert 'overall_score' in result
        # Com banco vazio, muitas validações devem retornar warnings
        assert result['warning_validations'] >= 0
    
    def test_run_full_validation_error_handling(self, validator):
        """Testa tratamento de erros na validação"""
        # Simula erro passando None como db_manager
        with patch.object(validator, '_execute_validation_rule', side_effect=Exception("Erro simulado")):
            result = validator.run_full_validation(Mock())
            
            assert isinstance(result, dict)
            assert result['overall_score'] == 0.0
            assert result['overall_status'] == 'error'
            assert 'error' in result
    
    def test_generate_recommendations(self, validator):
        """Testa geração de recomendações"""
        # Cria resultados com falhas e warnings
        failed_results = [
            ValidationResult("rule1", "failed", 30.0, "Falhou", suggestions="Corrigir dados"),
            ValidationResult("rule2", "warning", 70.0, "Warning", suggestions="Melhorar qualidade")
        ]
        
        recommendations = validator._generate_recommendations(failed_results)
        
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        # Deve incluir as sugestões dos resultados
        recommendations_text = ' '.join(recommendations)
        assert "Corrigir dados" in recommendations_text or "Melhorar qualidade" in recommendations_text
    
    def test_analyze_quality_trends_insufficient_data(self, validator, db_manager):
        """Testa análise de tendências com dados insuficientes"""
        trends = validator._analyze_quality_trends(db_manager)
        
        assert isinstance(trends, dict)
        assert 'trend' in trends
        assert 'message' in trends
        assert trends['trend'] == 'insufficient_data'
    
    def test_analyze_quality_trends_with_data(self, validator, db_manager):
        """Testa análise de tendências com dados suficientes"""
        # Adiciona alguns logs de qualidade
        with db_manager.get_session() as session:
            logs = [
                DataQualityLog(
                    timestamp=datetime.now() - timedelta(days=i),
                    validation_type='pipeline_validation',
                    overall_score=80.0 + i,
                    passed_validations=8,
                    failed_validations=2
                )
                for i in range(5)
            ]
            
            for log in logs:
                session.add(log)
            session.commit()
        
        trends = validator._analyze_quality_trends(db_manager)
        
        assert isinstance(trends, dict)
        assert 'trend' in trends
        assert 'message' in trends
        assert trends['trend'] in ['improving', 'declining', 'stable']
        assert 'recent_scores' in trends
        assert len(trends['recent_scores']) == 5


class TestDataQualityIntegration:
    """
    🔗 Testes de integração do sistema de qualidade
    """
    
    @pytest.fixture
    def temp_db_file(self):
        """Arquivo temporário para banco de testes"""
        fd, path = tempfile.mkstemp(suffix='.db')
        os.close(fd)
        yield path
        os.unlink(path)
    
    @pytest.fixture
    def integration_db_manager(self, temp_db_file):
        """Gerenciador de banco para testes de integração"""
        db_manager = DatabaseManager(f"sqlite:///{temp_db_file}")
        db_manager.create_tables()
        return db_manager
    
    @pytest.fixture
    def complete_test_data(self, integration_db_manager):
        """Conjunto completo de dados de teste"""
        with integration_db_manager.get_session() as session:
            # Produtos variados
            products = [
                Product(name="Smartphone Samsung", url="https://loja1.com/samsung", css_selector=".price", is_active=True),
                Product(name="Notebook Dell", url="https://loja2.com/dell", css_selector=".valor", is_active=True),
                Product(name="Fone JBL", url="https://loja3.com/jbl", css_selector=".preco", is_active=True),
                Product(name="", url="invalid", css_selector="", is_active=True),  # Produto inválido
                Product(name="Produto Inativo", url="https://loja4.com/inativo", css_selector=".price", is_active=False)
            ]
            
            for product in products:
                session.add(product)
            session.flush()
            
            # Histórico de preços variado
            now = datetime.now()
            price_records = []
            
            for i, product in enumerate(products[:3], 1):  # Apenas produtos válidos
                for j in range(5):  # 5 registros por produto
                    price = PriceHistory(
                        product_id=product.id,
                        current_price=100.0 + i * 10 + j * 5,
                        original_price=150.0 + i * 10 + j * 5 if j % 2 == 0 else None,
                        discount_percentage=20.0 if j % 2 == 0 else None,
                        availability="disponível" if j < 4 else "esgotado",
                        timestamp=now - timedelta(hours=j),
                        source_url=product.url,
                        css_selector_used=product.css_selector,
                        is_anomaly=(j == 4),  # Última entrada é anomalia
                        anomaly_details="preço_outlier" if j == 4 else ""
                    )
                    price_records.append(price)
            
            # Adiciona registro com falha
            price_records.append(
                PriceHistory(
                    product_id=4,  # Produto inválido
                    current_price=0.0,
                    availability="erro na extração",
                    timestamp=now - timedelta(hours=1),
                    source_url="invalid"
                )
            )
            
            for record in price_records:
                session.add(record)
            
            # Logs de qualidade históricos
            quality_logs = [
                DataQualityLog(
                    timestamp=now - timedelta(days=i),
                    validation_type='pipeline_validation',
                    overall_score=85.0 - i * 2,  # Score decrescente
                    passed_validations=8 - i,
                    failed_validations=2 + i,
                    details=f"Log {i}"
                )
                for i in range(7)
            ]
            
            for log in quality_logs:
                session.add(log)
            
            session.commit()
    
    def test_comprehensive_validation(self, integration_db_manager, complete_test_data):
        """Testa validação abrangente com dados complexos"""
        validator = DataQualityValidator()
        
        result = validator.run_full_validation(integration_db_manager)
        
        # Verificações básicas
        assert isinstance(result, dict)
        assert 'overall_score' in result
        assert 'validations' in result
        
        # Deve ter executado todas as validações
        assert len(result['validations']) == len(validator.validation_rules)
        
        # Verifica detalhes específicos das validações
        validation_names = [v['name'] for v in result['validations']]
        assert 'product_name_completeness' in validation_names
        assert 'url_completeness' in validation_names
        assert 'price_completeness' in validation_names
        
        # Score deve refletir problemas nos dados
        assert 0 <= result['overall_score'] <= 100
        
        # Deve ter recomendações devido aos problemas
        assert len(result['recommendations']) > 0
    
    def test_validation_performance(self, integration_db_manager, complete_test_data):
        """Testa performance da validação"""
        validator = DataQualityValidator()
        
        start_time = datetime.now()
        result = validator.run_full_validation(integration_db_manager)
        execution_time = (datetime.now() - start_time).total_seconds()
        
        # Validação deve executar em tempo razoável (< 5 segundos)
        assert execution_time < 5.0
        assert result['execution_time_seconds'] < 5.0
        assert result['overall_score'] >= 0
    
    def test_validation_consistency(self, integration_db_manager, complete_test_data):
        """Testa consistência dos resultados de validação"""
        validator = DataQualityValidator()
        
        # Executa validação múltiplas vezes
        results = []
        for _ in range(3):
            result = validator.run_full_validation(integration_db_manager)
            results.append(result['overall_score'])
        
        # Scores devem ser consistentes (diferença < 1%)
        max_diff = max(results) - min(results)
        assert max_diff < 1.0
    
    def test_validation_with_edge_cases(self, integration_db_manager):
        """Testa validação com casos extremos"""
        validator = DataQualityValidator()
        
        # Adiciona dados extremos
        with integration_db_manager.get_session() as session:
            # Produto com nome muito longo
            long_name_product = Product(
                name="a" * 1000,  # Nome muito longo
                url="https://example.com/long",
                css_selector=".price",
                is_active=True
            )
            session.add(long_name_product)
            
            # Preço extremamente alto
            extreme_price = PriceHistory(
                product_id=1,
                current_price=999999999.99,  # Preço extremo
                timestamp=datetime.now()
            )
            session.add(extreme_price)
            
            # Desconto impossível
            impossible_discount = PriceHistory(
                product_id=1,
                current_price=100.0,
                original_price=50.0,  # Original menor que atual
                discount_percentage=150.0,  # Desconto impossível
                timestamp=datetime.now() - timedelta(minutes=1)
            )
            session.add(impossible_discount)
            
            session.commit()
        
        result = validator.run_full_validation(integration_db_manager)
        
        # Validação deve lidar com casos extremos sem erro
        assert isinstance(result, dict)
        assert 'overall_score' in result
        # Score deve refletir problemas nos dados extremos
        assert result['overall_score'] < 100
    
    def test_validation_trend_analysis(self, integration_db_manager, complete_test_data):
        """Testa análise de tendências de qualidade"""
        validator = DataQualityValidator()
        
        # Executa primeira validação
        first_result = validator.run_full_validation(integration_db_manager)
        
        # Adiciona mais dados (melhora qualidade)
        with integration_db_manager.get_session() as session:
            # Corrige produto inválido
            invalid_product = session.query(Product).filter(Product.name == "").first()
            if invalid_product:
                invalid_product.name = "Produto Corrigido"
                invalid_product.url = "https://loja-corrigida.com/produto"
                invalid_product.css_selector = ".price"
            
            # Adiciona registros de preço válidos
            new_records = [
                PriceHistory(
                    product_id=1,
                    current_price=99.99,
                    timestamp=datetime.now(),
                    source_url="https://loja1.com/samsung"
                ),
                PriceHistory(
                    product_id=2,
                    current_price=199.99,
                    timestamp=datetime.now(),
                    source_url="https://loja2.com/dell"
                )
            ]
            
            for record in new_records:
                session.add(record)
            
            session.commit()
        
        # Executa segunda validação
        second_result = validator.run_full_validation(integration_db_manager)
        
        # Segunda validação deve ter score melhor
        assert second_result['overall_score'] >= first_result['overall_score']
        
        # Verifica mudança no score
        score_change = second_result.get('score_change', 0)
        assert score_change >= 0  # Deve ter melhorado ou mantido


if __name__ == "__main__":
    """
    Executa os testes quando chamado diretamente
    """
    pytest.main([__file__, "-v", "--tb=short"])
