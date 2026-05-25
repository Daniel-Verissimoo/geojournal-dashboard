# GeoJournal Dashboard 🗺️📸

Um dashboard em Python que lê fotografias de uma pasta do Google Drive, extrai metadados (Data, Hora e Geolocalização) e as plota em um mapa interativo.

## Funcionalidades
* Autenticação com a API do Google Drive (`pydrive2`).
* Extração automática de coordenadas GPS (`Pillow`).
* Tradução de coordenadas para nomes de cidades (`geopy`).
* Geração de um mapa interativo e responsivo (`folium`).

## Como usar
1. Clone este repositório.
2. Instale as dependências com `pip install -r requirements.txt`.
3. Adicione suas credenciais do Google Cloud (`client_secrets.json`) na raiz do projeto.
4. Execute o arquivo `dashboard_viagens.py`.