/* 實際產生的 web/js/items-data.js 丟進 relics.js 的 build()：確認資料檔的格式跟網頁對得上 */
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { load } = require('./load');

const win = load(['names.js', 'research.js', 'i18n.js', 'relics.js']);
vm.runInContext(fs.readFileSync(path.join(__dirname, '..', 'web', 'js', 'items-data.js'), 'utf8'), win);
const d = win.WFItemsData;
const data = win.WFRelics.build({ relics: d.relics, tables: d.tables, frames: d.frames, weapons: d.weapons });
const item = (n) => data.items.find((x) => x.name === n);

test('資料檔：基本物品與遺物都在', () => {
  assert.ok(item('Excalibur'));
  assert.ok(item('Braton Prime').comps.some((c) => c.full));
  assert.ok(data.relics.some(([n, ok]) => n === 'Lith A1' || ok === 1));
});

test('資料檔：Follie 的狩獵鋼韌之道那份掉落另外標示（steelLocations 要讀得到 Extra 表）', () => {
  const chassis = item('Follie').comps.find((c) => c.name === 'Chassis');
  assert.ok(chassis.drops.some(([loc]) => loc.includes('(Steel Path)')), JSON.stringify(chassis.drops));
});
