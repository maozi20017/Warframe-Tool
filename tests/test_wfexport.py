import lzma
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))


class LzmaAloneTest(unittest.TestCase):
    def test_keeps_last_line_when_trailing_garbage(self):
        import wfexport
        text = '\n'.join('ExportThing%d_en.json!00_%s' % (i, 'x' * 20) for i in range(30))
        data = lzma.compress(text.encode('utf-8'), format=lzma.FORMAT_ALONE) + b'\x00' * 8
        self.assertEqual(wfexport.lzma_alone(data), text)

    def test_header_with_known_size(self):
        """官方檔頭記有解壓後長度、沒有結束標記：要解到該長度為止"""
        import struct
        import wfexport
        text = '\n'.join('ExportThing%d_en.json!00_%s' % (i, 'y' * 20) for i in range(30))
        raw = text.encode('utf-8')
        data = bytearray(lzma.compress(raw, format=lzma.FORMAT_ALONE))
        data[5:13] = struct.pack('<q', len(raw))
        self.assertEqual(wfexport.lzma_alone(bytes(data) + b'\x00' * 8), text)


class RegionNodesTest(unittest.TestCase):
    def test_official_region_to_worldstate_name(self):
        """官方 ExportRegions → 世界狀態對照表的「名稱 (星球)」格式（WFCD 還沒收錄的節點用）"""
        import wfexport
        regions = [
            {'uniqueName': 'TauNode102', 'name': 'ASSASSINATION', 'systemName': 'Fornax'},
            {'uniqueName': 'TauNode155', 'name': 'Coral ', 'systemName': 'Perita'},
            {'uniqueName': 'TauNode104', 'name': 'VOID CASCADE', 'systemName': 'Fornax'},
        ]
        self.assertEqual(wfexport.region_nodes(regions), {
            'TauNode102': 'Assassination (Fornax)',
            'TauNode155': 'Coral (Perita)',
            'TauNode104': 'Void Cascade (Fornax)',
        })


if __name__ == '__main__':
    unittest.main()
