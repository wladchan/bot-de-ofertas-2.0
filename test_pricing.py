from pricing import get_smart_market_price
from products import CATEGORIAS_BUSCA
import random

def test():
    print("Testing Pricing Logic...")
    
    test_items = ['iPhone 11 64gb', 'PlayStation 4 Slim', 'Monitor 144hz', 'MacBook Air M1', 'Cadeira Gamer']
    
    for item in test_items:
        print(f"\n--- Checking: {item} ---")
        price, source, stats = get_smart_market_price(item)
        print(f"Final Ref Price: R$ {price}")
        print(f"Source: {source}")
        print(f"Stats Data: {stats}")

if __name__ == "__main__":
    test()
