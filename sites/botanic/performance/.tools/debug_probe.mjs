import puppeteer from "puppeteer";

const URL = process.argv[2];
const browser = await puppeteer.launch({
  headless: "new",
  args: ["--no-sandbox", "--disable-dev-shm-usage"],
});
const page = await browser.newPage();
// Use a realistic UA
await page.setUserAgent("Mozilla/5.0 (Linux; Android 11; moto g power (2021)) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36");
await page.setViewport({ width: 412, height: 915, deviceScaleFactor: 2, isMobile: true, hasTouch: true });

const response = await page.goto(URL, { waitUntil: "domcontentloaded", timeout: 60000 });
console.log("status:", response.status(), "url:", response.url());
console.log("headers content-type:", response.headers()["content-type"]);
const html = await page.content();
console.log("html length:", html.length);
console.log("title:", await page.title());
// wait a bit
await new Promise(r => setTimeout(r, 5000));
const resCount = await page.evaluate(() => performance.getEntriesByType("resource").length);
console.log("resources observed:", resCount);
await browser.close();
