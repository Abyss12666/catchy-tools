import {readFileSync,writeFileSync} from 'node:fs';
function read(name){return readFileSync(new URL(name,import.meta.url),'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n');}
const code=['src/receipt.mjs','synthetic/cases.mjs'].map(f=>read(f).replace(/^export /gm,'')).join('\n');
const html=read('src/page.html').replace('/* LOGIC */',()=>code);
writeFileSync(new URL('index.html',import.meta.url),html);
