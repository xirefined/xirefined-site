"""Before publishing the site: every file the page can ask for, and which of them the artifact doesn't have yet (or has
in an older copy). The page names some files outright (src: 'art/...', url(fonts/...)) and builds others in code
(each menu icon, each Compare piece and its game-size copy), so both kinds are listed here.

  python pubcheck.py required          the files the page can ask for (and any missing on disk: an error)
  python pubcheck.py plan              the files to publish with the page: required ones that are new or changed
                                       since the last publish; prints them as the Artifact tool's `files` map
  python pubcheck.py done              after that publish went through: record what was sent
  python pubcheck.py init <dir>        record what the artifact holds, from a folder of its files fetched with the
                                       Artifact tool's read (paths = the required list); required files it lacks
                                       are reported
The record is pubmanifest.json beside this script: published path -> sha256."""
import hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(HERE, 'site')
MAN, PLAN = os.path.join(HERE, 'pubmanifest.json'), os.path.join(HERE, 'pubplan.json')

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def required():
    page = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
    req = {'snapshot.json', 'art/cmp/index.json'}
    # named outright: src/href strings and CSS url(...)
    req |= set(re.findall(r"""['"]((?:art|fonts)/[\w./-]+\.(?:png|svg|json|woff2|otf|txt))['"]""", page))
    req |= set(re.findall(r'url\(((?:art|fonts)/[\w./-]+)\)', page))
    # the menu's and the addons' icons (navIcon(id), icon(m)): every icon navicons.py makes
    req |= {'art/nav/' + f for f in os.listdir(os.path.join(SITE, 'art', 'nav')) if f.endswith('.png')}
    # the setup's sample nameplates: icon: 'name' -> art/name.png
    req |= {f'art/{n}.png' for n in re.findall(r"\bicon: '(\w+)'", page)}
    # Compare: each piece's xihdui picture (key.png) only. The game's side comes from the maintainer's screenshots,
    # never from a smaller copy of xihdui's own: no -game or -16 file is used, and none may be published
    idx = json.load(open(os.path.join(SITE, 'art', 'cmp', 'index.json'), encoding='utf-8'))
    for items in idx.values():
        for it in items:
            req.add(f"art/cmp/{it['key']}.png")
            if it.get('orig'): req.add(f"art/cmp/{it['key']}-orig.png")     # the game's own picture (cmporig.py)
    art = json.loads(re.search(r'const CMP_ART = (\[.*?\]);', page).group(1))
    art += re.findall(r"\[/[^\]]*?/, '(\w+)'\]", re.search(r'const CMP_PIECE = \[(.*?)\];', page, re.S).group(1))
    for k in set(art): req.add(f'art/cmp/{k}.png')
    bad = re.findall(r"-game\.png|-16\.png|'-game'|'-16'", page)
    if bad: print('THE PAGE ASKS FOR A STAND-IN (a smaller copy of xihdui\'s as the game\'s):', set(bad), file=sys.stderr); sys.exit(2)
    req |= {'fonts/' + f for f in os.listdir(os.path.join(SITE, 'fonts')) if f.endswith('.txt')}   # the fonts' licences
    return sorted(req)

def load(p, d):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else d

cmd = sys.argv[1] if len(sys.argv) > 1 else 'plan'
req = required()
missing = [p for p in req if not os.path.exists(os.path.join(SITE, p))]
if cmd == 'required':
    print(json.dumps(req)); print(len(req), 'files', file=sys.stderr)
elif cmd == 'plan':
    man = load(MAN, {})
    todo = [p for p in req if p not in missing and man.get(p) != sha(os.path.join(SITE, p))]
    json.dump(todo, open(PLAN, 'w', encoding='utf-8'))
    print(json.dumps({p: p for p in todo}))
    print(f'{len(todo)} of {len(req)} required files to publish', file=sys.stderr)
elif cmd == 'done':
    man = load(MAN, {}); todo = load(PLAN, [])
    for p in todo: man[p] = sha(os.path.join(SITE, p))
    json.dump(man, open(MAN, 'w', encoding='utf-8'), indent=0, sort_keys=True); os.remove(PLAN)
    print('recorded', len(todo), 'published files;', len(man), 'in the record')
elif cmd == 'init':
    got = sys.argv[2]; man = {}; lacks = []
    for p in req:
        f = os.path.join(got, p)
        if os.path.exists(f): man[p] = sha(f)
        else: lacks.append(p)
    json.dump(man, open(MAN, 'w', encoding='utf-8'), indent=0, sort_keys=True)
    stale = [p for p in man if os.path.exists(os.path.join(SITE, p)) and man[p] != sha(os.path.join(SITE, p))]
    print(f'the artifact holds {len(man)} of {len(req)} required files')
    print('it lacks:', lacks); print('older copy than on disk:', stale)
if missing:
    print('NOT ON DISK (the page asks for them):', missing, file=sys.stderr); sys.exit(1)
