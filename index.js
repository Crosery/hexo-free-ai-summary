const { spawnSync } = require('node:child_process');
const path = require('node:path');

let alreadyRan = false;

hexo.extend.filter.register('before_generate', function () {
  const cfg = hexo.config.free_ai_summary || {};
  if (cfg.enable === false) return;
  if (alreadyRan) return;
  alreadyRan = true;

  const root = hexo.base_dir;
  const toolPath = path.join(__dirname, 'lib', 'generate_summaries.py');

  const apiKey = cfg.api_key || process.env.FREE_AI_SUMMARY_API_KEY || process.env.LONGCAT_API_KEY;
  const baseUrl = cfg.base_url || process.env.FREE_AI_SUMMARY_BASE_URL || 'https://api.longcat.chat/openai/v1/chat/completions';
  const model = cfg.model || process.env.FREE_AI_SUMMARY_MODEL || 'LongCat-Flash-Lite';
  const field = cfg.field || 'description';
  const postsDir = path.join(root, cfg.posts_dir || 'source/_posts');
  const limit = String(cfg.limit || 50);

  if (!apiKey) {
    hexo.log.warn('[free-ai-summary] API key not found. Skip auto summary generation.');
    hexo.log.warn('[free-ai-summary] Set free_ai_summary.api_key or env FREE_AI_SUMMARY_API_KEY / LONGCAT_API_KEY.');
    return;
  }

  const args = [
    toolPath,
    '--posts-dir', postsDir,
    '--api-key', apiKey,
    '--base-url', baseUrl,
    '--model', model,
    '--field', field,
    '--limit', limit,
  ];

  if (cfg.force) args.push('--force');
  if (cfg.two_paragraphs !== false) args.push('--two-paragraphs');

  hexo.log.info('[free-ai-summary] checking posts before generate...');
  const result = spawnSync('python3', args, {
    cwd: root,
    stdio: 'inherit',
    env: process.env,
    timeout: 1000 * 60 * 10,
  });

  if (result.error) throw result.error;
  if (typeof result.status === 'number' && result.status !== 0) {
    throw new Error(`[free-ai-summary] generator exited with code ${result.status}`);
  }

  hexo.log.info('[free-ai-summary] summary check finished.');
});
