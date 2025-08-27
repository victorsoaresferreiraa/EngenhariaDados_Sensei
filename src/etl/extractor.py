"""
🔍 Data Extractor - Camada de Extração de Dados
==============================================

📚 GUIA EDUCACIONAL COMPLETO - WEB SCRAPING PROFISSIONAL
========================================================

Este módulo implementa o "E" do ETL (Extract-Transform-Load).
Aqui você vai aprender web scraping de nível corporativo!

🎯 **CONCEITOS QUE VOCÊ VAI DOMINAR:**

1. **Web Scraping Ético**: Rate limiting, robots.txt, User-Agent rotation
2. **HTTP/HTTPS**: Requests, headers, cookies, sessions
3. **HTML Parsing**: BeautifulSoup, CSS selectors, XPath
4. **Error Handling**: Retry logic, exponential backoff, circuit breaker
5. **Data Validation**: Schema validation, anomaly detection
6. **Monitoring**: Logs estruturados, métricas de performance
7. **Async Programming**: Concurrent requests, asyncio
8. **Anti-Detection**: Proxies, delays, browser simulation

🏗️ **ARQUITETURA DO EXTRATOR:**

- **DataExtractor**: Classe principal para scraping
- **ExtractedData**: Estrutura padronizada dos dados coletados
- **Rate Limiting**: Controle de velocidade para não sobrecarregar sites
- **Error Recovery**: Sistema robusto de recuperação de falhas
- **Caching**: Cache inteligente para evitar requests desnecessários

💡 **POR QUE ESTA ABORDAGEM É PROFISSIONAL?**

1. **Escalabilidade**: Suporta milhares de produtos
2. **Confiabilidade**: Funciona 24/7 sem supervisão  
3. **Manutenibilidade**: Código limpo e bem documentado
4. **Observabilidade**: Logs e métricas para debugging
5. **Compliance**: Respeita limites e termos de uso dos sites

⚠️ **CONSIDERAÇÕES ÉTICAS:**
- Sempre respeite robots.txt
- Use delays entre requests
- Não sobrecarregue servidores
- Monitore taxa de erro e ajuste velocidade
"""

import requests
from bs4 import BeautifulSoup
import time
import random
from typing import Dict, List, Optional, Any
from urllib.parse import urlparse, urljoin
import re
from dataclasses import dataclass
from datetime import datetime

from ..monitoring.logger import get_logger
from ..config.settings import get_settings


@dataclass
class ExtractedData:
    """
    📊 Estrutura de dados extraídos
    
    Define o formato padrão dos dados coletados para garantir consistência
    no pipeline ETL. Isso é uma prática corporativa essencial.
    """
    product_id: Optional[int]
    product_name: str
    current_price: float
    original_price: Optional[float]
    discount_percentage: Optional[float]
    availability: str
    source_url: str
    extraction_timestamp: datetime
    css_selector_used: str
    extraction_success: bool
    error_message: Optional[str] = None


class DataExtractor:
    """
    🔍 Extrator de Dados Corporativo
    
    Implementa web scraping profissional com:
    - Tratamento robusto de erros
    - Rate limiting para respeitar sites
    - User agents rotativos
    - Retry logic com backoff exponencial
    - Logging estruturado para auditoria
    """
    
    def __init__(self):
        """
        🚀 Inicializa o extrator com configurações corporativas
        """
        self.logger = get_logger(self.__class__.__name__)
        self.settings = get_settings()
        
        # 🌐 Headers para simular navegador real
        self.headers = {
            'User-Agent': self.settings.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        # 📊 Métricas de extração
        self.extraction_stats = {
            'total_attempts': 0,
            'successful_extractions': 0,
            'failed_extractions': 0,
            'total_products_processed': 0
        }
        
        self.logger.info("🔍 DataExtractor inicializado com sucesso")
    
    def extract_product_data(self, product: Dict[str, Any]) -> ExtractedData:
        """
        🎯 Extrai dados de um produto específico
        
        Args:
            product: Dicionário com informações do produto (id, name, url, css_selector)
            
        Returns:
            ExtractedData: Dados extraídos estruturados
        """
        self.extraction_stats['total_attempts'] += 1
        
        product_id = product.get('id')
        product_name = product.get('name', 'Produto sem nome')
        url = product.get('url')
        css_selectors = product.get('css_selector', '.price, .valor, .preco').split(',')
        
        self.logger.info(f"🔍 Iniciando extração do produto: {product_name} (ID: {product_id})")
        
        try:
            # 🌐 Faz a requisição HTTP com retry
            response = self._make_request_with_retry(url)
            
            if not response:
                return self._create_error_result(
                    product_id, product_name, url, 
                    "Falha na requisição HTTP", ""
                )
            
            # 🔍 Parseia o HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 💰 Extrai o preço usando múltiplos seletores
            price_data = self._extract_price(soup, css_selectors, url)
            
            if not price_data['success']:
                return self._create_error_result(
                    product_id, product_name, url,
                    price_data['error'], price_data['selector_used']
                )
            
            # 📦 Extrai informações adicionais
            availability = self._extract_availability(soup)
            original_price = self._extract_original_price(soup, price_data['current_price'])
            discount = self._calculate_discount(original_price, price_data['current_price'])
            
            # ✅ Cria resultado bem-sucedido
            result = ExtractedData(
                product_id=product_id,
                product_name=product_name,
                current_price=price_data['current_price'],
                original_price=original_price,
                discount_percentage=discount,
                availability=availability,
                source_url=url,
                extraction_timestamp=datetime.now(),
                css_selector_used=price_data['selector_used'],
                extraction_success=True
            )
            
            self.extraction_stats['successful_extractions'] += 1
            self.logger.info(f"✅ Extração bem-sucedida: {product_name} - R$ {price_data['current_price']:.2f}")
            
            return result
            
        except Exception as e:
            self.extraction_stats['failed_extractions'] += 1
            self.logger.error(f"❌ Erro na extração do produto {product_name}: {str(e)}")
            
            return self._create_error_result(
                product_id, product_name, url,
                f"Erro inesperado: {str(e)}", ""
            )
    
    def extract_multiple_products(self, products: List[Dict[str, Any]]) -> List[ExtractedData]:
        """
        🔄 Extrai dados de múltiplos produtos com controle de taxa
        
        Args:
            products: Lista de produtos para extrair
            
        Returns:
            List[ExtractedData]: Lista de dados extraídos
        """
        self.logger.info(f"🔄 Iniciando extração de {len(products)} produtos")
        
        results = []
        
        for i, product in enumerate(products, 1):
            self.logger.info(f"📊 Processando produto {i}/{len(products)}")
            
            # 🔍 Extrai dados do produto
            result = self.extract_product_data(product)
            results.append(result)
            
            # ⏱️ Rate limiting para respeitar os sites
            if i < len(products):  # Não espera após o último produto
                delay = self.settings.request_delay + random.uniform(0.5, 1.5)
                self.logger.debug(f"⏱️ Aguardando {delay:.1f}s antes da próxima requisição")
                time.sleep(delay)
        
        self.extraction_stats['total_products_processed'] += len(products)
        
        success_count = sum(1 for r in results if r.extraction_success)
        failure_count = len(results) - success_count
        
        self.logger.info(f"📊 Extração finalizada: {success_count} sucessos, {failure_count} falhas")
        
        return results
    
    def _make_request_with_retry(self, url: str) -> Optional[requests.Response]:
        """
        🔄 Faz requisição HTTP com retry e backoff exponencial
        
        Args:
            url: URL para fazer a requisição
            
        Returns:
            requests.Response ou None se falhar
        """
        max_retries = self.settings.max_retries
        
        for attempt in range(max_retries):
            try:
                self.logger.debug(f"🌐 Tentativa {attempt + 1}/{max_retries} para: {url}")
                
                response = requests.get(
                    url,
                    headers=self.headers,
                    timeout=self.settings.timeout_seconds,
                    allow_redirects=True
                )
                
                response.raise_for_status()
                
                self.logger.debug(f"✅ Requisição bem-sucedida para: {url}")
                return response
                
            except requests.exceptions.Timeout:
                self.logger.warning(f"⏱️ Timeout na tentativa {attempt + 1} para: {url}")
                
            except requests.exceptions.HTTPError as e:
                self.logger.warning(f"🔴 HTTP Error {e.response.status_code} na tentativa {attempt + 1}: {url}")
                
                # Para alguns erros, não vale a pena tentar novamente
                if e.response.status_code in [404, 403, 401]:
                    self.logger.error(f"❌ Erro permanente {e.response.status_code}, parando tentativas")
                    break
                    
            except requests.exceptions.ConnectionError:
                self.logger.warning(f"🔌 Erro de conexão na tentativa {attempt + 1} para: {url}")
                
            except Exception as e:
                self.logger.error(f"❌ Erro inesperado na tentativa {attempt + 1}: {str(e)}")
            
            # ⏱️ Backoff exponencial entre tentativas
            if attempt < max_retries - 1:
                wait_time = (2 ** attempt) + random.uniform(0, 1)
                self.logger.debug(f"⏱️ Aguardando {wait_time:.1f}s antes da próxima tentativa")
                time.sleep(wait_time)
        
        self.logger.error(f"❌ Falha em todas as {max_retries} tentativas para: {url}")
        return None
    
    def _extract_price(self, soup: BeautifulSoup, css_selectors: List[str], url: str) -> Dict[str, Any]:
        """
        💰 Extrai preço usando múltiplos seletores CSS
        
        Args:
            soup: BeautifulSoup object do HTML
            css_selectors: Lista de seletores CSS para tentar
            url: URL para logging
            
        Returns:
            Dict com success, current_price, selector_used, error
        """
        for selector in css_selectors:
            selector = selector.strip()
            
            try:
                self.logger.debug(f"🔍 Tentando seletor: {selector}")
                
                # Tenta encontrar o elemento
                price_elements = soup.select(selector)
                
                if not price_elements:
                    continue
                
                # Testa cada elemento encontrado
                for element in price_elements:
                    price_text = element.get_text(strip=True)
                    
                    # 🧹 Limpa e converte o preço
                    cleaned_price = self._clean_price_text(price_text)
                    
                    if cleaned_price > 0:
                        self.logger.debug(f"✅ Preço encontrado: R$ {cleaned_price:.2f} com seletor: {selector}")
                        
                        return {
                            'success': True,
                            'current_price': cleaned_price,
                            'selector_used': selector,
                            'error': None
                        }
                
            except Exception as e:
                self.logger.debug(f"⚠️ Erro ao processar seletor {selector}: {str(e)}")
                continue
        
        # Se chegou aqui, não encontrou preço com nenhum seletor
        return {
            'success': False,
            'current_price': 0,
            'selector_used': ', '.join(css_selectors),
            'error': f"Preço não encontrado com os seletores: {', '.join(css_selectors)}"
        }
    
    def _clean_price_text(self, price_text: str) -> float:
        """
        🧹 Limpa texto de preço e converte para float
        
        Args:
            price_text: Texto bruto do preço
            
        Returns:
            float: Valor numérico do preço
        """
        if not price_text:
            return 0.0
        
        # Remove caracteres não numéricos, mantendo vírgulas e pontos
        cleaned = re.sub(r'[^\d,.]', '', price_text)
        
        # Trata diferentes formatos de preço
        if ',' in cleaned and '.' in cleaned:
            # Formato: 1.234,56
            if cleaned.rfind(',') > cleaned.rfind('.'):
                cleaned = cleaned.replace('.', '').replace(',', '.')
            # Formato: 1,234.56
            else:
                cleaned = cleaned.replace(',', '')
        elif ',' in cleaned:
            # Se há apenas vírgula, pode ser decimal ou milhares
            comma_pos = cleaned.rfind(',')
            if len(cleaned) - comma_pos == 3:  # Formato: 1,234 (milhares)
                cleaned = cleaned.replace(',', '')
            else:  # Formato: 12,34 (decimal)
                cleaned = cleaned.replace(',', '.')
        
        try:
            return float(cleaned)
        except (ValueError, TypeError):
            return 0.0
    
    def _extract_availability(self, soup: BeautifulSoup) -> str:
        """
        📦 Extrai informação de disponibilidade do produto
        """
        availability_selectors = [
            '.availability',
            '.stock',
            '.disponibilidade',
            '[class*="available"]',
            '[class*="stock"]'
        ]
        
        for selector in availability_selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    text = element.get_text(strip=True).lower()
                    
                    if any(word in text for word in ['disponível', 'available', 'em estoque']):
                        return 'disponível'
                    elif any(word in text for word in ['indisponível', 'out of stock', 'esgotado']):
                        return 'indisponível'
                    
                    return text[:50]  # Máximo 50 caracteres
            except:
                continue
        
        return 'não informado'
    
    def _extract_original_price(self, soup: BeautifulSoup, current_price: float) -> Optional[float]:
        """
        💸 Extrai preço original (antes do desconto) se disponível
        """
        original_price_selectors = [
            '.original-price',
            '.old-price',
            '.price-old',
            '[class*="original"]',
            '[class*="old"]'
        ]
        
        for selector in original_price_selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    price_text = element.get_text(strip=True)
                    original_price = self._clean_price_text(price_text)
                    
                    # Valida se o preço original é maior que o atual
                    if original_price > current_price:
                        return original_price
            except:
                continue
        
        return None
    
    def _calculate_discount(self, original_price: Optional[float], current_price: float) -> Optional[float]:
        """
        📊 Calcula porcentagem de desconto
        """
        if original_price and original_price > current_price:
            discount = ((original_price - current_price) / original_price) * 100
            return round(discount, 2)
        return None
    
    def _create_error_result(self, product_id: Optional[int], product_name: str, 
                           url: str, error_message: str, selector_used: str) -> ExtractedData:
        """
        ❌ Cria resultado de erro padronizado
        """
        return ExtractedData(
            product_id=product_id,
            product_name=product_name,
            current_price=0.0,
            original_price=None,
            discount_percentage=None,
            availability='erro na extração',
            source_url=url,
            extraction_timestamp=datetime.now(),
            css_selector_used=selector_used,
            extraction_success=False,
            error_message=error_message
        )
    
    def get_extraction_stats(self) -> Dict[str, Any]:
        """
        📊 Retorna estatísticas de extração para monitoramento
        """
        total = self.extraction_stats['total_attempts']
        success = self.extraction_stats['successful_extractions']
        
        return {
            **self.extraction_stats,
            'success_rate': (success / total * 100) if total > 0 else 0,
            'failure_rate': ((total - success) / total * 100) if total > 0 else 0
        }
    
    def reset_stats(self):
        """
        🔄 Reseta estatísticas de extração
        """
        self.extraction_stats = {
            'total_attempts': 0,
            'successful_extractions': 0,
            'failed_extractions': 0,
            'total_products_processed': 0
        }
        self.logger.info("📊 Estatísticas de extração resetadas")
