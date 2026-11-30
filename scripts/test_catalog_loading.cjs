const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {gunzipSync} = require('node:zlib');
const {chromium} = require('playwright');

const docs = path.resolve(__dirname, '../docs');
const base = 'http://jobs.test/project/';
const live = JSON.parse(gunzipSync(fs.readFileSync(path.join(docs, 'data/live.json.gz'))));

test('慢网可先看官网岗位，单个数据文件故障可独立恢复', async t => {
  const browser = await chromium.launch();
  t.after(() => browser.close());
  const page = await browser.newPage({viewport: {width: 390, height: 780}});
  await page.clock.setFixedTime(new Date(live.date + 'T12:00:00+08:00'));
  const errors = [], requests = [];
  page.on('pageerror', err => errors.push(err.message));
  let release, failCatalog = false, failResearch = true;
  const waitForIndex = new Promise(resolve => { release = resolve; });
  await page.route(base + '**', async route => {
    const file = new URL(route.request().url()).pathname.slice('/project/'.length) || 'index.html';
    requests.push(file);
    if (file === 'assets/catalog.json') {
      await waitForIndex;
      if (failCatalog) return route.fulfill({status: 503});
    }
    if (file === 'assets/analysis.json.gz' && failResearch) return route.fulfill({status: 503});
    return route.fulfill({path: path.join(docs, file)});
  });

  await page.goto(base + '#jobs', {waitUntil: 'domcontentloaded'});
  const preview = page.locator('#job-list a.job-row');
  const rows = page.locator('#job-list button.job-row');
  const cutoff = new Date(Date.parse(live.date) - live.freshDays * 86400000).toISOString().slice(0,10);
  const open = live.jobs.filter(j => j.state === 'open' && j.observed >= cutoff);
  assert.deepEqual(await preview.evaluateAll(links => links.map(a => a.href)), open.slice(0,12).map(j => j.url));
  assert(await preview.first().isVisible());
  assert(await page.locator('#company-filter').isDisabled());
  await page.goto(base + '#jobs?kind=' + encodeURIComponent('实习'), {waitUntil: 'domcontentloaded'});
  await preview.first().waitFor({state: 'hidden'});
  release();
  await rows.first().waitFor();
  assert.equal(await page.locator('#kind-filter').inputValue(), '实习');
  assert.deepEqual(await rows.evaluateAll(items => items.map(b => b.dataset.job)), open.filter(j => j.kinds.includes('实习')).slice(0,12).map(j => j.id));
  assert.deepEqual([...new Set(requests.filter(f => f.includes('.json')))], ['assets/catalog.json']);

  const example = open.find(j => j.kinds.includes('实习') && j.sourceState !== 'missing');
  await page.locator('#query').fill(example.id);
  await page.locator('#catalog-loading').waitFor({state: 'hidden'});
  await page.locator('#job-list button').filter({hasText: example.title}).first().click();
  await page.locator('#local-copy .raw-text').first().waitFor();
  assert.equal(await page.locator('#dialog-body .source-cta').getAttribute('href'), example.url);
  await page.locator('#dialog-body [data-glossary]').click();
  await page.getByRole('heading', {name: '研究资料暂未载入'}).waitFor();
  failResearch = false;
  await page.locator('#dialog-body').getByRole('button', {name: '重试'}).click();
  await page.locator('#guide-query').waitFor();
  await page.locator('#reader-back').click();
  await page.locator('#local-copy .raw-text').first().waitFor();

  failCatalog = true;
  await page.reload({waitUntil: 'domcontentloaded'});
  const retry = page.locator('#catalog-loading').getByRole('button', {name: '重试'});
  await retry.waitFor();
  await page.locator('#catalog-loading').getByText('查看首批岗位').click();
  await preview.first().waitFor();
  failCatalog = false;
  await retry.click();
  await rows.first().waitFor();
  assert.equal(await page.locator('#company-filter').isEnabled(), true);
  assert.equal(await page.locator('#job-list button').first().getAttribute('data-job'), open[0].id);
  assert.deepEqual(errors, []);
});
