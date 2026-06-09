import requests
from curl_cffi import requests as cffi_requests
from bs4 import BeautifulSoup
import re
import json
import random
import unicodedata
from products import BLACKLIST_NOVOS

# --- CONFIGURAÇÃO DE REDE ANTIBLOCK ---
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Safari/605.1.15',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/110.0',
]

def get_headers():
    return {
        'User-Agent': random.choice(USER_AGENTS),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
        'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8',
        'Referer': 'https://www.google.com/',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Ch-Ua': '"Not A(Brand";v="99", "Google Chrome";v="121", "Chromium";v="121"',
        'Sec-Ch-Ua-Mobile': '?0',
        'Sec-Ch-Ua-Platform': '"Windows"'
    }

# --- CIDADES GRANDE RECIFE ---
CIDADES_RECIFE = [
    'recife', 'jaboatao', 'jaboatão', 'olinda', 'paulista', 'camaragibe', 
    'sao lourenco', 'são lourenço', 'igarassu', 'abreu e lima', 'cabo', 
    'ipojuca', 'moreno', 'itapissuma'
]

def normalize_text(text):
    if not text: return ""
    return unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('ASCII').lower()

def check_recife_location(text):
    if not text: return False
    text = normalize_text(text)
    CIDADES_NORM = [normalize_text(c) for c in CIDADES_RECIFE]
    return any(c in text for c in CIDADES_NORM)

def clean_price(price_str):
    """
    Robust price cleaner.
    Handles: "R$ 1.200,00", "1200", "1.200", "69,99"
    Returns integer price or None if invalid.
    """
    if not price_str: return None
    try:
        # Remove currency symbols and whitespace
        s = re.sub(r'[^\d.,]', '', price_str)
        
        # Scenario: 1.200,00 OR 69,99 (Brazilian format)
        if ',' in s:
            # Assume comma is decimal separator
            # Remove dots (thousands separators)
            s = s.replace('.', '').replace(',', '.')
            return int(float(s))
        
        # Scenario: 1.200 (Could be 1200 or 1.200 USD)
        # In Brazil, dots are usually thousands separators.
        # But safeguards:
        if '.' in s:
            parts = s.split('.')
            if len(parts[-1]) == 2: 
                # e.g. 69.99 -> likely decimal in US format or bad scrape
                # But we are scraping BR sites usually.
                # If scraping "6.999", it means 6999.
                # If scraping "69.99" (Facebook sometimes), we treat as 69 (int).
                # Heuristic: If dot is followed by 1 or 2 digits, it's ambiguous.
                # If 3 digits (1.000), it's thousands.
                pass 
            
            # Default assumption for BR sites: dot is thousands separator
            s = s.replace('.', '')
            
        return int(float(s))
    except:
        return None

# --- SCRAPERS ---

def olx(query, lim, region_recife=False):
    if region_recife:
        url = f'https://www.olx.com.br/estado-pe/grande-recife?q={query.replace(" ","%20")}&cond=2'
    else:
        url = f'https://www.olx.com.br/brasil?q={query.replace(" ","%20")}&cond=2'
        
    try:
        r = cffi_requests.get(url, headers=get_headers(), impersonate="chrome", timeout=15)
        soup = BeautifulSoup(r.text, 'html.parser')
        
        next_data = soup.find('script', id='__NEXT_DATA__')
        results = []
        
        if next_data:
            try:
                data = json.loads(next_data.string)
                ads = data.get('props', {}).get('pageProps', {}).get('ads', [])
                for ad in ads:
                    if 'price' not in ad or 'title' not in ad: continue
                    tit_lower = ad['title'].lower()
                    if any(x in tit_lower for x in BLACKLIST_NOVOS): continue
                    
                    price = clean_price(ad['price'])
                    if not price: continue
                    
                    if region_recife:
                        loc = ad.get('location', '').lower()
                        if not check_recife_location(loc): continue 

                    img = ad.get('images', [{}])[0].get('url') if ad.get('images') else None

                    if price <= lim and price > (lim * 0.1):
                        results.append({
                            'site': 'OLX', 
                            'titulo': ad['title'], 
                            'preco': price, 
                            'link': ad.get('url', ''),
                            'img': img
                        })
                return results
            except: pass
            
        # Fallback HTML
        cards = soup.find_all('div', {'data-ds-component': 'DS-AdCard'})
        if not cards: cards = soup.find_all('section', {'data-ds-component': 'AdCard'})
        
        for c in cards:
            try:
                tit = c.find('h2').get_text(strip=True)
                if any(x in tit.lower() for x in BLACKLIST_NOVOS): continue
                
                price_str = c.find('h3').get_text()
                price = clean_price(price_str)
                if not price: continue

                link_tag = c.find('a')
                link = link_tag['href'] if link_tag else ''
                
                img_tag = c.find('img')
                img = img_tag['src'] if img_tag else None
                
                if price <= lim and price > (lim * 0.1): 
                    results.append({'site':'OLX','titulo':tit,'preco':price,'link':link, 'img': img})
            except: continue
        return results
    except: return []

def facebook_marketplace(query, lim, region_recife=False):
    """
    Scraper v2 - Mobile Version
    """
    base_url = "https://m.facebook.com/marketplace/recife" if region_recife else "https://m.facebook.com/marketplace/sp"
    
    HEADERS_MOB = {
        'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'pt-BR,pt;q=0.9',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none'
    }
    
    url = f"{base_url}/search/?query={query.replace(' ','%20')}"
    
    try:
        r = cffi_requests.get(url, headers=HEADERS_MOB, impersonate="chrome", timeout=15)
        soup = BeautifulSoup(r.text, 'html.parser')
        
        lista = []
        links = soup.find_all('a', href=re.compile(r'/marketplace/item/'))
        seen = set()
        
        for a in links:
            href = a['href']
            clean_link = "https://www.facebook.com" + href.split('?')[0]
            if clean_link in seen: continue
            seen.add(clean_link)
            
            container = a
            # Try to find image
            img_tag = container.find('img')
            if not img_tag and container.parent:
                 img_tag = container.parent.find('img')
            
            img_url = img_tag.get('src') if img_tag else None

            if container.parent and len(container.parent.text) < 300:
                container = container.parent
                
            full_text = container.get_text(" | ", strip=True) 
            
            # Regex for price (improved)
            # Looks for R$ followed by digits
            match_price = re.search(r'(?:R\$\s?)?(\d{1,3}(?:\.?\d{3})*(?:,\d{2})?)', full_text)
            if not match_price: continue
            
            price_str = match_price.group(1)
            price = clean_price(price_str)
            if not price: continue
            
            # Clean title
            tit_cand = re.sub(r'(?:R\$\s?)?(\d{1,3}(?:\.?\d{3})*(?:,\d{2})?)', '', full_text).replace('|',' ').strip()
            tit = re.sub(r'\s+', ' ', tit_cand)
            if len(tit) > 100: tit = tit[:100]
            
            if len(tit) < 3: continue
            if any(x in tit.lower() for x in BLACKLIST_NOVOS): continue
            
            if price <= lim and price > (lim * 0.1):
                lista.append({'site': 'Facebook', 'titulo': tit, 'preco': price, 'link': clean_link, 'img': img_url})
                
        return lista
    except: return []

def enjoei(query, lim, region_recife=False):
    # Enjoei is mostly national
    url = f'https://www.enjoei.com.br/buscar?q={query.replace(" ","+")}&sort=price_asc'
    try:
        r = cffi_requests.get(url, headers=get_headers(), impersonate="chrome", timeout=15)
        soup = BeautifulSoup(r.text, 'html.parser')
        cards = soup.find_all('div', class_=re.compile('product-card'))
        if not cards: cards = soup.find_all('a', class_=re.compile('product-card'))
        
        lista = []
        for c in cards:
            tit_tag = c.find('h3') or c.find('span', class_=re.compile('title'))
            if not tit_tag: 
                if c.name == 'a' and c.get('title'): tit = c.get('title')
                else: continue
            else: tit = tit_tag.get_text(strip=True)
            
            if any(x in tit.lower() for x in BLACKLIST_NOVOS): continue
            
            price_tag = c.find('span', class_=re.compile('price'))
            if not price_tag: continue
            
            price = clean_price(price_tag.get_text())
            if not price: continue
            
            if c.name == 'a': link = 'https://www.enjoei.com.br' + c['href']
            else:
                a = c.find('a')
                if not a: continue
                link = 'https://www.enjoei.com.br' + a['href']
            
            # Image
            img_tag = c.find('img')
            img = img_tag.get('src') if img_tag else None
            # Enjoei lazy loading sometimes puts url in data-src
            if not img and img_tag and img_tag.get('data-src'):
                img = img_tag.get('data-src')

            if price <= lim and price > (lim * 0.1):
                lista.append({'site': 'Enjoei', 'titulo': tit, 'preco': price, 'link': link, 'img': img})
        return lista
    except: return []

def shopee_usados(query, lim, region_recife=False):
    url = 'https://shopee.com.br/api/v4/search/search_items'
    params = {'by': 'relevancy', 'keyword': query, 'newest': 0, 'limit': 60, 'condition': '2'} 
    try:
        r = requests.get(url, params=params, headers=get_headers(), timeout=10).json()
        lista = []
        for i in r.get('items', []):
            p = i['item_basic']
            if p.get('condition') == 1: continue 
            if any(x in p['name'].lower() for x in BLACKLIST_NOVOS): continue
            
            if region_recife:
                loc = p.get('shop_location', '').lower()
                if 'pernambuco' not in loc and not check_recife_location(loc):
                    continue

            price = p['price']//100_000
            
            img_id = p.get('image')
            img_url = f"https://down-br.img.susercontent.com/file/{img_id}" if img_id else None

            if price <= lim and price > (lim * 0.1):
                link = f"https://shopee.com.br/{p['name'].replace(' ','-')}-i.{p['shopid']}.{p['itemid']}"
                lista.append({'site':'Shopee','titulo':p['name'],'preco':price,'link':link, 'img': img_url})
        return lista
    except: return []

def magalu_usados(query, lim, region_recife=False):
    url = f"https://www.magazineluiza.com.br/busca/{query.replace(' ','+')}/?filtro=condicao-produto:usado"
    try:
        r = cffi_requests.get(url, headers=get_headers(), impersonate="chrome", timeout=15)
        soup = BeautifulSoup(r.text, 'html.parser')
        cards = soup.find_all('li', {'data-testid': 'product-item'})
        if not cards: cards = soup.find_all('a', {'data-testid': 'product-card-container'})
        
        lista = []
        for c in cards:
            try:
                tit = c.find('h2', {'data-testid': 'product-title'}).get_text(strip=True)
                if any(x in tit.lower() for x in BLACKLIST_NOVOS): continue

                price_tag = c.find('p', {'data-testid': 'price-value'})
                if not price_tag: continue
                
                price = clean_price(price_tag.get_text())
                if not price: continue
                
                if c.name == 'a': href = c['href']
                else: href = c.find('a')['href']
                
                if href.startswith('http'): link = href
                else: link = f"https://www.magazineluiza.com.br{href}"
                
                img_tag = c.find('img')
                img = img_tag.get('src') if img_tag else None

                if price <= lim and price > (lim * 0.1):
                    lista.append({'site': 'Magalu', 'titulo': tit, 'preco': price, 'link': link, 'img': img})
            except: continue
        return lista
    except: return []

def get_ml_market_price(query):
    """
    Fetches market price stats from Mercado Libre (Used items).
    """
    q_slug = query.replace(' ','-')
    url = f"https://lista.mercadolivre.com.br/{q_slug}_Condicao_Usado_NoIndex_True"
    
    try:
        r = cffi_requests.get(url, headers=get_headers(), impersonate="chrome", timeout=15)
        soup = BeautifulSoup(r.text, 'html.parser')
        items = soup.find_all('li', class_='ui-search-layout__item')
        if not items: items = soup.select('div.ui-search-result__wrapper')
        
        prices = []
        # Keywords that pollute stats (accessories being sold as main item)
        STATS_BLACKLIST = [
            'capa', 'capinha', 'pelicula', 'cabo', 'fonte', 'caixa', 'manual', 
            'adesivo', 'suporte', 'tecla', 'peca', 'sucata', 'defeito', 'quebrado',
            'para brisa', 'moldura', 'fio', 'para pecas', 'leia', 'lote', 'so a caixa',
            'vazia', 'display', 'screen', 'touch', 'carcaça', 'bateria', 'botão'
        ]

        for c in items:
            tit_tag = c.find('h2') or c.find('a', class_='poly-component__title')
            if not tit_tag: continue
            
            tit_text = tit_tag.get_text().lower()
            if any(x in tit_text for x in BLACKLIST_NOVOS): continue
            
            # Filter noise
            if any(x in tit_text for x in STATS_BLACKLIST): continue
            
            price_tag = c.find('span', class_='andes-money-amount__fraction')
            if not price_tag:
                 pc = c.find('div', class_='poly-price__current')
                 if pc: price_tag = pc.find('span', class_='andes-money-amount__fraction')
            
            if price_tag:
                val_text = price_tag.get_text(strip=True)
                val = clean_price(val_text) # Use robust cleaner
                
                if val and val > 50: # Ignore very low artifacts
                    prices.append(val)
        
        if len(prices) < 3: 
            return {'price_median': 0, 'price_min': 0, 'price_max': 0, 'count': 0, 'raw_prices': []}
        
        # IQR Logic - Enhanced
        data = sorted(prices)
        n = len(data)
        
        def median(lst):
            mid = len(lst) // 2
            if len(lst) % 2 == 0: return (lst[mid-1] + lst[mid]) / 2
            return lst[mid]

        q1_idx = int(n * 0.25)
        q3_idx = int(n * 0.75)
        
        q1 = data[q1_idx]
        q3 = data[q3_idx]
        
        iqr = q3 - q1
        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)
        
        # Sanity check for lower bound
        if lower_bound <= (q1 * 0.1): # If lower bound is too low
            lower_bound = q1 * 0.5 

        clean_prices = [x for x in data if x >= lower_bound and x <= upper_bound]
        
        if not clean_prices:
             final_median = median(data)
        else:
             final_median = median(clean_prices)
             
        return {
            'price_median': int(final_median),
            'price_min': int(lower_bound),
            'price_max': int(upper_bound),
            'count': len(clean_prices),
            'raw_prices': data
        }

    except Exception as e: 
        print(f"Stats Error: {e}")
        return {'price_median': 0, 'price_min': 0, 'price_max': 0, 'count': 0, 'raw_prices': []}
