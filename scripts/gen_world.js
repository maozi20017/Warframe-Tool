// 產生 web/js/world-names.js：官方世界狀態（worldState.php）解析用的英文對照表。
// 資料來自 WFCD warframe-worldstate-data（api.warframestat.us 用的同一份）；WFCD 還沒收錄的節點用官方 ExportRegions 補（需要 Python），
// 所以解析出來的名稱跟 warframestat 一致，畫面上的翻譯（i18n.js）不用改。
// 用法：node scripts/gen_world.js
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const BASE = 'https://raw.githubusercontent.com/WFCD/warframe-worldstate-data/master/data/';
// 入侵獎勵只會是配方或道具；其他路徑用不到，不收以免檔案變大
const ITEM_PREFIXES = ['/lotus/types/recipes/', '/lotus/types/items/'];

async function get(name) {
  const res = await fetch(BASE + name + '.json');
  if (!res.ok) throw new Error(name + ': HTTP ' + res.status);
  return res.json();
}

async function main() {
  const [solNodes, missionTypes, factions, languages] = await Promise.all(
    ['solNodes', 'missionTypes', 'factionsData', 'languages'].map(get));

  const nodes = {};
  for (const [code, n] of Object.entries(solNodes)) nodes[code] = [n.value, n.enemy || '', n.type || ''];
  // WFCD 還沒收錄的新節點（例如焚市、佩麗塔）：用官方 ExportRegions 補名稱（敵人、類型留空）
  const official = JSON.parse(execFileSync('python', [path.join(__dirname, 'wfexport.py'), 'region-nodes'], { encoding: 'utf8' }));
  const added = [];
  for (const [code, value] of Object.entries(official)) if (!nodes[code]) { nodes[code] = [value, '', '']; added.push(code); }
  const missions = Object.fromEntries(Object.entries(missionTypes).map(([k, v]) => [k, v.value]));
  const facs = Object.fromEntries(Object.entries(factions).map(([k, v]) => [k, v.value]));
  const items = {};
  for (const [k, v] of Object.entries(languages)) if (ITEM_PREFIXES.some((p) => k.startsWith(p))) items[k] = v.value;

  const out =
    '/* 由 scripts/gen_world.js 產生，請勿手動修改。\n' +
    ' * 官方世界狀態的代碼 → 英文名稱（WFCD warframe-worldstate-data）。\n' +
    ' * nodes: 節點代碼 → [名稱 (星球), 敵人, 任務類型]；items 的 key 是小寫路徑 */\n' +
    'window.WFWorldNames = ' +
    JSON.stringify({ nodes, missions, factions: facs, items }) + ';\n';
  const file = path.join(__dirname, '..', 'web', 'js', 'world-names.js');
  fs.writeFileSync(file, out);
  console.log('wrote', file, Math.round(out.length / 1024) + ' KB',
    Object.keys(nodes).length + ' nodes,', Object.keys(items).length + ' items');
  if (added.length) console.log('官方補上的節點：' + added.join(', '));
}

main().catch((e) => { console.error(e); process.exit(1); });
