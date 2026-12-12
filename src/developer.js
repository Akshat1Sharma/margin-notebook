export const devDefaults = root => ({kind:root.includes('Spring')?'spring':'java',source:'',stdin:'',output:''});
export const starter='public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello, Margin!");\n    }\n}\n';
export function validDev(d){return !!d&&['java','spring','blank'].includes(d.kind)&&['source','stdin','output'].every(k=>typeof d[k]==='string'&&d[k].length<=200000)}
export function repoName(s){const v=String(s||'').trim().replace(/^https:\/\/github\.com\//,'').replace(/\/$/,'').replace(/\.git$/,'');return /^[A-Za-z0-9][A-Za-z0-9-]{0,38}\/[A-Za-z0-9_.-]{1,100}$/.test(v)&&!v.endsWith('/.')&&!v.endsWith('/..')?v:''}
export function codespaceLink(repo){const v=repoName(repo);return v?'https://codespaces.new/'+v+'?quickstart=1':'https://github.com/codespaces'}
export function topicFolder(t){if(!/^[a-f0-9]{24}$/.test(t.id))throw Error('Invalid topic');const slug=s=>String(s).normalize('NFKD').replace(/[^a-zA-Z0-9]+/g,'-').replace(/^-|-$/g,'').toLowerCase().slice(0,48)||'topic';return ['projects',slug(t.root),...t.path.map(slug),slug(t.title)+'-'+t.id].join('/')}
export function setupCommand(t,kind){if(!['java','spring','blank'].includes(kind))throw Error('Invalid template');return `python3 tools/new_poc.py ${topicFolder(t)} --kind ${kind}`}
export function quickUrl(source,stdin){const raw=JSON.stringify({source,stdin});if(raw.length>24000)throw Error('Draft too large for quick handoff; paste it into Quick Run.');return 'quick-run.html#'+encodeURIComponent(raw)}
