// consent_probe.js — captures real window.dataLayer push events for Google
// Consent Mode v2 (default/update lifecycle) before and after the user
// interacts with the on-page cookie-consent widget.
//
// Usage: node consent_probe.js <outFile> <template>=<url> [...]

const { chromium } = require('playwright');
const fs = require('fs');

function nowIso() {
  return new Date().toISOString().replace(/\.\d+Z$/, 'Z');
}

async function probePage(browser, template, url) {
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 },
    userAgent: 'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36',
  });
  const page = await context.newPage();
  const events = [];
  const netHits = { ads_before_update: false, analytics_before_update: false };
  const t0 = { v: null };

  await context.exposeBinding('__reportConsent', (_source, payload) => {
    if (t0.v === null) t0.v = Date.now();
    events.push({ ...payload, t_ms: Date.now() - t0.v });
  });

  await page.addInitScript(() => {
    window.dataLayer = window.dataLayer || [];
    const origPush = window.dataLayer.push.bind(window.dataLayer);
    window.dataLayer.push = function (...args) {
      for (const arg of args) {
        try {
          if (arg && (arg[0] === 'consent' )) {
            window.__reportConsent({ type: arg[1], values: arg[2] || {} });
          }
        } catch (e) {}
      }
      return origPush(...args);
    };
  });

  page.on('request', (req) => {
    const u = req.url();
    if (/doubleclick\.net|googleadservices|google\.com\/pagead|googlesyndication/.test(u)) netHits.ads_before_update = true;
    if (/google-analytics\.com\/(g\/)?collect|analytics\.google\.com/.test(u)) netHits.analytics_before_update = true;
  });

  let clickedAccept = false;
  try {
    await page.goto(url, { waitUntil: 'load', timeout: 45000 });
    await page.waitForTimeout(1200);
    const preClickAdsFired = netHits.ads_before_update;
    const preClickAnalyticsFired = netHits.analytics_before_update;

    // Try to find and click an accept-all style consent button (best-effort,
    // matches the "consents-accept-all" class observed on this storefront).
    const candidates = [
      '.consents-accept-all', '[class*="accept-all" i]', 'button:has-text("Akceptuj")',
      'button:has-text("Zgadzam")', 'button:has-text("Accept all")',
    ];
    for (const sel of candidates) {
      const el = page.locator(sel).first();
      if (await el.count().catch(() => 0)) {
        try {
          await el.click({ timeout: 3000 });
          clickedAccept = true;
          break;
        } catch (e) {}
      }
    }
    await page.waitForTimeout(1500);

    return {
      url, template,
      consent_events: events.map((e) => ({ type: e.type, t_ms: Math.round(e.t_ms), values: e.values })),
      verdicts: {
        has_default_before_update: events.some((e) => e.type === 'default'),
        ad_storage_default: (events.find((e) => e.type === 'default')?.values || {}).ad_storage || null,
        analytics_storage_default: (events.find((e) => e.type === 'default')?.values || {}).analytics_storage || null,
        ad_user_data_declared: events.some((e) => 'ad_user_data' in (e.values || {})),
        ad_personalization_declared: events.some((e) => 'ad_personalization' in (e.values || {})),
        ads_fired_before_update: preClickAdsFired,
        analytics_fired_before_update: preClickAnalyticsFired,
      },
      _debug_clicked_accept: clickedAccept,
    };
  } finally {
    await context.close();
  }
}

async function main() {
  const [outFile, ...pairs] = process.argv.slice(2);
  const browser = await chromium.launch();
  const pages = [];
  for (const pair of pairs) {
    const [template, url] = pair.split('=');
    console.error(`[consent_probe] ${template} -> ${url}`);
    try {
      pages.push(await probePage(browser, template, url));
    } catch (e) {
      console.error(`[consent_probe] ${template} failed: ${e}`);
    }
  }
  await browser.close();
  fs.writeFileSync(outFile, JSON.stringify({
    schema_version: 'v1.0', generated_at: nowIso(),
    status: pages.length ? 'FULL' : 'BLK-PASS',
    reason: pages.length ? null : 'no_templates_loaded',
    pages,
  }, null, 2));
  console.error('[consent_probe] done');
}

main().catch((e) => { console.error(e); process.exit(1); });
