const fs = require('fs'), vm = require('vm');
const s = fs.readFileSync('/home/claude/medieval-game/index.html', 'utf8');
function grab(name) { const i = s.search(new RegExp('var ' + name + '\\s*=')); if (i < 0) throw new Error(name); let j = s.indexOf('=', i) + 1; while (/\s/.test(s[j])) j++; const open = s[j], close = open === '{' ? '}' : ']'; let d = 0, k = j, q = null; for (; k < s.length; k++) { const c = s[k]; if (q) { if (c === '\\') k++; else if (c === q) q = null; continue; } if (c === '"' || c === "'") { q = c; continue; } if (c === open) d++; else if (c === close) { d--; if (!d) break; } } return vm.runInNewContext('(' + s.slice(j, k + 1) + ')'); }
const F = grab('FACTIONS'), NC = grab('NC'), DM = grab('DEFMIX'), SP = grab('SPECIAL'), CAP = grab('CAPITAL_CITY'), CR = grab('CITY_RAW'), DT = grab('DIFF_TAG'), ORDER = grab('ORDER'), HR = grab('HIST_REL'), CC = grab('CREST_CHAR');
let REALMS = null; try { REALMS = grab('REALMS'); } catch (e) {}
const hg = fs.readFileSync('/home/claude/apps/hegemony/index.html', 'utf8'); const m = hg.match(/const NATSRC = (\{.*?\});\n/s); const OLD = JSON.parse(m[1]);
const have = new Set(OLD.N.map(a => a[0])), cityHave = new Set(OLD.C.map(c => c[0]));
const city = {}; CR.forEach(c => { if (!city[c[0]]) city[c[0]] = c; });
const inWin = c => c && c[1] >= -14 && c[1] <= 146 && c[2] >= -36 && c[2] <= 64;
console.log('old sample khmer', JSON.stringify(OLD.N.find(a => a[0] === 'khmer')), JSON.stringify(F.khmer.traits));
console.log('old sample fat', JSON.stringify(OLD.N.find(a => a[0] === 'fat').slice(11)), JSON.stringify(F.fat.traits));
console.log('old sample ita', JSON.stringify(OLD.N.find(a => a[0] === 'ita').slice(11)), JSON.stringify(F.ita.traits));
const add = []; Object.keys(F).forEach(id => { if (have.has(id)) return; const cap = CAP[id], c = city[cap]; if (inWin(c)) add.push(id); else if (c && c[1] >= -20 && c[1] <= 152 && c[2] >= -40) console.log('just outside', id, F[id].name, cap, c); });
console.log('ADD', add.map(id => id + ' ' + F[id].name + ' ' + CAP[id] + ' ' + JSON.stringify(city[CAP[id]].slice(1)) + ' sel=' + JSON.stringify(DT[id]) + ' mix=' + JSON.stringify(DM[id]) + ' sp=' + JSON.stringify(SP[id]) + ' col=' + NC[id] + ' tr=' + JSON.stringify(F[id].traits)).join('\n'));
const newC = CR.filter(c => !cityHave.has(c[0]) && inWin(c)); console.log('NEW CITIES', JSON.stringify(newC));
console.log('REALMS', REALMS ? REALMS.length : null, 'OLD R', OLD.R.length, 'order has', add.map(id => ORDER.indexOf(id)).join(','));
fs.writeFileSync('ext.json', JSON.stringify({ F, NC, DM, SP, CAP, CR, DT, ORDER, HR, CC, REALMS, add, newC }));
