"""Rebuild the Fern Studio example history in Example/ from a fresh Pro install."""
from pathlib import Path as P
import tempfile,shutil,sys,json,subprocess as sp
root=P.cwd()
with tempfile.TemporaryDirectory() as tmp:
 d=P(tmp).resolve()/'demo'
 sp.run([sys.executable,'install.py','--pro',str(d)],check=True,stdout=sp.DEVNULL)
 for n in ['index.html','booking.py','probe.py']:shutil.copy(root/'Example'/n,d/n)
 def loop(*args,note=None,ok=True):
    t=sp.run([sys.executable,'-I','.product-framework/loop.py',*args],input=json.dumps(note),encoding='utf-8',cwd=d,capture_output=True)
    assert (t.returncode==0)==ok,t.stderr
 k=d/'product-knowledge'
 cases={'First request':'Confirmed','Repeat request':'Already booked','Closed time':'Unavailable'}
 req=dict(id='REQ-1',intent='Do not let two visitors reserve the same studio hour.',acceptance='A second request for the same hour in one session is rejected.',explanation='The local model remembers reserved hours until it closes.',data='Hours only, in memory. No names.',cost='No paid services.',risk='Separate devices can still book the same hour.',manual='Open the demo and select 10 AM twice.',sources=['booking.py'],tests=['probe.py'],depends=[],expected=cases,claims=cases)
 (k/'04-CHECKS/requirements.json').write_text(json.dumps([req],indent=2))
 note=dict(actor='Example builder',goal='Reserve studio time',change='Drafted the booking rules.',why='The studio has one seat per hour.',limits='No server or persistence.',open='Prevent conflicts across devices.',decision='Should customers be allowed to cancel?',next='Test a repeat booking.',resume='Read REQ-1 and run probe.py')
 loop('save',note=note)
 code=(d/'booking.py').read_text()
 (d/'booking.py').write_text(code.replace('occupied.add(slot)','pass'))
 loop('test','REQ-1',ok=False)
 note.update(change='A repeat request was accepted.',next='Save the chosen time before confirming.')
 loop('save',note=note)
 (d/'booking.py').write_text(code)
 note.update(change='Repeat requests are now rejected in one session.',next='Test two browsers before taking real bookings.')
 loop('save',note=note);loop('test','REQ-1');loop('check')
 for p in [d/'MY-PRODUCT.html',k/'03-PROJECT-MEMORY/CHANGELOG.md',k/'03-PROJECT-MEMORY/SESSION-HANDOFF.md',k/'04-CHECKS/requirements.json',k/'04-CHECKS/RESULTS.md',k/'.founderloop/impact.md']:
    shutil.copy(p,root/'Example'/p.name)
