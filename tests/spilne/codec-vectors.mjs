// SPDX-License-Identifier: LicenseRef-VOLNOSTI
// Повторно використано з juv4uk/ecosystem/scripts/spilne/codec-vectors.mjs; коміт bb5880d44f8fa56f2fed148da9891d65cfd2971f
// Спільні проби Base64 і шістнадцяткового: та сама перевірка друга мова - JavaScript (Node.js).
//
//     node codec-vectors.mjs [тека з пробами]
//
// Читає codec-vectors.tsv і codec-bad.tsv. Кодувальники тут узяті з Node (Buffer),
// не власні, - так проба звіряє дві різні реалізації. Код виходу 1, якщо хоч
// щось не збіглося.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HEX = /^[0-9a-fA-F]*$/;
const STD = /^[A-Za-z0-9+/]*={0,2}$/;
const URL_SAFE = /^[A-Za-z0-9_-]*$/;

function readTsv(path, columns) {
  const rows = [];
  const lines = readFileSync(path, 'utf8').split('\n');
  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i].replace(/\r$/, '');
    if (!line || line.startsWith('#')) continue;
    const parts = line.split('\t');
    if (parts.length !== columns) {
      throw new Error(`${path}: рядок ${i + 1}: треба ${columns} стовпців через табуляцію, а маємо ${parts.length}`);
    }
    rows.push([i + 1, parts]);
  }
  return rows;
}

function decodeHexStrict(text) {
  if (text.length % 2) throw new Error('непарна довжина');
  if (!HEX.test(text)) throw new Error('літера поза hex-абеткою');
  return Buffer.from(text, 'hex');
}

function decodeBase64Strict(text, urlSafe) {
  if (urlSafe) {
    if (!URL_SAFE.test(text)) throw new Error('символ поза url-абеткою');
    if (text.length % 4 === 1) throw new Error('довжина 1 за модулем 4');
    const out = Buffer.from(text, 'base64url');
    if (out.toString('base64url') !== text) throw new Error('неканонічне: молодші біти не нулі');
    return out;
  }
  if (!STD.test(text)) throw new Error('символ поза абеткою');
  if (text.length % 4) throw new Error('довжина не кратна чотирьом');
  const out = Buffer.from(text, 'base64');
  if (out.toString('base64') !== text) throw new Error('неканонічне: молодші біти не нулі');
  return out;
}

const folder = process.argv[2] ?? dirname(fileURLToPath(import.meta.url));
const good = readTsv(join(folder, 'codec-vectors.tsv'), 5);
const bad = readTsv(join(folder, 'codec-bad.tsv'), 4);
let wrong = 0;

for (const [number, [name, dataHex, b64, b64u, upper]] of good) {
  const data = decodeHexStrict(dataHex);
  if (data.toString('hex') !== dataHex) {
    console.log(`НІ  рядок ${number} «${name}»: вхід не малий hex: ${dataHex}`);
    wrong += 1;
  }
  const got = [data.toString('base64'), data.toString('base64url'), data.toString('hex').toUpperCase()];
  const want = [b64, b64u, upper];
  const labels = ['base64', 'base64url', 'hex-великі'];
  for (let k = 0; k < 3; k += 1) {
    if (got[k] !== want[k]) {
      console.log(`НІ  рядок ${number} «${name}»: ${labels[k]} ${got[k]}, а у файлі ${want[k]}`);
      wrong += 1;
    }
  }
  if (!decodeBase64Strict(b64, false).equals(data)) {
    console.log(`НІ  рядок ${number} «${name}»: base64 не вертається у вхід`);
    wrong += 1;
  }
  if (!decodeBase64Strict(b64u, true).equals(data)) {
    console.log(`НІ  рядок ${number} «${name}»: base64url не вертається у вхід`);
    wrong += 1;
  }
  if (!decodeHexStrict(upper).equals(data)) {
    console.log(`НІ  рядок ${number} «${name}»: hex-великі не вертаються у вхід`);
    wrong += 1;
  }
}

for (const [number, [name, kind, value]] of bad) {
  try {
    if (kind === 'hex') decodeHexStrict(value);
    else if (kind === 'base64') decodeBase64Strict(value, false);
    else if (kind === 'base64url') decodeBase64Strict(value, true);
    else {
      console.log(`НІ  хибний рядок ${number} «${name}»: невідомий вид ${kind}`);
      wrong += 1;
      continue;
    }
  } catch {
    continue;
  }
  console.log(`НІ  хибний рядок ${number} «${name}»: прийнято ${JSON.stringify(value)}, а мав бути відхилений`);
  wrong += 1;
}

console.log(`JavaScript: перевірено ${good.length} добрих проб і ${bad.length} хибних, розбіжностей ${wrong}`);
process.exit(wrong ? 1 : 0);
