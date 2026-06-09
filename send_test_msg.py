import os
import sys
import requests
sys.stdout.reconfigure(encoding='utf-8')
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv('TELEGRAM_TOKEN')
CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

if not TOKEN or not CHAT_ID:
    print("Erro: Credenciais não encontradas no .env")
    exit(1)

destinatarios = [x.strip() for x in CHAT_ID.split(',') if x.strip()]
msg = "🔔 *TESTE DE SISTEMA*\n\nO bot ScannerPro está online e configurado corretamente!\nSe você recebeu isso, a conexão está OK."
url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

print(f"Encontrados {len(destinatarios)} destinatários: {destinatarios}")

for chat in destinatarios:
    data = {'chat_id': chat, 'text': msg, 'parse_mode': 'Markdown'}
    try:
        print(f"Enviando para {chat}...")
        r = requests.post(url, json=data, timeout=10)
        if r.status_code == 200:
            print(f"✅ Sucesso para {chat}!")
        else:
            print(f"❌ Falha para {chat}: {r.status_code} - {r.text}")
    except Exception as e:
        print(f"❌ Erro ao conectar com {chat}: {e}")
