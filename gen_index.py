#!/usr/bin/env python3
"""Regenerate the PortArchiveNX index from the archive's own records.

Sources (all local, reconciled against the live account):
- ~/workspace/catalogue-mirror/manifest.json
- ~/workspace/catalogue-mirror/github-fill-state.json
- ~/workspace/switch-ports-daily/port-ids.json  (the catalogue pid registry,
  the ONLY pid authority: never mint a pid here, leave it blank when a
  mirror has no registry entry)
- live repo list of the switch-ports-daily GitHub account via gh

Pid mapping: a registry entry matches a mirror when its repo field, or the
owner/repo path inside its url (ports) or source_link (mods), equals the
mirror's original repo, case-insensitive. A repo can carry several pids
(one mirror serving several catalogue entries); list them all.
"""
import json, collections, re, subprocess, os, sys

BASE = '/home/hatch/workspace/catalogue-mirror'
REG = '/home/hatch/workspace/switch-ports-daily/port-ids.json'
OUT = '/home/hatch/workspace/portarchivenx'

def live_repos():
    tok = subprocess.check_output(['gh', 'auth', 'token', '--user', 'switch-ports-daily']).decode().strip()
    env = dict(os.environ, GH_TOKEN=tok)
    out = subprocess.check_output(
        ['gh', 'api', 'user/repos?per_page=100&affiliation=owner', '--paginate',
         '--jq', '.[] | [.name,(.private|tostring),(.size|tostring),.created_at] | @tsv'],
        env=env).decode()
    return [l.split('\t') for l in out.strip().splitlines() if l.strip()]

def path_from_url(u):
    if not u:
        return None
    m = re.search(r'(?:github\.com|gitlab\.com|codeberg\.org)/([^/]+/[^/#?]+)', u)
    return m.group(1).removesuffix('.git').lower() if m else None

def pid_map():
    reg = json.load(open(REG))
    pm = collections.defaultdict(list)
    for pid, e in reg['ports'].items():
        key = (e.get('repo') or '').lower() or path_from_url(e.get('url'))
        if key:
            pm[key].append(pid)
    for pid, e in reg.get('mods', {}).items():
        key = path_from_url(e.get('source_link'))
        if key:
            pm[key].append(pid)
    return pm

def main():
    live = live_repos()
    fs = json.load(open(f'{BASE}/github-fill-state.json'))
    man = json.load(open(f'{BASE}/manifest.json'))
    manmap = {r['repo'].lower(): r for r in man['repos']}
    pm = pid_map()
    giants = {"GhostlyDark/MM-Reloaded", "GhostlyDark/OoT-Reloaded", "niceboat0/CLANNAD-remake-Switch"}
    sha256 = {"KaueSantosOFC/OlympusPort", "Fishnoop/ra3-nx", "Dex793/REDriver2NX", "Fishnoop/Fable-Anniversary-NX"}
    rows = []
    for name, priv, size_kb, created in live:
        e = fs.get(name, {})
        orig = e.get('repo')
        if not orig:
            o, _, r = name.partition('--')
            orig = f"{o}/{r}"
        st, head = e.get('status'), e.get('head') or ''
        if orig in giants:
            status, note = 'Parked', 'Giant repo, parked by owner decision, cache kept offsite'
        elif orig in sha256:
            status, note = 'Parked', 'SHA-256 object format source, GitHub SHA-1 mirror refuses the push'
        elif st == 'done':
            status, note = 'Archived', ''
        elif head:
            status, note = 'Archived', 'Copy holds this head, original repo is gone or unreachable'
        elif st is None:
            status, note = 'File archive', 'Build or file-only project, archived as files with porter credit'
        else:
            status, note = 'Pending fill', 'Mirror created, fill in progress'
        m = manmap.get(orig.lower(), {})
        kr = (m.get('asset_policy') or {}).get('kept_release') or {}
        rows.append(dict(pids=pm.get(orig.lower(), []), original=orig,
                         archive=f"switch-ports-daily/{name}", status=status, note=note,
                         latest_release_kept=kr.get('tag', ''), head=head,
                         size_mb=round(int(size_kb) / 1024, 1), mirror_created=created[:10]))
    rows.sort(key=lambda r: (r['pids'][0] if r['pids'] else 'zzzz', r['original'].lower()))
    cnt = collections.Counter(r['status'] for r in rows)
    total_gb = round(sum(r['size_mb'] for r in rows) / 1024, 1)
    with_pid = sum(1 for r in rows if r['pids'])
    today = subprocess.check_output(['date', '+%B %d, %Y']).decode().strip().replace(' 0', ' ')
    json.dump({"generated": today, "archive_account": "switch-ports-daily",
               "total_repos": len(rows), "total_size_gb": total_gb,
               "counts": dict(cnt), "repos_with_catalogue_pid": with_pid, "repos": rows},
              open(f'{OUT}/archive.json', 'w'), indent=1)
    lines = ["# The archive, full list", "",
             f"Every repository the PortArchiveNX preservation archive holds, as of {today}. "
             f"{len(rows)} private mirror repos under the [switch-ports-daily](https://github.com/switch-ports-daily) archive account, {total_gb} GB in total. Full history in each mirror, latest release only.",
             "",
             "PID is the port's permanent ID in the Switch Ports Daily catalogue registry (port-ids.json), the same ID the catalogue uses. A mirror with several PIDs serves several catalogue entries. A blank PID means the mirror has no registry entry of its own, file archives and the catalogue's own self-mirror are in that case.",
             "",
             "| PID | Original repo | Archive copy | Status | Latest release kept |",
             "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {', '.join(r['pids'])} | [{r['original']}](https://github.com/{r['original']}) | {r['archive']} | {r['status']} | {r['latest_release_kept']} |")
    open(f'{OUT}/ARCHIVE.md', 'w').write('\n'.join(lines) + '\n')
    print(cnt, 'total', len(rows), 'with pid', with_pid, 'size GB', total_gb)

if __name__ == '__main__':
    sys.exit(main())
