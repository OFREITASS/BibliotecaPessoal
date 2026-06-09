# Biblioteca Pessoal - Flask

Projeto simples em Flask para gerenciar uma biblioteca pessoal.

A página inicial do projeto é o relatório da atividade. Dentro do relatório há um botão para acessar o sistema CRUD.

## Funcionalidades

- CRUD de livros: criar, listar, editar e excluir.
- Campos preenchidos pelo usuário: título, autor, nota e status de leitura.
- Persistência em arquivo JSON (data/livros.json).
- Consumo de API no backend: ao cadastrar ou editar um livro, o sistema consulta a API pública Open Library usando o título informado.
- Dados complementares buscados na API: título retornado pela API e ano da primeira publicação, quantidade de edições encontradas e um ISBN de exemplo.
- Processamento de dados: cálculo do total de livros, quantidade de livros lidos e média das notas.
- Views renderizadas no backend com templates Jinja2.
- Interface simples com Bootstrap.

## Requisitos

- Python 3.10 ou superior
- pip

## Como executar

1. Clone o repositório:

```bash
git clone URL_DO_REPOSITORIO
cd frameworks_flask_livros
```

2. Crie e ative um ambiente virtual:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate
```

3. Instale as dependências:

```bash
pip install -r requirements.txt
```

4. Execute o projeto:

```bash
python app.py
```

5. Acesse no navegador:

```text
http://127.0.0.1:5000
```

A rota `/` abre o relatório. Para acessar diretamente o sistema, use:

```text
http://127.0.0.1:5000/sistema
```

## Observação sobre a API

A aplicação consome a Open Library API no backend, usando a biblioteca `requests`. O usuário informa o autor manualmente no formulário; a API é usada apenas para complementar o cadastro com informações externas, como título retornado pela API e ano da primeira publicação, quantidade de edições encontradas e ISBN. Caso a conexão com a API falhe, o livro ainda será salvo, mas os campos complementares poderão aparecer como "não encontrado".
