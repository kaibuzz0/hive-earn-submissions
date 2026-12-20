from playwright.sync_api import sync_playwright
from pathlib import Path
import threading,http.server,functools
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(Path(__file__).parent)))
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for width,height in [(390,844),(1280,900)]:
  page=b.new_page(viewport={'width':width,'height':height},color_scheme='light'); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(f'http://127.0.0.1:{server.server_port}');page.locator('.product').first.wait_for();assert page.locator('.product').count()==3
  page.screenshot(path=f'light-{width}.png',full_page=True);page.locator('#theme').click();page.screenshot(path=f'dark-{width}.png',full_page=True)
  page.locator('#search').fill('cup');assert page.locator('.product').count()==1;page.locator('#search').fill('');page.locator('#lang').select_option('2');assert page.locator('html').get_attribute('lang')=='ko';page.locator('.product button').first.click();page.locator('#detailBody select').select_option('1');page.locator('#detailBody button').last.click();assert page.locator('#count').inner_text()=='1';page.locator('#cart').click();assert page.locator('#checkout').is_disabled();page.locator('.line button').last.click();assert page.locator('#count').inner_text()=='2';assert not errors;assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');print(f'PASS {width}: catalog, search, language, variant, cart, checkout guard, layout');page.close()
 b.close()
