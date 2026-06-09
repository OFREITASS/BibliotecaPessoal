from __future__ import annotations
import json
# Biblioteca usada para gerar identificadores únicos
import uuid
# Pathlib facilita trabalhar com caminhos de arquivos e pastas
from pathlib import Path
# Função mean é usada para calcular média
from statistics import mean
# Biblioteca externa usada para fazer requisições HTTP
# É ela que permite o Flask "conversar" com a API da Open Library
import requests

# Flask: cria a aplicação web
# flash: envia mensagens temporárias para a tela, ex: "Livro cadastrado com sucesso"
# redirect: redireciona o usuário para outra rota
# render_template: renderiza arquivos HTML da pasta templates
# request: acessa dados enviados pelo formulário ou pela URL
# url_for: monta URLs usando o nome das funções das rotas
from flask import Flask, flash, redirect, render_template, request, url_for


# A variável app representa o nosso sistema web
app = Flask(__name__)

# Chave usada pelo Flask para trabalhar com sessões e mensagens flash
app.secret_key = "dev-secret-key"


# Define onde ficará o arquivo JSON que guarda os livros cadastrados
# __file__ representa o arquivo app.py
# parent pega a pasta onde o app.py está
# O caminho vai ser algo como:
# projeto/data/livros.json
DATA_FILE = Path(__file__).parent / "data" / "livros.json"

# Garante que a pasta "data" exista
# Se a pasta já existir, não gera erro por causa do exist_ok=True
DATA_FILE.parent.mkdir(exist_ok=True)

# CARREGA OS LIVROS DO ARQUIVO JSON: 

def carregar_livros() -> list[dict]:

    if not DATA_FILE.exists():
        return []

    # Abre o arquivo livros.json em modo leitura.
    with DATA_FILE.open("r", encoding="utf-8") as arquivo:
        return json.load(arquivo)




# Salva a lista de livros no arquivo JSON
# Sempre que cadastramos, editamos ou excluímos um livro,
# usamos essa função para gravar a nova versão dos dados
def salvar_livros(livros: list[dict]) -> None:

    with DATA_FILE.open("w", encoding="utf-8") as arquivo:
        json.dump(livros, arquivo, ensure_ascii=False, indent=2)
        # ensure_ascii=False mantém acentos corretamente no arquivo
        # indent=2 deixa o JSON formatado e mais fácil de ler


def buscar_dados_open_library(titulo: str) -> dict:


    try:
        # requisição GET para a API da Open Library.
        # A URL é https://openlibrary.org/search.json
        # "title" envia o título pesquisado
        # "limit": 1 pede apenas o primeiro resultado
        # timeout=6 evita que o sistema fique travado se a API demorar muito
        resposta = requests.get(
            "https://openlibrary.org/search.json",
            params={"title": titulo, "limit": 1},
            timeout=6,
        )

        # Se a API retornar erro HTTP, como 404 ou 500,
        # essa linha força o Python a gerar uma exceção.
        resposta.raise_for_status()

        # Converte a resposta JSON da API para um dicionário Python.
        dados = resposta.json()

        # A Open Library retorna os resultados dentro da chave "docs".
        # Se não houver nenhum resultado, retornamos um dicionário vazio.
        if not dados.get("docs"):
            return {}

        # Pegamos o livro retornado pela API.
        primeiro = dados["docs"][0]

        # Montamos um dicionário apenas com os dados que queremos guardar.
        return {
            # Se qusier add mais infos, basta pegar as chaves disponiveis na resposta da API. (documentação na página relatorio.html)
            "titulo_api": primeiro.get("title"),
            "ano_primeira_publicacao": primeiro.get("first_publish_year"),
            "quantidade_edicoes": primeiro.get("edition_count"),
            # Pega a primeira isbn, se existir. 
            "isbn_api": primeiro.get("isbn", [None])[0] if primeiro.get("isbn") else None,
        }

    except requests.RequestException:
        # Se acontecer qualquer erro na requisição, o sistema não quebra
        # Apenas retorna um dicionário vazio e continua funcionando.
        return {}


def processar_estatisticas(livros: list[dict]) -> dict:
    # Cria uma lista apenas com notas válidas
    # O isdigit() garante que a nota seja um número antes de converter para int
    notas = [
        int(livro["nota"])
        for livro in livros
        if str(livro.get("nota", "")).isdigit()
    ]

    # Filtra os livros que possuem status igual a "Lido"
    lidos = [
        livro
        for livro in livros
        if livro.get("status") == "Lido"
    ]

    # Retorna um dicionário com as estatísticas calculadas
    return {
        "total": len(livros),
        "lidos": len(lidos),
        "media_notas": round(mean(notas), 2) if notas else 0,
    }


@app.route("/")
# Primeira página é o relatório
def relatorio():
    return render_template("relatorio.html")


@app.route("/sistema")
def sistema():
    busca = request.args.get("busca", "").strip().lower()
    livros = carregar_livros()

    # Se tiver algo digitado no campo busca, tenta encontrar algo 
    if busca:
        livros = [
            livro for livro in livros
            if busca in livro.get("titulo", "").lower()
            or busca in livro.get("autor", "").lower()
            or busca in livro.get("status", "").lower()
        ]

    # ordena por ordem alfabética
    livros = sorted(livros, key=lambda livro: livro.get("titulo", "").lower())

    # Renderiza a página index.html.
    # Também envia para o HTML:
    # - a lista de livros;
    # - as estatísticas calculadas;
    # - o texto pesquisado.
    return render_template(
        "index.html",
        livros=livros,
        estatisticas=processar_estatisticas(livros),
        busca=busca,
    )


@app.route("/novo", methods=["GET", "POST"])
def novo():
    # Rota para cadastrar um novo livro

    # Essa rota só aceita dois métodos
    #- GET: exibe o formulário vazio
    #- POST: recebe os dados enviados pelo formulário


    if request.method == "POST":
        # Pega os dados enviados pelo formulário HTML
        titulo = request.form["titulo"].strip()
        autor = request.form["autor"].strip()
        nota = request.form["nota"].strip()
        status = request.form["status"].strip()

        # no min titulo e autor 
        if not titulo or not autor:
            flash("Título e autor são obrigatórios.", "erro")
            return redirect(url_for("novo"))
        dados_api = buscar_dados_open_library(titulo)
        livros = carregar_livros()
        # adiciona o novo livro 
        livros.append({
            # Gera um ID
            "id": str(uuid.uuid4()),

            # Dados informados pelo usuário.
            "titulo": titulo,
            "autor": autor,
            "nota": nota,
            "status": status,

            # Dados retornados pela API
            # O operador ** espalha as chaves do dicionário dados_api
            # dentro do dicionário do livro
            # Exemplo: dados_api = {"titulo_api": "Dom Casmurro", "ano_primeira_publicacao": 1899}
            **dados_api,
        })


        salvar_livros(livros)
        flash("Livro cadastrado com sucesso.", "sucesso")

        return redirect(url_for("sistema"))

    # Se o método for GET, apenas mostra o formulário vazio.
    return render_template("form.html", livro=None, acao="Cadastrar")


@app.route("/editar/<livro_id>", methods=["GET", "POST"])
def editar(livro_id: str):

    livros = carregar_livros()

    # Procura o livro cujo ID seja igual ao ID recebido na URL
    livro = next((item for item in livros if item["id"] == livro_id), None)

    # Se não encontrar o livro, volta para o sistema com uma mensagem de erro.
    if livro is None:
        flash("Livro não encontrado.", "erro")
        return redirect(url_for("sistema"))

    if request.method == "POST":
        # Atualiza os dados do livro com os valores enviados pelo formulário.
        livro["titulo"] = request.form["titulo"].strip()
        livro["autor"] = request.form["autor"].strip()
        livro["nota"] = request.form["nota"].strip()
        livro["status"] = request.form["status"].strip()

        livro.update(buscar_dados_open_library(livro["titulo"]))
        salvar_livros(livros)
        flash("Livro atualizado com sucesso.", "sucesso")

        # volta para listagem 
        return redirect(url_for("sistema"))


    return render_template("form.html", livro=livro, acao="Atualizar")


@app.route("/excluir/<livro_id>", methods=["POST"])
def excluir(livro_id: str):
    # Cria uma nova lista contendo todos os livros, exceto o livro cujo ID é igual ao recebido na URL
    livros = [
        livro
        for livro in carregar_livros()
        if livro["id"] != livro_id
    ]
    salvar_livros(livros)
    flash("Livro excluído com sucesso.", "sucesso")
    return redirect(url_for("sistema"))


if __name__ == "__main__":
    app.run(debug=True)