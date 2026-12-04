"""Private project-to-run binding for the cooperative CORE protocol."""
import hashlib
import json
import os
from pathlib import Path
import stat


def path_for(project):
    project = project.resolve()
    home = Path(os.environ.get('XDG_STATE_HOME') or Path.home() / '.local/state')
    if not home.is_absolute():
        raise ValueError('XDG_STATE_HOME must be absolute')
    directory = home / 'morphe' / 'bindings'
    if directory.resolve().is_relative_to(project):
        raise ValueError('Binding storage must be outside project')
    key = hashlib.sha256(os.fsencode(project)).hexdigest()
    return directory / (key + '.json')


def private_file(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o077 or info.st_uid != os.getuid():
        raise ValueError('Binding must be a private regular file owned by the user')


def lookup(project):
    path = path_for(project)
    if not path.exists() and not path.is_symlink():
        return None
    private_file(path)
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or data.get('project') != str(project.resolve()):
        raise ValueError('Invalid project binding')
    run = Path(data['run'])
    if not run.is_absolute() or run.resolve() != run or not run.is_dir():
        raise ValueError('Authorized run is missing or moved; ask the maintainer')
    return run


def bind(project, run):
    project, run = project.resolve(), run.resolve()
    if not run.is_dir() or run.stat().st_mode & 0o077 or run.stat().st_uid != os.getuid():
        raise ValueError('Run must be a private user-owned directory')
    if run.is_relative_to(project) or project.is_relative_to(run):
        raise ValueError('Run must be outside project')
    path = path_for(project)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.parent.is_symlink() or path.parent.stat().st_mode & 0o077 or path.parent.stat().st_uid != os.getuid():
        raise ValueError('Binding directory must be private and user-owned')
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise ValueError('Project is already bound; preserve the authorized run') from exc
    with os.fdopen(fd, 'w', encoding='utf-8') as handle:
        json.dump({'project': str(project), 'run': str(run)}, handle)
        handle.write('\n')
    return path


def resolve(project, requested):
    authorized = lookup(project)
    if authorized is not None:
        if requested is not None and requested.resolve() != authorized:
            raise ValueError('Use the authorized run: ' + str(authorized))
        return authorized
    if requested is None:
        raise ValueError('No authorized run; ask the maintainer to prepare and bind one')
    return requested.resolve()


def difference(expected, actual):
    return f'missing={sorted(set(expected) - set(actual))}; unexpected={sorted(set(actual) - set(expected))}'


def authorize_path(project, state, name):
    if state['state'] not in ('planned', 'repair_required', 'checked', 'reviewed', 'candidate_pending_external_review'):
        raise ValueError('PLAN must succeed before write/edit')
    path = Path(name)
    if not name.strip() or '..' in path.parts:
        raise ValueError('Invalid write path')
    if path.is_absolute():
        if not path.is_relative_to(project):
            raise ValueError('Write path is outside project')
        path = path.relative_to(project)
    if path.as_posix() not in {Path(item).as_posix() for item in state['files']}:
        raise ValueError('Write path is not a declared deliverable: ' + str(path))
    current = project
    for part in path.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError('Symlink in write path: ' + str(current))
    if current.exists() and not current.is_file():
        raise ValueError('Write target must be a regular file')
    return path.as_posix()
