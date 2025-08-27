# 🔬 EXEMPLOS PRÁTICOS - CONCEITOS EM AÇÃO

## 🎯 **COMO USAR CADA CONCEITO NA PRÁTICA**

Este documento mostra **exemplos reais** de como cada conceito se manifesta no código do sistema, com variações que você pode implementar.

---

## 🏗️ **1. DEPENDENCY INJECTION - INJEÇÃO DE DEPENDÊNCIAS**

### **O Que É:**
Ao invés de criar objetos dentro de uma classe, você "injeta" (passa) dependências prontas.

### **Exemplo do Sistema:**

```python
# ❌ FORMA ERRADA (Tight Coupling):
class ETLPipeline:
    def __init__(self):
        self.db_manager = DatabaseManager()  # Cria aqui - ruim!
        self.logger = LoggerManager()        # Dependência fixa

# ✅ FORMA CORRETA (Dependency Injection):
class ETLPipeline:
    def __init__(self, db_manager: DatabaseManager, logger=None):
        self.db_manager = db_manager         # Recebe pronto - bom!
        self.logger = logger or get_logger() # Flexível
```

### **Vantagens:**
- **Testabilidade:** Pode injetar mock objects
- **Flexibilidade:** Troca implementações facilmente
- **Reutilização:** Uma instância serve várias classes

### **Variações que Você Pode Implementar:**

```python
# Exemplo 1: Monitor de Ações
class StockMonitor:
    def __init__(self, 
                 data_source: DataSource,      # Yahoo Finance, Alpha Vantage...
                 notification_service: NotificationService,  # Email, Slack...
                 storage: Storage):            # SQLite, PostgreSQL...
        self.data_source = data_source
        self.notification_service = notification_service
        self.storage = storage

# Exemplo 2: Sistema de Relatórios
class ReportGenerator:
    def __init__(self, 
                 template_engine: TemplateEngine,  # Jinja2, Mustache...
                 export_service: ExportService):   # PDF, Excel...
        self.template_engine = template_engine
        self.export_service = export_service
```

---

## 🔍 **2. CONTEXT MANAGERS - GERENCIAMENTO AUTOMÁTICO**

### **O Que É:**
Garante que recursos sejam criados e destruídos automaticamente.

### **Exemplo do Sistema:**

```python
# Nosso context manager para sessões de banco:
@contextmanager
def get_session(self) -> Session:
    session = self.SessionLocal()
    try:
        yield session                    # "Empresta" a sessão
    except SQLAlchemyError as e:
        session.rollback()               # Desfaz se der erro
        raise
    finally:
        session.close()                  # SEMPRE fecha

# USO:
with db_manager.get_session() as session:
    session.add(produto)
    session.commit()
# Automaticamente fecha a sessão aqui!
```

### **Outros Context Managers que Você Pode Criar:**

```python
# Exemplo 1: Gerenciador de Arquivos CSV
@contextmanager
def csv_processor(filename: str):
    file = open(filename, 'w', newline='', encoding='utf-8')
    writer = csv.writer(file)
    try:
        yield writer
    finally:
        file.close()

# USO:
with csv_processor('dados.csv') as writer:
    writer.writerow(['nome', 'preco'])
    writer.writerow(['Produto A', 29.99])
# Arquivo automaticamente fechado!

# Exemplo 2: Gerenciador de Tempo
@contextmanager
def measure_time(operation_name: str):
    start = time.time()
    logger.info(f"Iniciando {operation_name}")
    try:
        yield
    finally:
        duration = time.time() - start
        logger.info(f"{operation_name} executado em {duration:.2f}s")

# USO:
with measure_time("extração de dados"):
    # Sua operação aqui
    data = extract_products()
# Automaticamente mede tempo!
```

---

## 🎭 **3. DECORATORS - FUNCIONALIDADES AUTOMÁTICAS**

### **O Que É:**
Adiciona funcionalidades a funções sem modificar o código original.

### **Exemplo do Sistema:**

```python
# Decorator de performance do sistema:
def log_performance(func):
    def wrapper(*args, **kwargs):
        start_time = datetime.now()
        logger.info(f"🚀 Iniciando: {func.__name__}")
        
        try:
            result = func(*args, **kwargs)
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.info(f"✅ Concluído: {func.__name__} em {execution_time:.3f}s")
            return result
        except Exception as e:
            logger.error(f"❌ Falhou: {func.__name__} - {str(e)}")
            raise
    return wrapper

# USO:
@log_performance
def extract_product_data(url: str):
    # Sua função aqui
    return scrape_price(url)
```

### **Decorators Personalizados que Você Pode Criar:**

```python
# Exemplo 1: Retry Automático
def retry(max_attempts=3, delay=1):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts - 1:
                        raise
                    time.sleep(delay * (2 ** attempt))  # Backoff exponencial
        return wrapper
    return decorator

# USO:
@retry(max_attempts=5, delay=2)
def call_api(url: str):
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

# Exemplo 2: Cache Automático
def cache_result(ttl_seconds=300):  # Cache por 5 minutos
    cache = {}
    def decorator(func):
        def wrapper(*args, **kwargs):
            key = f"{func.__name__}_{hash(str(args) + str(kwargs))}"
            now = time.time()
            
            if key in cache:
                result, timestamp = cache[key]
                if now - timestamp < ttl_seconds:
                    return result  # Retorna do cache
            
            result = func(*args, **kwargs)
            cache[key] = (result, now)
            return result
        return wrapper
    return decorator

# USO:
@cache_result(ttl_seconds=600)  # Cache por 10 minutos
def get_exchange_rate(from_currency: str, to_currency: str):
    return api.get_rate(from_currency, to_currency)
```

---

## 📊 **4. PROPERTIES - CÁLCULOS DINÂMICOS**

### **O Que É:**
Permite usar métodos como se fossem atributos, calculando valores na hora.

### **Exemplo do Sistema:**

```python
# Nossa property para cálculo de economia:
@property
def savings_amount(self) -> Optional[float]:
    if (self.original_price is not None and 
        self.current_price is not None and 
        self.original_price > self.current_price):
        return round(float(self.original_price) - float(self.current_price), 2)
    return None

# USO:
price_record = PriceHistory(original_price=100.0, current_price=85.0)
print(price_record.savings_amount)  # 15.0 (calculado automaticamente!)
```

### **Properties Avançadas que Você Pode Criar:**

```python
# Exemplo 1: Análise de Investimentos
class Investment:
    def __init__(self, initial_value, current_value, years):
        self.initial_value = initial_value
        self.current_value = current_value
        self.years = years
    
    @property
    def total_return(self):
        return self.current_value - self.initial_value
    
    @property
    def return_percentage(self):
        return (self.total_return / self.initial_value) * 100
    
    @property
    def annual_return_rate(self):
        return ((self.current_value / self.initial_value) ** (1/self.years) - 1) * 100
    
    @property
    def investment_grade(self):
        rate = self.annual_return_rate
        if rate >= 15: return "Excelente"
        elif rate >= 10: return "Muito Bom"
        elif rate >= 5: return "Bom"
        else: return "Ruim"

# USO:
investment = Investment(10000, 15000, 3)
print(f"Retorno: {investment.return_percentage:.1f}%")
print(f"Taxa anual: {investment.annual_return_rate:.1f}%")
print(f"Classificação: {investment.investment_grade}")

# Exemplo 2: Análise de Performance
class SystemMetrics:
    def __init__(self):
        self._response_times = []
        self._error_count = 0
        self._total_requests = 0
    
    @property
    def average_response_time(self):
        return sum(self._response_times) / len(self._response_times) if self._response_times else 0
    
    @property
    def error_rate(self):
        return (self._error_count / self._total_requests * 100) if self._total_requests > 0 else 0
    
    @property
    def health_status(self):
        if self.error_rate > 5: return "Critical"
        elif self.error_rate > 1: return "Warning"
        elif self.average_response_time > 1000: return "Slow"
        else: return "Healthy"
```

---

## 🔄 **5. STRATEGY PATTERN - MÚLTIPLAS ESTRATÉGIAS**

### **O Que É:**
Define múltiplas formas de fazer a mesma coisa e escolhe dinamicamente.

### **Exemplo do Sistema:**

```python
# Múltiplas estratégias para encontrar preços:
css_selectors = [
    '.price',           # Estratégia 1
    '.valor',           # Estratégia 2  
    '.preco',           # Estratégia 3
    '[data-price]'      # Estratégia 4
]

for selector in css_selectors:
    price_elements = soup.select(selector)
    if price_elements:
        # Primeira estratégia que funcionar, para aqui
        return extract_price(price_elements[0])
```

### **Strategy Patterns Avançados:**

```python
# Exemplo 1: Múltiplos Processadores de Dados
class DataProcessor:
    def __init__(self):
        self.strategies = {
            'csv': CSVProcessor(),
            'json': JSONProcessor(), 
            'xml': XMLProcessor(),
            'excel': ExcelProcessor()
        }
    
    def process_file(self, filename: str, file_type: str):
        strategy = self.strategies.get(file_type)
        if not strategy:
            raise ValueError(f"Tipo {file_type} não suportado")
        
        return strategy.process(filename)

# Exemplo 2: Múltiplos Exportadores
class ReportExporter:
    def __init__(self):
        self.exporters = {
            'pdf': PDFExporter(),
            'excel': ExcelExporter(),
            'csv': CSVExporter(),
            'powerpoint': PowerPointExporter()
        }
    
    def export(self, data, format: str, filename: str):
        exporter = self.exporters.get(format)
        if not exporter:
            available = ', '.join(self.exporters.keys())
            raise ValueError(f"Formato {format} não disponível. Use: {available}")
        
        return exporter.export(data, filename)
```

---

## 🎯 **6. VALIDATION PATTERNS - VALIDAÇÃO ROBUSTA**

### **Exemplo do Sistema:**

```python
# Validator do Pydantic:
@validator('database_url')
def validate_database_url(cls, v):
    if not v or len(v.strip()) == 0:
        raise ValueError("Database URL não pode estar vazia")
    
    if not v.startswith(('sqlite:', 'postgresql:', 'mysql:')):
        raise ValueError("URL deve ser sqlite, postgresql ou mysql")
    
    return v
```

### **Validators Personalizados:**

```python
# Exemplo 1: Validador de Email Corporativo
@validator('email')
def validate_corporate_email(cls, v):
    if not v:
        raise ValueError("Email é obrigatório")
    
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', v):
        raise ValueError("Email inválido")
    
    # Apenas emails corporativos
    blocked_domains = ['gmail.com', 'yahoo.com', 'hotmail.com']
    domain = v.split('@')[1].lower()
    if domain in blocked_domains:
        raise ValueError("Use email corporativo")
    
    return v.lower()

# Exemplo 2: Validador de Preço
@validator('price')
def validate_price(cls, v):
    if v is None:
        return v
    
    if v <= 0:
        raise ValueError("Preço deve ser positivo")
    
    if v > 1000000:  # 1 milhão
        raise ValueError("Preço muito alto (máximo R$ 1.000.000)")
    
    # Máximo 2 casas decimais
    if round(v, 2) != v:
        raise ValueError("Preço deve ter no máximo 2 casas decimais")
    
    return round(v, 2)
```

---

## 🔍 **7. QUERY PATTERNS - CONSULTAS EFICIENTES**

### **Exemplo do Sistema:**

```python
# Query otimizada com relacionamentos:
def get_products_with_latest_prices(self, limit: int = 10):
    return self.session.query(Product)\
        .options(selectinload(Product.price_history))\
        .order_by(Product.created_at.desc())\
        .limit(limit)\
        .all()
```

### **Query Patterns Avançados:**

```python
# Exemplo 1: Agregações Complexas
def get_monthly_savings_summary(self, year: int):
    return self.session.query(
        func.extract('month', PriceHistory.created_at).label('month'),
        func.count(PriceHistory.id).label('total_records'),
        func.sum(PriceHistory.original_price - PriceHistory.current_price).label('total_savings'),
        func.avg(PriceHistory.discount_percentage).label('avg_discount'),
        func.max(PriceHistory.original_price - PriceHistory.current_price).label('best_deal')
    ).filter(
        func.extract('year', PriceHistory.created_at) == year,
        PriceHistory.current_price < PriceHistory.original_price
    ).group_by(
        func.extract('month', PriceHistory.created_at)
    ).order_by('month').all()

# Exemplo 2: Query com Múltiplos Joins
def get_performance_report(self, start_date, end_date):
    return self.session.query(
        Product.name,
        Product.category,
        func.count(PriceHistory.id).label('price_checks'),
        func.avg(PriceHistory.current_price).label('avg_price'),
        func.min(PriceHistory.current_price).label('lowest_price'),
        func.max(PriceHistory.current_price).label('highest_price'),
        func.sum(
            case([(PriceHistory.current_price < PriceHistory.original_price, 1)], else_=0)
        ).label('deal_count')
    ).join(PriceHistory)\
     .filter(PriceHistory.created_at.between(start_date, end_date))\
     .group_by(Product.id, Product.name, Product.category)\
     .order_by(func.count(PriceHistory.id).desc())\
     .all()
```

---

## 🎨 **8. DASHBOARD PATTERNS - INTERFACES PROFISSIONAIS**

### **Exemplo do Sistema:**

```python
# Layout responsivo com colunas:
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Economia Total", f"R$ {total_savings:,.2f}", delta="+5%")

with col2:
    st.metric("Desconto Médio", f"{avg_discount:.1f}%", delta="+0.5%")
```

### **Dashboard Patterns Avançados:**

```python
# Exemplo 1: Dashboard Condicional
def render_kpi_section(self, data):
    if not data:
        st.warning("⚠️ Nenhum dado disponível")
        return
    
    # Layout adaptativo baseado na quantidade de métricas
    metrics_count = len(data)
    if metrics_count <= 3:
        cols = st.columns(metrics_count)
    else:
        # Quebra em múltiplas linhas
        cols_per_row = 4
        for i in range(0, metrics_count, cols_per_row):
            cols = st.columns(min(cols_per_row, metrics_count - i))
            for j, col in enumerate(cols):
                if i + j < metrics_count:
                    metric = data[i + j]
                    with col:
                        st.metric(metric['label'], metric['value'], metric['delta'])

# Exemplo 2: Filtros Interativos
def create_filters_sidebar(self):
    with st.sidebar:
        st.subheader("🔍 Filtros")
        
        # Filtro de data
        date_range = st.date_input(
            "Período",
            value=(datetime.now() - timedelta(days=30), datetime.now()),
            max_value=datetime.now()
        )
        
        # Filtro de categoria
        categories = self.get_available_categories()
        selected_categories = st.multiselect(
            "Categorias",
            options=categories,
            default=categories
        )
        
        # Filtro de valor
        price_range = st.slider(
            "Faixa de Preço (R$)",
            min_value=0,
            max_value=10000,
            value=(0, 1000),
            step=50
        )
        
        return {
            'date_range': date_range,
            'categories': selected_categories,
            'price_range': price_range
        }
```

---

## 🎯 **EXERCÍCIOS PRÁTICOS PARA VOCÊ**

### **Nível Iniciante:**
1. Crie um decorator que conta quantas vezes uma função foi chamada
2. Implemente um context manager para cronometrar operações
3. Adicione uma property que calcula a idade de um produto (dias desde criação)

### **Nível Intermediário:**
1. Crie um sistema de múltiplos exportadores (CSV, JSON, Excel)
2. Implemente um cache decorator com TTL configurável
3. Adicione validadores customizados para CEP e telefone

### **Nível Avançado:**
1. Crie um sistema de notificações com múltiplas estratégias (email, SMS, Slack)
2. Implemente um retry decorator com backoff exponencial
3. Adicione um sistema de métricas com dashboard em tempo real

---

## 🚀 **DICAS DE IMPLEMENTAÇÃO**

### **1. Comece Pequeno:**
- Implemente um conceito por vez
- Teste isoladamente antes de integrar
- Use exemplos simples primeiro

### **2. Evolua Gradualmente:**
- Adicione complexidade incrementalmente
- Refatore conforme aprende
- Documente suas decisões

### **3. Pratique Regularmente:**
- Crie variações dos exemplos
- Implemente em projetos pessoais
- Estude código de projetos open source

**LEMBRE-SE:** Estes padrões são a diferença entre código amador e profissional. Empresas valorizam quem domina estes conceitos!