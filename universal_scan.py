import os, sys, time, threading, argparse, json, random
from colorama import init, Fore, Style
import requests as std_requests
from dotenv import load_dotenv

load_dotenv()

# Modulos
from products import CATEGORIAS_BUSCA
from scrapers import olx, shopee_usados, enjoei, magalu_usados, facebook_marketplace
from pricing import get_smart_market_price
from ai_validator import analisar_oferta_ia

init(autoreset=True)

# Args
parser = argparse.ArgumentParser()
parser.add_argument('--recife', action='store_true')
parser.add_argument('-u', action='store_true') # Compatibilidade
args, unknown = parser.parse_known_args()

DESCONTO_MIN = 50 
regiao_recife = args.recife

TOKEN_TELEGRAM = os.getenv('TELEGRAM_TOKEN')
CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

class Cor:
    CYAN = Fore.CYAN + Style.BRIGHT
    LIME = Fore.GREEN + Style.BRIGHT
    WARN = Fore.YELLOW + Style.BRIGHT
    RST = Style.RESET_ALL

def enviar_telegram(msg):
    if not TOKEN_TELEGRAM or not CHAT_ID: return
    destinatarios = [x.strip() for x in CHAT_ID.split(',') if x.strip()]
    url = f"https://api.telegram.org/bot{TOKEN_TELEGRAM}/sendMessage"
    for chat in destinatarios:
        try: std_requests.post(url, json={'chat_id': chat, 'text': msg[:4000], 'parse_mode': 'Markdown'}, timeout=10)
        except: pass

def worker_produto(produto, vistos, results_lock, results_list):
    print(f"{Cor.CYAN}SCAN:{Cor.RST} {produto}...")
    
    # 1. PREÇO INTELIGENTE (Consenso)
    # Returns: price, source_name, stats_dict
    market_price, source_type, stats = get_smart_market_price(produto)
    
    if market_price < 200: # Preço de lixo ou erro
        # print(f"  SKIP: Preço base muito baixo ({market_price})")
        return

    # Smart Limit: 
    # Use the statistical LOWER BOUND as the reference for "Good Deal" if available and reliable
    # Otherwise fallback to market_price
    
    ref_price = market_price
    # The new pricing.py is already robust. We trust 'market_price' as the consensus reference.
    # No need to average with price_min manually anymore.


    # Dynamic Discount Logic (Smart/Safe Discounts)
    # High liquidity items (Apple, Consoles) and Stable Goods are suspicious at 70% off. 
    # Use 35-40% for them to find REAL deals (not just scans).
    required_discount = DESCONTO_MIN
    
    high_value_keywords = [
        'iphone', 'ps5', 'rtx', 'ipad', 'macbook', 's23', 's22', 's24', 'galaxy z',
        'camera', 'lente', 'canon', 'sony', 'fujifilm', 'nikon',
        'drone', 'dji', 'gopro',
        'monitor', 'tv', 'oled', 'qled',
        'garmin', 'apple watch',
        'nintendo', 'switch', 'steam deck', 'xbox', 'playstation',
        'jbl', 'bose', 'fender', 'gibson', 'roland', 'yamaha'
    ]
    
    if any(k in produto.lower() for k in high_value_keywords):
        required_discount = 40 # 40% OFF is excellent for these items
    
    limite_compra = int(ref_price * (1 - required_discount/100))
    
    print(f"  REF: R$ {market_price} (Min: {stats.get('price_min',0)}) | ALVO < R$ {limite_compra}")

    # 2. BUSCAR OFERTAS
    ofertas_brutas = [] 
    
    # Scrapers
    fontes = [
        (olx, "OLX"), (facebook_marketplace, "FB"), 
        (shopee_usados, "Shopee"), (enjoei, "Enjoei"), (magalu_usados, "Magalu")
    ]
    
    local_offers = []
    
    def run_scraper(scraper_func, site_name):
        try:
            # Chama scraper passando flag de região
            itens = scraper_func(produto, limite_compra, region_recife=regiao_recife)
            if itens: local_offers.extend(itens)
        except Exception as e: pass

    threads_scraper = []
    for f, name in fontes:
        t = threading.Thread(target=run_scraper, args=(f, name))
        threads_scraper.append(t)
        t.start()
    
    for t in threads_scraper: t.join()
    
    # 3. PROCESSAR
    for o in local_offers:
        if o['link'] in vistos: continue
        
        # Validar IA
        aprovado, motivo = analisar_oferta_ia(o['titulo'], o['preco'], produto, o['link'], o.get('img'))
        
        if aprovado:
            desconto = int((1 - o['preco']/market_price) * 100)
            print(f"{Cor.LIME}  >>> ACHADO: {o['titulo']} - R$ {o['preco']} ({desconto}% OFF){Cor.RST}")
            
            # Formatação segura
            safe_tit = str(o['titulo']).replace('*','').replace('_','').replace('[','').replace(']','')
            
            msg = (f"🔥 *DEAL ALERT* 🔥\n\n📦 {safe_tit}\n"
                   f"💰 *R$ {o['preco']}* (Ref: {market_price})\n"
                   f"📉 *{desconto}% OFF*\n"
                   f"📍 {o['site']}\n"
                   f"🔍 Motivo IA: {motivo}\n"
                   f"🔗 {o['link']}")
            enviar_telegram(msg)
            
            with results_lock:
                results_list.append(o)
                # Salvar no CSV
                try:
                    with open('ofertas.csv', 'a', encoding='utf-8') as f:
                        f.write(f"{o['site']};{o['titulo']};{o['preco']};{o['link']}\n")
                except: pass
        else:
            print(f"{Cor.WARN}  [IA REJECT] {o['titulo']} ({motivo}){Cor.RST}")
            
        vistos.add(o['link'])

def main():
    print(f"{Cor.LIME}--- SCANNER PRO 3.0 ---{Cor.RST}")
    print(f"Modo: {'RECIFE' if regiao_recife else 'BRASIL'} | Desc: {DESCONTO_MIN}%")
    
    enviar_telegram("🤖 Scanner 3.0 Online! Arquitetura Modular + IA Google Lens Forense.")
    
    vistos = set()
    try:
        if os.path.exists('ofertas.csv'):
            with open('ofertas.csv', 'r', encoding='utf-8') as f:
                for line in f:
                    # Tenta pegar link
                    try:
                        parts = line.strip().split(',')
                        if len(parts) > 1: dados = parts
                        else: dados = line.strip().split(';')
                        
                        # Pega o ultimo campo que parece link (começa com http)
                        for p in reversed(dados):
                             if p.startswith('http'):
                                 vistos.add(p)
                                 break
                    except: pass
    except: pass
    
    while True:
        try:
            prods = list(CATEGORIAS_BUSCA)
            random.shuffle(prods)
            # Foco nos 40 primeiros aleatórios
            prods = prods[:40] 
            
            for p in prods:
                worker_produto(p, vistos, threading.Lock(), [])
                time.sleep(2) # Pace
                
            print(f"\n{Cor.CYAN}Ciclo concluido. Aguardando...{Cor.RST}")
            time.sleep(30)
        except Exception as e:
            print(f"Erro Loop: {e}")
            time.sleep(10)

if __name__ == '__main__':
    main()