"""Explicit technical commitments, not natural-language entailment."""
import re

FEATURES = ('container-query', 'css-grid', 'media-query')
MENTIONS = {'container-query': r'\bcontainer quer(?:y|ies)\b|\bconsultas? de contenedor\b',
            'css-grid': r'\bCSS grid\b', 'media-query': r'\bmedia quer(?:y|ies)\b'}


def validate(items, files):
    if not isinstance(items, list):
        raise ValueError('Technical evidence items must be a list')
    seen = set()
    for item in items:
        if (not isinstance(item, dict) or set(item) != {'file', 'feature'} or
                not isinstance(item['file'], str) or item['file'] not in files or
                not item['file'].lower().endswith('.css') or item['feature'] not in FEATURES):
            raise ValueError('Technical evidence requires a declared CSS file and a supported feature: ' + ', '.join(FEATURES))
        key = (item['file'], item['feature'])
        if key in seen:
            raise ValueError('Duplicate technical evidence item: ' + str(key))
        seen.add(key)
    return items


def evaluate(items, inventory):
    by_key = {(item['file'], item['feature']): item for item in inventory}
    result = []
    for item in items:
        evidence = by_key.get((item['file'], item['feature']))
        result.append({**item, 'status': 'source_observed' if evidence else 'not_observed',
                       'line': evidence['line'] if evidence else None})
    return result


def review_evidence(review, inventory):
    claims = evaluate(review.get('technical_claims', []), inventory)
    prose = ' '.join(review.get(key, '') for key in ('composition', 'content', 'assets', 'interaction'))
    represented = {item['feature'] for item in claims}
    mentions = [feature for feature, pattern in MENTIONS.items()
                if feature not in represented and re.search(pattern, prose, re.I)]
    return {'technical_claims': claims, 'unstructured_feature_mentions': mentions,
            'prose_status': 'self_reported', 'limits': 'Source tokens only; no proof of computed layout, interaction or prose meaning.'}
