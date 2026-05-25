from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS

def converter_para_decimal(dms, ref):
    graus = float(dms[0])
    minutos = float(dms[1]) / 60.0
    segundos = float(dms[2]) / 3600.0
    decimal = graus + minutos + segundos
    if ref in ['S', 'W']: decimal = -decimal
    return decimal

def descobrir_segredos(caminho_da_foto):
    print(f"A investigar a foto: {caminho_da_foto}...")
    try:
        img = Image.open(caminho_da_foto)
        exif = img._getexif()
        
        if not exif:
            return "❌ Esta foto não tem NENHUM dado escondido (EXIF limpo)."

        gps_info = {}
        for (idx, tag) in TAGS.items():
            if tag == 'GPSInfo' and idx in exif:
                for (key, val) in GPSTAGS.items():
                    if key in exif[idx]: gps_info[val] = exif[idx][key]

        if not gps_info or 'GPSLatitude' not in gps_info:
            return "❌ A foto tem dados, mas o GPS estava desligado no telemóvel."

        lat = converter_para_decimal(gps_info['GPSLatitude'], gps_info['GPSLatitudeRef'])
        lon = converter_para_decimal(gps_info['GPSLongitude'], gps_info['GPSLongitudeRef'])
        
        return f"✅ GPS Encontrado! Latitude: {lat:.6f} | Longitude: {lon:.6f}\n📍 Veja no Google Maps: https://www.google.com/maps?q={lat},{lon}"
        
    except Exception as e:
        return f"Erro ao ler a imagem: {e}"

# Mude o nome aqui para o nome da foto que quer testar
resultado = descobrir_segredos("gps_teste/IMG_20190726_122419278_HDR.jpg") 
print(resultado)