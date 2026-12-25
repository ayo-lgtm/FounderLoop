from playwright.sync_api import sync_playwright
from pathlib import Path as P
with sync_playwright() as a:
 b=a.chromium.launch(args=['--no-sandbox'])
 for w in (375,1366):
  p=b.new_page(viewport={'width':w,'height':800})
  errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  def fits():assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),p.url
  p.goto(P('START-HERE.html').resolve().as_uri());fits()
  p.locator('button').click()
  p.locator('a').last.click();fits();assert p.locator('textarea').count()==14;p.locator('button').last.click()
  p.locator('a').last.click();p.locator('a').first.click();fits()
  for expected in ['Confirmed','Already booked']:
   p.get_by_text('10 AM',exact=True).click();assert p.locator('output').inner_text()==expected
  p.locator('a').click();fits()
  p.get_by_text('Features',exact=True).click();p.locator('input').fill('Repeat request');assert p.locator('.panel section:visible').count()==1;fits()
  p.get_by_text('History',exact=True).click();p.locator('summary').first.click();fits()
  assert not errors,errors
  print(w,'pass')
 b.close()
