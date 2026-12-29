"""Drive the kit's pages in Chromium at phone and desktop widths.

Needs Playwright for Python with Chromium. Set CHROMIUM_PATH to use an existing browser binary.
"""
import importlib.util, os, sys
from pathlib import Path as P
from playwright.sync_api import sync_playwright

ROOT = P(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('plan_check', ROOT/'GitHub/.github/founderloop/plan_check.py')
plan_check = importlib.util.module_from_spec(spec); sys.dont_write_bytecode = True; spec.loader.exec_module(plan_check)
url = lambda name: (ROOT / name).as_uri()

import functools, http.server, json, threading
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT / 'Lite')))
threading.Thread(target=srv.serve_forever, daemon=True).start()
seed = {p.relative_to(ROOT / 'Lite').as_posix(): p.read_text(encoding='utf8') for p in (ROOT / 'Lite/product-knowledge').rglob('*.md')}
# The folder picker cannot be automated, so the page is given a private browser folder holding a blank notebook.
STUB='''async()=>{const root=await navigator.storage.getDirectory();for await(const k of root.keys())await root.removeEntry(k,{recursive:true});
const proj=await root.getDirectoryHandle('my-app',{create:true});
for(const [path,text] of Object.entries(SEED)){let d=proj;const parts=path.split('/');for(const x of parts.slice(0,-1))d=await d.getDirectoryHandle(x,{create:true});const w=await(await d.getFileHandle(parts.at(-1),{create:true})).createWritable();await w.write(text);await w.close()}
window.showDirectoryPicker=async()=>proj;window.__read=async path=>{let d=proj;const parts=path.split('/');for(const x of parts.slice(0,-1))d=await d.getDirectoryHandle(x);return (await(await d.getFileHandle(parts.at(-1))).getFile()).text()};
window.__write=async(path,text)=>{let d=proj;const parts=path.split('/');for(const x of parts.slice(0,-1))d=await d.getDirectoryHandle(x,{create:true});const w=await(await d.getFileHandle(parts.at(-1),{create:true})).createWritable();await w.write(text);await w.close()}}'''.replace('SEED',json.dumps(seed))

with sync_playwright() as pw:
    options = {'args': ['--no-sandbox']}
    if os.environ.get('CHROMIUM_PATH'):
        options['executable_path'] = os.environ['CHROMIUM_PATH']
    for width in (320, 375, 1366):
        browser = pw.chromium.launch(**options)  # a fresh browser for each width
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
        assert p.evaluate('localStorage.length') == 0  # each pass starts with empty storage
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
        p.evaluate('copies')  # a person never reloads within milliseconds of a click
        p.reload()
        p.wait_for_function("document.getElementById('what').value === 'A booking page for a yoga studio'", timeout=5000)
        # If the browser drops its main store, the notebook comes back from the second copy.
        p.evaluate('copies')  # wait until the second copy is on disk
        p.evaluate("localStorage.removeItem('founderloop-notebook-v1')"); p.reload()
        p.wait_for_function("document.querySelectorAll('#handoffs .entry').length === 2 && document.getElementById('what').value === 'A booking page for a yoga studio'", timeout=5000)
        fits()

        # Project notebook page: fill in the idea, approve a proposal, refuse to overwrite the AI's edits.
        p.goto(f'http://127.0.0.1:{srv.server_port}/MY-NOTEBOOK.html'); p.evaluate('('+STUB+')()')
        p.locator('#connect').click()
        p.get_by_role('heading',name='Your next step: 1 · My idea').wait_for()
        fits()
        p.get_by_role('button',name='Fill this in now').click()
        p.get_by_label('What am I building?').fill('A booking page\n# not a heading')
        p.get_by_label('Who is it for?').fill('My clients'); p.get_by_label('Who is it for?').blur()
        p.evaluate('queue')
        idea=p.evaluate("__read('product-knowledge/01-MY-IDEA/IDEA.md')")
        assert '## What am I building?\n> Example' in idea and 'A booking page\n\\# not a heading\n' in idea and 'My clients' in idea and idea.count('## ')==10, idea
        fits()
        # proposals: AI adds one on disk, founder approves
        prop='product-knowledge/03-PROJECT-MEMORY/PROPOSALS.md'
        t=p.evaluate(f"__read('{prop}')").replace('| | | | | | | |','| P-1 | Add rate limiting | Stops abuse \\| spam | Low | Security review | proposed | |')
        p.evaluate("([a,b])=>__write(a,b)",[prop,t]); p.locator('#refresh').click(); p.evaluate('queue')
        p.get_by_role('button',name='Waiting for me (1)').click()
        assert p.get_by_label('P-1 · Why it helps').input_value()=='Stops abuse | spam'
        p.get_by_role('button',name='Approve P-1').click()
        p.get_by_role('button',name='Undo my decision on P-1').wait_for(); p.evaluate('queue')
        now=p.evaluate(f"__read('{prop}')")
        assert '| approved | 20' in now and 'by the founder' in now and 'Stops abuse \\| spam' in now and 'Last review: never' in now, now
        # The approval is signed in the browser, and the GitHub check accepts it. Forgeries fail.
        signs=lambda:(p.evaluate("__read('product-knowledge/03-PROJECT-MEMORY/APPROVAL-KEY.json')"),p.evaluate("__read('product-knowledge/03-PROJECT-MEMORY/APPROVALS.jsonl')"))
        p.get_by_text('✓ Signed by you on').wait_for()
        keyfile,entries=signs(); pub=plan_check.read_key(keyfile); entry=json.loads(entries); cell=plan_check.rows(now)['P-1']
        good=plan_check.decisions(pub,entries)
        assert good['P-1']['decision']=='approved' and good['P-1']['wording']==plan_check.wording(cell)
        assert plan_check.fingerprint(pub) in p.locator('#key').inner_text()
        for change in ({'id':'P-9'},{'decision':'rejected'},{'at':'2099-01-01'},{'wording':'0'*64},{'sig':'A'*86},{'sig':None}):
            assert not plan_check.decisions(pub,json.dumps({**entry,**change})), change
        assert p.evaluate("kv('key:'+name).then(k=>k.secret.extractable)") is False
        # conflict: file changes on disk while page holds old copy
        p.evaluate("([a,b])=>__write(a,b)",[prop,now.replace('Add rate limiting','Add limits')])
        p.get_by_role('button',name='Undo my decision on P-1').click()
        p.evaluate('queue'); assert 'changed by someone else' in p.locator('#status').inner_text()
        assert 'approved' in p.evaluate(f"__read('{prop}')")
        # requests table: add row, script text is inert
        p.get_by_role('button',name='My journey').click(); p.get_by_role('button',name='2 My requests and bugs').click()
        p.get_by_role('button',name='+ Add one').click(); p.evaluate('queue')
        p.get_by_label('What I want, in my words').fill('<img src=x onerror=alert(1)> booking form'); p.get_by_label('What I want, in my words').blur()
        p.evaluate('queue')
        assert p.locator('#view img').count()==0 and 'booking form |' in p.evaluate("__read('product-knowledge/01-MY-IDEA/REQUESTS.md')")
        p.get_by_role('button',name='What happened').click(); p.get_by_role('button',name='Map').click(); fits()

        # The page checks the AI's report against the files that really changed.
        put=lambda path,text:p.evaluate("([a,b])=>__write(a,b)",[path,text])
        log='product-knowledge/03-PROJECT-MEMORY/HANDOFF-LOG.md'
        put('.git/config','[remote "origin"]\n\turl = https://github.com/acme/shop.git\n'); put('.git/HEAD','ref: refs/heads/main\n')
        put('app.py','print("hi")\n'); put('hidden.py','x = 1\n'); put('node_modules/lib/a.js','1')
        put(log,p.evaluate(f"__read('{log}')").replace('### Not started yet','### '+p.evaluate('TODAY')+' · Test AI\nGoal: greet\nChanged: added a greeting\nWhere:\n- `app.py` lines 1-3: says hello to the visitor\n- `ghost.py`: charges the card\n- `product-knowledge/01-MY-IDEA/REQUESTS.md`: marked the request done\nTested: ran it\nOpen problems: none\nDecision needed: Which colour?\n\n### Not started yet'))
        p.locator('#refresh').click(); p.evaluate('queue')
        p.get_by_role('button',name='My journey').click()
        assert '1 file(s) changed without being mentioned. 1 file(s) were named but did not change.' in p.locator('#view').inner_text()
        p.get_by_role('button',name='See what does not match').click()
        box=p.locator('#truth').inner_text()
        quiet,wrong,ok=(box.index(x) for x in ('does not mention it','not changed since then','explained in the report'))
        assert 'REQUESTS.md' not in box  # notebook files are not code and are never reported as missing changes
        assert quiet<box.index('hidden.py')<wrong<box.index('ghost.py')<ok<box.index('app.py') and 'node_modules' not in box and 'says hello to the visitor' in box, box
        # Exact changed lines, a report that points to the wrong lines, and hidden secrets.
        put('app.py',''.join(f'line {i}\n' for i in range(1,61))); put('.env','KEY=topsecretvalue\n'); p.locator('#refresh').click(); p.evaluate('queue')
        p.evaluate("watchFromNow()"); assert p.evaluate("'app.py' in copies && !('.env' in copies)")
        put('app.py',''.join('api_key = "abcdef123456"\n' if i==40 else f'line {i}\n' for i in range(1,61))); put('.env','KEY=othersecretvalue\n'); put('hidden.py','x = 2\n')
        p.locator('#refresh').click(); p.evaluate('queue')
        li=p.locator('#truth li',has_text='app.py').last
        assert 'the change is at lines 40.' in li.inner_text(), li.inner_text()
        li.locator('summary').click(); assert '1 line(s) added, 1 removed' in li.inner_text() and '- line 40' in li.inner_text() and '+ 40 api_key' in li.inner_text() and 'line 20' not in li.inner_text()
        assert 'topsecret' not in p.locator('#view').inner_text() and 'othersecret' not in p.locator('#view').inner_text()
        # Blind second opinion: real changes only, no report, no secrets; then compared side by side.
        p.get_by_role('button',name='1. Copy the changes for a different AI').click(); msg=clipboard()
        assert '- line 40' in msg and '[hidden]' in msg and 'abcdef123456' not in msg and 'says hello' not in msg and '.env' in msg and 'secretvalue' not in msg, msg
        p.get_by_label('2. Paste what the other AI answered').fill('It stores a key. <b>x</b>'); p.get_by_label('2. Paste what the other AI answered').blur()
        p.get_by_role('button',name='They do not match').click()
        p.get_by_role('button',name='Copy a message asking my AI to settle it').click()
        assert 'It stores a key.' in clipboard() and 'says hello to the visitor' in clipboard() and p.locator('#blind b b').count()==0
        fits()
        assert p.locator('#truth a').last.get_attribute('href')=='https://github.com/acme/shop/blob/main/app.py#L1-L3'
        p.get_by_role('button',name='Copy a message asking my AI to explain').click()
        assert 'hidden.py' in clipboard() and 'app.py' not in clipboard()
        p.get_by_role('button',name='Copy a brief for an engineer').click()
        assert 'What the product is: A booking page' in clipboard() and 'github.com/acme/shop' in clipboard() and '`app.py` lines 1-3' in clipboard()
        fits()
        p.get_by_role('button',name='I have checked these. Start watching from now').click()
        p.wait_for_function("!document.getElementById('truth').textContent.includes('hidden.py')")
        assert 'ghost.py' in p.locator('#truth').inner_text()

        # An approval or an idea change that did not come from this page is flagged and can be undone.
        idea_path='product-knowledge/01-MY-IDEA/IDEA.md'
        mine=p.evaluate(f"__read('{idea_path}')")
        put(idea_path,mine.replace('My clients','Everyone on earth'))
        put(prop,p.evaluate(f"__read('{prop}')").replace('| approved |','| approved |',1)+'| P-2 | Sell user data | Money | High | AI | approved | 2026-01-01 by the founder |\n')
        p.locator('#refresh').click(); p.evaluate('queue')
        p.get_by_role('button',name='Waiting for me').click()
        guard=p.locator('#guard').inner_text()
        assert 'P-2 · Sell user data' in guard and 'Before: My clients' in guard and 'Now: Everyone on earth' in guard and 'P-1 · Add limits was reworded after you decided' in guard, guard
        p.get_by_role('button',name='No, undo P-2').click(); p.get_by_role('button',name='No, undo P-2').wait_for(state='detached'); p.evaluate('queue')
        p.get_by_role('button',name='Yes, I decided P-1').click(); p.get_by_role('button',name='Yes, I decided P-1').wait_for(state='detached')
        p.get_by_role('button',name='Put my idea text back').click(); p.evaluate('queue')
        assert '| P-2 | Sell user data | Money | High | AI | proposed |' in p.evaluate(f"__read('{prop}')")
        got=p.evaluate(f"__read('{idea_path}')")
        assert got==mine and p.locator('#guard').count()==0, (got==mine, p.locator('#guard').count() and p.locator('#guard').inner_text(), p.evaluate(f"__read('{prop}')")[-400:])
        # Someone swaps the key: the page notices, refuses to sign, and the founder takes back control.
        put('product-knowledge/03-PROJECT-MEMORY/APPROVAL-KEY.json',json.dumps({'x':json.loads(keyfile)['y'],'y':json.loads(keyfile)['x']}))
        p.locator('#refresh').click(); p.evaluate('queue')
        assert 'is not yours' in p.locator('#key').inner_text()
        before=signs()[1]; p.get_by_role('button',name='Approve P-2').click(); p.evaluate('queue')
        assert signs()[1]==before and 'not the one in this browser' in p.locator('#status').inner_text()
        p.once('dialog',lambda d:d.accept()); p.get_by_role('button',name='Use this browser’s key').click(); p.get_by_text('Your approvals are signed with a key').wait_for()
        assert json.loads(signs()[0])['x']==json.loads(keyfile)['x']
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
        browser.close()

    # Browsers that cannot write files still show the notebook, read-only.
    browser = pw.chromium.launch(**options)
    v=browser.new_page(); v.add_init_script('delete window.showDirectoryPicker; delete Window.prototype.showDirectoryPicker')
    v.goto(f'http://127.0.0.1:{srv.server_port}/MY-NOTEBOOK.html')
    v.locator('#pick').set_input_files(str(ROOT/'Lite'))
    v.get_by_role('heading',name='Your next step: 1 · My idea').wait_for()
    v.get_by_role('button',name='Fill this in now').click()
    v.get_by_label('What am I building?').fill('x'); v.get_by_label('What am I building?').blur()
    assert 'can only show your notebook' in v.locator('#status').inner_text()
    assert v.evaluate('document.documentElement.scrollWidth <= innerWidth')
    print('view only pass')
    browser.close()
