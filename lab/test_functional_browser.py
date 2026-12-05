"""Opt-in Chromium integration tests; no generated or private artifacts."""
import os
import unittest
from lab.functional import browser_evaluate
from lab.pulse_contract import SNAPSHOT, HOUR, SIX
import json


def fixture(viewport=True):
    meta = '<meta name="viewport" content="width=device-width, initial-scale=1">' if viewport else ''
    data = json.dumps(SNAPSHOT)
    trends = json.dumps([' '.join(f'{o} {u}: {v} ms' for o,u,v in series) for series in (HOUR, SIX)])
    return '''<!doctype html><html><head>''' + meta + '''</head><body>
    <div class="time-selector"><button id="hour-btn" class="active">Last hour</button><button id="six-hour-btn">Last six hours</button></div>
    <label for="status-filter">Status</label><select id="status-filter"><option>All</option><option>Operational</option><option>Degraded</option><option>Unavailable</option></select>
    <table id="service-table"><tbody></tbody></table><div id="trend-container"></div><script>
    const data = ''' + data + '''; const trends = ''' + trends + ''';
    const filter=document.querySelector('select'); const tbody=document.querySelector('tbody');
    function render(){tbody.innerHTML=data.filter(row=>filter.value==='All'||filter.value===row[1]).map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('');}
    function windowSelect(i){document.querySelectorAll('button').forEach((b,j)=>b.classList.toggle('active',i===j));document.querySelector('#trend-container').textContent=trends[i];}
    filter.onchange=render;document.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>windowSelect(i));render();windowSelect(0);
    </script></body></html>'''


class BrowserTests(unittest.TestCase):
    def test_working_contract(self):
        checks, _ = browser_evaluate(fixture(), 'text-table', os.environ.get('MORPHE_CHROMIUM'))
        self.assertEqual(checks.outcome(), 'pass', checks.items)

    def test_missing_viewport(self):
        checks, _ = browser_evaluate(fixture(False), 'text-table', os.environ.get('MORPHE_CHROMIUM'))
        self.assertEqual(checks.outcome(), 'fail')
        self.assertEqual({x['id'] for x in checks.items if x['status']=='fail'}, {'390.viewport', '320.viewport'})
