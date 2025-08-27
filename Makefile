# 🔧 Makefile - Monitor de Preços Corporativo
# ==========================================
# Comandos de automação para desenvolvimento e deploy

.PHONY: help install install-dev test test-cov lint format clean docker-build docker-run setup-db backup-db restore-db docs deploy-staging deploy-prod

# Configurações
PYTHON := python3.11
PIP := pip
POETRY := poetry
DOCKER := docker
DOCKER_COMPOSE := docker-compose

# Cores para output
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[0;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

# ==========================================
# Help
# ==========================================
help: ## Mostra este menu de ajuda
	@echo "$(BLUE)Monitor de Preços Corporativo - Comandos Disponíveis$(NC)"
	@echo "=================================================="
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ==========================================
# Instalação e Setup
# ==========================================
install: ## Instala dependências de produção
	@echo "$(YELLOW)Instalando dependências de produção...$(NC)"
	$(PIP) install --upgrade pip
	$(PIP) install -e .

install-dev: ## Instala dependências de desenvolvimento
	@echo "$(YELLOW)Instalando dependências de desenvolvimento...$(NC)"
	$(PIP) install --upgrade pip
	$(PIP) install -e ".[dev,all]"
	pre-commit install

setup: ## Setup completo do projeto
	@echo "$(YELLOW)Configurando projeto...$(NC)"
	cp .env.example .env
	@echo "$(GREEN)✅ Arquivo .env criado$(NC)"
	@echo "$(YELLOW)⚠️  Configure suas variáveis em .env$(NC)"
	$(MAKE) install-dev
	$(MAKE) setup-db
	@echo "$(GREEN)✅ Setup concluído!$(NC)"

# ==========================================
# Banco de Dados
# ==========================================
setup-db: ## Configura banco de dados
	@echo "$(YELLOW)Configurando banco de dados...$(NC)"
	$(PYTHON) -c "from src.database.connection import DatabaseManager; DatabaseManager().create_tables()"
	@echo "$(GREEN)✅ Banco de dados configurado$(NC)"

migrate: ## Executa migrações do banco
	@echo "$(YELLOW)Executando migrações...$(NC)"
	alembic upgrade head

backup-db: ## Faz backup do banco de dados
	@echo "$(YELLOW)Fazendo backup do banco...$(NC)"
	mkdir -p backups
	$(PYTHON) scripts/backup_database.py
	@echo "$(GREEN)✅ Backup realizado$(NC)"

restore-db: ## Restaura backup do banco (uso: make restore-db BACKUP=arquivo.sql)
	@echo "$(YELLOW)Restaurando backup $(BACKUP)...$(NC)"
	$(PYTHON) scripts/restore_database.py $(BACKUP)
	@echo "$(GREEN)✅ Backup restaurado$(NC)"

# ==========================================
# Desenvolvimento
# ==========================================
run: ## Executa aplicação localmente
	@echo "$(YELLOW)Iniciando aplicação...$(NC)"
	streamlit run app.py --server.port 5000

run-dev: ## Executa aplicação em modo desenvolvimento
	@echo "$(YELLOW)Iniciando aplicação (modo dev)...$(NC)"
	streamlit run app.py --server.port 5000 --server.runOnSave true

etl: ## Executa pipeline ETL manualmente
	@echo "$(YELLOW)Executando pipeline ETL...$(NC)"
	$(PYTHON) -c "from src.etl.pipeline import ETLPipeline; from src.database.connection import DatabaseManager; ETLPipeline(DatabaseManager()).run_full_pipeline()"

shell: ## Abre shell Python com contexto do projeto
	@echo "$(YELLOW)Abrindo shell Python...$(NC)"
	$(PYTHON) -c "from src.database.connection import DatabaseManager; from src.etl.pipeline import ETLPipeline; db = DatabaseManager(); print('Variáveis disponíveis: db, ETLPipeline')"

# ==========================================
# Testes
# ==========================================
test: ## Executa todos os testes
	@echo "$(YELLOW)Executando testes...$(NC)"
	pytest

test-unit: ## Executa apenas testes unitários
	@echo "$(YELLOW)Executando testes unitários...$(NC)"
	pytest -m "unit"

test-integration: ## Executa apenas testes de integração
	@echo "$(YELLOW)Executando testes de integração...$(NC)"
	pytest -m "integration"

test-cov: ## Executa testes com coverage
	@echo "$(YELLOW)Executando testes com coverage...$(NC)"
	pytest --cov=src --cov-report=html --cov-report=term-missing

test-watch: ## Executa testes em modo watch
	@echo "$(YELLOW)Executando testes em modo watch...$(NC)"
	pytest-watch

# ==========================================
# Qualidade de Código
# ==========================================
lint: ## Executa linting do código
	@echo "$(YELLOW)Executando linting...$(NC)"
	flake8 src/
	mypy src/
	bandit -r src/

format: ## Formata código automaticamente
	@echo "$(YELLOW)Formatando código...$(NC)"
	black src/ tests/
	isort src/ tests/

format-check: ## Verifica formatação sem alterar
	@echo "$(YELLOW)Verificando formatação...$(NC)"
	black --check src/ tests/
	isort --check-only src/ tests/

pre-commit: ## Executa todos os hooks do pre-commit
	@echo "$(YELLOW)Executando pre-commit...$(NC)"
	pre-commit run --all-files

security: ## Verifica vulnerabilidades de segurança
	@echo "$(YELLOW)Verificando segurança...$(NC)"
	bandit -r src/ -f json -o security-report.json
	safety check

# ==========================================
# Docker
# ==========================================
docker-build: ## Constrói imagem Docker
	@echo "$(YELLOW)Construindo imagem Docker...$(NC)"
	$(DOCKER) build -t monitor-precos:latest .

docker-build-dev: ## Constrói imagem Docker para desenvolvimento
	@echo "$(YELLOW)Construindo imagem Docker (dev)...$(NC)"
	$(DOCKER) build --target development -t monitor-precos:dev .

docker-run: ## Executa container Docker
	@echo "$(YELLOW)Executando container...$(NC)"
	$(DOCKER) run -p 5000:5000 --env-file .env monitor-precos:latest

docker-up: ## Sobe stack completa com docker-compose
	@echo "$(YELLOW)Subindo stack completa...$(NC)"
	$(DOCKER_COMPOSE) up -d

docker-up-dev: ## Sobe stack de desenvolvimento
	@echo "$(YELLOW)Subindo stack de desenvolvimento...$(NC)"
	$(DOCKER_COMPOSE) -f docker-compose.yml -f docker-compose.dev.yml up -d

docker-down: ## Para e remove containers
	@echo "$(YELLOW)Parando containers...$(NC)"
	$(DOCKER_COMPOSE) down

docker-logs: ## Mostra logs dos containers
	$(DOCKER_COMPOSE) logs -f

docker-clean: ## Remove imagens e containers não utilizados
	@echo "$(YELLOW)Limpando Docker...$(NC)"
	$(DOCKER) system prune -f
	$(DOCKER) image prune -f

# ==========================================
# Documentação
# ==========================================
docs: ## Gera documentação
	@echo "$(YELLOW)Gerando documentação...$(NC)"
	mkdir -p docs/api
	$(PYTHON) scripts/generate_docs.py

docs-serve: ## Serve documentação localmente
	@echo "$(YELLOW)Servindo documentação...$(NC)"
	$(PYTHON) -m http.server 8080 --directory docs/

# ==========================================
# Monitoramento
# ==========================================
metrics: ## Mostra métricas do sistema
	@echo "$(YELLOW)Coletando métricas...$(NC)"
	$(PYTHON) scripts/show_metrics.py

health: ## Verifica saúde do sistema
	@echo "$(YELLOW)Verificando saúde do sistema...$(NC)"
	$(PYTHON) scripts/health_check.py

logs: ## Mostra logs do sistema
	tail -f logs/system.log

logs-errors: ## Mostra apenas logs de erro
	tail -f logs/errors.log

# ==========================================
# Deploy
# ==========================================
deploy-staging: ## Deploy para staging
	@echo "$(YELLOW)Fazendo deploy para staging...$(NC)"
	./scripts/deploy.sh staging

deploy-prod: ## Deploy para produção
	@echo "$(YELLOW)Fazendo deploy para produção...$(NC)"
	./scripts/deploy.sh production

rollback: ## Rollback da última versão
	@echo "$(YELLOW)Fazendo rollback...$(NC)"
	./scripts/rollback.sh

# ==========================================
# Limpeza
# ==========================================
clean: ## Remove arquivos temporários
	@echo "$(YELLOW)Limpando arquivos temporários...$(NC)"
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .coverage htmlcov/ .pytest_cache/
	rm -rf .mypy_cache/ .tox/
	@echo "$(GREEN)✅ Limpeza concluída$(NC)"

clean-data: ## Remove dados temporários (cuidado!)
	@echo "$(RED)⚠️  ATENÇÃO: Isso vai apagar todos os dados!$(NC)"
	@read -p "Tem certeza? [y/N]: " confirm && [ "$$confirm" = "y" ]
	rm -rf data/ logs/ backups/
	@echo "$(GREEN)✅ Dados removidos$(NC)"

# ==========================================
# Utilitários
# ==========================================
requirements: ## Gera requirements.txt
	@echo "$(YELLOW)Gerando requirements.txt...$(NC)"
	pip freeze > requirements.txt

check: ## Verifica dependências desatualizadas
	@echo "$(YELLOW)Verificando dependências...$(NC)"
	pip list --outdated

update: ## Atualiza dependências
	@echo "$(YELLOW)Atualizando dependências...$(NC)"
	pip install --upgrade pip
	pip install --upgrade -e ".[dev,all]"

version: ## Mostra versão atual
	@echo "$(BLUE)Monitor de Preços Corporativo$(NC)"
	@$(PYTHON) -c "import src; print(f'Versão: {src.__version__}')"

init-project: ## Inicializa novo projeto
	@echo "$(YELLOW)Inicializando projeto...$(NC)"
	git init
	$(MAKE) setup
	git add .
	git commit -m "feat: initial project setup"
	@echo "$(GREEN)✅ Projeto inicializado!$(NC)"

# ==========================================
# Aliases
# ==========================================
start: run ## Alias para run
dev: run-dev ## Alias para run-dev
up: docker-up ## Alias para docker-up
down: docker-down ## Alias para docker-down
build: docker-build ## Alias para docker-build