"""Maintainer-only storage inventory and explicit, conservative pruning (Linux)."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile
import time
from contextlib import contextmanager

LIMIT = 1024 * 1024 * 1024
RETENTION = 30 * 86400
GROUPS = ('evaluations', 'visual-lab', 'atlas', 'runs')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def tree(path, strict=False):
    """Allocated bytes, latest change, metadata fingerprint; no symlink traversal."""
    digest = hashlib.sha256()
    seen, size, latest = set(), 0, 0
    device = path.lstat().st_dev
    def visit(p):
        nonlocal size, latest
        s = p.lstat()
        require(not strict or (s.st_dev == device and s.st_uid == os.getuid()
                and (stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode))),
                'Unsafe entry: ' + str(p))
        key = (s.st_dev, s.st_ino)
        if key not in seen:
            size += s.st_blocks * 512
            seen.add(key)
        latest = max(latest, s.st_mtime_ns, s.st_ctime_ns)
        digest.update(json.dumps([str(p.relative_to(path)), s.st_dev, s.st_ino,
                                  s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns]).encode())
        if stat.S_ISDIR(s.st_mode) and s.st_dev == device:
            for child in sorted(p.iterdir()):
                visit(child)
    visit(path)
    return size, latest / 1e9, digest.hexdigest()


def overlap(a, b):
    return a == b or a.is_relative_to(b) or b.is_relative_to(a)


def private_json(path):
    s = path.lstat()
    require(stat.S_ISREG(s.st_mode) and s.st_uid == os.getuid() and not s.st_mode & 0o077,
            'Invalid private metadata: ' + str(path))
    return json.loads(path.read_text())


class Storage:
    def __init__(self, root, bindings):
        self.root, self.bindings = root, bindings
        require(root.is_absolute() and root.resolve() == root and root.is_dir()
                and root.stat().st_uid == os.getuid(), 'Use an existing canonical user-owned MORPHE data root')
        self.registry = root / '.lab-storage.json'

    def records(self):
        if not self.registry.exists() and not self.registry.is_symlink():
            return {}
        data = private_json(self.registry)
        require(isinstance(data, dict), 'Invalid storage registry')
        return data

    @contextmanager
    def locked(self):
        fd = os.open(self.root / '.lab-storage.lock', os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'r+') as lock:
            s = os.fstat(lock.fileno())
            require(stat.S_ISREG(s.st_mode) and s.st_uid == os.getuid() and not s.st_mode & 0o077, 'Invalid storage lock')
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield

    def save(self, records):
        fd, name = tempfile.mkstemp(prefix='.lab-storage-', dir=self.root)
        try:
            with os.fdopen(fd, 'w') as handle:
                json.dump(records, handle, indent=2)
            os.replace(name, self.registry)
        finally:
            Path(name).unlink(missing_ok=True)

    def target(self, ident):
        parts = Path(ident).parts
        require(len(parts) == 2 and parts[0] in ('evaluations', 'visual-lab')
                and parts[1] not in ('.', '..') and not parts[1].startswith('.')
                and ident == '/'.join(parts), 'Use an exact group/name identifier')
        p = self.root / ident
        require(p.resolve() == p and p.is_dir() and p.stat().st_uid == os.getuid(), 'Unsafe or missing target')
        return p

    def protected_by_run(self, p):
        # All bindings and all known run projects are protected, even terminal runs.
        for directory, binding in ((self.bindings, True), (self.root / 'runs', False)):
            require(directory.resolve() == directory, 'Noncanonical run/binding directory')
            if not directory.exists():
                continue
            require(directory.is_dir(), 'Invalid run/binding directory')
            for item in directory.iterdir():
                if binding and item.suffix != '.json':
                    continue
                if not binding:
                    require(item.is_dir() and not item.is_symlink(), 'Unknown RUN entry')
                data = private_json(item if binding else item / 'state.json')
                project = Path(data['project'])
                require(project.is_absolute(), 'Invalid RUN project')
                if overlap(p, project.resolve()):
                    return True
        return False

    def safe_tree(self, p):
        # Linux mountinfo also detects bind mounts on the same filesystem.
        for line in Path('/proc/self/mountinfo').read_text().splitlines():
            raw = line.split()[4]
            import re
            mount = Path(re.sub(r'\\([0-7]{3})', lambda m: chr(int(m[1], 8)), raw))
            require(not mount.is_relative_to(p), 'Mount inside deletion target')
        return tree(p, strict=True)

    def mark(self, ident, protected, now):
        p = self.target(ident)
        with self.locked():
            records = self.records()
            if protected:
                records[ident] = {'protected': True}
            else:
                require(ident.startswith('evaluations/'), 'Visual lab is protected by policy')
                require(not records.get(ident, {}).get('protected'), 'Protected experiment')
                require(not self.protected_by_run(p), 'Project has a RUN or binding')
                _, _, fingerprint = self.safe_tree(p)
                records[ident] = {'protected': False, 'completed_at': now, 'fingerprint': fingerprint}
            self.save(records)

    def plan(self, ident, now):
        p = self.target(ident)
        require(ident.startswith('evaluations/'), 'Visual lab is protected by policy')
        record = self.records().get(ident, {})
        require(record.get('protected') is False and 'completed_at' in record, 'Unclassified or protected experiment')
        require(not self.protected_by_run(p), 'Project has a RUN or binding')
        size, latest, fingerprint = self.safe_tree(p)
        require(fingerprint == record['fingerprint'], 'Experiment changed; inspect and register completion again')
        require(now - max(record['completed_at'], latest) >= RETENTION, 'Retention period has not elapsed')
        token = hashlib.sha256(json.dumps([str(p), record, fingerprint], sort_keys=True).encode()).hexdigest()
        return {'target': ident, 'allocated_bytes': size, 'confirmation': token, 'dry_run': True}

    def prune(self, ident, now, token=None):
        if token is None:
            return self.plan(ident, now)
        with self.locked():
            plan = self.plan(ident, now)
            require(token == plan['confirmation'], 'Confirmation does not match current dry-run')
            require(shutil.rmtree.avoids_symlink_attacks, 'Symlink-safe deletion unavailable')
            shutil.rmtree(self.target(ident))
            records = self.records()
            del records[ident]
            self.save(records)
            return {'target': ident, 'deleted': True, 'dry_run': False}

    def stats(self):
        size = tree(self.root)[0]
        return {'root': str(self.root), 'allocated_bytes': size, 'warning_threshold_bytes': LIMIT,
                'warning': size >= LIMIT, 'retention_days': 30, 'disk_free_bytes': shutil.disk_usage(self.root).free,
                'groups': {p.name: tree(p)[0] for p in sorted(self.root.iterdir()) if p.is_dir() and not p.is_symlink()}}

    def listing(self):
        records = self.records()
        result = []
        for group in ('evaluations', 'visual-lab'):
            directory = self.root / group
            require(directory.resolve() == directory, 'Unsafe group')
            if not directory.exists():
                continue
            for p in sorted(directory.iterdir()):
                if not p.is_dir() or p.is_symlink():
                    continue
                ident = group + '/' + p.name
                record = records.get(ident, {})
                status = 'protected' if group == 'visual-lab' or record.get('protected') else 'registered' if 'completed_at' in record else 'unclassified'
                result.append({'target': ident, 'allocated_bytes': tree(p)[0], 'status': status})
        return sorted(result, key=lambda x: -x['allocated_bytes'])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('stats'); sub.add_parser('list')
    sub.add_parser('protect').add_argument('target')
    complete = sub.add_parser('complete'); complete.add_argument('target')
    complete.add_argument('--confirm-inactive', action='store_true', required=True)
    prune = sub.add_parser('prune'); prune.add_argument('target')
    mode = prune.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true'); mode.add_argument('--apply', action='store_true')
    prune.add_argument('--confirm'); prune.add_argument('--confirm-inactive', action='store_true')
    args = parser.parse_args(argv)
    try:
        store = Storage(Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share')/'morphe',
                        Path(os.environ.get('XDG_STATE_HOME') or Path.home()/'.local/state')/'morphe/bindings')
        if args.command == 'stats': result = store.stats()
        elif args.command == 'list': result = store.listing()
        elif args.command in ('protect', 'complete'):
            store.mark(args.target, args.command == 'protect', time.time()); result = {'registered': args.target, 'protected': args.command == 'protect'}
        else:
            require(not args.apply or (args.confirm and args.confirm_inactive), 'Apply requires dry-run confirmation and --confirm-inactive')
            require(args.apply or not args.confirm, '--confirm requires --apply')
            result = store.prune(args.target, time.time(), args.confirm if args.apply else None)
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(1, 'Storage refused: ' + str(exc) + '\n')


if __name__ == '__main__':
    raise SystemExit(main())
