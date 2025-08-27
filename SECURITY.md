# Política de Segurança

## Versões Suportadas

Aplicamos atualizações de segurança apenas para a versão mais recente do projeto.

| Versão | Suportada          |
| ------- | ------------------ |
| 1.0.x   | ✅                |
| < 1.0   | ❌                |

## Reportando Vulnerabilidades

A segurança é uma prioridade máxima para nós. Se você descobrir uma vulnerabilidade de segurança, agradecemos seus esforços e investigação responsável.

### Como Reportar

**NÃO** abra uma issue pública para vulnerabilidades de segurança.

Para relatar uma vulnerabilidade de segurança:

1. **Email**: Envie detalhes para security@empresa.com
2. **Assunto**: `[SECURITY] Vulnerabilidade no Monitor de Preços`
3. **Conteúdo**: Inclua o máximo de detalhes possível

### Informações Necessárias

Inclua as seguintes informações no seu report:

- **Tipo de vulnerabilidade** (ex: SQL injection, XSS, etc.)
- **Localização** (arquivo/linha específica se conhecido)
- **Impacto potencial** da vulnerabilidade
- **Passos para reproduzir** ou proof of concept
- **Possíveis mitigações** se você tiver sugestões

### Exemplo de Report

```
Assunto: [SECURITY] Possível SQL Injection em query de produtos

Descrição:
Identifiquei uma possível vulnerabilidade de SQL injection na função 
get_products_by_name() no arquivo src/database/queries.py, linha 45.

Localização:
- Arquivo: src/database/queries.py
- Função: get_products_by_name()
- Linha: 45

Detalhes:
A função concatena diretamente input do usuário na query SQL sem sanitização:
query = f"SELECT * FROM products WHERE name = '{product_name}'"

Reprodução:
1. Acesse endpoint /api/products
2. Envie payload: {"name": "'; DROP TABLE products; --"}
3. Query maliciosa é executada

Impacto:
- Exposição de dados sensíveis
- Possível corrupção ou perda de dados
- Escalação de privilégios

Sugestão:
Utilizar prepared statements ou ORM para sanitizar inputs.
```

### Processo de Resposta

1. **Confirmação** (24 horas): Confirmaremos recebimento do report
2. **Avaliação** (72 horas): Avaliaremos a vulnerabilidade e impacto
3. **Correção** (Depende da severidade): Desenvolveremos e testaremos correção
4. **Notificação** (Após correção): Notificaremos sobre resolução
5. **Divulgação** (30 dias após correção): Divulgação coordenada se apropriado

### Classificação de Severidade

Classificamos vulnerabilidades usando CVSS 3.1:

- **Crítica** (9.0-10.0): Correção imediata (24-48h)
- **Alta** (7.0-8.9): Correção prioritária (1 semana)
- **Média** (4.0-6.9): Correção programada (1 mês)
- **Baixa** (0.1-3.9): Próxima release programada

### Reconhecimento

Reconhecemos responsável disclosure através de:

- Menção no arquivo SECURITY.md (se desejado)
- Crédito nas release notes de segurança
- Possível recompensa (a ser determinada caso a caso)

## Configurações de Segurança

### Variáveis de Ambiente Sensíveis

Nunca commite as seguintes informações:

```bash
# ❌ NUNCA COMMITAR
DATABASE_URL=postgresql://user:password@host/db
SECRET_KEY=sua-chave-secreta
JWT_SECRET=sua-jwt-secret
ENCRYPTION_KEY=sua-encryption-key
SMTP_PASSWORD=sua-senha-email
API_KEYS=suas-chaves-api
```

### Configurações Recomendadas

#### Produção

```env
# Segurança de banco
DATABASE_URL=postgresql://user:****@host/db
SQLALCHEMY_ENGINE_OPTIONS='{"pool_pre_ping": true, "pool_recycle": 300}'

# Criptografia
SECRET_KEY=use-gerador-seguro-256-bits
ENCRYPTION_ALGORITHM=AES-256-GCM

# Headers de segurança
SECURE_HEADERS=true
HTTPS_ONLY=true
HSTS_MAX_AGE=31536000

# Rate limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=3600

# Logging de segurança
SECURITY_LOGS_ENABLED=true
AUDIT_LOGS_ENABLED=true
```

#### Desenvolvimento

```env
# Use valores de desenvolvimento
DATABASE_URL=sqlite:///dev.db
SECRET_KEY=development-key-not-secure
DEBUG=true

# Desabilite features de produção
HTTPS_ONLY=false
RATE_LIMIT_ENABLED=false
```

### Boas Práticas

#### Acesso a Dados

- Use conexões criptografadas (SSL/TLS)
- Implemente principle of least privilege
- Valide e sanitize todos os inputs
- Use prepared statements para SQL
- Implemente rate limiting

#### Logging de Segurança

```python
# Log eventos de segurança
security_logger.warning(
    "Tentativa de acesso negada",
    extra={
        "user_ip": request.remote_addr,
        "user_agent": request.user_agent,
        "endpoint": request.endpoint,
        "timestamp": datetime.utcnow()
    }
)
```

#### Validação de Input

```python
from pydantic import BaseModel, validator

class ProductInput(BaseModel):
    name: str
    url: str
    
    @validator('name')
    def validate_name(cls, v):
        if len(v) > 500:
            raise ValueError('Nome muito longo')
        if '<' in v or '>' in v:
            raise ValueError('Caracteres inválidos')
        return v
```

## Dependências de Segurança

### Auditoria de Dependências

Execute regularmente:

```bash
# Verificar vulnerabilidades conhecidas
pip-audit

# Atualizar dependências de segurança
pip install --upgrade pip-audit safety
```

### Dependências Críticas

Monitore atualizações de segurança para:

- `sqlalchemy` (ORM principal)
- `requests` (HTTP client)
- `cryptography` (criptografia)
- `pydantic` (validação)
- `streamlit` (framework web)

## Incident Response

### Em Caso de Breach

1. **Contenção imediata**
   - Isole sistemas afetados
   - Preserve evidências
   - Documente cronologia

2. **Avaliação de impacto**
   - Identifique dados comprometidos
   - Avalie escopo do incident
   - Determine causa raiz

3. **Notificação**
   - Equipe interna imediata
   - Usuários afetados (se necessário)
   - Autoridades (se obrigatório)

4. **Recuperação**
   - Implemente correções
   - Restore de backups limpos
   - Monitore atividade suspeita

5. **Lições aprendidas**
   - Post-mortem detalhado
   - Melhoria de processos
   - Atualização de políticas

### Contatos de Emergência

- **Security Lead**: security@empresa.com
- **Technical Lead**: tech@empresa.com
- **Emergency Phone**: +55 11 9999-9999

## Atualizações desta Política

Esta política de segurança é revisada trimestralmente e atualizada conforme necessário. 

Última atualização: Janeiro 2024
Próxima revisão: Abril 2024