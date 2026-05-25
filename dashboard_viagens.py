import folium
from folium.plugins import MarkerCluster
import base64
from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive
from PIL import Image, ImageOps
from PIL.ExifTags import TAGS, GPSTAGS
import io
from datetime import datetime
import os
from geopy.geocoders import Nominatim

# --- CONFIGURAÇÕES SALVAS ---
COR_PIN = "purple"
ICONE_PIN = "camera"
GAP_VIAGEM_HORAS = 168 
COR_ROTA = "#800080"
OPACIDADE_ROTA = 1.0     
ESPESSURA_ROTA = 3
ID_PASTA = "19M08D0Y7NQfNlYH9d08wF672NC70XTa9" 

# Inicializar Geocoder
geolocator = Nominatim(user_agent="meu_dashboard_viagens_logbook")
cache_locais = {}

# CSS PARA O ZOOM, LOGBOOK E JOURNAL (MANTIVE O SEU E MELHOREI O VISUAL)
ESTILO_CSS = """
<style>
    /* Modal de Zoom */
    .modal { display: none; position: fixed; z-index: 9999; padding-top: 50px; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.9); backdrop-filter: blur(5px); }
    .modal-content { margin: auto; display: block; width: 80%; max-width: 1000px; border-radius: 15px; box-shadow: 0 0 20px rgba(128,0,128,0.5); }
    .img-clicavel { cursor: zoom-in; transition: 0.3s; border-radius: 8px; width: 100%; box-shadow: 0 4px 8px rgba(0,0,0,0.3); }
    .img-clicavel:hover { opacity: 0.9; transform: scale(1.02); }

    /* Estilo do Logbook (Painel Flutuante com Glassmorphism) */
    .logbook {
        position: fixed; top: 20px; left: 50px; z-index: 1000;
        background: rgba(255, 255, 255, 0.7); backdrop-filter: blur(10px);
        padding: 15px; border-radius: 15px; border: 1px solid rgba(255, 255, 255, 0.3);
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.2);
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; min-width: 180px;
    }
    .logbook h4 { margin: 0 0 10px 0; color: #800080; font-size: 16px; border-bottom: 1px solid #ddd; padding-bottom: 5px; }
    .logbook p { margin: 5px 0; font-size: 13px; color: #333; display: flex; align-items: center; }
    
    /* Estilo Journal para as anotações dentro do Popup */
    .journal-box { padding: 10px; font-family: 'Georgia', serif; border-left: 3px solid #800080; margin-top: 10px; background: #f9f9f9; font-style: italic; color: #444; }
</style>
<div id="meuModal" class="modal" onclick="this.style.display='none'"><img class="modal-content" id="imgExpandida"></div>
<script>
    function expandir(src) {
        var modal = document.getElementById('meuModal');
        var modalImg = document.getElementById('imgExpandida');
        modal.style.display = "block";
        modalImg.src = src;
    }
</script>
"""

# --- FUNÇÕES DE APOIO (MANTIDAS) ---
def obter_nome_local(lat, lon):
    chave = (round(lat, 3), round(lon, 3))
    if chave in cache_locais: return cache_locais[chave]
    try:
        location = geolocator.reverse(f"{lat}, {lon}", language='pt', timeout=10)
        address = location.raw.get('address', {})
        cidade = address.get('city') or address.get('town') or address.get('village') or address.get('suburb') or "Local"
        pais = address.get('country', "")
        res = f"{cidade}, {pais}"
        cache_locais[chave] = res
        return res
    except: return "Coordenadas GPS"

def converter_para_decimal(dms, ref):
    graus = float(dms[0]); minutos = float(dms[1]) / 60.0; segundos = float(dms[2]) / 3600.0
    decimal = graus + minutos + segundos
    if ref in ['S', 'W']: decimal = -decimal
    return decimal

def extrair_dados(caminho):
    try:
        img = Image.open(caminho); exif = img._getexif()
        if not exif: return None
        data = None
        for (idx, tag) in TAGS.items():
            if tag == 'DateTimeOriginal' and idx in exif:
                data = datetime.strptime(exif[idx], '%Y:%m:%d %H:%M:%S')
        gps = {}
        for (idx, tag) in TAGS.items():
            if tag == 'GPSInfo' and idx in exif:
                for (key, val) in GPSTAGS.items():
                    if key in exif[idx]: gps[val] = exif[idx][key]
        lat = converter_para_decimal(gps['GPSLatitude'], gps['GPSLatitudeRef'])
        lon = converter_para_decimal(gps['GPSLongitude'], gps['GPSLongitudeRef'])
        return {"lat": lat, "lon": lon, "data": data}
    except: return None

# ADICIONADA: Função para gerar o conteúdo do Journal no Popup
def gerar_popup_journal(conteudo_binario, data_obj, local_nome):
    img = Image.open(io.BytesIO(conteudo_binario))
    img = ImageOps.exif_transpose(img)
    
    # Thumbnail para o mapa
    img_thumb = img.copy(); img_thumb.thumbnail((250, 250))
    buf_t = io.BytesIO(); img_thumb.save(buf_t, format="JPEG")
    base64_t = base64.b64encode(buf_t.getvalue()).decode()
    
    # Imagem HD para o Zoom
    img_zoom = img.copy(); img_zoom.thumbnail((1200, 1200))
    buf_z = io.BytesIO(); img_zoom.save(buf_z, format="JPEG")
    base64_z = base64.b64encode(buf_z.getvalue()).decode()
    
    data_txt = data_obj.strftime('%d/%m/%Y %H:%M') if data_obj else ""
    
    return f"""
    <div style="text-align:left; min-width:220px; font-family: sans-serif;">
        <img src="data:image/jpeg;base64,{base64_t}" class="img-clicavel" onclick="parent.expandir('data:image/jpeg;base64,{base64_z}')">
        <p style="margin-top:10px; margin-bottom:5px;"><b>📍 {local_nome}</b><br><small>📅 {data_txt}</small></p>
        <div class="journal-box">
            "Este é um registro do seu GeoJournal. Clique na imagem para reviver este momento em tela cheia."
        </div>
    </div>
    """

# --- CONEXÃO DRIVE (EXATAMENTE SEU CÓDIGO ORIGINAL) ---
gauth = GoogleAuth(); gauth.settings['get_refresh_token'] = True
gauth.LoadCredentialsFile("mycreds.txt")
if not gauth.credentials: gauth.LocalWebserverAuth()
elif gauth.access_token_expired: 
    try: gauth.Refresh()
    except: gauth.LocalWebserverAuth()
else: gauth.Authorize()
gauth.SaveCredentialsFile("mycreds.txt")
drive = GoogleDrive(gauth)

# --- PROCESSAMENTO (MANTIDO) ---
print("Gerando Logbook e Mapa...")
lista_fotos = []
arquivos = drive.ListFile({'q': f"'{ID_PASTA}' in parents and trashed=false"}).GetList()

cidades_visitadas = set()
anos = []

for arq in arquivos:
    print(f"  📸 {arq['title']}")
    arq.GetContentFile('temp.jpg')
    dados = extrair_dados('temp.jpg')
    if dados:
        with open('temp.jpg', 'rb') as f: dados['bin'] = f.read()
        dados['local'] = obter_nome_local(dados['lat'], dados['lon'])
        lista_fotos.append(dados)
        cidades_visitadas.add(dados['local'])
        if dados['data']: anos.append(dados['data'].year)

lista_fotos.sort(key=lambda x: x['data'] if x['data'] else datetime.min)

# Estatísticas para o Logbook
total_fotos = len(lista_fotos)
total_locais = len(cidades_visitadas)
periodo = f"{min(anos)} — {max(anos)}" if anos else "N/A"

# Criar o HTML do Logbook (Estilo Glassmorphism)
logbook_html = f"""
<div class="logbook">
    <h4>GeoJournal</h4>
    <p><span>📸</span> {total_fotos} momentos</p>
    <p><span>📍</span> {total_locais} locais únicos</p>
    <p><span>📅</span> {periodo}</p>
</div>
"""

# --- MAPA ---
mapa = folium.Map(location=[0,0], zoom_start=2, tiles="CartoDB positron")
mapa.get_root().html.add_child(folium.Element(ESTILO_CSS + logbook_html))
cluster = MarkerCluster(name="Fotos").add_to(mapa)

trajeto = []; ultima_data = None
for foto in lista_fotos:
    pos = [foto['lat'], foto['lon']]
    if ultima_data and foto['data']:
        if (foto['data'] - ultima_data).total_seconds()/3600 > GAP_VIAGEM_HORAS:
            if len(trajeto) > 1:
                folium.PolyLine(trajeto, color=COR_ROTA, weight=ESPESSURA_ROTA, opacity=OPACIDADE_ROTA, dash_array='5,10').add_to(mapa)
            trajeto = [pos]
        else: trajeto.append(pos)
    else: trajeto.append(pos)
    ultima_data = foto['data']
    
    # USANDO A NOVA FUNÇÃO DE POPUP JOURNAL
    html = gerar_popup_journal(foto['bin'], foto['data'], foto['local'])
    folium.Marker(pos, popup=folium.Popup(html, max_width=280), icon=folium.Icon(color=COR_PIN, icon=ICONE_PIN, prefix='fa')).add_to(cluster)

if len(trajeto) > 1:
    folium.PolyLine(trajeto, color=COR_ROTA, weight=ESPESSURA_ROTA, opacity=OPACIDADE_ROTA, dash_array='5,10').add_to(mapa)

# Camadas Extras
folium.TileLayer(tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", attr="Esri", name="Satélite").add_to(mapa)
folium.TileLayer(tiles="CartoDB dark_matter", name="Modo Noturno").add_to(mapa)
folium.LayerControl(position='topright', collapsed=False).add_to(mapa)

mapa.save("GeoJournal_Final.html")
if os.path.exists('temp.jpg'): os.remove('temp.jpg')
print(f"\n✅ GeoJournal concluído! Abra 'GeoJournal_Final.html'.")