"""Describe rendered section geometry; never assign an aesthetic score."""
import argparse
import json
import math
import statistics
from pathlib import Path


def profile(record):
    d = record['details']
    width, height = d['page']
    vw, vh = d['viewport']
    if min(width, height, vw, vh) <= 0:
        raise ValueError('invalid page or viewport dimensions')
    sections = sorted((s for s in d['sections'] if s['h'] > 0 and s['w'] > 0), key=lambda s: s['y'])
    def inside(item, s):
        return s['y'] <= item['y'] + item['h']/2 < s['y']+s['h']
    rows = []
    for i, s in enumerate(sections):
        headings = [h for h in d['headings'] if inside(h, s) and h['tag'] in ('h1','h2')]
        heading = headings[0] if headings else None
        images = [m for m in d['images'] if m['loaded'] and inside(m, s) and min(m['w'],m['h'])>=80]
        rows.append({'region': i+1, 'id': s['id'], 'heading': s['heading'], 'start_vh': round(s['y']/vh,3),
                     'height_vh': round(s['h']/vh,3), 'words_per_vh': round(s['words']*vh/s['h'],2),
                     'primary_heading_x': round(heading['x']/vw,3) if heading else None,
                     'primary_heading_size': heading['size'] if heading else None,
                     'text_alignment': heading['align'] if heading else None,
                     'loaded_large_images': len(images), 'background_css': s['bg'],
                     'gap_after_vh': round((sections[i+1]['y']-s['y']-s['h'])/vh,3) if i+1<len(sections) else None})
    transitions = []
    for a,b in zip(rows,rows[1:]):
        ax,bx=a['primary_heading_x'],b['primary_heading_x']
        transitions.append({'from':a['region'],'to':b['region'],
            'height_ratio':round(b['height_vh']/a['height_vh'],3) if a['height_vh'] else None,
            'heading_anchor_delta':round(abs(bx-ax),3) if ax is not None and bx is not None else None,
            'density_delta_words_per_vh':round(b['words_per_vh']-a['words_per_vh'],2),
            'css_background_changed':a['background_css']!=b['background_css']})
    hs=[s['h']/vh for s in sections]
    return {'file':record['file'],'sha256':record['sha256'],'viewport':d['viewport'],
            'regions':rows,'transitions':transitions,
            'height_cv':round(statistics.pstdev(hs)/statistics.mean(hs),3) if hs else None,
            'limits':'Region boxes are top-level DOM children, not perceptual chapters. Text density uses words, not glyph pixels. CSS backgrounds may be transparent. Images exclude CSS backgrounds. No aesthetic rank.'}


def analyze(document):
    if document.get('schema') != 'morphe.visual-analysis/0.1':
        raise ValueError('unsupported input schema')
    return {'schema':'morphe.visual-rhythm/1','conditions':document['conditions'],'results':[profile(x) for x in document['results']]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('metrics',type=Path);p.add_argument('--output',required=True,type=Path)
    a=p.parse_args();a.output.write_text(json.dumps(analyze(json.loads(a.metrics.read_text())),ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__': main()
