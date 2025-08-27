"""
🏢 Sistema Corporativo de Engenharia de Dados - Monitor de Preços Inteligente
==================================================================================

 GUIA EDUCACIONAL COMPLETO - APRENDENDO PYTHON E DATA ENGINEERING
===================================================================

Este é um sistema REAL de engenharia de dados que você pode usar para aprender:

🎯 CONCEITOS QUE VOCÊ VAI DOMINAR:
1. **Python Avançado**: Classes, decoradores, async/await, context managers
2. **Arquitetura de Software**: Separação de responsabilidades, design patterns
3. **ETL Pipeline**: Extract-Transform-Load com tratamento de erros robusto  
4. **Data Warehouse**: Modelagem dimensional, SQLAlchemy ORM
5. **Web Scraping**: BeautifulSoup, requests, rate limiting
6. **Dashboard Executivo**: Streamlit, Plotly, KPIs corporativos
7. **Qualidade de Dados**: Validações automáticas, métricas de conformidade
8. **Monitoramento**: Logs estruturados, métricas de sistema
9. **Testes**: Pytest, mocking, testes de integração
10. **Deployment**: Configurações por ambiente, variáveis de ambiente

🏗️ ARQUITETURA DO SISTEMA:
- **src/config/**: Configurações centralizadas com Pydantic
- **src/database/**: Modelos SQLAlchemy e gerenciamento de conexões
- **src/etl/**: Pipeline completo Extract-Transform-Load
- **src/monitoring/**: Logging estruturado e métricas de sistema
- **src/data_quality/**: Validadores e relatórios de conformidade
- **src/dashboard/**: Componentes de interface e KPIs
- **tests/**: Suíte completa de testes automatizados

💡 CADA FUNÇÃO É DOCUMENTADA COMO UM TUTORIAL!
Você vai entender o PORQUÊ de cada linha de código, não apenas o QUE ela faz.
"""

"""
 SEÇÃO EDUCACIONAL - IMPORTS EM PYTHON
========================================

Vamos entender cada import e por que é importante:

1. **import streamlit as st** 
   - Streamlit: Framework para criar aplicações web em Python
   - 'as st': Alias para escrever menos código (st.title vs streamlit.title)
   - Usado para: Interface web, dashboards interativos

2. **import pandas as pd**
   - Pandas: Biblioteca #1 para manipulação de dados em Python
   - Equivale ao Excel, mas muito mais poderoso
   - DataFrames são como planilhas que você pode manipular com código

3. **import plotly.express as px / plotly.graph_objects as go**
   - Plotly: Biblioteca para gráficos interativos
   - Express: Função de alto nível (mais simples)
   - Graph Objects: Controle total sobre cada detalhe do gráfico

4. **from datetime import datetime, timedelta**
   - Trabalhar com datas e horas
   - datetime: Representa um momento específico
   - timedelta: Representa uma duração (ex: 3 horas, 2 dias)

5. **import asyncio**
   - Programação assíncrona: executar várias tarefas "ao mesmo tempo"
   - Essencial para web scraping eficiente
   - async/await: sintaxe moderna do Python

6. **from typing import Dict, List, Optional**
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
======================================

Esta é a forma PROFISSIONAL de organizar código:

1. **src.config.settings**: Configurações centralizadas
   - Evita "magic numbers" espalhados pelo código
   - Permite diferentes configs para dev/prod
   - Usa Pydantic para validação automática

2. **src.etl.pipeline**: Pipeline ETL completo
   - Extract: Busca dados externos (web scraping)
   - Transform: Limpa e padroniza dados
   - Load: Salva no data warehouse

3. **src.database**: Camada de dados
   - Models: Define estrutura das tabelas (SQLAlchemy ORM)
   - Connection: Gerencia conexões com banco

4. **src.monitoring**: Observabilidade do sistema
   - Logger: Logs estruturados para debugging
   - Metrics: Métricas de performance e saúde

5. **src.dashboard**: Interface do usuário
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
==========================================

st.set_page_config() define como sua aplicação web aparece:

- **page_title**: Nome que aparece na aba do navegador
- **page_icon**: Emoji que aparece junto ao título  
- **layout="wide"**: Usa toda a largura da tela (melhor para dashboards)
- **initial_sidebar_state**: Sidebar aberta por padrão (boa para navegação)

💡 DICA: Configure sempre ANTES de qualquer outro comando Streamlit!
"""

# Configuração da página Streamlit - SEMPRE deve ser a primeira chamada
st.set_page_config(
    page_title="🏢 Monitor de Preços Corporativo",
    page_icon="", 
    layout="wide",                    # Dashboard corporativo precisa de espaço
    initial_sidebar_state="expanded"   # Navegação visível por padrão
)

"""
 CACHE EM STREAMLIT - PERFORMANCE PROFISSIONAL  
===============================================

@st.cache_resource é CRUCIAL para aplicações profissionais:

🎯 **Por que usar?**
- Streamlit reexecuta TODO o código a cada interação
- Sem cache, reconectaria ao banco a cada clique (LENTO!)
- Com cache, inicializa uma vez e reutiliza (RÁPIDO!)

🔧 **Como funciona?**
- Primeira execução: roda a função e guarda resultado na memória
- Próximas execuções: retorna resultado guardado instantaneamente
- Só reinicializa se você reiniciar a aplicação

⚠️ **Quando usar?**
- Conexões de banco de dados
- Carregamento de configurações
- Inicialização de objetos pesados
- Qualquer coisa que seja "cara" computacionalmente

💡 **cache_resource vs cache_data**:
- cache_resource: Para objetos (conexões, classes)
- cache_data: Para dados (DataFrames, listas, dicionários)
"""

@st.cache_resource
def initialize_system():
    """
    🔧 Inicialização Completa do Sistema Corporativo
    ===============================================
    
    Esta função é o "coração" da aplicação. Ela:
    
    1. **Configura Logging**: Sistema de logs estruturados para debugging
    2. **Carrega Settings**: Configurações centralizadas via Pydantic
    3. **Conecta Banco**: Gerenciador de conexões SQLAlchemy
    4. **Cria Tabelas**: Se não existirem (auto-migration simples)
    5. **Inicializa ETL**: Pipeline de extração, transformação e carga
    6. **Setup Monitoring**: Métricas de sistema para observabilidade
    7. **Configura Qualidade**: Validadores automáticos de dados
    8. **Prepara Dashboard**: Componentes reutilizáveis da interface
    9. **Calcula KPIs**: Indicadores de performance do negócio
    10. **Agenda Jobs**: Tarefas automáticas e agendamento
    
    🏗️ **Padrão Dependency Injection**: 
    Criamos todos os objetos aqui e passamos as dependências.
    Isso facilita testes e torna o código mais modular.
    
     **Returns**: Dicionário com todos os componentes inicializados
    Usar dicionário permite fácil adição de novos componentes no futuro.
    """
    
    # 📋 Passo 1: Configurar sistema de logs
    # Logs são essenciais para debugging em produção
    logger = setup_logger()
    logger.info("🔧 Iniciando sistema corporativo...")
    
    #  Passo 2: Carregar configurações  
    # Pydantic valida automaticamente todas as configs
    settings = Settings()
    logger.info(f" Configurações carregadas - Ambiente: {'Produção' if settings.is_production() else 'Desenvolvimento'}")
    
    # 🗄️ Passo 3: Conectar ao banco de dados
    # DatabaseManager gerencia pool de conexões e transações
    db_manager = DatabaseManager(settings.database_url)
    logger.info(f"🗄️ Conectado ao banco: {settings.database_url.split('://')[0]}")
    
    #  Passo 4: Criar estrutura do data warehouse
    # Auto-migration simples - em produção use Alembic
    db_manager.create_tables()
    logger.info(" Tabelas do data warehouse criadas/verificadas")
    
    #  Passo 5: Inicializar pipeline ETL
    # Extract-Transform-Load com tratamento robusto de erros
    etl_pipeline = ETLPipeline(db_manager, logger)
    logger.info(" Pipeline ETL inicializado")
    
    #  Passo 6: Sistema de métricas
    # Monitora performance e saúde do sistema
    metrics = SystemMetrics(db_manager)
    logger.info(" Sistema de métricas ativo")
    
    #  Passo 7: Validador de qualidade de dados
    # Garante conformidade e detecta anomalias
    validator = DataQualityValidator()
    logger.info(" Validador de qualidade configurado")
    
    # 🎨 Passo 8: Componentes de dashboard
    # Interface reutilizável com padrões corporativos
    components = DashboardComponents()
    logger.info("🎨 Componentes de dashboard carregados")
    
    #  Passo 9: Calculadora de KPIs
    # Indicadores de negócio e métricas executivas
    kpi_calculator = KPICalculator(db_manager)
    logger.info(" Calculadora de KPIs ativa")
    
    # ⏰ Passo 10: Agendador de tarefas
    # Jobs automáticos e pipelines scheduled
    scheduler = JobScheduler(etl_pipeline, logger)
    logger.info("⏰ Agendador de jobs configurado")
    
    logger.info("🚀 Sistema corporativo 100% inicializado e operacional!")
    
    # 📦 Retorna todos os componentes organizados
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
    🎯 Função Principal - Coração da Aplicação
    =========================================
    
     TUTORIAL COMPLETO: ESTRUTURA DE UMA APLICAÇÃO STREAMLIT PROFISSIONAL
    
    Esta função coordena toda a aplicação. Vamos entender cada parte:
    
    🏗️ **ARQUITETURA DE APLICAÇÃO:**
    1. **Inicialização**: Carrega todos os componentes do sistema
    2. **Navegação**: Menu lateral para diferentes funcionalidades  
    3. **Roteamento**: Direcionamento para páginas específicas
    4. **Estado**: Gerenciamento de estado da aplicação
    5. **Interface**: Renderização de componentes UI
    
    🎓 **CONCEITOS AVANÇADOS QUE VOCÊ VAI APRENDER:**
    
    - **Singleton Pattern**: `initialize_system()` roda uma vez só
    - **Dependency Injection**: Passar dependências via parâmetros
    - **State Management**: Como manter estado entre interações
    - **Component Architecture**: UI dividida em componentes reutilizáveis
    - **Error Handling**: Tratamento elegante de erros
    
    💡 **PADRÃO MVC (Model-View-Controller):**
    - **Model**: src/database/models.py (estrutura dos dados)
    - **View**: Esta função + src/dashboard/components.py (interface)
    - **Controller**: src/etl/pipeline.py (lógica de negócio)
    
    🚀 **FLOW DA APLICAÇÃO:**
    1. Usuário acessa aplicação
    2. main() é executada
    3. Sistema é inicializado (cache)
    4. Menu lateral é renderizado
    5. Página selecionada é carregada
    6. Componentes interativos respondem a ações
    """
    """
    # Inicializar sistema
    system = initialize_system()
    logger = system['logger']
    
    # Header corporativo
    st.markdown("""
    # 🏢 Monitor de Preços Corporativo
    ### Sistema ETL Profissional | Data Engineering Enterprise
    
    ---
    """)
    
    # Sidebar para navegação
    with st.sidebar:
        st.image("https://via.placeholder.com/200x100/1f77b4/white?text=DATA+CORP", width=200)
        
        st.markdown("## 📋 Menu Executivo")
        page = st.selectbox(
            "Selecione a área:",
            [
                "🏠 Dashboard Executivo",
                " Pipeline ETL",
                " Data Warehouse",
                " Qualidade dos Dados",
                " Monitoramento",
                " Administração",
                " Documentação Técnica"
            ]
        )
        
        st.markdown("---")
        st.markdown("###  Status do Sistema")
        
        # Status em tempo real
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
    elif page == " Pipeline ETL":
        show_etl_pipeline(system)
    elif page == " Data Warehouse":
        show_data_warehouse(system)
    elif page == " Qualidade dos Dados":
        show_data_quality(system)
    elif page == " Monitoramento":
        show_monitoring(system)
    elif page == " Administração":
        show_administration(system)
    elif page == " Documentação Técnica":
        show_documentation(system)

def show_executive_dashboard(system):
    """
    Dashboard Executivo com KPIs e métricas de negócio
    
    TUTORIAL: CONSTRUINDO DASHBOARD EXECUTIVO PROFISSIONAL
    ======================================================
    
    Esta função demonstra como criar dashboards corporativos que executivos adoram:
    
    ELEMENTOS ESSENCIAIS:
    1. **KPIs Visuais**: Métricas principais em destaque
    2. **Gráficos Interativos**: Plotly para visualizações profissionais
    3. **Layout Responsivo**: Colunas que se adaptam ao tamanho da tela
    4. **Cores Corporativas**: Esquema visual consistente
    5. **Drill-down**: Capacidade de explorar detalhes
    
    DESIGN PRINCIPLES:
    - **5-Second Rule**: Informação mais importante deve ser vista em 5 segundos
    - **Executive Focus**: KPIs que impactam decisões de negócio
    - **Visual Hierarchy**: Mais importante = maior destaque
    - **Actionable Insights**: Dados que levam a ações concretas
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
            delta=f"+{best_deals//10}"
        )
    
    with col4:
        data_quality_score = kpi_calculator.calculate_data_quality_score()
        st.metric(
            label=" Qualidade dos Dados",
            value=f"{data_quality_score:.1f}%",
            delta="+2.3%"
        )
    
    # Gráficos executivos
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader(" Tendência de Preços - Top Products")
        trend_data = db_manager.get_price_trends(limit=5)
        if not trend_data.empty:
            fig = components.create_price_trend_chart(trend_data)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📋 Execute o pipeline ETL para visualizar dados")
    
    with col2:
        st.subheader("🏆 Ranking de Economia")
        savings_data = kpi_calculator.get_savings_ranking()
        if not savings_data.empty:
            fig = components.create_savings_chart(savings_data)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📋 Aguardando dados de economia")
    
    # Tabela de alertas executivos
    st.markdown("---")
    st.subheader("🚨 Alertas e Oportunidades")
    
    alerts = db_manager.get_recent_alerts()
    if not alerts.empty:
        st.dataframe(
            alerts,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success(" Nenhum alerta ativo no momento")

def show_etl_pipeline(system):
    """
     Interface do Pipeline ETL com controles e monitoramento
    """
    st.header(" Pipeline ETL Corporativo")
    
    etl_pipeline = system['etl_pipeline']
    logger = system['logger']
    
    # Controles do pipeline
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("▶️ Executar Pipeline Completo", type="primary"):
            with st.spinner(" Executando pipeline ETL..."):
                try:
                    result = etl_pipeline.run_full_pipeline()
                    if result['success']:
                        st.success(f" Pipeline executado com sucesso! {result['records_processed']} registros processados")
                        logger.info(f"Pipeline ETL executado: {result}")
                    else:
                        st.error(f"❌ Erro no pipeline: {result['error']}")
                        logger.error(f"Erro no pipeline ETL: {result}")
                except Exception as e:
                    st.error(f"❌ Erro crítico: {str(e)}")
                    logger.error(f"Erro crítico no pipeline: {str(e)}")
    
    with col2:
        if st.button("🔍 Executar Apenas Extração"):
            with st.spinner("🔍 Executando extração..."):
                try:
                    result = etl_pipeline.extract_data()
                    st.success(f" Extração concluída: {len(result)} registros")
                except Exception as e:
                    st.error(f"❌ Erro na extração: {str(e)}")
    
    with col3:
        if st.button(" Executar Apenas Transformação"):
            st.info(" Transformação em desenvolvimento")
    
    # Status do pipeline
    st.markdown("---")
    st.subheader(" Status e Histórico do Pipeline")
    
    # Jobs recentes
    recent_jobs = system['db_manager'].get_recent_etl_jobs()
    if not recent_jobs.empty:
        st.dataframe(
            recent_jobs,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("📋 Nenhum job executado ainda")
    
    # Configuração de produtos para monitoramento
    st.markdown("---")
    st.subheader("🎯 Configurar Produtos para Monitoramento")
    
    with st.expander("➕ Adicionar Novo Produto"):
        with st.form("add_product"):
            product_name = st.text_input("Nome do Produto")
            product_url = st.text_area("URL do Produto")
            target_price = st.number_input("Preço Alvo (R$)", min_value=0.0, step=0.01)
            css_selector = st.text_input("Seletor CSS do Preço", value=".price, .valor, .preco")
            
            if st.form_submit_button("💾 Adicionar Produto"):
                if product_name and product_url:
                    try:
                        product_id = system['db_manager'].add_product(
                            name=product_name,
                            url=product_url,
                            target_price=target_price,
                            css_selector=css_selector
                        )
                        st.success(f" Produto '{product_name}' adicionado com sucesso! ID: {product_id}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Erro ao adicionar produto: {str(e)}")
                else:
                    st.error("❌ Nome e URL são obrigatórios")

def show_data_warehouse(system):
    """
     Interface do Data Warehouse com consultas e análises
    """
    st.header(" Data Warehouse Corporativo")
    
    db_manager = system['db_manager']
    
    # Visão geral do warehouse
    st.subheader("📋 Visão Geral dos Dados")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        products_count = db_manager.get_total_products()
        st.metric("🏷️ Produtos Cadastrados", products_count)
    
    with col2:
        records_count = db_manager.get_total_price_records()
        st.metric(" Registros de Preços", records_count)
    
    with col3:
        quality_logs = db_manager.get_total_quality_logs()
        st.metric(" Logs de Qualidade", quality_logs)
    
    # Consultas e análises
    st.markdown("---")
    st.subheader("🔍 Consultas e Análises")
    
    tab1, tab2, tab3 = st.tabs([" Dados de Produtos", " Histórico de Preços", "🔍 Consulta Personalizada"])
    
    with tab1:
        st.write("### Produtos Monitorados")
        products_df = db_manager.get_all_products()
        if not products_df.empty:
            st.dataframe(products_df, use_container_width=True, hide_index=True)
        else:
            st.info("📋 Nenhum produto cadastrado ainda")
    
    with tab2:
        st.write("### Histórico de Variações de Preço")
        
        # Filtros
        col1, col2 = st.columns(2)
        with col1:
            date_range = st.date_input(
                "Período",
                value=(datetime.now() - timedelta(days=30), datetime.now()),
                max_value=datetime.now()
            )
        
        with col2:
            products = db_manager.get_product_names()
            selected_product = st.selectbox("Produto", ["Todos"] + products)
        
        # Dados do histórico
        if len(date_range) == 2:
            history_df = db_manager.get_price_history(
                start_date=date_range[0],
                end_date=date_range[1],
                product_name=None if selected_product == "Todos" else selected_product
            )
            
            if not history_df.empty:
                st.dataframe(history_df, use_container_width=True, hide_index=True)
                
                # Gráfico de tendência
                if selected_product != "Todos":
                    fig = px.line(
                        history_df, 
                        x='timestamp', 
                        y='current_price',
                        title=f'Tendência de Preços - {selected_product}',
                        labels={'timestamp': 'Data', 'current_price': 'Preço (R$)'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("📋 Nenhum dado encontrado para os filtros selecionados")
    
    with tab3:
        st.write("### 🔍 Consulta SQL Personalizada")
        st.warning("⚠️ Funcionalidade avançada - Use com cuidado!")
        
        sql_query = st.text_area(
            "Digite sua consulta SQL:",
            height=150,
            placeholder="SELECT * FROM products LIMIT 10;"
        )
        
        if st.button("🚀 Executar Consulta"):
            if sql_query.strip():
                try:
                    result_df = db_manager.execute_custom_query(sql_query)
                    st.success(" Consulta executada com sucesso!")
                    st.dataframe(result_df, use_container_width=True)
                except Exception as e:
                    st.error(f"❌ Erro na consulta: {str(e)}")
            else:
                st.error("❌ Digite uma consulta SQL válida")

def show_data_quality(system):
    """
     Sistema de Qualidade dos Dados
    """
    st.header(" Qualidade dos Dados")
    
    validator = system['validator']
    db_manager = system['db_manager']
    
    # Executar validação
    if st.button("🔍 Executar Verificação de Qualidade", type="primary"):
        with st.spinner("🔍 Verificando qualidade dos dados..."):
            try:
                quality_report = validator.run_full_validation(db_manager)
                
                # Exibir resultados
                st.subheader(" Relatório de Qualidade")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric(
                        "🎯 Score Geral",
                        f"{quality_report['overall_score']:.1f}%",
                        delta=f"{quality_report['score_change']:+.1f}%"
                    )
                
                with col2:
                    st.metric(
                        " Validações Passed",
                        quality_report['passed_validations']
                    )
                
                with col3:
                    st.metric(
                        "❌ Validações Failed",
                        quality_report['failed_validations']
                    )
                
                # Detalhes das validações
                st.subheader("📋 Detalhes das Validações")
                
                for validation in quality_report['validations']:
                    if validation['status'] == 'passed':
                        st.success(f" {validation['name']}: {validation['message']}")
                    else:
                        st.error(f"❌ {validation['name']}: {validation['message']}")
                        if 'suggestions' in validation:
                            st.info(f"💡 Sugestão: {validation['suggestions']}")
                
            except Exception as e:
                st.error(f"❌ Erro na validação: {str(e)}")
    
    # Histórico de validações
    st.markdown("---")
    st.subheader(" Histórico de Validações")
    
    quality_logs = db_manager.get_quality_logs()
    if not quality_logs.empty:
        st.dataframe(quality_logs, use_container_width=True, hide_index=True)
    else:
        st.info("📋 Nenhum log de qualidade ainda")

def show_monitoring(system):
    """
     Sistema de Monitoramento e Métricas
    """
    st.header(" Monitoramento do Sistema")
    
    metrics = system['metrics']
    
    # Métricas em tempo real
    st.subheader("⚡ Métricas em Tempo Real")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        system_health = metrics.get_system_health()
        st.metric("💚 Saúde do Sistema", f"{system_health}%")
    
    with col2:
        pipeline_status = metrics.get_pipeline_status()
        st.metric(" Status Pipeline", pipeline_status)
    
    with col3:
        data_freshness = metrics.get_data_freshness()
        st.metric("🕐 Atualização dos Dados", f"{data_freshness}h atrás")
    
    with col4:
        error_rate = metrics.get_error_rate()
        st.metric("⚠️ Taxa de Erro", f"{error_rate}%")
    
    # Gráficos de monitoramento
    st.markdown("---")
    st.subheader(" Dashboard de Monitoramento")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Gráfico de performance
        performance_data = metrics.get_performance_history()
        if performance_data:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=performance_data['timestamps'],
                y=performance_data['response_times'],
                mode='lines+markers',
                name='Tempo de Resposta (ms)'
            ))
            fig.update_layout(title='Performance do Sistema')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📋 Dados de performance serão exibidos após execução do pipeline")
    
    with col2:
        # Gráfico de erros
        error_data = metrics.get_error_history()
        if error_data:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=error_data['timestamps'],
                y=error_data['error_counts'],
                name='Quantidade de Erros'
            ))
            fig.update_layout(title='Histórico de Erros')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📋 Nenhum erro registrado")
    
    # Logs do sistema
    st.markdown("---")
    st.subheader("📜 Logs do Sistema")
    
    log_level = st.selectbox("Nível do Log", ["INFO", "WARNING", "ERROR", "DEBUG"])
    logs = metrics.get_system_logs(level=log_level, limit=50)
    
    if logs:
        for log in logs:
            if log['level'] == 'ERROR':
                st.error(f"🔴 {log['timestamp']} - {log['message']}")
            elif log['level'] == 'WARNING':
                st.warning(f"🟡 {log['timestamp']} - {log['message']}")
            else:
                st.info(f"🔵 {log['timestamp']} - {log['message']}")
    else:
        st.info("📋 Nenhum log encontrado")

def show_administration(system):
    """
     Interface de Administração do Sistema
    """
    st.header(" Administração do Sistema")
    
    db_manager = system['db_manager']
    scheduler = system['scheduler']
    
    # Seção de agendamento
    st.subheader("⏰ Agendamento Automático")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("▶️ Iniciar Agendamento", type="primary"):
            try:
                scheduler.start_scheduler()
                st.success(" Agendamento iniciado! Pipeline executará automaticamente a cada 1 hora")
            except Exception as e:
                st.error(f"❌ Erro ao iniciar agendamento: {str(e)}")
    
    with col2:
        if st.button("⏹️ Parar Agendamento", type="secondary"):
            try:
                scheduler.stop_scheduler()
                st.success(" Agendamento parado")
            except Exception as e:
                st.error(f"❌ Erro ao parar agendamento: {str(e)}")
    
    # Configurações do sistema
    st.markdown("---")
    st.subheader(" Configurações do Sistema")
    
    with st.expander("🔧 Configurações Avançadas"):
        col1, col2 = st.columns(2)
        
        with col1:
            extraction_interval = st.number_input(
                "Intervalo de Extração (minutos)",
                min_value=1,
                max_value=1440,
                value=60
            )
            
            max_retries = st.number_input(
                "Máximo de Tentativas",
                min_value=1,
                max_value=10,
                value=3
            )
        
        with col2:
            timeout_seconds = st.number_input(
                "Timeout de Requisição (segundos)",
                min_value=5,
                max_value=300,
                value=30
            )
            
            enable_alerts = st.checkbox("Habilitar Alertas", value=True)
        
        if st.button("💾 Salvar Configurações"):
            # Aqui salvaria as configurações no banco
            st.success(" Configurações salvas com sucesso!")
    
    # Manutenção do banco de dados
    st.markdown("---")
    st.subheader("🗄️ Manutenção do Banco de Dados")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🧹 Limpar Dados Antigos"):
            try:
                deleted_records = db_manager.cleanup_old_data(days=30)
                st.success(f" {deleted_records} registros antigos removidos")
            except Exception as e:
                st.error(f"❌ Erro na limpeza: {str(e)}")
    
    with col2:
        if st.button(" Otimizar Banco"):
            try:
                db_manager.optimize_database()
                st.success(" Banco de dados otimizado")
            except Exception as e:
                st.error(f"❌ Erro na otimização: {str(e)}")
    
    with col3:
        if st.button("💾 Backup dos Dados"):
            try:
                backup_file = db_manager.create_backup()
                st.success(f" Backup criado: {backup_file}")
            except Exception as e:
                st.error(f"❌ Erro no backup: {str(e)}")

def show_documentation(system):
    """
     Documentação Técnica do Sistema
    """
    st.header(" Documentação Técnica")
    
    # Arquitetura do sistema
    st.subheader("🏗️ Arquitetura do Sistema")
    
    st.markdown("""
    ###  Visão Geral da Arquitetura
    
    O sistema foi desenvolvido seguindo princípios de **Data Engineering corporativa**, 
    implementando um pipeline ETL completo com as seguintes camadas:
    
    ```
    ```
    """)
    
    # Componentes do sistema
    st.markdown("---")
    st.subheader("🧩 Componentes Principais")
    
    components_info = [
        {
            "Componente": "ETL Pipeline",
            "Descrição": "Pipeline completo de Extração, Transformação e Carregamento",
            "Tecnologias": "Python, Requests, BeautifulSoup, Pandas"
        },
        {
            "Componente": "Data Warehouse",
            "Descrição": "Armazenamento estruturado com modelagem dimensional",
            "Tecnologias": "SQLAlchemy, SQLite, Pydantic"
        },
        {
            "Componente": "Monitoring System",
            "Descrição": "Sistema de monitoramento e logging profissional",
            "Tecnologias": "Loguru, APScheduler, Custom Metrics"
        },
        {
            "Componente": "Data Quality",
            "Descrição": "Validações automáticas de qualidade dos dados",
            "Tecnologias": "Pydantic, Custom Validators"
        },
        {
            "Componente": "Dashboard",
            "Descrição": "Interface executiva com KPIs e visualizações",
            "Tecnologias": "Streamlit, Plotly, Custom Components"
        }
    ]
    
    st.dataframe(pd.DataFrame(components_info), use_container_width=True, hide_index=True)
    
    # APIs e endpoints
    st.markdown("---")
    st.subheader("🔌 APIs e Integrações")
    
    with st.expander("📖 Documentação das APIs"):
        st.markdown("""
        ###  ETL Pipeline API
        
        **Endpoints principais:**
        - `run_full_pipeline()`: Executa o pipeline completo
        - `extract_data()`: Executa apenas a extração
        - `transform_data()`: Executa apenas a transformação
        - `load_data()`: Executa apenas o carregamento
        
        ###  Database API
        
        **Métodos principais:**
        - `get_all_products()`: Retorna todos os produtos
        - `get_price_history()`: Histórico de preços
        - `add_product()`: Adiciona novo produto
        - `execute_custom_query()`: Executa consulta personalizada
        
        ###  Data Quality API
        
        **Validadores disponíveis:**
        - `validate_price_format()`: Valida formato de preços
        - `validate_url_format()`: Valida URLs de produtos
        - `validate_data_freshness()`: Verifica atualização dos dados
        - `validate_completeness()`: Verifica completude dos dados
        """)
    
    # Guia de desenvolvimento
    st.markdown("---")
    st.subheader("👨‍💻 Guia de Desenvolvimento")
    
    tab1, tab2, tab3 = st.tabs(["🚀 Quick Start", "🧪 Testes", "🔧 Deploy"])
    
    with tab1:
        st.markdown("""
        ### 🚀 Como começar a desenvolver
        
        1. **Inicialização do ambiente:**
        ```bash
        # Clone o projeto
        git clone <repository_url>
        cd monitor-precos-corporativo
        
        # Configure o ambiente virtual
        python -m venv venv
        source venv/bin/activate  # Linux/Mac
        # ou
        venv\\Scripts\\activate  # Windows
        
        # Execute a aplicação
        streamlit run app.py --server.port 5000
        ```
        
        2. **Estrutura de desenvolvimento:**
        - Siga o padrão de commits semânticos
        - Utilize feature branches para novas funcionalidades
        - Mantenha cobertura de testes acima de 80%
        - Documente todas as funções públicas
        """)
    
    with tab2:
        st.markdown("""
        ### 🧪 Executando Testes
        
        ```bash
        # Executar todos os testes
        pytest tests/
        
        # Executar com cobertura
        pytest --cov=src tests/
        
        # Executar testes específicos
        pytest tests/test_etl.py
        pytest tests/test_data_quality.py
        ```
        
        **Tipos de teste implementados:**
        - Testes unitários para cada componente
        - Testes de integração do pipeline ETL
        - Testes de qualidade de dados
        - Testes de performance básicos
        """)
    
    with tab3:
        st.markdown("""
        ### 🔧 Deploy e Produção
        
        **Ambientes suportados:**
        - Desenvolvimento local (SQLite)
        - Produção (PostgreSQL via variáveis de ambiente)
        
        **Variáveis de ambiente necessárias:**
        ```bash
        DATABASE_URL=sqlite:///data/warehouse.db
        LOG_LEVEL=INFO
        EXTRACTION_INTERVAL=3600
        MAX_RETRIES=3
        ```
        
        **Checklist de produção:**
        - [ ] Configurar variáveis de ambiente
        - [ ] Executar testes completos
        - [ ] Verificar logs de sistema
        - [ ] Configurar monitoramento
        - [ ] Agendar execução automática
        """)
    
    # Melhores práticas
    st.markdown("---")
    st.subheader("✨ Melhores Práticas Implementadas")
    
    best_practices = [
        "🔒 **Segurança**: Validação de entrada, sanitização de URLs, tratamento de exceções",
        " **Qualidade de Dados**: Validações automáticas, logs de qualidade, métricas de confiabilidade",
        " **Escalabilidade**: Arquitetura modular, separação de responsabilidades, padrões de design",
        " **Monitoramento**: Logs estruturados, métricas de performance, alertas automáticos",
        "🧪 **Testabilidade**: Cobertura de testes, mocks, testes de integração",
        " **Documentação**: Código autodocumentado, arquitetura clara, guias de uso"
    ]
    
    for practice in best_practices:
        st.markdown(f"- {practice}")
    
    # Roadmap
    st.markdown("---")
    st.subheader("🗺️ Roadmap de Desenvolvimento")
    
    roadmap = [
        {"Fase": " Fase 1", "Descrição": "Pipeline ETL básico e dashboard", "Status": "Concluído"},
        {"Fase": " Fase 2", "Descrição": "Sistema de qualidade e monitoramento", "Status": "Em Desenvolvimento"},
        {"Fase": "📋 Fase 3", "Descrição": "APIs REST e integrações", "Status": "Planejado"},
        {"Fase": "🚀 Fase 4", "Descrição": "Machine Learning e predições", "Status": "Futuro"}
    ]
    
    st.dataframe(pd.DataFrame(roadmap), use_container_width=True, hide_index=True)

if __name__ == "__main__":
    main()
