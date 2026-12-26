"""Install an unused copy into a new folder or a clean existing Git root."""
from pathlib import Path as P
import subprocess as sp, sys, shutil, argparse
parser=argparse.ArgumentParser()
parser.add_argument('project',type=P)
parser.add_argument('--dry-run',action='store_true')
args=parser.parse_args()
base=P(__file__).resolve().parent
src=base/'Template'
dst=args.project.resolve()
def stop(msg):sys.exit('Stopped. '+msg)
if not shutil.which('git') or sys.version_info<(3,10):stop('Install Git and Python 3.10 or newer.')
if dst==base or base in dst.parents or dst in base.parents:stop('Choose a project outside the distribution folder.')
if (src/'product-knowledge/16-AUDIT-HISTORY/events.jsonl').stat().st_size:stop('Use a fresh, blank distribution.')
def git(*a):return sp.run(['git','-C',str(dst),*a],capture_output=True,text=True)
existing=dst.exists()
if existing and not dst.is_dir():stop('Choose a folder.')
if existing and any(dst.iterdir()):
    if git('rev-parse','--show-toplevel').returncode or P(git('rev-parse','--show-toplevel').stdout.strip()).resolve()!=dst:stop('Use a clean Git project root or an empty folder.')
    status=git('status','--porcelain')
    if status.returncode or status.stdout:stop('Preserve pending work first. Use a clean branch.')
new=not (dst/'.git').exists()
if new:
    ancestor=dst
    while not ancestor.exists():ancestor=ancestor.parent
    if sp.run(['git','-C',str(ancestor),'rev-parse','--show-toplevel'],capture_output=True).returncode==0:stop('Avoid a nested repository.')
files=[p for p in src.rglob('*') if p.is_file() and '__pycache__' not in p.parts and '.git' not in p.parts]
if not files:stop('Template missing.')
for p in files:
    q=dst/p.relative_to(src)
    if p.is_symlink() or q.exists() or q.is_symlink() or q.resolve()!=q:stop(f'Conflict at {q}. No changes made. Merge instructions manually on a separate branch.')
print('Planned new files:',len(files))
if args.dry_run:sys.exit()
if not new:
    index = sp.run(['git', '-C', str(dst), 'ls-files', '--stage', '-z'], capture_output=True)
    if index.returncode:
        stop('Cannot inspect the Git index.')
    if index.stdout:
        scan = sp.run([sys.executable, '-I', str(src/'.product-framework/security.py')], cwd=dst)
        if scan.returncode:
            stop('Review the credential check in Template folder 08. No files copied.')
dst.mkdir(parents=True,exist_ok=True)
if new:sp.run(['git','init','-q',str(dst)],check=True)
for p in files:
    q=dst/p.relative_to(src)
    q.parent.mkdir(exist_ok=True,parents=True)
    with q.open('xb') as f:f.write(p.read_bytes())
for action in ['sync','check']:
    sp.run([sys.executable,'-I','.product-framework/loop.py',action],cwd=dst,check=True)
print('Installed. Open',dst/'MY-PRODUCT.html','· Monitoring is opt-in. No files committed.')
