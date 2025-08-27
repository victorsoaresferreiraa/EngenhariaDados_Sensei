"""
🔄 Data Transformer - Camada de Transformação de Dados
=====================================================

Componente responsável pela limpeza, validação e transformação dos dados extraídos.
Implementa regras de negócio e padronização para garantir qualidade dos dados.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import re
from dataclasses import asdict

from .extractor import ExtractedData
from ..monitoring.logger import get_logger
from ..config.settings import get_settings
from ..data_quality.validators import DataQualityValidator


class DataTransformer:
    """
    🔄 Transformador de Dados Corporativo
    
    Responsável por:
    - Limpeza e padronização de dados
    - Validação de regras de negócio
    - Detecção de anomalias
    - Enriquecimento de dados
    - Agregações e cálculos
    """
    
    def __init__(self):
        """
        🚀 Inicializa o transformador
        """
        self.logger = get_logger(self.__class__.__name__)
        self.settings = get_settings()
        self.validator = DataQualityValidator()
        
        # 📊 Métricas de transformação
        self.transformation_stats = {
            'records_processed': 0,
            'records_cleaned': 0,
            'records_validated': 0,
            'records_enriched': 0,
            'anomalies_detected': 0,
            'validation_errors': 0
        }
        
        self.logger.info("🔄 DataTransformer inicializado com sucesso")
    
    def transform_extracted_data(self, extracted_data: List[ExtractedData]) -> pd.DataFrame:
        """
        🎯 Transforma dados extraídos em DataFrame limpo e validado
        
        Args:
            extracted_data: Lista de dados extraídos
            
        Returns:
            pd.DataFrame: Dados transformados e validados
        """
        self.logger.info(f"🔄 Iniciando transformação de {len(extracted_data)} registros")
        
        # Converte para DataFrame
        df = self._convert_to_dataframe(extracted_data)
        
        # Pipeline de transformação
        df = self._clean_data(df)
        df = self._validate_data(df)
        df = self._detect_anomalies(df)
        df = self._enrich_data(df)
        df = self._standardize_formats(df)
        df = self._calculate_metrics(df)
        
        # Atualiza estatísticas
        self.transformation_stats['records_processed'] = len(df)
        
        success_count = len(df[df['is_valid'] == True])
        self.logger.info(f"✅ Transformação concluída: {success_count}/{len(df)} registros válidos")
        
        return df
    
    def _convert_to_dataframe(self, extracted_data: List[ExtractedData]) -> pd.DataFrame:
        """
        📊 Converte dados extraídos para DataFrame
        """
        self.logger.debug("📊 Convertendo dados extraídos para DataFrame")
        
        # Converte para lista de dicionários
        data_dicts = [asdict(data) for data in extracted_data]
        
        # Cria DataFrame
        df = pd.DataFrame(data_dicts)
        
        if df.empty:
            self.logger.warning("⚠️ DataFrame vazio após conversão")
            return pd.DataFrame()
        
        # Converte tipos de dados
        df['extraction_timestamp'] = pd.to_datetime(df['extraction_timestamp'])
        df['current_price'] = pd.to_numeric(df['current_price'], errors='coerce')
        df['original_price'] = pd.to_numeric(df['original_price'], errors='coerce')
        df['discount_percentage'] = pd.to_numeric(df['discount_percentage'], errors='coerce')
        
        self.logger.debug(f"📊 DataFrame criado com {len(df)} registros e {len(df.columns)} colunas")
        return df
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        🧹 Limpa e padroniza os dados
        """
        self.logger.debug("🧹 Iniciando limpeza dos dados")
        
        if df.empty:
            return df
        
        original_count = len(df)
        
        # Remove duplicatas baseado em product_id e timestamp (mesmo minuto)
        df['timestamp_minute'] = df['extraction_timestamp'].dt.floor('min')
        df = df.drop_duplicates(subset=['product_id', 'timestamp_minute'], keep='last')
        df = df.drop('timestamp_minute', axis=1)
        
        # Limpa nomes de produtos
        df['product_name'] = df['product_name'].str.strip()
        df['product_name'] = df['product_name'].str.replace(r'\s+', ' ', regex=True)
        
        # Limpa URLs
        df['source_url'] = df['source_url'].str.strip()
        
        # Padroniza disponibilidade
        df['availability'] = df['availability'].str.lower().str.strip()
        df['availability'] = df['availability'].map(self._standardize_availability)
        
        # Remove preços inválidos (negativos ou zero para produtos com extração bem-sucedida)
        mask = (df['extraction_success'] == True) & (df['current_price'] <= 0)
        df.loc[mask, 'extraction_success'] = False
        df.loc[mask, 'error_message'] = df.loc[mask, 'error_message'].fillna('') + ' [Preço inválido detectado na transformação]'
        
        cleaned_count = original_count - len(df)
        self.transformation_stats['records_cleaned'] = cleaned_count
        
        self.logger.debug(f"🧹 Limpeza concluída: {cleaned_count} registros removidos/corrigidos")
        return df
    
    def _standardize_availability(self, availability: str) -> str:
        """
        📦 Padroniza status de disponibilidade
        """
        if pd.isna(availability):
            return 'não informado'
        
        availability = str(availability).lower().strip()
        
        # Mapeamento de termos para status padronizados
        if any(term in availability for term in ['disponível', 'available', 'em estoque', 'in stock']):
            return 'disponível'
        elif any(term in availability for term in ['indisponível', 'unavailable', 'out of stock', 'esgotado', 'sold out']):
            return 'indisponível'
        elif any(term in availability for term in ['erro', 'error', 'falha']):
            return 'erro na extração'
        else:
            return 'não informado'
    
    def _validate_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        ✅ Valida dados usando regras de negócio
        """
        self.logger.debug("✅ Iniciando validação dos dados")
        
        if df.empty:
            df['is_valid'] = pd.Series(dtype=bool)
            df['validation_errors'] = pd.Series(dtype=str)
            return df
        
        # Inicializa colunas de validação
        df['is_valid'] = True
        df['validation_errors'] = ''
        
        # Validação de URLs
        url_mask = ~df['source_url'].str.match(r'^https?://', na=False)
        df.loc[url_mask, 'is_valid'] = False
        df.loc[url_mask, 'validation_errors'] += 'URL inválida; '
        
        # Validação de nomes de produtos
        name_mask = (df['product_name'].str.len() < 3) | df['product_name'].isna()
        df.loc[name_mask, 'is_valid'] = False
        df.loc[name_mask, 'validation_errors'] += 'Nome muito curto; '
        
        # Validação de preços para extrações bem-sucedidas
        price_mask = (df['extraction_success'] == True) & (
            df['current_price'].isna() | 
            (df['current_price'] <= 0) | 
            (df['current_price'] > 1000000)  # Preço máximo razoável
        )
        df.loc[price_mask, 'is_valid'] = False
        df.loc[price_mask, 'validation_errors'] += 'Preço inválido; '
        
        # Validação de desconto (se presente)
        discount_mask = (
            df['discount_percentage'].notna() & 
            ((df['discount_percentage'] < 0) | (df['discount_percentage'] > 99))
        )
        df.loc[discount_mask, 'is_valid'] = False
        df.loc[discount_mask, 'validation_errors'] += 'Desconto inválido; '
        
        # Remove ponto e vírgula final das mensagens de erro
        df['validation_errors'] = df['validation_errors'].str.rstrip('; ')
        
        valid_count = df['is_valid'].sum()
        invalid_count = len(df) - valid_count
        
        self.transformation_stats['records_validated'] = valid_count
        self.transformation_stats['validation_errors'] = invalid_count
        
        self.logger.debug(f"✅ Validação concluída: {valid_count} válidos, {invalid_count} inválidos")
        return df
    
    def _detect_anomalies(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        🔍 Detecta anomalias nos dados
        """
        self.logger.debug("🔍 Detectando anomalias nos dados")
        
        if df.empty or len(df) < 2:
            df['has_anomaly'] = pd.Series(dtype=bool)
            df['anomaly_type'] = pd.Series(dtype=str)
            return df
        
        df['has_anomaly'] = False
        df['anomaly_type'] = ''
        
        # Detecta preços outliers usando IQR
        successful_extractions = df[df['extraction_success'] == True]
        
        if len(successful_extractions) > 3:
            prices = successful_extractions['current_price']
            Q1 = prices.quantile(0.25)
            Q3 = prices.quantile(0.75)
            IQR = Q3 - Q1
            
            # Outliers são valores além de 1.5 * IQR dos quartis
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outlier_mask = (
                (df['current_price'] < lower_bound) | 
                (df['current_price'] > upper_bound)
            ) & df['extraction_success']
            
            df.loc[outlier_mask, 'has_anomaly'] = True
            df.loc[outlier_mask, 'anomaly_type'] += 'preço_outlier; '
        
        # Detecta descontos suspeitos (muito altos)
        high_discount_mask = (
            df['discount_percentage'].notna() & 
            (df['discount_percentage'] > 80)
        )
        df.loc[high_discount_mask, 'has_anomaly'] = True
        df.loc[high_discount_mask, 'anomaly_type'] += 'desconto_suspeito; '
        
        # Detecta produtos com muitas falhas de extração
        failure_counts = df[df['extraction_success'] == False].groupby('product_id').size()
        frequent_failures = failure_counts[failure_counts >= 3].index
        
        frequent_failure_mask = df['product_id'].isin(frequent_failures)
        df.loc[frequent_failure_mask, 'has_anomaly'] = True
        df.loc[frequent_failure_mask, 'anomaly_type'] += 'falhas_frequentes; '
        
        # Remove ponto e vírgula final
        df['anomaly_type'] = df['anomaly_type'].str.rstrip('; ')
        
        anomaly_count = df['has_anomaly'].sum()
        self.transformation_stats['anomalies_detected'] = anomaly_count
        
        if anomaly_count > 0:
            self.logger.warning(f"⚠️ {anomaly_count} anomalias detectadas")
        
        return df
    
    def _enrich_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        🔍 Enriquece dados com informações adicionais
        """
        self.logger.debug("🔍 Enriquecendo dados")
        
        if df.empty:
            return df
        
        # Adiciona informações temporais
        df['extraction_date'] = df['extraction_timestamp'].dt.date
        df['extraction_hour'] = df['extraction_timestamp'].dt.hour
        df['day_of_week'] = df['extraction_timestamp'].dt.day_name()
        
        # Calcula economia potencial se há preço original
        df['potential_savings'] = df['original_price'] - df['current_price']
        df['potential_savings'] = df['potential_savings'].where(df['potential_savings'] > 0, 0)
        
        # Categoriza faixa de preço
        df['price_category'] = pd.cut(
            df['current_price'],
            bins=[0, 50, 200, 500, 1000, float('inf')],
            labels=['baixo', 'médio', 'alto', 'premium', 'luxo'],
            include_lowest=True
        )
        
        # Extrai domínio da URL
        df['domain'] = df['source_url'].str.extract(r'https?://(?:www\.)?([^/]+)')
        
        # Adiciona flag de oferta especial
        df['is_special_offer'] = (
            (df['discount_percentage'].notna()) & 
            (df['discount_percentage'] >= self.settings.alert_threshold_percentage)
        )
        
        enriched_count = len(df)
        self.transformation_stats['records_enriched'] = enriched_count
        
        self.logger.debug(f"🔍 Enriquecimento concluído: {enriched_count} registros processados")
        return df
    
    def _standardize_formats(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        📋 Padroniza formatos dos dados
        """
        self.logger.debug("📋 Padronizando formatos")
        
        if df.empty:
            return df
        
        # Arredonda valores numéricos
        df['current_price'] = df['current_price'].round(2)
        df['original_price'] = df['original_price'].round(2)
        df['discount_percentage'] = df['discount_percentage'].round(2)
        df['potential_savings'] = df['potential_savings'].round(2)
        
        # Padroniza strings
        string_columns = ['product_name', 'availability', 'domain']
        for col in string_columns:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip().str.lower()
        
        # Converte booleanos
        boolean_columns = ['extraction_success', 'is_valid', 'has_anomaly', 'is_special_offer']
        for col in boolean_columns:
            if col in df.columns:
                df[col] = df[col].astype(bool)
        
        return df
    
    def _calculate_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        📊 Calcula métricas agregadas por produto
        """
        self.logger.debug("📊 Calculando métricas agregadas")
        
        if df.empty:
            return df
        
        # Para cada produto, calcula estatísticas históricas
        product_metrics = df.groupby('product_id').agg({
            'current_price': ['min', 'max', 'mean', 'count'],
            'extraction_success': 'mean',
            'has_anomaly': 'sum'
        }).round(2)
        
        # Flatten column names
        product_metrics.columns = [
            'min_price_seen', 'max_price_seen', 'avg_price', 'total_extractions',
            'success_rate', 'anomaly_count'
        ]
        
        # Merge de volta ao DataFrame principal
        df = df.merge(
            product_metrics, 
            left_on='product_id', 
            right_index=True, 
            how='left'
        )
        
        # Calcula percentual de economia vs preço médio histórico
        df['savings_vs_avg'] = ((df['avg_price'] - df['current_price']) / df['avg_price'] * 100).round(2)
        df['savings_vs_avg'] = df['savings_vs_avg'].where(df['savings_vs_avg'] > 0, 0)
        
        # Adiciona flag de melhor preço histórico
        df['is_best_price'] = df['current_price'] == df['min_price_seen']
        
        return df
    
    def get_transformation_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        📊 Retorna resumo da transformação
        """
        if df.empty:
            return {
                'total_records': 0,
                'valid_records': 0,
                'invalid_records': 0,
                'anomalies': 0,
                'success_rate': 0,
                'transformation_stats': self.transformation_stats
            }
        
        summary = {
            'total_records': len(df),
            'valid_records': df['is_valid'].sum() if 'is_valid' in df.columns else 0,
            'invalid_records': (~df['is_valid']).sum() if 'is_valid' in df.columns else 0,
            'successful_extractions': df['extraction_success'].sum(),
            'failed_extractions': (~df['extraction_success']).sum(),
            'anomalies': df['has_anomaly'].sum() if 'has_anomaly' in df.columns else 0,
            'special_offers': df['is_special_offer'].sum() if 'is_special_offer' in df.columns else 0,
            'average_price': df[df['extraction_success']]['current_price'].mean() if len(df[df['extraction_success']]) > 0 else 0,
            'price_range': {
                'min': df[df['extraction_success']]['current_price'].min() if len(df[df['extraction_success']]) > 0 else 0,
                'max': df[df['extraction_success']]['current_price'].max() if len(df[df['extraction_success']]) > 0 else 0
            },
            'domains': df['domain'].value_counts().to_dict() if 'domain' in df.columns else {},
            'transformation_stats': self.transformation_stats
        }
        
        return summary
    
    def reset_stats(self):
        """
        🔄 Reseta estatísticas de transformação
        """
        self.transformation_stats = {
            'records_processed': 0,
            'records_cleaned': 0,
            'records_validated': 0,
            'records_enriched': 0,
            'anomalies_detected': 0,
            'validation_errors': 0
        }
        self.logger.info("📊 Estatísticas de transformação resetadas")
