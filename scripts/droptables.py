"""解析官方掉落表網頁（https://www.warframe.com/droptables）。

輸出跟 drops.warframestat.us 一樣的形狀，網頁的 relics.js 不用改：
  relics            [{tier, relicName, state, rewards:[{itemName, chance}]}]
  missionRewards    {星球:{節點:{gameMode, [isEvent], rewards:{A:[..]} 或 [..]}}}
  transientRewards  [{objectiveName, rewards:[{rotation, itemName, chance}]}]
  keyRewards        [{keyName, rewards:{A:[..]} 或 {'':[..]}}]
  各地賞金          [{bountyLevel, rewards:{A:[{itemName, chance, stage}]} 或 {'':[..]}}]
  enemyBlueprints   [{enemy, dropChance, items:[{itemName, chance}]}]
"""
import re
from html.parser import HTMLParser

BOUNTY = {
    'cetusRewards': 'cetusBountyRewards',
    'solarisRewards': 'solarisRewards',
    'deimosRewards': 'deimosRewards',
    'zarimanRewards': 'zarimanRewards',
    'entratiLabRewards': 'entratiLabRewards',
    'hexRewards': 'hexRewards',
    'tauRewards': 'tauRewards',
}
ROTATION = re.compile(r'^Rotation ([A-Z])$')
CHANCE = re.compile(r'\(([\d.]+)%\)')


class _Rows(HTMLParser):
    """把網頁拆成 {區段 id: [列, ...]}，每列是 [(th|td, 文字), ...]"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sections, self.cur, self.row, self.cell = {}, None, None, None
        self.in_h3 = False

    def handle_starttag(self, tag, attrs):
        if tag == 'h3':
            sid = dict(attrs).get('id')
            if sid:
                self.cur = self.sections.setdefault(sid, [])
        elif tag == 'tr' and self.cur is not None:
            self.row = []
        elif tag in ('th', 'td') and self.row is not None:
            self.cell = [tag, '']

    def handle_endtag(self, tag):
        if tag in ('th', 'td') and self.cell is not None and self.row is not None:
            self.row.append((self.cell[0], self.cell[1].strip()))
            self.cell = None
        elif tag == 'tr' and self.row is not None:
            self.cur.append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell[1] += data


def _chance(s):
    m = CHANCE.search(s)
    return float(m.group(1)) if m else 0.0


def _texts(row):
    return [t for _, t in row if t]


def _blocks(rows):
    """依空白列切成一張張表"""
    block = []
    for row in rows:
        if not _texts(row):
            if block:
                yield block
            block = []
        else:
            block.append(row)
    if block:
        yield block


def _rotated(items):
    """{輪次: [..]}；全部沒有輪次就回傳 list（同 drops.warframestat.us）"""
    if list(items) == ['']:
        return items['']
    return items


def _missions(rows):
    out = {}
    for block in _blocks(rows):
        head = _texts(block[0])[0]
        extra = head.endswith(' Extra')
        if extra:
            head = head[:-len(' Extra')]
        event = head.startswith('Event: ')
        if event:
            head = head[len('Event: '):]
        m = re.match(r'^(.+?)/(.+) \((.+)\)$', head)
        if not m:
            continue
        planet, node, mode = m.group(1).strip(), m.group(2).strip(), m.group(3)
        if extra:
            node += ' (Extra)'
        nodes = out.setdefault(planet, {})
        if node in nodes and nodes[node]['gameMode'] != mode:
            node += ' (' + mode + ')'  # 同節點不同模式（九重天的 Caches）：同 drops.warframestat.us 的命名
        entry = nodes.setdefault(node, {'gameMode': mode, 'rewards': {}})
        if event:
            entry['isEvent'] = True
        rewards = entry['rewards'] if isinstance(entry['rewards'], dict) else {'': entry['rewards']}
        rot = ''
        for row in block[1:]:
            t = _texts(row)
            if len(t) == 1 and ROTATION.match(t[0]):
                rot = ROTATION.match(t[0]).group(1)
            elif len(t) == 2:
                rewards.setdefault(rot, []).append({'itemName': t[0], 'chance': _chance(t[1])})
        entry['rewards'] = _rotated(rewards)
    return out


def _relics(rows):
    out = []
    for block in _blocks(rows):
        m = re.match(r'^(\w+) (\w+) Relic \((\w+)\)$', _texts(block[0])[0])
        if not m:
            continue
        out.append({'tier': m.group(1), 'relicName': m.group(2), 'state': m.group(3), 'rewards': [
            {'itemName': t[0], 'chance': _chance(t[1])} for t in map(_texts, block[1:]) if len(t) == 2]})
    return out


def _named(rows, key):
    """鑰匙表：名稱標題＋輪次"""
    out = []
    for block in _blocks(rows):
        rewards, rot = {}, ''
        for row in block[1:]:
            t = _texts(row)
            if len(t) == 1 and ROTATION.match(t[0]):
                rot = ROTATION.match(t[0]).group(1)
            elif len(t) == 2:
                rewards.setdefault(rot, []).append({'itemName': t[0], 'chance': _chance(t[1])})
        out.append({key: _texts(block[0])[0], 'rewards': rewards})
    return out


def _transient(rows):
    out = []
    for block in _blocks(rows):
        rewards, rot = [], ''
        for row in block[1:]:
            t = _texts(row)
            if len(t) == 1 and ROTATION.match(t[0]):
                rot = ROTATION.match(t[0]).group(1)
            elif len(t) == 2:
                rewards.append({'rotation': rot, 'itemName': t[0], 'chance': _chance(t[1])})
        out.append({'objectiveName': _texts(block[0])[0], 'rewards': rewards})
    return out


def _bounties(rows):
    out = []
    for block in _blocks(rows):
        rewards, rot, stage = {}, '', ''
        for row in block[1:]:
            t = _texts(row)
            tags = [tag for tag, text in row if text]
            if len(t) == 1 and ROTATION.match(t[0]):
                rot = ROTATION.match(t[0]).group(1)
            elif len(t) == 1 and tags == ['th']:
                stage = t[0]
            elif len(t) == 2:
                rewards.setdefault(rot, []).append({'itemName': t[0], 'chance': _chance(t[1]), 'stage': stage})
        out.append({'bountyLevel': _texts(block[0])[0], 'rewards': rewards})
    return out


def _enemies(rows):
    out = []
    for block in _blocks(rows):
        head = _texts(block[0])
        if len(head) != 2:
            continue
        m = re.search(r'([\d.]+)%', head[1])
        out.append({'enemy': head[0], 'dropChance': float(m.group(1)) if m else 0.0, 'items': [
            {'itemName': t[0], 'chance': _chance(t[1])} for t in map(_texts, block[1:]) if len(t) == 2]})
    return out


def parse(html):
    p = _Rows()
    p.feed(html)
    s = p.sections
    out = {
        'relics': _relics(s.get('relicRewards', [])),
        'missionRewards': _missions(s.get('missionRewards', [])),
        'transientRewards': _transient(s.get('transientRewards', [])),
        'keyRewards': _named(s.get('keyRewards', []), 'keyName'),
        'enemyBlueprints': _enemies(s.get('blueprintByAvatar', [])),
    }
    for sid, key in BOUNTY.items():
        out[key] = _bounties(s.get(sid, []))
    return out
