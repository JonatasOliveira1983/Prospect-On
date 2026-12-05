import sys
import os
import time
from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1400, "height": 2200})
        
        print("Acessando http://localhost:3000/dashboard...", flush=True)
        page.goto("http://localhost:3000/dashboard", timeout=30000)
        page.wait_for_timeout(3000)
        
        # Clica no primeiro lead para abrir o modal A4
        row = page.locator("tr").filter(has_text="Cidade Ademar").first
        if not row.is_visible():
            row = page.locator("tr").nth(1)
        
        print("Clicando no lead para abrir o modal A4...", flush=True)
        row.click()
        page.wait_for_timeout(3000)
        
        # Localiza os elementos .a4-page
        pages = page.locator(".a4-page").all()
        print(f"Total de páginas .a4-page encontradas: {len(pages)}", flush=True)
        
        for i, pg in enumerate(pages):
            box = pg.bounding_box()
            print(f"Página {i+1}: Largura={box['width']:.1f}px | Altura={box['height']:.1f}px", flush=True)
        
        # Tira screenshot do modal mostrando a transição entre Folha 1 e Folha 2
        screenshot_path = "backend/scratch/a4_modal_transition_check.png"
        page.screenshot(path=screenshot_path)
        print(f"Screenshot salvo em {screenshot_path}", flush=True)
        
        browser.close()

if __name__ == "__main__":
    run()
