# 🐳 Dockerfile - Monitor de Preços Corporativo
# ============================================
# Multi-stage build para otimização de tamanho e segurança

# ==========================================
# STAGE 1: Build Dependencies
# ==========================================
FROM python:3.11-slim as builder

# Instalar dependências de sistema para compilação
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Criar diretório de trabalho
WORKDIR /app

# Copiar arquivos de dependências
COPY pyproject.toml ./

# Instalar dependências Python
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir --user poetry \
    && poetry config virtualenvs.create false \
    && poetry install --only=main --no-dev

# ==========================================
# STAGE 2: Production Image
# ==========================================
FROM python:3.11-slim as production

# Metadados do container
LABEL maintainer="seu.email@empresa.com"
LABEL version="1.0.0"
LABEL description="Monitor de Preços Corporativo - Sistema ETL"

# Variáveis de ambiente para Python
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    PORT=5000

# Criar usuário não-root para segurança
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Instalar dependências de sistema necessárias
RUN apt-get update && apt-get install -y \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Criar diretórios necessários
RUN mkdir -p /app/data /app/logs /app/backups \
    && chown -R appuser:appuser /app

# Definir diretório de trabalho
WORKDIR /app

# Copiar dependências Python do stage builder
COPY --from=builder /root/.local /home/appuser/.local

# Copiar código da aplicação
COPY --chown=appuser:appuser . .

# Ajustar PATH para incluir binários do usuário
ENV PATH=/home/appuser/.local/bin:$PATH

# Trocar para usuário não-root
USER appuser

# Verificar instalação
RUN python --version && pip --version

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:$PORT/_health || exit 1

# Expor porta da aplicação
EXPOSE $PORT

# Comando padrão para executar a aplicação
CMD ["streamlit", "run", "app.py", "--server.port=5000", "--server.address=0.0.0.0"]

# ==========================================
# STAGE 3: Development Image (opcional)
# ==========================================
FROM production as development

# Trocar para root temporariamente para instalar dev dependencies
USER root

# Instalar dependências de desenvolvimento
RUN pip install --no-cache-dir \
    pytest \
    pytest-cov \
    black \
    flake8 \
    mypy \
    pre-commit

# Voltar para usuário não-root
USER appuser

# Comando para desenvolvimento (com reload)
CMD ["streamlit", "run", "app.py", "--server.port=5000", "--server.address=0.0.0.0", "--server.runOnSave=true"]