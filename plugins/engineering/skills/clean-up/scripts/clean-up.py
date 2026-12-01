#!/usr/bin/env python3
import argparse, glob, json, os, re, shutil, subprocess, time

p = argparse.ArgumentParser(description="Sort every branch, worktree, remote branch, and .scratch entry under the roots "
                            "into REMOVE, REVIEW, or KEEP, one line each with the reason.")
p.add_argument("--root", action="append", help="folder whose child repos and .scratch folders to clean (default ~/Code)")
p.add_argument("--keep", action="append", default=[], help="path or branch name to leave alone")
p.add_argument("--keep-file", help="file with one --keep item per line")
p.add_argument("--days", type=float, default=7, help="a .scratch entry is old after this many days untouched")
p.add_argument("--apply", action="store_true", help="remove what the dry run marks REMOVE")
a = p.parse_args()
roots = [os.path.realpath(os.path.expanduser(r)) for r in (a.root or ["~/Code"])]
items = a.keep + (open(a.keep_file).read().splitlines() if a.keep_file else [])


def resolve(k):
    for path in [os.path.expanduser(k)] + [os.path.join(r, k) for r in roots]:
        if "/" in k and os.path.exists(path):
            return os.path.realpath(path)
    return k


keep = {resolve(k.strip()) for k in items if k.strip()}


def run(*cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def git(repo, *args):
    return run("git", "-C", repo, *args)


def ancestor(repo, a_, b):
    return subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", a_, b], capture_output=True).returncode == 0


def under(path, base):
    return path == base or path.startswith(base.rstrip("/") + "/")


def kept_path(path):
    return any(under(path, k) or under(k, path) for k in keep if k.startswith("/"))


def in_use():
    text = run("lsof", "-a", "-d", "cwd", "-Fn") or ""
    paths = {l[1:] for l in text.splitlines() if l.startswith("n/")}
    for f in glob.glob(os.path.expanduser("~/Library/LaunchAgents/*.plist")) + glob.glob(os.path.expanduser("~/.config/systemd/user/*")):
        paths |= set(re.findall(r"(/[^<>\"'\s]+)", open(f, errors="ignore").read()))
    paths |= set(re.findall(r"(/[^\s'\"]+)", run("crontab", "-l") or ""))
    return {os.path.realpath(x) for x in paths}


busy = in_use()


def busy_path(path):
    return any(under(b, path) for b in busy)


rows = []


def out(action, kind, repo, item, why, size=0, **extra):
    rows.append(dict(action=action, kind=kind, repo=repo, item=item, why=why, size=size, **extra))


def prs_for(repo):
    data = run("gh", "pr", "list", "--author", "@me", "--state", "all", "--limit", "1000",
               "--json", "number,state,headRefName,headRefOid", cwd=repo)
    by = {}
    for pr in json.loads(data or "[]"):
        by.setdefault(pr["headRefName"], []).append(pr)
    return by


def has_commit(repo, sha):
    return git(repo, "cat-file", "-e", sha + "^{commit}") is not None or git(repo, "fetch", "-q", "origin", sha) is not None


def dead_by_pr(repo, tip, prs):
    for pr in prs:
        if pr["state"] in ("MERGED", "CLOSED") and has_commit(repo, pr["headRefOid"]) and ancestor(repo, tip, pr["headRefOid"]):
            return f"PR #{pr['number']} {pr['state'].lower()}"
    return None


def dead_by_sha(repo, tip):
    found = run("gh", "pr", "list", "--state", "all", "--search", tip, "--json", "number,state,headRefOid", cwd=repo)
    return dead_by_pr(repo, tip, json.loads(found or "[]"))


def landed(repo, default, ref):
    tree = git(repo, "merge-tree", "--write-tree", default, ref)
    return tree is not None and tree.splitlines()[0] == git(repo, "rev-parse", default + "^{tree}")


repos = sorted({os.path.dirname(g) for r in roots for g in glob.glob(os.path.join(r, "*", ".git")) if os.path.isdir(g)})
scratch_dirs, removed_wts = set(), set()

for repo in repos:
    name = os.path.basename(repo)
    remote = "origin" in (git(repo, "remote") or "").split()
    if remote:
        git(repo, "fetch", "-q", "--prune", "origin")
    default = git(repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD") if remote else None
    default = default or next((b for b in ("main", "master") if git(repo, "rev-parse", "-q", "--verify", b)), None)
    if not default:
        continue
    default_name = default.removeprefix("origin/")
    prs = prs_for(repo) if remote else {}
    me = set((git(repo, "config", "--get-all", "user.email") or "").split())

    worktrees, cur = [], {}
    for line in (git(repo, "worktree", "list", "--porcelain") or "").splitlines() + [""]:
        if not line:
            cur and worktrees.append(cur)
            cur = {}
        else:
            k, _, v = line.partition(" ")
            cur[k] = v
    main = worktrees[0]["worktree"]
    on_branch = {w.get("branch", "").removeprefix("refs/heads/"): w["worktree"] for w in worktrees if w.get("branch")}

    dead = {}
    for b in (git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads") or "").splitlines():
        if b == default_name:
            continue
        tip = git(repo, "rev-parse", b)
        mine = prs.get(b, [])
        where = on_branch.get(b)
        if b in keep or (where and where != main and kept_path(where)):
            out("KEEP", "branch", name, b, "asked to keep")
        elif any(pr["state"] == "OPEN" for pr in mine):
            out("KEEP", "branch", name, b, "open PR #" + ",".join(str(pr["number"]) for pr in mine if pr["state"] == "OPEN"))
        else:
            why = ("merged into " + default if ancestor(repo, b, default) else None) or dead_by_pr(repo, tip, mine) \
                or (remote and dead_by_sha(repo, tip)) or ("content already on " + default if landed(repo, default, b) else None)
            if why:
                dead[b] = why
            else:
                ahead = git(repo, "rev-list", "--count", f"{default}..{b}")
                pushed = remote and bool(git(repo, "branch", "-r", "--contains", b))
                out("REVIEW", "branch", name, b, f"{ahead} commits not on {default}, " + ("pushed" if pushed else "on this machine only")
                    + (", no PR" if not mine else ""))

    for w in worktrees:
        path, b = w["worktree"], w.get("branch", "").removeprefix("refs/heads/")
        if path == main:
            continue
        if "prunable" in w or not os.path.isdir(path):
            out("REMOVE", "worktree", name, path, "folder is gone, prune")
            continue
        if kept_path(path) or b in keep:
            out("KEEP", "worktree", name, path, "asked to keep")
        elif busy_path(path):
            out("KEEP", "worktree", name, path, "a process or launch agent uses it"); dead.pop(b, None)
        elif git(path, "status", "--porcelain"):
            out("REVIEW", "worktree", name, path, "uncommitted changes"); dead.pop(b, None)
        elif b in dead:
            out("REMOVE", "worktree", name, path, f"branch {b}: {dead[b]}"); removed_wts.add(path)
        elif not b and (ancestor(path, "HEAD", default) or (remote and git(path, "branch", "-r", "--contains", "HEAD"))):
            out("REMOVE", "worktree", name, path, "detached, its commit is already on a branch"); removed_wts.add(path)
        else:
            out("KEEP", "worktree", name, path, f"branch {b or 'detached'} is still live")
        scratch_dirs.add(os.path.join(path, ".scratch"))

    for b, why in dead.items():
        if on_branch.get(b) == main:
            if git(main, "status", "--porcelain") or busy_path(main):
                out("REVIEW", "branch", name, b, why + ", but the main checkout has it and is busy or has uncommitted changes")
                continue
            why += f", switch the main checkout to {default_name} first"
        out("REMOVE", "branch", name, b, why, default=default_name)

    if remote:
        for line in (git(repo, "for-each-ref", "--format=%(refname:short) %(objectname)", "refs/remotes/origin") or "").splitlines():
            ref, tip = line.split()
            b = ref.removeprefix("origin/")
            if "/" not in ref or b in ("HEAD", default_name):
                continue
            mine = prs.get(b, [])
            authors = set((git(repo, "log", "--format=%ae", f"{default}..{ref}") or "").split())
            if not mine and not (authors and authors <= me):
                continue
            if b in keep:
                out("KEEP", "remote", name, ref, "asked to keep")
            elif any(pr["state"] == "OPEN" for pr in mine):
                out("KEEP", "remote", name, ref, "open PR")
            elif ancestor(repo, ref, default):
                out("REMOVE", "remote", name, ref, "merged into " + default)
            elif why := dead_by_pr(repo, tip, [pr for pr in mine if pr["state"] == "MERGED"]):
                out("REMOVE", "remote", name, ref, why)
            elif why := dead_by_pr(repo, tip, mine):
                out("REVIEW", "remote", name, ref, why + " unmerged, so its branch may be kept on purpose")
            else:
                out("REVIEW", "remote", name, ref, f"{git(repo, 'rev-list', '--count', f'{default}..{ref}')} commits not on {default}"
                    + (", no PR" if not mine else ""))
    scratch_dirs.add(os.path.join(repo, ".scratch"))

for r in roots:
    scratch_dirs |= {os.path.join(r, ".scratch")} | set(glob.glob(os.path.join(r, "*", ".scratch")))


cutoff = time.time() - a.days * 86400


def age_and_size(path):
    t, size = os.lstat(path).st_mtime, 0
    for d, _, files in os.walk(path) if os.path.isdir(path) and not os.path.islink(path) else []:
        for f in files:
            try:
                st = os.lstat(os.path.join(d, f))
            except OSError:
                continue
            if st.st_mtime > cutoff:
                return 0, 0
            t, size = max(t, st.st_mtime), size + st.st_size
    return (time.time() - t) / 86400, size or os.lstat(path).st_size


all_wts = {row["item"] for row in rows if row["kind"] == "worktree"}
named = set()
for repo in repos:
    named |= set(re.findall(r"\.scratch/([\w.-]+)", git(repo, "grep", "-ohE", r"\.scratch/[A-Za-z0-9_.-]+", "--", ":!*.md") or ""))
for sd in sorted(scratch_dirs):
    if not os.path.isdir(sd) or any(under(sd, w) for w in removed_wts):
        continue
    for e in sorted(os.listdir(sd)):
        path = os.path.join(sd, e)
        age, size = age_and_size(path)
        if age < a.days:
            continue
        if kept_path(path):
            out("KEEP", "scratch", "", path, "asked to keep")
        elif busy_path(path):
            out("KEEP", "scratch", "", path, "a process or launch agent uses it")
        elif any(under(w, path) for w in all_wts - removed_wts):
            out("KEEP", "scratch", "", path, "holds a worktree")
        elif e in named:
            out("KEEP", "scratch", "", path, "a repo's code names it")
        else:
            out("REMOVE", "scratch", "", path, f"untouched {age:.0f} days", size)

order = {"REMOVE": 0, "REVIEW": 1, "KEEP": 2}
for row in sorted(rows, key=lambda r: (order[r["action"]], r["kind"], r["repo"], r["item"])):
    size = f", {row['size'] / 1e6:.0f} MB" if row["size"] >= 1e6 else ""
    print(f"{row['action']:6} {row['kind']:8} {row['repo'] + ' ' if row['repo'] else ''}{row['item']}  ({row['why']}{size})")
freed = sum(r["size"] for r in rows if r["action"] == "REMOVE")
print(f"\n{sum(r['action'] == 'REMOVE' for r in rows)} to remove, {sum(r['action'] == 'REVIEW' for r in rows)} to review, "
      f".scratch holds {freed / 1e9:.1f} GB" + ("" if a.apply else ". Dry run: nothing removed. Rerun with --apply."))

if a.apply:
    failed, trash = [], os.path.expanduser("~/.Trash")
    by_repo = {os.path.basename(r): r for r in repos}
    todo = [r for r in rows if r["action"] == "REMOVE"]
    stamp = time.strftime("%Y-%m-%d %H.%M.%S")
    for i, r in enumerate(todo):
        repo, item = by_repo.get(r["repo"]), r["item"]
        if r["kind"] == "worktree":
            ok = git(repo, "worktree", "remove", item) if os.path.isdir(item) else ""
        elif r["kind"] == "branch":
            if "switch the main checkout" in r["why"]:
                git(repo, "switch", "-q", r["default"]) is not None and git(repo, "pull", "-q", "--ff-only")
            ok = git(repo, "branch", "-D", item)
        elif r["kind"] == "remote":
            b = item.removeprefix("origin/")
            ok = git(repo, "push", "-q", "origin", "--delete", b)
            ok = "" if ok is not None or git(repo, "ls-remote", "--exit-code", "--heads", "origin", b) is None else None
        elif os.path.isdir(trash):
            dest = os.path.join(trash, f"{os.path.basename(item)} {stamp} {i}")
            ok = "" if run("mv", item, dest) is not None else None
        else:
            shutil.rmtree(item, ignore_errors=True) if os.path.isdir(item) and not os.path.islink(item) else os.remove(item)
            ok = None if os.path.lexists(item) else ""
        if ok is None:
            failed.append(r)
    for repo in repos:
        git(repo, "worktree", "prune")
    print(f"Removed {len(todo) - len(failed)} of {len(todo)}.")
    for r in failed:
        print(f"FAILED {r['kind']} {r['repo']} {r['item']}")
