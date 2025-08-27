# Guia de Contribuição

Obrigado por considerar contribuir para o Monitor de Preços Corporativo! Este documento contém diretrizes para contribuições.

## 📋 Sumário

- [Código de Conduta](#código-de-conduta)
- [Como Contribuir](#como-contribuir)
- [Configuração do Ambiente](#configuração-do-ambiente)
- [Padrões de Código](#padrões-de-código)
- [Processo de Pull Request](#processo-de-pull-request)
- [Reportando Bugs](#reportando-bugs)
- [Sugerindo Funcionalidades](#sugerindo-funcionalidades)

## Código de Conduta

Este projeto adere ao [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). Ao participar, você concorda em manter este código.

## Como Contribuir

### Tipos de Contribuição

Aceitamos vários tipos de contribuição:

- **🐛 Correção de bugs**: Correções para problemas identificados
- **✨ Novas funcionalidades**: Implementação de recursos solicitados
- **📚 Documentação**: Melhorias na documentação e exemplos
- **🧪 Testes**: Adição ou melhoria de testes
- **🔧 Refatoração**: Melhorias no código sem alterar funcionalidade
- **🎨 UI/UX**: Melhorias na interface e experiência do usuário

### Antes de Começar

1. Verifique se já existe uma issue relacionada
2. Para mudanças grandes, crie uma issue primeiro para discussão
3. Fork o repositório
4. Configure o ambiente de desenvolvimento

## Configuração do Ambiente

### Pré-requisitos

- Python 3.11 ou superior
- Git
- PostgreSQL (opcional, usa SQLite por padrão)

### Configuração Local

```bash
# 1. Clone seu fork
git clone https://github.com/seu-usuario/monitor-precos-corporativo.git
cd monitor-precos-corporativo

# 2. Configure upstream
git remote add upstream https://github.com/original-repo/monitor-precos-corporativo.git

# 3. Crie ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

# 4. Instale dependências de desenvolvimento
pip install -r requirements-dev.txt

# 5. Configure pré-commit hooks
pre-commit install

# 6. Configure variáveis de ambiente
cp .env.example .env
# Edite .env com suas configurações

# 7. Inicialize banco de dados
python -c "from src.database.connection import DatabaseManager; DatabaseManager().create_tables()"

# 8. Execute testes para verificar setup
pytest
```

## Padrões de Código

### Python

- **Estilo**: Seguimos [PEP 8](https://pep8.org/)
- **Formatação**: Usamos [Black](https://black.readthedocs.io/)
- **Linting**: Usamos [Flake8](https://flake8.pycqa.org/)
- **Type Hints**: Obrigatório para funções públicas
- **Docstrings**: Formato Google para documentação

### Estrutura de Commit

```
tipo(escopo): descrição breve

Descrição mais detalhada se necessário.

- Item de mudança específica
- Outro item de mudança

Fixes #123
```

**Tipos de commit:**
- `feat`: Nova funcionalidade
- `fix`: Correção de bug
- `docs`: Documentação
- `style`: Formatação, pontuação
- `refactor`: Refatoração de código
- `test`: Adição ou correção de testes
- `chore`: Manutenção, configs, builds

### Exemplo de Código

```python
from typing import Optional, List, Dict, Any
from datetime import datetime

class DataProcessor:
    """
    Processa dados extraídos aplicando transformações e validações.
    
    Esta classe implementa o padrão Strategy para diferentes tipos
    de processamento de dados.
    """
    
    def __init__(self, config: Dict[str, Any]) -> None:
        """
        Inicializa o processador com configurações.
        
        Args:
            config: Dicionário com configurações do processador
        """
        self.config = config
        self._logger = get_logger(self.__class__.__name__)
    
    def process_data(self, data: List[Dict[str, Any]]) -> Optional[List[Dict[str, Any]]]:
        """
        Processa lista de dados aplicando transformações.
        
        Args:
            data: Lista de dicionários com dados brutos
            
        Returns:
            Lista de dados processados ou None se erro
            
        Raises:
            ValidationError: Se dados não passarem na validação
        """
        if not data:
            self._logger.warning("Nenhum dado fornecido para processamento")
            return None
        
        processed_data = []
        for item in data:
            try:
                processed_item = self._process_single_item(item)
                processed_data.append(processed_item)
            except Exception as e:
                self._logger.error(f"Erro processando item: {e}")
                continue
        
        return processed_data
```

## Processo de Pull Request

### 1. Preparação

```bash
# Sincronize com upstream
git fetch upstream
git checkout main
git merge upstream/main

# Crie branch para sua feature
git checkout -b feature/nome-da-funcionalidade
```

### 2. Desenvolvimento

- Faça commits pequenos e focados
- Escreva mensagens de commit descritivas
- Mantenha histórico limpo (use rebase se necessário)
- Adicione testes para novo código
- Atualize documentação se necessário

### 3. Testes

```bash
# Execute todos os testes
pytest

# Verifique coverage
pytest --cov=src --cov-report=html

# Execute linting
flake8 src/
black --check src/
mypy src/
```

### 4. Submissão

1. Push da branch para seu fork
2. Abra Pull Request no GitHub
3. Preencha template de PR
4. Aguarde review

### Template de Pull Request

```markdown
## Descrição

Breve descrição do que foi alterado.

## Tipo de Mudança

- [ ] Bug fix (mudança que corrige problema)
- [ ] Nova funcionalidade (mudança que adiciona funcionalidade)
- [ ] Breaking change (mudança que quebra compatibilidade)
- [ ] Documentação (mudança apenas na documentação)

## Como Testar

1. Configure ambiente conforme README
2. Execute comando X
3. Verifique resultado Y

## Checklist

- [ ] Código segue padrões do projeto
- [ ] Self-review realizado
- [ ] Comentários adicionados em código complexo
- [ ] Documentação atualizada
- [ ] Testes adicionados/atualizados
- [ ] Todos os testes passam
- [ ] Sem conflitos com main

## Screenshots (se aplicável)

## Issues Relacionadas

Fixes #123
```

## Reportando Bugs

### Antes de Reportar

1. Verifique se bug já foi reportado
2. Confirme que é realmente um bug
3. Colete informações necessárias

### Template de Bug Report

```markdown
**Descrição do Bug**
Descrição clara e concisa do problema.

**Para Reproduzir**
Passos para reproduzir:
1. Vá para '...'
2. Clique em '....'
3. Role até '....'
4. Veja erro

**Comportamento Esperado**
O que deveria acontecer.

**Screenshots**
Se aplicável, adicione screenshots.

**Ambiente:**
- OS: [ex: Ubuntu 20.04]
- Python: [ex: 3.11]
- Versão: [ex: 1.0.0]

**Logs**
Inclua logs relevantes.

**Contexto Adicional**
Qualquer outra informação sobre o problema.
```

## Sugerindo Funcionalidades

### Template de Feature Request

```markdown
**Funcionalidade Relacionada ao Problema**
Descrição clara do problema que esta funcionalidade resolve.

**Solução Desejada**
Descrição clara da solução que você gostaria.

**Alternativas Consideradas**
Outras soluções que você considerou.

**Contexto Adicional**
Qualquer outro contexto sobre a feature request.
```

## Diretrizes de Review

### Para Reviewers

- Seja construtivo e respeitoso
- Explique o "porquê" dos comentários
- Sugira melhorias quando possível
- Foque na qualidade do código, não no autor

### Para Contribuidores

- Responda construtivamente aos comentários
- Faça alterações solicitadas
- Mantenha discussão técnica focada
- Seja paciente durante o processo

## Reconhecimento

Contribuidores são listados no arquivo AUTHORS.md e reconhecidos nas release notes.

## Dúvidas?

- Abra uma issue com label "question"
- Entre em contato via email: dev@empresa.com
- Participe das discussões no GitHub

Obrigado por contribuir! 🚀