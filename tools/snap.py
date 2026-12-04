"""The wireframe's snapshot of the repos, for the preview (the hosted site reads the same files live): for each addon,
main's head and docs, the latest release tag's player docs, and the bug-report form's title. Reads with git only.
  python snap.py   -> site/snapshot.json"""
import os, json, re, subprocess, datetime

FFXI = os.environ.get('XIREFINED_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # (the folder holding the addon repos: this repo's parent)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = FFXI
MODS = ['xihdui', 'ximap', 'xirange', 'xiperf', 'xiwide', 'imguiscale', 'xikeys']
# every doc the site shows, per audience; files a repo doesn't have are skipped
PLAYER = ['README.md', 'docs/commands.md', 'docs/features.md', 'docs/flags.md', 'docs/fonts.md', 'CHANGELOG.md']
DEV = ['CONTRIBUTING.md', 'TECHNICAL.md', 'ASSETS.md', 'docs/ASSET_RULES.md', 'docs/PROTOCOL.md', 'docs/RELEASING.md']

def git(repo, *args):
    r = subprocess.run(['git', '-C', os.path.join(FF, repo), *args], capture_output=True)
    return r.stdout.decode('utf-8') if r.returncode == 0 else None

def show(repo, ref, path): return git(repo, 'show', f'{ref}:{path}')

def head(repo, ref='main'):
    out = git(repo, 'log', '-1', '--format=%h|%cd|%s', '--date=short', ref)
    if not out: return {}
    h, d, s = out.strip().split('|', 2)
    return {'sha': h, 'date': d, 'subject': s}

def changelog_top(text, n=8):
    parts = re.split(r'(?m)^(?=## )', text)
    return parts[0] + ''.join(parts[1:n + 1])

snap = {'taken': datetime.date.today().isoformat(), 'repos': {}}
for m in MODS:
    d = {'head': head(m), 'files': {}, 'docs': [], 'release': None}
    for p in PLAYER + DEV:
        t = show(m, 'main', p)
        if t is None: continue
        d['files'][p] = changelog_top(t) if p == 'CHANGELOG.md' else t
        if p != 'CHANGELOG.md': d['docs'].append({'path': p, 'who': 'players' if p in PLAYER else 'contributors'})
    tag = (git(m, 'tag', '--sort=-creatordate') or '').split()
    if tag:
        tag = tag[0]
        rel = {'tag': tag, 'date': (git(m, 'log', '-1', '--format=%cd', '--date=short', tag) or '').strip(), 'files': {}}
        for p in PLAYER:
            t = show(m, tag, p)
            if t is not None: rel['files'][p] = changelog_top(t) if p == 'CHANGELOG.md' else t
        # the release's zips, as GitHub lists them on the hosted site (name and size), from the newest folder of
        # prepared releases that holds this version's (<FFXI>\releases\<date>\); none if not prepared here
        ver, rel['assets'] = tag.lstrip('v'), []
        rdir = os.path.join(FF, 'releases')
        for day in sorted(os.listdir(rdir), reverse=True) if os.path.isdir(rdir) else []:
            zs = [z for z in os.listdir(os.path.join(rdir, day)) if re.fullmatch(rf'{re.escape(m)}-{re.escape(ver)}(-windower)?\.zip', z)]
            if zs:
                rel['assets'] = [{'name': z, 'size': os.path.getsize(os.path.join(rdir, day, z))} for z in sorted(zs)]; break
        d['release'] = rel
    # the changes on main waiting for the next release: one changes/<name>.md per change (the release gathers them
    # into CHANGELOG.md); the folder's README.md says how to write one, so it is left out
    names = (git(m, 'ls-tree', '--name-only', 'main', 'changes/') or '').split()
    d['changes'] = [{'name': p.split('/')[-1], 'text': show(m, 'main', p)} for p in names
                    if p.endswith('.md') and p != 'changes/README.md']
    bug = show(m, 'main', '.github/ISSUE_TEMPLATE/bug.yml')
    if bug:
        nm = re.search(r'(?m)^name:\s*(.+)$', bug)
        d['bugform'] = {'file': 'bug.yml', 'name': nm.group(1).strip().strip('"\'') if nm else 'Bug report'}
    snap['repos'][m] = d
snap['repos']['.github'] = {'head': head('.github'), 'files': {'README.md': show('.github', 'main', 'README.md')}}
out = os.path.join(HERE, 'site', 'snapshot.json')
json.dump(snap, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print('snapshot', os.path.getsize(out) // 1024, 'KB, taken', snap['taken'])
for m in MODS:
    r = snap['repos'][m]
    print(m, r['head'].get('sha'), 'docs:', len(r['docs']), 'release:', (r['release'] or {}).get('tag'), 'zips:', [(a['name'], a['size']) for a in (r['release'] or {}).get('assets', [])], 'bug form:', 'bugform' in r)
