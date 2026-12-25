// SPDX-License-Identifier: LicenseRef-VOLNOSTI
// Повторно використано з juv4uk/ecosystem/scripts/spilne/hash-vectors.mjs; коміт e50eb05c2b8ff72f389bde311575bbf317779fa7
// Спільні проби CRC32 і SHA-256: та сама перевірка друга мова - JavaScript (Node.js).
//
//     node hash-vectors.mjs [шлях до hash-vectors.tsv]
//
// CRC32 рахує власним побітовим кодом (поліном 0xEDB88320, початок 0xFFFFFFFF,
// вихід XOR 0xFFFFFFFF), SHA-256 - node:crypto. Код виходу 1, якщо хоч один
// рядок не збігся.
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

function crc32(bytes) {
  let crc = 0xffffffff;
  for (const byte of bytes) {
    crc ^= byte;
    for (let bit = 0; bit < 8; bit += 1) {
      crc = (crc >>> 1) ^ ((crc & 1) === 1 ? 0xedb88320 : 0);
    }
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function hexOf(bytes) {
  let out = '';
  for (const byte of bytes) out += byte.toString(16).padStart(2, '0');
  return out;
}

const path = process.argv[2] ?? new URL('hash-vectors.tsv', import.meta.url);
const lines = readFileSync(path, 'utf8').split('\n');
let total = 0;
let bad = 0;
for (let i = 0; i < lines.length; i += 1) {
  const line = lines[i].replace(/\r$/, '');
  if (!line || line.startsWith('#')) continue;
  const parts = line.split('\t');
  if (parts.length !== 4) {
    console.log(`НІ  рядок ${i + 1}: треба 4 стовпці через табуляцію, а маємо ${parts.length}`);
    bad += 1;
    continue;
  }
  const [name, dataHex, crc, sha] = parts;
  const data = Buffer.from(dataHex, 'hex');
  if (hexOf(data) !== dataHex) {
    console.log(`НІ  рядок ${i + 1} «${name}»: вхід не hex: ${dataHex}`);
    bad += 1;
    continue;
  }
  total += 1;
  const gotCrc = crc32(data).toString(16).padStart(8, '0');
  const gotSha = createHash('sha256').update(data).digest('hex');
  if (gotCrc !== crc) {
    console.log(`НІ  рядок ${i + 1} «${name}»: crc32 ${gotCrc}, а у файлі ${crc}`);
    bad += 1;
  }
  if (gotSha !== sha) {
    console.log(`НІ  рядок ${i + 1} «${name}»: sha256 ${gotSha}, а у файлі ${sha}`);
    bad += 1;
  }
}
console.log(`JavaScript: перевірено ${total} проб, розбіжностей ${bad}`);
process.exit(bad ? 1 : 0);
