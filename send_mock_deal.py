from universal_scan import enviar
import time

def send_mock():
    # Simulating a captured deal
    item = {
        'titulo': 'PlayStation 5 Slim 1TB Edição Digital',
        'preco': 3499.00,
        'market_price': 3999.00,
        'link': 'https://www.mercadolivre.com.br/exemplo-ps5',
        'site': 'ML'
    }
    
    desc = 13
    
    # Send explanatory message first
    print("Enviando aviso de bloqueio...")
    enviar("⚠️ *Aviso de Debug*\n\nTentei capturar anúncios reais, mas recebi bloqueio (Erro 403) dos sites (ML/OLX/Shopee). Isso é comum em bots sem proxy residencial.\n\n👇 *Abaixo, uma simulação de como a oferta chegaria:*")
    
    time.sleep(1)
    
    print("Enviando oferta simulada...")
    safe_title = item['titulo']
    msg = (f"🔥 *OFERTA DETECTADA (Simulação)*\n\n"
           f"📦 {safe_title}\n"
           f"💰 *R$ {item['preco']:.2f}* (Méd: R${item['market_price']:.0f})\n"
           f"📉 {desc}% OFF\n"
           f"🔗 {item['link']}")
    
    enviar(msg)
    print("✅ Enviado.")

if __name__ == '__main__':
    send_mock()
