"""Drive the kit's pages in Chromium at phone and desktop widths.

Needs Playwright for Python with Chromium. Set CHROMIUM_PATH to use an existing browser binary.
"""
import os
from pathlib import Path as P
from playwright.sync_api import sync_playwright

ROOT = P(__file__).resolve().parent
url = lambda name: (ROOT / name).as_uri()

with sync_playwright() as pw:
    options = {'args': ['--no-sandbox']}
    if os.environ.get('CHROMIUM_PATH'):
        options['executable_path'] = os.environ['CHROMIUM_PATH']
    browser = pw.chromium.launch(**options)
    for width in (375, 1366):
        ctx = browser.new_context(viewport={'width': width, 'height': 800})
        ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
        p = ctx.new_page()
        errors = []
        p.on('pageerror', lambda e: errors.append(str(e)))

        def fits():
            assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'), p.url

        def clipboard():
            return p.evaluate('navigator.clipboard.readText()')

        # Front door: three paths, each Lite/Pro button reveals its own setup message.
        p.goto(url('START-HERE.html')); fits()
        assert p.locator('#setup').is_hidden()
        p.get_by_role('button', name='Set up Lite').click()
        text = p.locator('#prompt').input_value()
        assert 'install.py --dry-run' in text and '--pro' not in text and 'Lite' in text
        p.get_by_role('button', name='Set up Pro').click()
        assert '--pro --dry-run' in p.locator('#prompt').input_value()
        p.locator('#copy').click()
        assert '--pro' in clipboard()
        assert p.locator('#path-pro').get_attribute('aria-current') == 'true'
        fits()

        # Handbook: 15 prompts, path table links, copy works.
        p.get_by_role('link', name='Open the handbook →').click(); fits()
        assert p.locator('textarea').count() == 15
        p.locator('#jump').select_option('p11')
        assert p.evaluate('location.hash') == '#p11'
        p.locator('#p4 .copy').click()
        assert '02-PLAN' in clipboard()
        p.get_by_role('link', name='Open the Notebook').click(); fits()

        # Notebook: write idea, examples, copy messages, paste a handoff, survive reload.
        p.evaluate('localStorage.clear()'); p.reload()
        p.locator('#what').fill('A booking page for a yoga studio')
        p.locator('#never').fill('Show one client another client\'s bookings')
        p.get_by_label('EX-1 Try this').fill('Book 10 AM twice')
        p.get_by_label('EX-1 Expected result').fill('Second request refused')
        p.locator('#today').fill('Add the booking form')
        p.locator('#copy-start').click()
        start = clipboard()
        assert 'A booking page for a yoga studio' in start and 'EX-1: Try: Book 10 AM twice' in start and 'TODAY I WANT TO: Add the booking form' in start
        p.locator('#copy-end').click()
        assert 'Decision needed:' in clipboard() and 'EX-1:' in clipboard()
        p.locator('#copy-prove').click()
        assert 'Prove example EX-1' in clipboard()
        p.locator('#paste').fill('Goal: bookings\nChanged: added form\nWhy: owner asked\nTested: tried 10 AM twice\nNot covered: two phones\nOpen problems: none\nDecision needed: allow cancelling?\nNext step: add storage\nEX-1: second request was refused')
        p.locator('#add-handoff').click()
        assert 'Handoff saved, 1 example result' in p.locator('#status').inner_text()
        assert 'second request was refused' in p.get_by_label('EX-1 What actually happened').input_value()
        p.locator('#paste').fill('<img src=x onerror=alert(1)>')
        p.locator('#add-handoff').click()
        assert 'Missing:' in p.locator('#status').inner_text() and p.locator('.entry img').count() == 0
        p.reload()
        p.wait_for_function("document.getElementById('what').value === 'A booking page for a yoga studio'", timeout=5000)
        assert p.locator('#handoffs .entry').count() == 2
        fits()

        # Example app and its dashboard.
        p.goto(url('START-HERE.html'))
        p.get_by_role('link', name='Try the example →').click(); fits()
        for expected in ['Confirmed', 'Already booked']:
            p.get_by_text('10 AM', exact=True).click()
            assert p.locator('output').inner_text() == expected
        p.get_by_role('link', name='Review the evidence →').click(); fits()
        p.get_by_text('Features', exact=True).click()
        p.locator('input').fill('Repeat request')
        assert p.locator('.panel section:visible').count() == 1; fits()
        p.get_by_text('History', exact=True).click()
        p.locator('summary').first.click(); fits()
        assert not errors, errors
        print(width, 'pass')
        ctx.close()
    browser.close()
