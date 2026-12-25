# Спільні проби гешу та кодування

Ці файли перенесено зі спільного набору екосистеми, щоб перевіряти дві мовні реалізації в окремому швидкому CI.

Підстава у шаховому коді:
- `training/replay.py` кодує стан генератора через Base64 і декодує його з `validate=True`;
- `ReplayBuffer.save/load` створює та перевіряє SHA-256 контрольної суми запису.

Запуск із кореня сховища — однією командою `npm test` (вона й у звичайній перевірці сховища), або поштучно:

```sh
python3 tests/spilne/hash-vectors.py
node tests/spilne/hash-vectors.mjs
python3 tests/spilne/codec-vectors.py
node tests/spilne/codec-vectors.mjs
```

Хибні Base64 і hex-входи містяться окремо в `codec-bad.tsv`; обидва перевіряльники мають відхилити кожен із них. Набір SHA-256 також перевіряє CRC32 як додатковий спільний еталон; це не означає, що шаховий код використовує CRC32.

**Походження:**
- Набір геш-сум: `juv4uk/ecosystem/scripts/spilne/`, коміт `e50eb05c2b8ff72f389bde311575bbf317779fa7`.
- Набір Base64/hex: `juv4uk/ecosystem/scripts/spilne/`, коміт `bb5880d44f8fa56f2fed148da9891d65cfd2971f`.
