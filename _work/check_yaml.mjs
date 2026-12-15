// 校验 DSH profile 的 YAML 与 provider / 默认模型（ESM）
import y from 'js-yaml';
import fs from 'fs';

const P = 'C:/Users/HPCT/.dsh/profiles/web/cordis.patch.yml';
const d = y.load(fs.readFileSync(P, 'utf8'));
console.log('YAML_OK, 顶层类型 =', Array.isArray(d) ? 'array(' + d.length + ')' : typeof d);

let prov = null;
const defaults = [];
const walk = (node, path) => {
  if (!node || typeof node !== 'object') return;
  if (Array.isArray(node)) { node.forEach((v, i) => walk(v, path + '[' + i + ']')); return; }
  if (node.providers && typeof node.providers === 'object') prov = node.providers;
  if ((node.provider || node.model) && (String(path).includes('agent-default') || node.id === 'agent-default-model')) {
    defaults.push({ path, provider: node.provider, model: node.model });
  }
  for (const k of Object.keys(node)) walk(node[k], path + '.' + k);
};
walk(d, '$');

console.log('providers =', prov ? Object.keys(prov).join(',') : '(未找到)');
if (prov && prov.intern) {
  console.log('intern.baseURL  =', prov.intern.baseURL);
  console.log('intern.api      =', prov.intern.api);
  console.log('intern.apiKeyEnv=', prov.intern.apiKeyEnv);
  console.log('intern.models   =', prov.intern.models.map((m) => m.id).join(','));
}
console.log('默认模型 =', JSON.stringify(defaults));
