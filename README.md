# 🏢 Monitor de Preços Corporativo

[![Python Version](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Data Engineering](https://img.shields.io/badge/Data%20Engineering-Professional-orange.svg)]()

> Sistema completo de Data Engineering para monitoramento inteligente de preços em e-commerce, projetado para demonstrar práticas corporativas de ETL, Data Warehouse e Business Intelligence.

## 🎯 **Sobre o Projeto**

Este sistema simula um ambiente corporativo real de Data Engineering, implementando um pipeline completo de monitoramento de preços que coleta, processa, armazena e analisa dados de produtos em tempo real.

### **Por que este projeto é especial?**

- **🏗️ Arquitetura Corporativa**: Padrões enterprise como Dependency Injection, Strategy Pattern, Observer Pattern
- **📊 ETL Completo**: Extract-Transform-Load com data quality, validação e monitoramento
- **🗄️ Data Warehouse**: Modelagem dimensional otimizada para analytics
- **📈 Business Intelligence**: Dashboards executivos com KPIs e métricas corporativas
- **🔍 Observabilidade**: Logging estruturado, métricas e alertas
- **✅ Qualidade**: Validação automática, testes e documentação completa

## 🚀 **Demo Rápida**

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/monitor-precos-corporativo.git
cd monitor-precos-corporativo

# Configure ambiente
cp .env.example .env
# Edite o .env com suas configurações

# Execute o sistema
streamlit run app.py --server.port 5000
```

Acesse: `http://localhost:5000`

## 📋 **Funcionalidades**

### **📊 Dashboard Executivo**
- KPIs em tempo real (economia, desconto médio, ofertas ativas)
- Gráficos interativos de tendências de preços
- Ranking de maiores economias
- Métricas de saúde do sistema

### **🔄 Pipeline ETL**
- Extração automatizada de preços via web scraping
- Transformação com limpeza e validação de dados
- Carregamento otimizado no data warehouse
- Agendamento automático de execuções

### **📊 Data Warehouse**
- Modelagem dimensional (Facts & Dimensions)
- Histórico completo de preços
- Auditoria e rastreabilidade
- Queries otimizadas para analytics

### **✅ Qualidade dos Dados**
- Validações automáticas de integridade
- Detecção de anomalias e outliers
- Score de qualidade por dataset
- Relatórios de data quality

### **📈 Monitoramento**
- Logs estruturados com Loguru
- Métricas de performance em tempo real
- Alertas configuráveis
- Health checks automáticos

## 🏗️ **Arquitetura**

```
src/
├── config/          # Configurações centralizadas
├── database/        # ORM e conexões
├── etl/            # Pipeline Extract-Transform-Load
├── monitoring/      # Logging e métricas
├── dashboard/       # Componentes visuais
├── data_quality/    # Validações e controle
└── scheduler/       # Agendamento de jobs
```

### **Stack Tecnológica**

- **Backend**: Python 3.11+, SQLAlchemy, Pydantic
- **Database**: PostgreSQL (produção), SQLite (desenvolvimento)
- **ETL**: BeautifulSoup, Requests, Pandas
- **Frontend**: Streamlit, Plotly
- **Monitoring**: Loguru, APScheduler
- **Quality**: Custom validators, data profiling

## ⚙️ **Instalação e Configuração**

### **Pré-requisitos**

- Python 3.11 ou superior
- PostgreSQL (opcional - usa SQLite por padrão)
- Git

### **Instalação**

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/seu-usuario/monitor-precos-corporativo.git
   cd monitor-precos-corporativo
   ```

2. **Configure ambiente virtual:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # ou
   venv\Scripts\activate     # Windows
   ```

3. **Instale dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure variáveis de ambiente:**
   ```bash
   cp .env.example .env
   # Edite .env com suas configurações
   ```

5. **Inicialize o banco de dados:**
   ```bash
   python -c "from src.database.connection import DatabaseManager; DatabaseManager().create_tables()"
   ```

### **Configuração do Banco**

#### **SQLite (Desenvolvimento)**
```env
DATABASE_URL=sqlite:///data/warehouse.db
```

#### **PostgreSQL (Produção)**
```env
DATABASE_URL=postgresql://usuario:senha@localhost:5432/monitor_precos
```

## 🎮 **Como Usar**

### **1. Executar o Dashboard**
```bash
streamlit run app.py --server.port 5000
```

### **2. Adicionar Produtos para Monitoramento**
No dashboard, vá para "Administração" → "Gerenciar Produtos"

### **3. Executar Pipeline ETL**
- **Manual**: No dashboard → "Pipeline ETL" → "Executar Pipeline Completo"
- **Automático**: Configure agendamento em "Administração" → "Configurações"

### **4. Visualizar Dados**
- **Dashboard Executivo**: KPIs e gráficos principais
- **Data Warehouse**: Dados brutos e histórico
- **Qualidade**: Relatórios de validação

## 📊 **Exemplos de Uso**

### **Adicionando um Produto**
```python
from src.database.models import Product
from src.database.connection import DatabaseManager

product = Product(
    name="iPhone 15 Pro",
    url="https://example-store.com/iphone-15-pro",
    css_selector=".price-now, .price-current",
    target_price=5000.00
)

db = DatabaseManager()
with db.get_session() as session:
    session.add(product)
    session.commit()
```

### **Executando ETL Programaticamente**
```python
from src.etl.pipeline import ETLPipeline
from src.database.connection import DatabaseManager

db_manager = DatabaseManager()
pipeline = ETLPipeline(db_manager)

result = pipeline.run_full_pipeline()
print(f"Processados: {result['records_processed']} registros")
```

### **Consultando Dados**
```python
# Top 10 maiores economias
from src.dashboard.kpis import KPICalculator

kpi_calc = KPICalculator(db_manager)
top_deals = kpi_calc.get_top_deals(limit=10)
print(top_deals)
```

## 🔧 **Configurações Avançadas**

### **Web Scraping**
```env
REQUEST_DELAY=1.0          # Delay entre requisições (segundos)
MAX_RETRIES=3              # Tentativas máximas
TIMEOUT_SECONDS=30         # Timeout por requisição
USER_AGENT=Mozilla/5.0...  # User Agent personalizado
```

### **Pipeline ETL**
```env
EXTRACTION_INTERVAL=3600   # Intervalo de execução (segundos)
BATCH_SIZE=100             # Produtos por lote
ENABLE_MONITORING=true     # Habilita monitoramento
```

### **Qualidade dos Dados**
```env
DATA_QUALITY_THRESHOLD=80.0  # Score mínimo (%)
ENABLE_AUTO_VALIDATION=true  # Validação automática
```

## 📈 **Monitoramento e Logs**

### **Estrutura de Logs**
```
logs/
├── system.log      # Logs gerais do sistema
├── errors.log      # Apenas erros
└── audit.log       # Logs de auditoria (produção)
```

### **Métricas Disponíveis**
- Taxa de sucesso do pipeline
- Tempo médio de execução
- Produtos processados por hora
- Score de qualidade dos dados
- Uso de CPU e memória

### **Alertas Configuráveis**
- Falhas no pipeline ETL
- Score de qualidade baixo
- Produtos indisponíveis
- Anomalias de preço

## 🧪 **Testes**

```bash
# Executar todos os testes
pytest

# Testes específicos
pytest tests/test_etl.py
pytest tests/test_data_quality.py

# Com coverage
pytest --cov=src --cov-report=html
```

## 📚 **Documentação Técnica**

- [**Guia de Arquitetura**](docs/ARCHITECTURE.md) - Design patterns e decisões técnicas
- [**Tutorial ETL**](docs/ETL_GUIDE.md) - Como funciona o pipeline
- [**API Reference**](docs/API.md) - Documentação das classes e métodos
- [**Deployment Guide**](docs/DEPLOYMENT.md) - Como deployar em produção

## 🤝 **Contribuindo**

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

### **Padrões de Código**
- Siga PEP 8 para Python
- Documente todas as funções públicas
- Adicione testes para novas funcionalidades
- Use type hints sempre que possível

## 📄 **Licença**

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para detalhes.

## 👨‍💻 **Autor**

**Seu Nome** - Data Engineer  
📧 seu.email@exemplo.com  
🔗 [LinkedIn](https://linkedin.com/in/seu-perfil)  
🐙 [GitHub](https://github.com/seu-usuario)

## 🙏 **Agradecimentos**

- Comunidade Python pela excelente documentação
- Streamlit pela facilidade de criar dashboards
- SQLAlchemy pelo ORM poderoso
- Todas as bibliotecas open source utilizadas

---

⭐ **Se este projeto te ajudou, considere dar uma estrela!**

*"Data Engineering é sobre transformar dados em insights acionáveis que geram valor para o negócio."*