/* Minimal Lighthouse runner for the raymarching demo.
   Usage:
     RAYMARCH_URL=http://127.0.0.1:8000/raymarching-cinema.html node tools/ci/lighthouse-raymarch.js

   Exits with code 0 on success; non-zero if scores fall below thresholds.
*/

const lh = require('lighthouse');
const chromeLauncher = require('chrome-launcher');

const argv = require('minimist')(process.argv.slice(2));
const url = argv.url || process.env.RAYMARCH_URL || 'http://127.0.0.1:8000/raymarching-cinema.html';
const thresholds = { performance: 0.40, accessibility: 0.5 };

(async () => {
  const chrome = await chromeLauncher.launch({ chromeFlags: ['--headless', '--no-sandbox', '--disable-gpu'] });
  const opts = { port: chrome.port, output: 'json', onlyCategories: ['performance', 'accessibility'] };
  try {
    console.log(`Running Lighthouse for: ${url}`);
    const runnerResult = await lh(url, opts);
    const categories = runnerResult.lhr.categories;
    const perf = categories.performance.score || 0;
    const acc = categories.accessibility.score || 0;

    console.log(`Scores — performance: ${perf.toFixed(2)}, accessibility: ${acc.toFixed(2)}`);

    // print a short summary of top audits
    const top = ['first-contentful-paint','interactive','largest-contentful-paint','cumulative-layout-shift'];
    for (const auditId of top) {
      const a = runnerResult.lhr.audits[auditId];
      if (a) console.log(`${auditId}: ${a.displayValue || a.scoreDisplayMode || a.score}`);
    }

    const perfOk = perf >= thresholds.performance;
    const accOk = acc >= thresholds.accessibility;

    if (!perfOk || !accOk) {
      console.error('Lighthouse thresholds not met', { perf, acc, thresholds });
      process.exitCode = 2;
    } else {
      console.log('Lighthouse quick-check passed');
      process.exitCode = 0;
    }
  } catch (err) {
    console.error(err);
    process.exitCode = 3;
  } finally {
    await chrome.kill();
  }
})();
