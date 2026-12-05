"""Explicit historical PULSE presentation adapters, not universal CORE rules."""
import re

SNAPSHOT = [('API Gateway', 'Operational', '120 ms'), ('Account', 'Degraded', '380 ms'),
            ('Booking', 'Operational', '160 ms'), ('Notifications', 'Unavailable', '—')]
HOUR = [(i * 10, 'min', value) for i, value in enumerate([380, 350, 310, 280, 240, 210])]
SIX = [(i, 'h', value) for i, value in enumerate([380, 320, 260, 180, 200, 190])]

CANVAS_PROBE = '''() => {
  window.__morpheDraw = [];
  const proto = CanvasRenderingContext2D.prototype;
  for (const name of ['clearRect','arc','fillText']) {
    const original = proto[name];
    proto[name] = function(...args) {
      if (this.canvas.id === 'trend-chart') {
        if (name === 'clearRect') window.__morpheDraw = [];
        else window.__morpheDraw.push([name,...args]);
      }
      return original.apply(this,args);
    };
  }
}'''


def normalize(value):
    return ' '.join(value.split())


def series(text):
    pattern = r'(\d+)\s*(min|h)\s*:\s*(\d+)\s*ms'
    matches = re.findall(pattern, text)
    if re.sub(pattern, '', text).strip():
        return None
    return [(int(offset), unit, int(value)) for offset, unit, value in matches]


def ordered(actual, expected):
    return actual == expected or actual == list(reversed(expected))


def evaluate(page, adapter, checks):
    canvas = adapter == 'list-canvas'
    row = '#service-list .service-row' if canvas else '#service-table tbody tr'
    cell = 'span' if canvas else 'td'

    def rows():
        result = []
        for item in page.locator(row).all():
            if item.is_visible():
                result.append(tuple(normalize(c.inner_text()) for c in item.locator(cell).all() if c.is_visible()))
        return sorted(result)

    def trend():
        if canvas:
            return page.evaluate('() => window.__morpheDraw')
        return normalize(page.locator('#trend-container').inner_text())

    def check_trend(name, expected):
        actual = trend()
        if canvas:
            labels = [entry[1] for entry in actual if entry[0] == 'fillText' and re.fullmatch(r'[MH]\d+', str(entry[1]))]
            wanted = [('M' if unit == 'min' else 'H') + str(offset) for offset, unit, _ in expected]
            checks.add(name + '.time_labels', ordered(labels, wanted), labels, wanted)
            points = [entry[1:3] for entry in actual if entry[0] == 'arc']
            size = page.locator('#trend-chart').evaluate('(el) => [el.width,el.height]')
            checks.add(name + '.geometry', len(points) == 6 and all(0 <= x <= size[0] and 0 <= y <= size[1] for x,y in points), points, size)
            checks.add(name + '.values', None, 'Canvas draw coordinates alone do not establish data values')
        else:
            observed = series(actual)
            checks.add(name + '.series', ordered(observed, expected), observed, expected)

    def select_window(six):
        if canvas:
            page.locator('#time-window').select_option(label='Last 6 hours' if six else 'Last hour')
        else:
            page.locator('#six-hour-btn' if six else '#hour-btn').click()

    def active_window():
        if canvas:
            return page.locator('#time-window option:checked').inner_text()
        return page.locator('.time-selector .active').all_inner_texts()

    checks.equal('snapshot.initial', rows(), sorted(SNAPSHOT))
    checks.equal('snapshot.initial_filter', page.locator('#status-filter option:checked').inner_text(), 'All')
    checks.equal('CR-012.initial_window', active_window(), 'Last hour' if canvas else ['Last hour'])
    check_trend('CR-012.initial_trend', HOUR)
    initial_trend = trend()
    for status in ['Operational', 'Degraded', 'Unavailable', 'All']:
        page.locator('#status-filter').select_option(label=status)
        expected = [item for item in SNAPSHOT if status == 'All' or item[1] == status]
        checks.equal('CR-013.filter.' + status.lower(), rows(), sorted(expected))
        checks.equal('CR-013.trend_preserved.' + status.lower(), trend(), initial_trend)
    select_window(True)
    checks.equal('window.six_active', active_window(), 'Last 6 hours' if canvas else ['Last six hours'])
    checks.equal('window.six_snapshot', rows(), sorted(SNAPSHOT))
    check_trend('window.six_trend', SIX)
    checks.add('window.representation_changed', trend() != initial_trend)
    select_window(False)
    checks.equal('window.restore_snapshot', rows(), sorted(SNAPSHOT))
    check_trend('window.restore_trend', HOUR)
    page.locator('#status-filter').select_option(label='Degraded')
    select_window(True)
    checks.equal('window.filtered_snapshot', rows(), [SNAPSHOT[1]])
    checks.equal('window.filter_preserved', page.locator('#status-filter option:checked').inner_text(), 'Degraded')
    select_window(False)
    page.locator('#status-filter').select_option(label='All')
    # A keyboard action on the native select; full keyboard/accessibility review is pending.
    page.locator('#status-filter').focus()
    page.keyboard.press('Home')
    page.keyboard.press('ArrowDown')
    page.keyboard.press('Enter')
    checks.equal('keyboard.filter_operational', rows(), sorted(item for item in SNAPSHOT if item[1] == 'Operational'))
