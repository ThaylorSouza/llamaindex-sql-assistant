# LlamaIndex Text-to-SQL Assistant

> Assistente de consultas em linguagem natural sobre bases de dados SQLite, construído com **LlamaIndex**, **Groq (Llama 3.3 70B)** e **HuggingFace Embeddings (`BAAI/bge-m3`)**.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![LlamaIndex](https://img.shields.io/badge/LlamaIndex-Text--to--SQL-blueviolet?style=flat-square)
![SQLite](https://img.shields.io/badge/SQLite-07405E?style=flat-square&logo=sqlite&logoColor=white)

## Visão Geral

Este projeto demonstra como consultar uma base de dados relacional (`escola.db`) utilizando perguntas em português natural, sem escrever SQL manualmente.

Além do pipeline padrão de Text-to-SQL, o projeto implementa uma etapa de **enriquecimento automático de contexto**: o LLM analisa uma amostra de 5 registos de cada tabela e gera descrições detalhadas das colunas, aumentando a precisão na seleção de tabelas e na geração das queries SQL.

## Arquitetura do Pipeline

1. **Base de Dados (`SQLite`):** 3 tabelas relacionais (`Alunos`, `Professores` e `Disciplinas`), cada uma populada com 20 registos sintéticos.
2. **Indexação de Esquema:** Criação de um `ObjectIndex` com `VectorStoreIndex` e embeddings `BAAI/bge-m3` para recuperar dinamicamente a tabela relevante para cada pergunta.
3. **Enriquecimento de Contexto:** Geração automática de `context_str` para cada `SQLTableSchema` com base em amostras reais das tabelas.
4. **Motor de Consulta:** `SQLTableRetrieverQueryEngine` ligado ao modelo `llama-3.3-70b-versatile` (via Groq) para traduzir a pergunta em SQL, executar a query e sintetizar a resposta final.

## Estrutura do Projeto

```text
llamaindex-sql-assistant/
├── cria_tabela.py       # Criação do esquema da base de dados escola.db
├── insere_dados.py      # Geração e inserção de dados sintéticos
├── projeto.ipynb        # Pipeline completo de Text-to-SQL e testes
├── requirements.txt     # Dependências do projeto
├── .env.example         # Modelo de variáveis de ambiente
└── .gitignore
```

## Exemplos de Consultas

**Pergunta:** *"Quais estados mais frequentes na tabela Alunos?"*
* **SQL Gerado:**
  ```sql
  SELECT Estado, COUNT(ID_Aluno) AS Frequencia
  FROM Alunos
  GROUP BY Estado
  ORDER BY Frequencia DESC
  ```
* **Resposta:** *"Os estados mais frequentes na tabela Alunos são RJ, com 6 ocorrências, seguido por BA, com 5 ocorrências, e SP e MG, com 4 ocorrências cada."*

**Pergunta:** *"Quantos professores de Física que residem em São Paulo?"*
* **SQL Gerado:**
  ```sql
  SELECT COUNT(P.ID_Professor)
  FROM Professores P
  WHERE P.Especialidade = 'Física' AND P.Cidade = 'São Paulo'
  ```
* **Resposta:** *"Existem 2 professores de Física que residem em São Paulo."*

## Como Executar Localmente

```bash
# 1. Clonar o repositório
git clone [https://github.com/ThaylorSouza/llamaindex-sql-assistant.git](https://github.com/SEU-USUARIO/llamaindex-sql-assistant.git)
cd llamaindex-sql-assistant

# 2. Criar e ativar o ambiente virtual
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Configurar a chave da API da Groq
cp .env.example .env
# Edite o ficheiro .env e adicione a sua GROQ_API_KEY

# 5. Criar e popular a base de dados
python cria_tabela.py
python insere_dados.py
```

Depois, basta abrir e executar o notebook `projeto.ipynb` no Jupyter ou no VS Code.
