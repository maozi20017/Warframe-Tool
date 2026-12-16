import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'scripts'))
HTML = (ROOT / 'fixtures' / 'droptables-mini.html').read_text(encoding='utf-8')


def parsed():
    import droptables
    return droptables.parse(HTML)


class MissionTest(unittest.TestCase):
    def test_rotations_and_chance(self):
        m = parsed()['missionRewards']['Mercury']['Apollodorus']
        self.assertEqual(m['gameMode'], 'Survival')
        self.assertEqual(m['rewards']['A'], [{'itemName': '100 Endo', 'chance': 50.0}])
        self.assertEqual(m['rewards']['B'], [{'itemName': 'Lith P10 Relic', 'chance': 7.69}])

    def test_no_rotation_is_list(self):
        m = parsed()['missionRewards']['Mercury']['Lares']
        self.assertEqual(m['rewards'], [{'itemName': 'Lith S18 Relic', 'chance': 12.5}])

    def test_extra_table_gets_extra_node(self):
        venus = parsed()['missionRewards']['Venus']
        self.assertEqual(venus['Vesper Relay']['rewards']['A'][0]['chance'], 5.0)
        self.assertEqual(venus['Vesper Relay (Extra)']['gameMode'], "Follie's Hunt")
        self.assertEqual(venus['Vesper Relay (Extra)']['rewards']['A'][0]['chance'], 6.0)

    def test_same_node_different_mode(self):
        """同節點不同模式（九重天的 Skirmish 與 Caches）：第二個節點名加上模式，同 drops.warframestat.us"""
        earth = parsed()['missionRewards']['Earth']
        self.assertEqual(earth['Bendar Cluster']['gameMode'], 'Skirmish')
        self.assertEqual(earth['Bendar Cluster (Caches)']['gameMode'], 'Caches')

    def test_node_name_trimmed(self):
        self.assertIn('Coral', parsed()['missionRewards']['Perita'])

    def test_event_prefix(self):
        m = parsed()['missionRewards']['Europa']['Cryotic Front']
        self.assertEqual(m['gameMode'], 'Capture')
        self.assertTrue(m['isEvent'])


class RelicTest(unittest.TestCase):
    def test_relics(self):
        r = parsed()['relics']
        self.assertEqual(r[0], {'tier': 'Axi', 'relicName': 'A1', 'state': 'Intact', 'rewards': [
            {'itemName': 'Akstiletto Prime Barrel', 'chance': 11.0},
            {'itemName': 'Nikana Prime Blueprint', 'chance': 2.0}]})
        self.assertEqual(r[1]['state'], 'Radiant')


class OtherTablesTest(unittest.TestCase):
    def test_keys(self):
        self.assertEqual(parsed()['keyRewards'], [{'keyName': 'Recover The Orokin Archive', 'rewards': {
            'A': [{'itemName': 'Lith V12 Relic', 'chance': 2.21}]}}])

    def test_transient(self):
        t = parsed()['transientRewards']
        self.assertEqual(t[0]['objectiveName'], 'Arbitrations')
        self.assertEqual(t[0]['rewards'][1], {'rotation': 'B', 'itemName': 'Neo V8 Relic', 'chance': 3.0})
        self.assertEqual(t[1]['rewards'], [{'rotation': '', 'itemName': 'Dragon Mod Pack', 'chance': 50.0}])

    def test_bounty_with_stages(self):
        b = parsed()['cetusBountyRewards'][0]
        self.assertEqual(b['bountyLevel'], 'Level 5 - 15 Cetus Bounty')
        self.assertEqual(b['rewards']['A'][1], {'itemName': 'Lith G1 Relic', 'chance': 15.49,
                                                'stage': 'Stage 2, Stage 3 of 4, and Stage 3 of 5'})

    def test_bounty_without_rotation(self):
        b = parsed()['tauRewards'][0]
        self.assertEqual(b['bountyLevel'], 'Level 55 - 60 Tau Fornax Junkyard Bounty')
        self.assertEqual(b['rewards'][''], [{'itemName': 'Brysko Chassis Blueprint', 'chance': 13.16, 'stage': 'Final stage'}])

    def test_enemy_blueprints(self):
        self.assertEqual(parsed()['enemyBlueprints'], [{'enemy': 'Corrupted Vor', 'dropChance': 50.0, 'items': [
            {'itemName': 'Some Thing Blueprint', 'chance': 20.0}]}])


if __name__ == '__main__':
    unittest.main()
