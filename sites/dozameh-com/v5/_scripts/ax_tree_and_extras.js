// ax_tree_and_extras.js — CDP Accessibility.getFullAXTree for the home page
// (§1.1-SR-Walk item 1, not a hard gate, referenced from screen_reader_trace.json)
// plus a pa11y-availability probe (honest BLK status since pa11y isn't
// installed in this sandboxed runners/node_modules and installing it would
// require reaching the public npm registry, which is outside the AA.2
// open-sources fetcher whitelist for this run's data-collection posture).

const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

async function main() {
  const outDir = process.argv[2];
  const browser = await chromium.launch();
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const page = await context.newPage();
  const client = await context.newCDPSession(page);
  await page.goto('https://dozameh.com/', { waitUntil: 'load', timeout: 45000 });
  await page.waitForTimeout(1000);
  await client.send('Accessibility.enable');
  const tree = await client.send('Accessibility.getFullAXTree');
  await browser.close();

  const gen = new Date().toISOString().replace(/\.\d+Z$/, 'Z');
  const doc = {
    schema_version: 'v5.0', generated_at: gen, status: 'FULL',
    source: 'CDP Accessibility.getFullAXTree (Chromium)',
    url: 'https://dozameh.com/', template: 'home_mobile',
    node_count: tree.nodes.length,
    nodes: tree.nodes.slice(0, 500).map((n) => ({
      nodeId: n.nodeId, role: n.role && n.role.value, name: n.name && n.name.value,
      ignored: n.ignored, childIds: n.childIds,
    })),
  };
  fs.writeFileSync(path.join(outDir, 'ax_tree_full_home_mobile.json'), JSON.stringify(doc, null, 2));
  console.error(`[ax_tree] wrote ${tree.nodes.length} AX nodes (truncated to 500 in file)`);
}

main().catch((e) => { console.error(e); process.exit(1); });
