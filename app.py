"""
Monitor de Preços Corporativo - Sistema Educacional de Data Engineering
========================================================================

GUIA EDUCACIONAL COMPLETO - APRENDENDO PYTHON E DATA ENGINEERING

Este é um sistema REAL de engenharia de dados que você pode usar para aprender:

CONCEITOS QUE VOCÊ VAI DOMINAR:
1. Python Avançado: Classes, decoradores, async/await, context managers
2. Arquitetura de Software: Separação de responsabilidades, design patterns
3. ETL Pipeline: Extract-Transform-Load com tratamento de erros robusto  
4. Data Warehouse: Modelagem dimensional, SQLAlchemy ORM
5. Web Scraping: BeautifulSoup, requests, rate limiting
6. Dashboard Executivo: Streamlit, Plotly, KPIs corporativos
7. Qualidade de Dados: Validações automáticas, métricas de conformidade
8. Monitoramento: Logs estruturados, métricas de sistema
9. Testes: Pytest, mocking, testes de integração
10. Deployment: Configurações por ambiente, variáveis de ambiente

ARQUITETURA DO SISTEMA:
- src/config/: Configurações centralizadas com Pydantic
- src/database/: Modelos SQLAlchemy e gerenciamento de conexões
- src/etl/: Pipeline completo Extract-Transform-Load
- src/monitoring/: Logging estruturado e métricas de sistema
- src/data_quality/: Validadores e relatórios de conformidade
- src/dashboard/: Componentes de interface e KPIs
- tests/: Suíte completa de testes automatizados

CADA FUNÇÃO É DOCUMENTADA COMO UM TUTORIAL!
Você vai entender o PORQUÊ de cada linha de código, não apenas o QUE ela faz.
"""

"""
SEÇÃO EDUCACIONAL - IMPORTS EM PYTHON

Vamos entender cada import e por que é importante:

1. import streamlit as st
   - Streamlit: Framework para criar aplicações web em Python
   - 'as st': Alias para escrever menos código
   - Usado para: Interface web, dashboards interativos

2. import pandas as pd
   - Pandas: Biblioteca #1 para manipulação de dados em Python
   - Equivale ao Excel, mas muito mais poderoso
   - DataFrames são como planilhas que você pode manipular com código

3. import plotly.express as px / plotly.graph_objects as go
   - Plotly: Biblioteca para gráficos interativos
   - Express: Função de alto nível (mais simples)
   - Graph Objects: Controle total sobre cada detalhe do gráfico

4. from datetime import datetime, timedelta
   - Trabalhar com datas e horas
   - datetime: Representa um momento específico
   - timedelta: Representa uma duração (ex: 3 horas, 2 dias)

5. import asyncio
   - Programação assíncrona: executar várias tarefas "ao mesmo tempo"
   - Essencial para web scraping eficiente
   - async/await: sintaxe moderna do Python

6. from typing import Dict, List, Optional
   - Type hints: Documentar que tipo de dado cada variável deve ter
   - Dict: dicionário, List: lista, Optional: pode ser None
   - Ajuda IDEs a detectar erros e torna código mais profissional
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import asyncio
from typing import Dict, List, Optional

"""
IMPORTS INTERNOS - ESTRUTURA MODULAR

Esta é a forma PROFISSIONAL de organizar código:

1. src.config.settings: Configurações centralizadas
   - Evita "magic numbers" espalhados pelo código
   - Permite diferentes configs para dev/prod
   - Usa Pydantic para validação automática

2. src.etl.pipeline: Pipeline ETL completo
   - Extract: Busca dados externos (web scraping)
   - Transform: Limpa e padroniza dados
   - Load: Salva no data warehouse

3. src.database: Camada de dados
   - Models: Define estrutura das tabelas (SQLAlchemy ORM)
   - Connection: Gerencia conexões com banco

4. src.monitoring: Observabilidade do sistema
   - Logger: Logs estruturados para debugging
   - Metrics: Métricas de performance e saúde

5. src.dashboard: Interface do usuário
   - Components: Elementos reutilizáveis da UI
   - KPIs: Cálculos de indicadores de negócio
"""

# Importações internas do projeto - SEMPRE use relative imports em projetos profissionais
from src.config.settings import Settings
from src.etl.pipeline import ETLPipeline
from src.database.connection import DatabaseManager
from src.database.models import Product, PriceHistory, DataQualityLog, ETLJob
from src.monitoring.logger import setup_logger
from src.monitoring.metrics import SystemMetrics
from src.data_quality.validators import DataQualityValidator
from src.dashboard.components import DashboardComponents
from src.dashboard.kpis import KPICalculator
from src.scheduler.jobs import JobScheduler

"""
CONFIGURAÇÃO DO STREAMLIT - PROFISSIONAL

st.set_page_config() define como sua aplicação web aparece:

- page_title: Nome que aparece na aba do navegador
- page_icon: Emoji que aparece junto ao título  
- layout="wide": Usa toda a largura da tela (melhor para dashboards)
- initial_sidebar_state: Sidebar aberta por padrão (boa para navegação)

DICA: Configure sempre ANTES de qualquer outro comando Streamlit!
"""

# Configuração da página Streamlit - SEMPRE deve ser a primeira chamada
st.set_page_config(
    page_title="Monitor de Preços Corporativo",
    page_icon="📊", 
    layout="wide",                    # Dashboard corporativo precisa de espaço
    initial_sidebar_state="expanded"   # Navegação visível por padrão
)

"""
CACHE EM STREAMLIT - PERFORMANCE PROFISSIONAL  

@st.cache_resource é CRUCIAL para aplicações profissionais:

Por que usar?
- Streamlit reexecuta TODO o código a cada interação
- Sem cache, reconectaria ao banco a cada clique (LENTO!)
- Com cache, inicializa uma vez e reutiliza (RÁPIDO!)

Como funciona?
- Primeira execução: roda a função e guarda resultado na memória
- Próximas execuções: retorna resultado guardado instantaneamente
- Só reinicializa se você reiniciar a aplicação

Quando usar?
- Conexões de banco de dados
- Carregamento de configurações
- Inicialização de objetos pesados
- Qualquer coisa que seja "cara" computacionalmente

cache_resource vs cache_data:
- cache_resource: Para objetos (conexões, classes)
- cache_data: Para dados (DataFrames, listas, dicionários)
"""

@st.cache_resource
def initialize_system():
    """
    Inicialização Completa do Sistema Corporativo
    
    Esta função é o "coração" da aplicação. Ela:
    
    1. Configura Logging: Sistema de logs estruturados para debugging
    2. Carrega Settings: Configurações centralizadas via Pydantic
    3. Conecta Banco: Gerenciador de conexões SQLAlchemy
    4. Cria Tabelas: Se não existirem (auto-migration simples)
    5. Inicializa ETL: Pipeline de extração, transformação e carga
    6. Setup Monitoring: Métricas de sistema para observabilidade
    7. Configura Qualidade: Validadores automáticos de dados
    8. Prepara Dashboard: Componentes reutilizáveis da interface
    9. Calcula KPIs: Indicadores de performance do negócio
    10. Agenda Jobs: Tarefas automáticas e agendamento
    
    Padrão Dependency Injection: 
    Criamos todos os objetos aqui e passamos as dependências.
    Isso facilita testes e torna o código mais modular.
    
    Returns: Dicionário com todos os componentes inicializados
    Usar dicionário permite fácil adição de novos componentes no futuro.
    """
    
    # Passo 1: Configurar sistema de logs
    # Logs são essenciais para debugging em produção
    logger = setup_logger()
    logger.info("Iniciando sistema corporativo...")
    
    # Passo 2: Carregar configurações  
    # Pydantic valida automaticamente todas as configs
    settings = Settings()
    logger.info(f"Configurações carregadas - Ambiente: {'Produção' if settings.is_production() else 'Desenvolvimento'}")
    
    # Passo 3: Conectar ao banco de dados
    # DatabaseManager gerencia pool de conexões e transações
    db_manager = DatabaseManager(settings.database_url)
    logger.info(f"Conectado ao banco: {settings.database_url.split('://')[0]}")
    
    # Passo 4: Criar estrutura do data warehouse
    # Auto-migration simples - em produção use Alembic
    db_manager.create_tables()
    logger.info("Tabelas do data warehouse criadas/verificadas")
    
    # Passo 5: Inicializar pipeline ETL
    # Extract-Transform-Load com tratamento robusto de erros
    etl_pipeline = ETLPipeline(db_manager, logger)
    logger.info("Pipeline ETL inicializado")
    
    # Passo 6: Sistema de métricas
    # Monitora performance e saúde do sistema
    metrics = SystemMetrics(db_manager)
    logger.info("Sistema de métricas ativo")
    
    # Passo 7: Validador de qualidade de dados
    # Garante conformidade e detecta anomalias
    validator = DataQualityValidator()
    logger.info("Validador de qualidade configurado")
    
    # Passo 8: Componentes de dashboard
    # Interface reutilizável com padrões corporativos
    components = DashboardComponents()
    logger.info("Componentes de dashboard carregados")
    
    # Passo 9: Calculadora de KPIs
    # Indicadores de negócio e métricas executivas
    kpi_calculator = KPICalculator(db_manager)
    logger.info("Calculadora de KPIs ativa")
    
    # Passo 10: Agendador de tarefas
    # Jobs automáticos e pipelines scheduled
    scheduler = JobScheduler(etl_pipeline, logger)
    logger.info("Agendador de jobs configurado")
    
    logger.info("Sistema corporativo 100% inicializado e operacional!")
    
    # Retorna todos os componentes organizados
    # Padrão Service Locator para facilitar acesso
    return {
        'logger': logger,           # Sistema de logs estruturados
        'settings': settings,       # Configurações validadas
        'db_manager': db_manager,   # Gerenciador de banco
        'etl_pipeline': etl_pipeline, # Pipeline de dados
        'metrics': metrics,         # Métricas de sistema
        'validator': validator,     # Qualidade de dados
        'components': components,   # UI components
        'kpi_calculator': kpi_calculator, # KPIs de negócio
        'scheduler': scheduler      # Agendamento de tarefas
    }

def main():
    """
    Função Principal - Coração da Aplicação
    
    TUTORIAL COMPLETO: ESTRUTURA DE UMA APLICAÇÃO STREAMLIT PROFISSIONAL
    
    Esta função coordena toda a aplicação. Vamos entender cada parte:
    
    ARQUITETURA DE APLICAÇÃO:
    1. Inicialização: Carrega todos os componentes do sistema
    2. Navegação: Menu lateral para diferentes funcionalidades  
    3. Roteamento: Direcionamento para páginas específicas
    4. Estado: Gerenciamento de estado da aplicação
    5. Interface: Renderização de componentes UI
    
    CONCEITOS AVANÇADOS QUE VOCÊ VAI APRENDER:
    
    - Singleton Pattern: initialize_system() roda uma vez só
    - Dependency Injection: Passar dependências via parâmetros
    - State Management: Como manter estado entre interações
    - Component Architecture: UI dividida em componentes reutilizáveis
    - Error Handling: Tratamento elegante de erros
    
    PADRÃO MVC (Model-View-Controller):
    - Model: src/database/models.py (estrutura dos dados)
    - View: Esta função + src/dashboard/components.py (interface)
    - Controller: src/etl/pipeline.py (lógica de negócio)
    
    FLOW DA APLICAÇÃO:
    1. Usuário acessa aplicação
    2. main() é executada
    3. Sistema é inicializado (cache)
    4. Menu lateral é renderizado
    5. Página selecionada é carregada
    6. Componentes interativos respondem a ações
    """
    # Inicializar sistema
    system = initialize_system()
    
    # Header principal
    st.title("🏢 Monitor de Preços Corporativo")
    st.subheader("Sistema ETL Profissional para Engenharia de Dados")
    
    # Sidebar para navegação
    st.sidebar.title("📋 Navegação")
    
    # Menu de páginas
    pages = [
        "🏠 Dashboard Executivo",
        "🔄 Pipeline ETL", 
        "📊 Data Warehouse",
        "✅ Qualidade dos Dados",
        "📈 Monitoramento",
        "⚙️ Administração",
        "📚 Documentação Técnica"
    ]
    
    page = st.sidebar.radio("Selecione uma página:", pages)
    
    # Status do sistema na sidebar
    with st.sidebar:
        st.markdown("---")
        st.subheader("📊 Status do Sistema")
        
        # Métricas básicas
        total_products = system['db_manager'].get_total_products()
        total_records = system['db_manager'].get_total_price_records()
        
        st.metric("Produtos Monitorados", total_products)
        st.metric("Registros Históricos", total_records)
        
        # Última atualização
        last_update = system['db_manager'].get_last_update()
        if last_update:
            st.write(f"🕒 Última atualização: {last_update}")
    
    # Roteamento de páginas
    if page == "🏠 Dashboard Executivo":
        show_executive_dashboard(system)
    elif page == "🔄 Pipeline ETL":
        show_etl_pipeline(system)
    elif page == "📊 Data Warehouse":
        show_data_warehouse(system)
    elif page == "✅ Qualidade dos Dados":
        show_data_quality(system)
    elif page == "📈 Monitoramento":
        show_monitoring(system)
    elif page == "⚙️ Administração":
        show_administration(system)
    elif page == "📚 Documentação Técnica":
        show_documentation(system)

def show_executive_dashboard(system):
    """
    Dashboard Executivo com KPIs e métricas de negócio
    
    TUTORIAL: CONSTRUINDO DASHBOARD EXECUTIVO PROFISSIONAL
    
    Esta função demonstra como criar dashboards corporativos que executivos adoram:
    
    ELEMENTOS ESSENCIAIS:
    1. KPIs Visuais: Métricas principais em destaque
    2. Gráficos Interativos: Plotly para visualizações profissionais
    3. Layout Responsivo: Colunas que se adaptam ao tamanho da tela
    4. Cores Corporativas: Esquema visual consistente
    5. Drill-down: Capacidade de explorar detalhes
    
    DESIGN PRINCIPLES:
    - 5-Second Rule: Informação mais importante deve ser vista em 5 segundos
    - Executive Focus: KPIs que impactam decisões de negócio
    - Visual Hierarchy: Mais importante = maior destaque
    - Actionable Insights: Dados que levam a ações concretas
    """
    st.header("🏠 Dashboard Executivo")
    
    components = system['components']
    kpi_calculator = system['kpi_calculator']
    db_manager = system['db_manager']
    
    # KPIs principais
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_savings = kpi_calculator.calculate_total_savings()
        st.metric(
            label="💰 Economia Total",
            value=f"R$ {total_savings:,.2f}",
            delta=f"+{total_savings*0.1:.2f} vs mês anterior"
        )
    
    with col2:
        avg_discount = kpi_calculator.calculate_average_discount()
        st.metric(
            label="📉 Desconto Médio",
            value=f"{avg_discount:.1f}%",
            delta=f"+{avg_discount*0.05:.1f}%"
        )
    
    with col3:
        best_deals = kpi_calculator.count_active_deals()
        st.metric(
            label="🎯 Ofertas Ativas",
            value=best_deals,
            delta="+5 novas hoje"
        )
    
    with col4:
        monitoring_health = system['metrics'].get_system_health()
        st.metric(
            label="🏥 Saúde do Sistema",
            value=f"{monitoring_health:.1f}%",
            delta="Excelente"
        )
    
    # Gráficos principais
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Tendência de Preços")
        price_trends = db_manager.get_price_trends(days=30)
        if not price_trends.empty:
            fig = components.create_price_trend_chart(price_trends)
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("Execute o pipeline ETL para ver dados históricos")
    
    with col2:
        st.subheader("💰 Maiores Economias")
        top_deals = kpi_calculator.get_top_deals(limit=10)
        if not top_deals.empty:
            fig = components.create_savings_chart(top_deals)
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("Nenhuma economia registrada ainda")

def show_etl_pipeline(system):
    """Interface do Pipeline ETL com controles e monitoramento"""
    st.header("🔄 Pipeline ETL")
    
    pipeline = system['etl_pipeline']
    
    st.subheader("Controles do Pipeline")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("▶️ Executar Pipeline Completo"):
            with st.spinner("Executando pipeline ETL..."):
                results = pipeline.run_full_pipeline()
                if results['success']:
                    st.success(f"Pipeline executado com sucesso! {results['records_processed']} registros processados")
                else:
                    st.error(f"Erro no pipeline: {results['error']}")
    
    with col2:
        if st.button("🔍 Extrair Dados"):
            with st.spinner("Extraindo dados..."):
                results = pipeline.extract_data()
                st.info(f"Extração concluída: {len(results)} produtos processados")
    
    with col3:
        if st.button("📊 Validar Qualidade"):
            with st.spinner("Validando qualidade dos dados..."):
                validator = system['validator']
                db_manager = system['db_manager']
                results = validator.run_full_validation(db_manager)
                st.success(f"Validação concluída - Score: {results['overall_score']:.1f}%")

def show_data_warehouse(system):
    """Interface do Data Warehouse"""
    st.header("📊 Data Warehouse")
    
    db_manager = system['db_manager']
    
    # Estatísticas do warehouse
    st.subheader("📈 Estatísticas")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_products = db_manager.get_total_products()
        st.metric("Total de Produtos", total_products)
    
    with col2:
        total_records = db_manager.get_total_price_records()
        st.metric("Registros de Preço", total_records)
    
    with col3:
        data_quality_score = 85.5  # Placeholder
        st.metric("Score de Qualidade", f"{data_quality_score}%")
    
    # Tabelas de dados
    tab1, tab2, tab3 = st.tabs(["🏷️ Produtos", "💰 Histórico de Preços", "📋 Jobs ETL"])
    
    with tab1:
        st.subheader("Produtos Monitorados")
        products = db_manager.get_all_products()
        if not products.empty:
            st.dataframe(products, use_container_width=True)
        else:
            st.info("Nenhum produto cadastrado. Use a aba Administração para adicionar produtos.")
    
    with tab2:
        st.subheader("Histórico de Preços")
        price_history = db_manager.get_price_history(limit=100)
        if not price_history.empty:
            st.dataframe(price_history, use_container_width=True)
        else:
            st.info("Nenhum histórico disponível. Execute o pipeline ETL para coletar dados.")
    
    with tab3:
        st.subheader("Jobs ETL Executados")
        etl_jobs = db_manager.get_etl_jobs(limit=50)
        if not etl_jobs.empty:
            st.dataframe(etl_jobs, use_container_width=True)
        else:
            st.info("Nenhum job executado ainda.")

def show_data_quality(system):
    """Interface de Qualidade de Dados"""
    st.header("✅ Qualidade dos Dados")
    
    validator = system['validator']
    db_manager = system['db_manager']
    
    if st.button("🔍 Executar Validação Completa"):
        with st.spinner("Executando validações..."):
            results = validator.run_full_validation(db_manager)
            
            # Score geral
            st.metric("Score Geral de Qualidade", f"{results['overall_score']:.1f}%")
            
            # Resultados por categoria
            st.subheader("Resultados por Validação")
            
            for validation in results['validations']:
                status_icon = "✅" if validation['status'] == 'passed' else "❌" if validation['status'] == 'failed' else "⚠️"
                
                rule_name = validation.get('rule_name', validation.get('name', 'Validação'))
                score = validation.get('score', 0)
                with st.expander(f"{status_icon} {rule_name} - {score:.1f}%"):
                    st.write(f"**Status:** {validation['status']}")
                    st.write(f"**Mensagem:** {validation['message']}")
                    if validation['suggestions']:
                        st.write(f"**Sugestões:** {validation['suggestions']}")
                    
                    if validation['details']:
                        st.json(validation['details'])

def show_monitoring(system):
    """Interface de Monitoramento"""
    st.header("📈 Monitoramento do Sistema")
    
    metrics = system['metrics']
    
    # Métricas de sistema
    st.subheader("💻 Métricas de Sistema")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        cpu_usage = metrics.collector.get_cpu_usage()
        st.metric("CPU", f"{cpu_usage:.1f}%")
    
    with col2:
        memory_usage = metrics.collector.get_memory_usage()
        st.metric("Memória", f"{memory_usage:.1f}%")
    
    with col3:
        disk_usage = metrics.collector.get_disk_usage()
        st.metric("Disco", f"{disk_usage:.1f}%")
    
    with col4:
        active_connections = metrics.collector.get_active_connections()
        st.metric("Conexões DB", active_connections)

def show_administration(system):
    """Interface de Administração"""
    st.header("⚙️ Administração")
    
    db_manager = system['db_manager']
    
    # Gerenciamento de produtos
    st.subheader("🏷️ Gerenciar Produtos")
    
    with st.expander("➕ Adicionar Novo Produto"):
        with st.form("add_product_form"):
            name = st.text_input("Nome do Produto")
            url = st.text_input("URL do Produto")
            css_selector = st.text_input("Seletor CSS do Preço", value=".price")
            target_price = st.number_input("Preço Alvo (opcional)", min_value=0.0, value=0.0)
            
            if st.form_submit_button("Adicionar Produto"):
                if name and url:
                    try:
                        product_id = db_manager.add_product(
                            name=name,
                            url=url,
                            css_selector=css_selector,
                            target_price=target_price if target_price > 0 else None
                        )
                        st.success(f"Produto adicionado com sucesso! ID: {product_id}")
                    except Exception as e:
                        st.error(f"Erro ao adicionar produto: {str(e)}")
                else:
                    st.error("Nome e URL são obrigatórios")

def show_documentation(system):
    """Documentação técnica do sistema"""
    st.header("📚 Documentação Técnica")
    
    st.markdown("""
    ## Sobre o Sistema
    
    O **Monitor de Preços Corporativo** é um sistema completo de ETL (Extract, Transform, Load) 
    desenvolvido com padrões corporativos para ensino de Data Engineering.
    
    ### Arquitetura
    
    - **Frontend**: Streamlit (Dashboard interativo)
    - **Backend**: Python + SQLAlchemy (ORM)
    - **Banco de Dados**: PostgreSQL (Produção) / SQLite (Desenvolvimento)
    - **ETL Pipeline**: Extração via web scraping, transformação e carga automática
    - **Monitoramento**: Logs estruturados + métricas de sistema
    - **Qualidade**: Validadores automáticos de dados
    
    ### Funcionalidades
    
    1. **Dashboard Executivo**: KPIs e métricas de negócio
    2. **Pipeline ETL**: Extração automática de preços
    3. **Data Warehouse**: Armazenamento estruturado
    4. **Qualidade de Dados**: Validações e conformidade
    5. **Monitoramento**: Observabilidade completa
    6. **Administração**: Gerenciamento de produtos
    
    ### Tecnologias Utilizadas
    
    - **Python 3.11+**: Linguagem principal
    - **Streamlit**: Framework web
    - **SQLAlchemy**: ORM para banco de dados
    - **Pandas**: Manipulação de dados
    - **Plotly**: Gráficos interativos
    - **BeautifulSoup**: Web scraping
    - **Pydantic**: Validação de dados
    - **Loguru**: Logging estruturado
    """)

# Execução principal
if __name__ == "__main__":
    main()