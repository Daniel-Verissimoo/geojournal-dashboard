from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive
import os

def conectar_ao_drive():
    try:
        gauth = GoogleAuth()
        
        # Tenta carregar credenciais guardadas (para não pedir login sempre)
        gauth.LoadCredentialsFile("mycreds.txt")
        
        if gauth.credentials is None:
            # Se não existem, pede login no navegador
            gauth.LocalWebserverAuth()
        elif gauth.access_token_expired:
            # Se expiraram, renova automaticamente
            gauth.Refresh()
        else:
            # Se estão ok, inicializa
            gauth.Authorize()
            
        # Guarda as credenciais para a próxima vez
        gauth.SaveCredentialsFile("mycreds.txt")
        
        return GoogleDrive(gauth)
    except Exception as e:
        return f"Erro na autenticação: {e}"

# --- TESTE DE CONEXÃO ---
drive = conectar_ao_drive()

if isinstance(drive, GoogleDrive):
    print("Conectado com sucesso ao Google Drive!")
    
    # Listar os primeiros 5 ficheiros apenas para testar
    lista_ficheiros = drive.ListFile({'maxResults': 5}).GetList()
    for f in lista_ficheiros:
        print(f'Ficheiro encontrado: {f["title"]}')
else:
    print(drive)