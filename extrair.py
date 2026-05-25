import folium
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS

def obter_dados_gps(exif):
    """Filtra apenas as informações de GPS no meio de todos os metadados."""
    if not exif: return None
    dados_gps = {}
    for (idx, tag) in TAGS.items():
        if tag == 'GPSInfo':
            if idx not in exif: return None
            for (key, val) in GPSTAGS.items():
                if key in exif[idx]:
                    dados_gps[val] = exif[idx][key]
    return dados_gps

def converter_para_decimal(dms, ref):
    """Converte Graus, Minutos e Segundos para Graus Decimais (formato do mapa)."""
    graus = float(dms[0])
    minutos = float(dms[1]) / 60.0
    segundos = float(dms[2]) / 3600.0
    
    decimal = graus + minutos + segundos
    if ref in ['S', 'W']:
        decimal = -decimal
    return decimal

def extrair_coordenadas(caminho_foto):
    """Abre a imagem e tenta extrair a Latitude e Longitude."""
    try:
        img = Image.open(caminho_foto)
        exif = img._getexif()
        gps = obter_dados_gps(exif)
        
        if not gps:
            return "Nenhum dado de GPS encontrado na imagem."
            
        lat = converter_para_decimal(gps['GPSLatitude'], gps['GPSLatitudeRef'])
        lon = converter_para_decimal(gps['GPSLongitude'], gps['GPSLongitudeRef'])
        
        return lat, lon
    except Exception as e:
        return f"Erro ao processar a imagem: {e}"

# --- ÁREA DE TESTE ATUALIZADA ---
caminho = "fotos_teste/viagem.jpg" # Lembre-se de checar se o nome está igual ao da sua foto
resultado = extrair_coordenadas(caminho)

# Verifica se o resultado é uma tupla de (latitude, longitude) e não um erro
if isinstance(resultado, tuple): 
    lat, lon = resultado
    print(f"Sucesso! Desenhando o mapa na Latitude {lat}, Longitude {lon}...")
    
    # 1. Cria o mapa base, centralizado na coordenada da sua foto
    meu_mapa = folium.Map(location=[lat, lon], zoom_start=15, tiles="CartoDB positron")
    
    # 2. Adiciona o alfinete (Marcador)
    folium.Marker(
        [lat, lon],
        popup="Minha Foto foi tirada aqui!", # Texto que aparece ao clicar
        tooltip="Clique para ver"            # Texto que aparece ao passar o mouse
    ).add_to(meu_mapa)
    
    # 3. Salva o resultado em um arquivo visualizável
    meu_mapa.save("meu_primeiro_mapa.html")
    print("Mapa gerado com sucesso!")
else:
    print(resultado) # Imprime o erro, caso a foto não tenha GPS