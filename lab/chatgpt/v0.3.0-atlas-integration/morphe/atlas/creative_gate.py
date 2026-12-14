"""Read-only creative preflight. Detect shared content flows; verify review inputs, never score art."""
import argparse
import hashlib
import itertools
import json
import re
import struct
import zlib
from difflib import SequenceMatcher
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

SCHEMA = 'morphe.creative-review/1'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(s):
    return ' '.join(re.findall(r'\w+', s.casefold()))


class Flow(HTMLParser):
    def __init__(self):
        super().__init__()
        self.main = False
        self.heading = None
        self.words = []
        self.headings = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'main':
            self.main = True
        if not self.main:
            return
        if tag in ('h1', 'h2', 'h3'):
            self.heading, self.words = tag, []
        if tag == 'a':
            raw = attrs.get('href', '') or ''
            p = urlsplit(raw)
            if p.scheme in ('', 'http', 'https') and p.path.strip('/'):
                self.links.append(p.path.rstrip('/'))

    def handle_data(self, value):
        if self.main and self.heading:
            self.words.append(value)

    def handle_endtag(self, tag):
        if self.main and tag == self.heading:
            value = normalize(' '.join(self.words))
            if value:
                self.headings.append(value)
            self.heading = None
        if tag == 'main':
            self.main = False


def signature(path):
    p = Flow()
    p.feed(path.read_text(encoding='utf-8'))
    return {'headings': p.headings, 'routes': list(dict.fromkeys(p.links))}


def compare(paths):
    entries = [{'file': p.name, 'sha256': digest(p), **signature(p)} for p in paths]
    pairs = []
    for a, b in itertools.combinations(entries, 2):
        ar, br = a['routes'], b['routes']
        ah, bh = a['headings'], b['headings']
        route = SequenceMatcher(None, ar, br, autojunk=False).ratio() if min(len(ar), len(br)) >= 3 else None
        heading = SequenceMatcher(None, ah, bh, autojunk=False).ratio() if min(len(ah), len(bh)) >= 3 else None
        flag = (route is not None and route >= .9) or (heading is not None and heading >= .8)
        pairs.append({'a': a['file'], 'b': b['file'], 'route_similarity': route,
                      'heading_similarity': heading, 'shared_flow_review': flag,
                      'insufficient_signal': route is None and heading is None})
    return {'directions': entries, 'pairs': pairs,
            'limits': 'Static main-content order only; not rendered layout, UX, originality or proof of duplication. Shared flows may be justified by invariants.'}


def png_size(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not PNG')
    pos, size, idat = 8, None, False
    while pos + 12 <= len(data):
        n = struct.unpack_from('>I', data, pos)[0]
        end = pos + 12 + n
        if end > len(data):
            break
        tag, payload = data[pos+4:pos+8], data[pos+8:end-4]
        if zlib.crc32(tag + payload) != struct.unpack_from('>I', data, end-4)[0]:
            break
        if pos == 8:
            if tag != b'IHDR' or n != 13:
                break
            size = struct.unpack_from('>II', payload)
        if tag == b'IDAT' and n:
            idat = True
        if tag == b'IEND' and n == 0 and end == len(data) and size and idat:
            return size
        pos = end
    raise ValueError('invalid PNG chunks')


def review(root, manifest):
    errors = []
    def require(ok, msg):
        if not ok:
            errors.append(msg)
    def artifact(spec, label):
        try:
            p = (root / spec['path']).resolve(strict=True)
            if not p.is_relative_to(root) or not p.is_file() or digest(p) != spec['sha256']:
                raise ValueError('path or digest mismatch')
            return p
        except (OSError, KeyError, TypeError, ValueError):
            errors.append(label + ': missing or invalid artifact/hash')
            return None
    def capture(spec, label, width=None):
        p = artifact(spec, label)
        if p:
            try:
                w, h = png_size(p.read_bytes())
                require(w > 0 and h > 0 and (width is None or w == width), label + ': incorrect capture dimensions')
            except ValueError:
                errors.append(label + ': invalid PNG capture')
        return p
    def meaningful(s):
        return isinstance(s, str) and len(s.strip()) >= 20
    require(manifest.get('schema') == SCHEMA, 'schema mismatch')
    require(meaningful(manifest.get('task')), 'specific task required')
    require(isinstance(manifest.get('invariants'), list), 'declare invariants explicitly')
    packet_path = artifact(manifest.get('atlas_packet', {}), 'ATLAS packet')
    if packet_path:
        try:
            packet = json.loads(packet_path.read_text())
            require(packet.get('schema') == 'morphe.atlas.packet/1' and bool(packet.get('exact')) and 'research_gaps' in packet, 'ATLAS packet incomplete')
        except (ValueError, OSError):
            errors.append('ATLAS packet invalid JSON')
    refs = manifest.get('references', [])
    ids, hosts, reference_captures = set(), set(), set()
    for r in refs:
        i = r.get('id')
        u = urlsplit(r.get('url', ''))
        require(isinstance(i, str) and i and i not in ids, 'unique reference id required')
        ids.add(i)
        if u.scheme == 'https' and u.hostname and not u.username and not u.password:
            hosts.add(u.hostname.lower().removeprefix('www.'))
        else:
            errors.append('reference: invalid source URL')
        require(r.get('kind') == 'visual_capture', 'reference: text or unvisited lead is not visual evidence')
        rc = capture(r.get('capture', {}), 'reference ' + str(i))
        if rc:
            require(digest(rc) not in reference_captures, 'duplicate reference capture')
            reference_captures.add(digest(rc))
        for field in ('observation', 'adaptation', 'limit'):
            require(meaningful(r.get(field)), 'reference ' + str(i) + ': missing ' + field)
    require(len(hosts) >= 2, 'two distinct reference hosts required')
    assets = manifest.get('critical_assets', [])
    require(isinstance(assets, list) and bool(assets), 'critical asset inventory required')
    asset_ids = set()
    for a in assets:
        i = a.get('id')
        require(isinstance(i, str) and i and i not in asset_ids, 'unique asset id required')
        asset_ids.add(i)
        require(a.get('state') == 'verified_original' or a.get('state') == 'verified_licensed', 'asset ' + str(i) + ': unresolved or placeholder')
        artifact(a.get('file', {}), 'asset ' + str(i))
        require(meaningful(a.get('provenance')), 'asset ' + str(i) + ': provenance required')
    dirs = manifest.get('directions', [])
    require(len(dirs) == 3, 'three substantive directions required')
    paths, dir_ids, render_digests = [], set(), set()
    for d in dirs:
        i = d.get('id')
        require(isinstance(i, str) and i and i not in dir_ids, 'unique direction id required')
        dir_ids.add(i)
        p = artifact(d.get('html', {}), 'direction ' + str(i))
        if p:
            paths.append(p)
        for field in ('concept', 'reading_path', 'visual_mechanism', 'tradeoff'):
            require(meaningful(d.get(field)), 'direction ' + str(i) + ': missing ' + field)
        require(bool(d.get('reference_ids')) and set(d['reference_ids']) <= ids, 'direction ' + str(i) + ': source application missing')
        for viewport, width in (('desktop', 1440), ('mobile', 390)):
            c = d.get('renders', {}).get(viewport, {})
            cp = capture(c.get('capture', {}), str(i) + ' ' + viewport, width)
            if cp:
                key = (viewport, digest(cp))
                require(key not in render_digests, 'identical direction capture: ' + viewport)
                render_digests.add(key)
            require(c.get('html_sha256') == d.get('html', {}).get('sha256'), str(i) + ' ' + viewport + ': render binding mismatch')
            require(c.get('assets_loaded') is True and c.get('fonts_loaded') is True, str(i) + ' ' + viewport + ': assets or fonts unverified')
            require(meaningful(c.get('observation')), str(i) + ' ' + viewport + ': visual review missing')
    result = compare(paths)
    require(len({digest(p) for p in paths}) == 3 and len({p.name for p in paths}) == 3, 'directions must have distinct HTML bytes and filenames')
    if len(paths) == 3 and len({p.name for p in paths}) == 3 and len(dir_ids) == 3 and all(isinstance(i, str) for i in dir_ids):
        by_name = {p.name: d.get('id') for p, d in zip(paths, dirs)}
        for pair in result['pairs']:
            if pair['shared_flow_review'] or pair['insufficient_signal']:
                key = '|'.join(sorted([by_name[pair['a']], by_name[pair['b']]]))
                note = manifest.get('pair_reviews', {}).get(key, {})
                require(meaningful(note.get('difference')) and meaningful(note.get('reason_to_preserve_flow')), 'pair ' + key + ': shared/uncertain flow requires explicit visual comparison')
    return {'status': 'blocked' if errors else 'ready_for_human_review', 'errors': errors,
            'comparison': result, 'limits': 'Hashes bind submitted bytes, not their truth. Source and render observations are reviewer attestations. No aesthetic approval or model learning inferred.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest='command', required=True)
    c = s.add_parser('compare')
    c.add_argument('html', nargs=3, type=Path)
    r = s.add_parser('review')
    r.add_argument('manifest', type=Path)
    a = p.parse_args()
    if a.command == 'compare':
        result = compare(a.html)
    else:
        try:
            result = review(a.manifest.resolve().parent, json.loads(a.manifest.read_text()))
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            result = {'status': 'blocked', 'errors': ['invalid review manifest: ' + str(exc)]}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(result.get('status') == 'blocked')


if __name__ == '__main__':
    raise SystemExit(main())
