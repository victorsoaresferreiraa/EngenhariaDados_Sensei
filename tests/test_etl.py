"""
🧪 Testes do Pipeline ETL
========================

Testes unitários e de integração para o pipeline ETL corporativo.
Verifica funcionamento de extração, transformação e carregamento.
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os

# Importações do sistema
from src.etl.extractor import DataExtractor, ExtractedData
from src.etl.transformer import DataTransformer
from src.etl.loader import DataLoader
from src.etl.pipeline import ETLPipeline
from src.database.connection import DatabaseManager
from src.database.models import Product, PriceHistory, ETLJob
from src.config.settings import Settings


class TestDataExtractor:
    """
    🔍 Testes do extrator de dados
    """
    
    @pytest.fixture
    def extractor(self):
        """Fixture do extrator"""
        return DataExtractor()
    
    @pytest.fixture
    def sample_product(self):
        """Produto de exemplo para testes"""
        return {
            'id': 1,
            'name': 'Produto Teste',
            'url': 'https://example.com/produto',
            'css_selector': '.price, .valor'
        }
    
    def test_extractor_initialization(self, extractor):
        """Testa inicialização do extrator"""
        assert extractor is not None
        assert hasattr(extractor, 'headers')
        assert hasattr(extractor, 'extraction_stats')
        assert extractor.extraction_stats['total_attempts'] == 0
    
    def test_clean_price_text(self, extractor):
        """Testa limpeza de texto de preço"""
        # Testes com diferentes formatos
        test_cases = [
            ("R$ 123,45", 123.45),
            ("1.234,56", 1234.56),
            ("R$1234.56", 1234.56),
            ("123,45 reais", 123.45),
            ("1,234.56", 1234.56),
            ("invalid", 0.0),
            ("", 0.0),
            (None, 0.0)
        ]
        
        for input_text, expected in test_cases:
            result = extractor._clean_price_text(input_text)
            assert result == expected, f"Failed for input: {input_text}"
    
    @patch('requests.get')
    def test_make_request_with_retry_success(self, mock_get, extractor):
        """Testa requisição HTTP bem-sucedida"""
        # Mock de resposta bem-sucedida
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = "<html><span class='price'>R$ 99,90</span></html>"
        mock_get.return_value = mock_response
        
        result = extractor._make_request_with_retry("https://example.com")
        
        assert result is not None
        assert result.status_code == 200
        mock_get.assert_called_once()
    
    @patch('requests.get')
    def test_make_request_with_retry_failure(self, mock_get, extractor):
        """Testa falha na requisição HTTP"""
        # Mock de falha na requisição
        mock_get.side_effect = Exception("Connection error")
        
        result = extractor._make_request_with_retry("https://example.com")
        
        assert result is None
        assert mock_get.call_count == extractor.settings.max_retries
    
    @patch.object(DataExtractor, '_make_request_with_retry')
    def test_extract_product_data_success(self, mock_request, extractor, sample_product):
        """Testa extração bem-sucedida de dados"""
        # Mock de resposta HTML
        mock_response = Mock()
        mock_response.text = "<html><span class='price'>R$ 149,90</span></html>"
        mock_request.return_value = mock_response
        
        result = extractor.extract_product_data(sample_product)
        
        assert isinstance(result, ExtractedData)
        assert result.extraction_success is True
        assert result.current_price == 149.90
        assert result.product_name == "Produto Teste"
    
    @patch.object(DataExtractor, '_make_request_with_retry')
    def test_extract_product_data_failure(self, mock_request, extractor, sample_product):
        """Testa falha na extração de dados"""
        # Mock de falha na requisição
        mock_request.return_value = None
        
        result = extractor.extract_product_data(sample_product)
        
        assert isinstance(result, ExtractedData)
        assert result.extraction_success is False
        assert result.current_price == 0.0
        assert "Falha na requisição HTTP" in result.error_message
    
    def test_get_extraction_stats(self, extractor):
        """Testa obtenção de estatísticas"""
        # Simula algumas extrações
        extractor.extraction_stats['total_attempts'] = 10
        extractor.extraction_stats['successful_extractions'] = 8
        
        stats = extractor.get_extraction_stats()
        
        assert stats['total_attempts'] == 10
        assert stats['successful_extractions'] == 8
        assert stats['success_rate'] == 80.0
        assert stats['failure_rate'] == 20.0


class TestDataTransformer:
    """
    🔄 Testes do transformador de dados
    """
    
    @pytest.fixture
    def transformer(self):
        """Fixture do transformador"""
        return DataTransformer()
    
    @pytest.fixture
    def sample_extracted_data(self):
        """Dados extraídos de exemplo"""
        return [
            ExtractedData(
                product_id=1,
                product_name="Produto A",
                current_price=99.90,
                original_price=149.90,
                discount_percentage=33.33,
                availability="disponível",
                source_url="https://example.com/produto-a",
                extraction_timestamp=datetime.now(),
                css_selector_used=".price",
                extraction_success=True
            ),
            ExtractedData(
                product_id=2,
                product_name="Produto B",
                current_price=0.0,
                original_price=None,
                discount_percentage=None,
                availability="erro na extração",
                source_url="https://example.com/produto-b",
                extraction_timestamp=datetime.now(),
                css_selector_used=".price",
                extraction_success=False,
                error_message="Preço não encontrado"
            )
        ]
    
    def test_transformer_initialization(self, transformer):
        """Testa inicialização do transformador"""
        assert transformer is not None
        assert hasattr(transformer, 'transformation_stats')
        assert transformer.transformation_stats['records_processed'] == 0
    
    def test_convert_to_dataframe(self, transformer, sample_extracted_data):
        """Testa conversão para DataFrame"""
        df = transformer._convert_to_dataframe(sample_extracted_data)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert 'product_id' in df.columns
        assert 'current_price' in df.columns
        assert 'extraction_success' in df.columns
    
    def test_clean_data(self, transformer, sample_extracted_data):
        """Testa limpeza de dados"""
        df = transformer._convert_to_dataframe(sample_extracted_data)
        cleaned_df = transformer._clean_data(df)
        
        assert isinstance(cleaned_df, pd.DataFrame)
        assert len(cleaned_df) <= len(df)  # Pode remover duplicatas
    
    def test_validate_data(self, transformer, sample_extracted_data):
        """Testa validação de dados"""
        df = transformer._convert_to_dataframe(sample_extracted_data)
        validated_df = transformer._validate_data(df)
        
        assert 'is_valid' in validated_df.columns
        assert 'validation_errors' in validated_df.columns
        
        # Produto A deve ser válido
        product_a = validated_df[validated_df['product_id'] == 1].iloc[0]
        assert product_a['is_valid'] is True
        
        # Produto B pode ser inválido devido ao preço zero
        product_b = validated_df[validated_df['product_id'] == 2].iloc[0]
        # Como extraction_success é False, o preço zero é aceitável
    
    def test_detect_anomalies(self, transformer, sample_extracted_data):
        """Testa detecção de anomalias"""
        df = transformer._convert_to_dataframe(sample_extracted_data)
        df_with_anomalies = transformer._detect_anomalies(df)
        
        assert 'has_anomaly' in df_with_anomalies.columns
        assert 'anomaly_type' in df_with_anomalies.columns
    
    def test_transform_extracted_data_complete(self, transformer, sample_extracted_data):
        """Testa transformação completa"""
        result_df = transformer.transform_extracted_data(sample_extracted_data)
        
        assert isinstance(result_df, pd.DataFrame)
        assert len(result_df) == 2
        
        # Verifica se todas as colunas necessárias estão presentes
        expected_columns = [
            'product_id', 'current_price', 'is_valid', 'has_anomaly',
            'extraction_success', 'price_category'
        ]
        
        for col in expected_columns:
            assert col in result_df.columns
    
    def test_get_transformation_summary(self, transformer, sample_extracted_data):
        """Testa geração de resumo de transformação"""
        df = transformer.transform_extracted_data(sample_extracted_data)
        summary = transformer.get_transformation_summary(df)
        
        assert 'total_records' in summary
        assert 'valid_records' in summary
        assert 'successful_extractions' in summary
        assert summary['total_records'] == 2


class TestDataLoader:
    """
    💾 Testes do carregador de dados
    """
    
    @pytest.fixture
    def db_manager(self):
        """Fixture do gerenciador de banco em memória"""
        db_manager = DatabaseManager("sqlite:///:memory:")
        db_manager.create_tables()
        return db_manager
    
    @pytest.fixture
    def loader(self, db_manager):
        """Fixture do carregador"""
        return DataLoader(db_manager)
    
    @pytest.fixture
    def sample_transformed_data(self):
        """DataFrame transformado de exemplo"""
        return pd.DataFrame([
            {
                'product_id': 1,
                'product_name': 'Produto Teste',
                'current_price': 99.90,
                'original_price': 149.90,
                'discount_percentage': 33.33,
                'availability': 'disponível',
                'source_url': 'https://example.com/produto',
                'extraction_timestamp': datetime.now(),
                'css_selector_used': '.price',
                'is_valid': True,
                'extraction_success': True,
                'has_anomaly': False,
                'anomaly_type': ''
            }
        ])
    
    def test_loader_initialization(self, loader):
        """Testa inicialização do carregador"""
        assert loader is not None
        assert hasattr(loader, 'loading_stats')
        assert loader.loading_stats['records_inserted'] == 0
    
    def test_create_etl_job(self, loader):
        """Testa criação de job ETL"""
        job_id = loader.create_etl_job("test_job", "running")
        
        assert job_id is not None
        assert isinstance(job_id, int)
    
    def test_update_etl_job(self, loader):
        """Testa atualização de job ETL"""
        job_id = loader.create_etl_job("test_job", "running")
        
        success = loader.update_etl_job(job_id, "completed", 10)
        
        assert success is True
    
    def test_load_price_data_success(self, loader, sample_transformed_data, db_manager):
        """Testa carregamento bem-sucedido de dados"""
        # Primeiro, adiciona um produto
        with db_manager.get_session() as session:
            product = Product(
                name="Produto Teste",
                url="https://example.com/produto",
                css_selector=".price"
            )
            session.add(product)
            session.flush()
            sample_transformed_data.loc[0, 'product_id'] = product.id
            session.commit()
        
        result = loader.load_price_data(sample_transformed_data)
        
        assert result['success'] is True
        assert result['stats']['inserted'] == 1
    
    def test_load_price_data_empty(self, loader):
        """Testa carregamento com DataFrame vazio"""
        empty_df = pd.DataFrame()
        
        result = loader.load_price_data(empty_df)
        
        assert result['success'] is False
        assert "Nenhum dado para carregar" in result['message']
    
    def test_get_loading_stats(self, loader):
        """Testa obtenção de estatísticas de carregamento"""
        stats = loader.get_loading_stats()
        
        assert 'records_inserted' in stats
        assert 'records_updated' in stats
        assert 'insert_rate' in stats
        assert 'records_per_second' in stats


class TestETLPipeline:
    """
    🔄 Testes do pipeline ETL completo
    """
    
    @pytest.fixture
    def db_manager(self):
        """Fixture do gerenciador de banco em memória"""
        db_manager = DatabaseManager("sqlite:///:memory:")
        db_manager.create_tables()
        
        # Adiciona produto de teste
        with db_manager.get_session() as session:
            product = Product(
                name="Produto Pipeline",
                url="https://example.com/produto-pipeline",
                css_selector=".price",
                is_active=True
            )
            session.add(product)
            session.commit()
        
        return db_manager
    
    @pytest.fixture
    def pipeline(self, db_manager):
        """Fixture do pipeline ETL"""
        from src.monitoring.logger import get_logger
        logger = get_logger("test_pipeline")
        return ETLPipeline(db_manager, logger)
    
    def test_pipeline_initialization(self, pipeline):
        """Testa inicialização do pipeline"""
        assert pipeline is not None
        assert hasattr(pipeline, 'extractor')
        assert hasattr(pipeline, 'transformer')
        assert hasattr(pipeline, 'loader')
        assert hasattr(pipeline, 'pipeline_stats')
    
    @patch.object(DataExtractor, 'extract_multiple_products')
    def test_run_extraction_phase(self, mock_extract, pipeline):
        """Testa fase de extração do pipeline"""
        # Mock de dados extraídos
        mock_extract.return_value = [
            ExtractedData(
                product_id=1,
                product_name="Produto Pipeline",
                current_price=199.90,
                original_price=None,
                discount_percentage=None,
                availability="disponível",
                source_url="https://example.com/produto-pipeline",
                extraction_timestamp=datetime.now(),
                css_selector_used=".price",
                extraction_success=True
            )
        ]
        
        result = pipeline._run_extraction_phase()
        
        assert result['success'] is True
        assert len(result['data']) == 1
        assert result['successful_extractions'] == 1
    
    def test_extract_data(self, pipeline):
        """Testa método de extração simplificado"""
        with patch.object(pipeline.extractor, 'extract_multiple_products') as mock_extract:
            mock_extract.return_value = []
            
            result = pipeline.extract_data()
            
            assert isinstance(result, list)
            mock_extract.assert_called_once()
    
    def test_get_pipeline_health(self, pipeline):
        """Testa verificação de saúde do pipeline"""
        health = pipeline.get_pipeline_health()
        
        assert 'health_status' in health
        assert 'success_rate' in health
        assert 'total_runs' in health
        assert 'component_stats' in health
    
    def test_reset_pipeline_stats(self, pipeline):
        """Testa reset das estatísticas"""
        # Simula algumas execuções
        pipeline.pipeline_stats['total_runs'] = 5
        pipeline.pipeline_stats['successful_runs'] = 4
        
        pipeline.reset_pipeline_stats()
        
        assert pipeline.pipeline_stats['total_runs'] == 0
        assert pipeline.pipeline_stats['successful_runs'] == 0


class TestETLIntegration:
    """
    🔗 Testes de integração do sistema ETL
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
    def integration_pipeline(self, integration_db_manager):
        """Pipeline para testes de integração"""
        from src.monitoring.logger import get_logger
        logger = get_logger("integration_test")
        return ETLPipeline(integration_db_manager, logger)
    
    def test_full_pipeline_integration(self, integration_pipeline, integration_db_manager):
        """Testa integração completa do pipeline ETL"""
        # Adiciona produto real para teste
        with integration_db_manager.get_session() as session:
            product = Product(
                name="Produto Integração",
                url="https://httpbin.org/json",  # URL que sempre retorna JSON
                css_selector="body",
                is_active=True
            )
            session.add(product)
            session.commit()
        
        # Mock da extração para evitar dependência de rede
        with patch.object(integration_pipeline.extractor, 'extract_multiple_products') as mock_extract:
            mock_extract.return_value = [
                ExtractedData(
                    product_id=1,
                    product_name="Produto Integração",
                    current_price=299.99,
                    original_price=399.99,
                    discount_percentage=25.0,
                    availability="disponível",
                    source_url="https://httpbin.org/json",
                    extraction_timestamp=datetime.now(),
                    css_selector_used="body",
                    extraction_success=True
                )
            ]
            
            # Executa pipeline completo
            result = integration_pipeline.run_full_pipeline()
            
            # Verifica resultado
            assert result['success'] is True
            assert result['records_processed'] == 1
            
            # Verifica se dados foram inseridos no banco
            with integration_db_manager.get_session() as session:
                price_count = session.query(PriceHistory).count()
                assert price_count == 1
                
                etl_job_count = session.query(ETLJob).count()
                assert etl_job_count == 1
    
    def test_pipeline_error_handling(self, integration_pipeline):
        """Testa tratamento de erros no pipeline"""
        # Força erro removendo todos os produtos
        with integration_pipeline.db_manager.get_session() as session:
            session.query(Product).delete()
            session.commit()
        
        result = integration_pipeline.run_full_pipeline()
        
        assert result['success'] is False
        assert 'error' in result
    
    def test_pipeline_performance(self, integration_pipeline, integration_db_manager):
        """Testa performance do pipeline com múltiplos produtos"""
        # Adiciona múltiplos produtos
        with integration_db_manager.get_session() as session:
            for i in range(5):
                product = Product(
                    name=f"Produto Performance {i}",
                    url=f"https://example.com/produto-{i}",
                    css_selector=".price",
                    is_active=True
                )
                session.add(product)
            session.commit()
        
        # Mock da extração
        with patch.object(integration_pipeline.extractor, 'extract_multiple_products') as mock_extract:
            mock_extract.return_value = [
                ExtractedData(
                    product_id=i,
                    product_name=f"Produto Performance {i}",
                    current_price=100.0 + i * 10,
                    original_price=None,
                    discount_percentage=None,
                    availability="disponível",
                    source_url=f"https://example.com/produto-{i}",
                    extraction_timestamp=datetime.now(),
                    css_selector_used=".price",
                    extraction_success=True
                )
                for i in range(1, 6)
            ]
            
            start_time = datetime.now()
            result = integration_pipeline.run_full_pipeline()
            execution_time = (datetime.now() - start_time).total_seconds()
            
            # Verifica que executou em tempo razoável (< 10 segundos)
            assert execution_time < 10.0
            assert result['success'] is True
            assert result['records_processed'] == 5


if __name__ == "__main__":
    """
    Executa os testes quando chamado diretamente
    """
    pytest.main([__file__, "-v", "--tb=short"])
