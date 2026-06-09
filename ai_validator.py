import os
import time
import json
import requests
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv('GEMINI_API_KEY')

if API_KEY:
    genai.configure(api_key=API_KEY)

def analisar_oferta_ia(titulo, preco, query_original, link, img_url=None):
    if not API_KEY:
        return True, "IA Off (Liberado)"

    # Advanced Forensic Prompt
    prompt_text = f"""
    ROLE: Forensic E-commerce Auditor & Antiques Expert.
    TASK: Analyze this listing to detect SCAMS, MISLEADING TITLES, or ACCESSORIES sold as main products.
    
    CONTEXT:
    - User Query (Target): "{query_original}"
    - Listing Title: "{titulo}"
    - Price: R$ {preco}
    - Image Provided: {"YES" if img_url else "NO"}

    CHECKS:
    1. EXAT MATCH: Does the title match the target? (e.g. strict match logic).
    2. MAIN UNIT CHECK: Is it the ACTUAL DEVICE or just a box, manual, cable, photo? (Reject if "Caixa", "Box", "Foto").
    3. PRICE LOGIC: Is the price suspicious? 
       - If too low (< 10% of market), is it a scam or broken?
       - If "Free" or "R$ 0", reject.
    4. SELLER TYPE: Personal vs Store. Prefer Personal.
    5. IMAGE CHECK (Only if image provided): verify if the image shows the actual product.

    OUTPUT JSON:
    {{
        "aprovado": boolean,
        "confidence": int (0-100),
        "reason": "Short explanation in Portuguese",
        "category": "Product" | "Accessory" | "Scam/Spam"
    }}
    """
    
    model = genai.GenerativeModel('gemini-2.0-flash')
    
    inputs = [prompt_text]
    if img_url:
        try:
            resp = requests.get(img_url, timeout=5)
            if resp.status_code == 200:
                inputs.append({'mime_type': 'image/jpeg', 'data': resp.content})
        except: pass
    
    
    # Updated to a stable model version
    model_name = 'gemini-1.5-flash' 
    
    for _ in range(3):
        try:
            model = genai.GenerativeModel(model_name)
            resp = model.generate_content(inputs)
            if not resp.parts: return False, "Safety Block"
            
            clean = resp.text.replace('```json','').replace('```','').strip()
            # Extract JSON if wrapped in text
            if '{' in clean:
                clean = clean[clean.find('{'):clean.rfind('}')+1]
                
            d = json.loads(clean)
            return d.get('aprovado', False), d.get('reason', 'N/A')
        except Exception as e:
            msg_err = str(e)
            if "429" in msg_err:
                print(f"DEBUG AI: Quota hit for offer analysis, waiting 10s...")
                time.sleep(10)
                continue
            if "404" in msg_err or "not found" in msg_err.lower():
                print(f"DEBUG AI: Model {model_name} not found. Switching to gemini-pro for fallback.")
                model_name = 'gemini-pro'
                continue

            print(f"DEBUG AI ERROR: {msg_err}")
            time.sleep(1)
            
    return True, "IA Error (Pass)"

# Caching for Price Estimation to save Quota
PRICE_CACHE = {}

def estimar_preco_justo_ia(nome_produto):
    if not API_KEY: return None
    
    # Check Cache
    if nome_produto in PRICE_CACHE:
        return PRICE_CACHE[nome_produto]

    # Prompt for Range Estimation
    prompt = f"""
    Expert Proprietary Appraisal for USED market in Brazil.
    Product: "{nome_produto}"
    
    Task: Estimate the Fair Market Value (BRL) for a USED, WORKING condition unit.
    Ignore broken/for parts or "sealed/new" prices.
    
    Output JSON only:
    {{
        "min": int,
        "max": int,
        "avg": int
    }}
    """
    
    for attempt in range(3):
        try:
            model = genai.GenerativeModel('gemini-1.5-flash')
            resp = model.generate_content(prompt)
            text = resp.text.replace('```json','').replace('```','').strip()
            if '{' in text: text = text[text.find('{'):text.rfind('}')+1]
            
            data = json.loads(text)
            
            # Cache the result
            PRICE_CACHE[nome_produto] = data
            return data
            
        except Exception as e:
            if "429" in str(e):
                print(f"DEBUG AI: Quota hit for {nome_produto}, waiting 10s...")
                time.sleep(10) # Wait for quota recovery
                continue
            
            # Print other errors for debug but don't crash
            print(f"DEBUG AI ERROR (Pricing): {e}")
            return None
            
    return None
