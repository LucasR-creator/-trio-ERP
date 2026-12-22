# Átrio ERP

Sistema de gestão empresarial em desenvolvimento, construído com Python, FastAPI, SQLAlchemy, SQLite e uma interface web em HTML, CSS e JavaScript. Esta versão é destinada a estudos e demonstração; ainda não está pronta para uso comercial.

## Demonstração online

[Experimente a demonstração do Átrio ERP](https://lucasr-creator.github.io/-trio-ERP/). Os dados são fictícios e ficam apenas no navegador. A demonstração não utiliza a API ou banco de dados do sistema completo.

## O que esta versão oferece

- Cadastro de empresas e autenticação com senhas protegidas por Argon2.
- Painel com indicadores e atividades recentes.
- Cadastro de produtos, movimentação de estoque e registro de vendas com um produto por venda na interface.
- Lançamentos financeiros e cadastro de clientes e fornecedores.
- API com rotas adicionais para filiais, relatórios e outros registros. Algumas dessas rotas ainda não possuem telas nesta nova interface.

A interface foi recriada porque os arquivos originais não estavam no repositório. O módulo fiscal registra informações, mas não emite nem transmite notas fiscais oficiais.

## Executar no Windows

Instale Python 3.11 ou superior e Git. No terminal:

```powershell
git clone https://github.com/LucasR-creator/-trio-ERP.git atrio-erp
cd atrio-erp
.\iniciar_windows.bat
```

Ou execute manualmente:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Abra http://127.0.0.1:8000. Para o painel, crie uma conta e entre em http://127.0.0.1:8000/painel. A documentação da API fica em http://127.0.0.1:8000/docs fora do ambiente de produção.

No Linux ou macOS, ative o ambiente com `source .venv/bin/activate` e execute os demais comandos equivalentes.

## Testes

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Os testes usam um banco SQLite temporário e verificam autenticação, limite de tentativas, validação, estoque, vendas e acesso às páginas.

## Segurança e limitações

O limite de login permite cinco tentativas por endereço de rede a cada 15 minutos, incluindo tentativas bem-sucedidas. É armazenado na memória do processo e reinicia com o servidor; não é compartilhado entre múltiplos processos. Antes de implantar publicamente, implemente limitação compartilhada com configuração adequada de proxy, além de HTTPS, controle de permissões e auditoria de segurança.

Não publique bancos reais, credenciais, tokens ou backups. SQLite é adequado para desenvolvimento; concorrência, transações e a integridade do estoque precisam de testes adicionais antes de uso em produção. Informações de ambiente de exemplo ficam em `.env.example`.

## Estrutura

- `main.py`: rotas da API e regras de negócio.
- `models.py`: modelos e tabelas do banco de dados.
- `schemas.py`: validação dos dados recebidos pela API.
- `static/`: páginas e recursos da interface.
- `tests/`: testes automatizados da API.
- `backup_automatico.py`: utilitário de backup.
- `Dockerfile` e `docker-compose.yml`: configuração de contêiner.

## Arquitetura

O navegador carrega a interface em `static/`, que conversa com as rotas da API FastAPI. Os modelos de entrada validam as requisições; o SQLAlchemy usa os modelos de banco para persistir os dados. A demonstração online é estática e usa dados locais fictícios.

```mermaid
flowchart LR
    A[Interface web] --> B[API FastAPI]
    B --> C[Validação Pydantic]
    B --> D[SQLAlchemy]
    D --> E[Banco de dados]
```

## Interface

Painel da demonstração online com dados fictícios:

![Painel da demonstração Átrio ERP](painel-demo.jpg)

## Autor

Lucas Rocha da Cruz — [LucasR-creator](https://github.com/LucasR-creator).
