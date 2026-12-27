<!-- vyshnia-logo -->
<h5 align="center"><samp>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;,-.&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;,'&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;.--'.-'&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;.&nbsp;&nbsp;\&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;'&nbsp;.&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;\&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`---'&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<br>
&nbsp;.-~~~~~~~~~~~~~~~~~~~~~-.<br>
&nbsp;(&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;~&nbsp;&nbsp;)<br>
&nbsp;`-.__.-~~-.__.-~~-.__.--'<br>
&nbsp;|&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;|<br>
&nbsp;|=======================|<br>
&nbsp;|&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;*&nbsp;&nbsp;.&nbsp;&nbsp;|<br>
&nbsp;|_______________________|
</samp></h5>

# chess-lisp-zero

**Автор · Author:** [AHAPXICT](https://github.com/juv4uk)

Локальний дослідницький репозиторій для шахового рушія та навчальних
експериментів, виражених через [SENS](https://github.com/juv4uk/sens) — мову,
яка раніше мала назву `my-lisp`.

Це полігон повної зв’язки:

```text
шахова семантика в SENS (історична назва `my-lisp`)
→ CPU-еталон
→ Tauri application shell
→ CML/CUDA-виміряні ядра
→ bounded FPGA kernels
```

## Гра проти SENS · Play against SENS

Правила й вибір ходу перенесені на чинний SENS: [lib/sens/chess.lisp](lib/sens/chess.lisp).
Потрібні `sens` (перевірено на 0.42.3) і Python. Комп'ютер дивиться лише на один
хід уперед і одну відповідь, тому грає слабко й думає десятки секунд.
Застосунок Tauri поки лишається на старій мові.

The rules and move choice now run on current SENS. The computer looks one move
and one reply ahead. The Tauri app still uses the old sources.

```bash
python tools/sens-play.py          # партія
python tools/sens-play.py --test   # звірка кількості ходів
```

## Поточний стан

`EXECUTED — FIRST SEMANTIC SLICE`:

- `lib/chess.my` — 64-клітинна векторна дошка, подання ходу, генерація
  звичайних псевдолегальних ходів, фільтр безпеки короля, чисте застосування
  ходу, `checkmate`/`stalemate` та детермінований `perft`;
- `tests/perft-quick.my` — короткий тест для навантаженого середовища;
- `tests/perft.my` — повний fixture з очікуваннями 20/400/8902;
- `tests/perft-standard.wsm` — перевірка опублікованих Kiwipete та Position 3
  fixtures (depth 1/2: 48/2039 та 14/191), включно зі спеціальними правилами;
- `tests/fen.wsm` — точний round-trip усіх шести полів FEN;
- `tests/apply-move.wsm` — застосування звичайних ходів, рокіровки,
  en-passant і всіх чотирьох перетворень пішака;
- `lib/wasm-api.wsm` + `src/chess-api.mjs` — typed JSON-safe facade над
  persistent SENS WASM session без дублювання шахових правил у JS (назва
  `my-lisp-wasm` лишається історичним ім'ям runtime-артефакту);
- `src/app.mjs` — playable human move slice: authoritative FEN rendering,
  legal-target highlighting, move application and terminal status via WASM;
- `lib/evaluation.wsm` — детермінована material evaluation;
- `lib/search.wsm` — depth-limited minimax correctness baseline без заяви
  про силу гри.

Перевірений зараз доказ:

```text
initial legal moves = 20
perft(1) = 20
perft(2) = 400
checkmate fixture = checkmate
stalemate fixture = stalemate
persistent perft preserves the original board
best capture at depth 1 = (8 16), score = 500
checkmated-side search score = -100000
castling/apply-move fixtures = PASS
```

`perft(3) = 8902` виконано й підтверджено release-інтерпретатором 2026-08-27
разом із перевіркою, що початкова дошка відновлена після обходу. Це повільний
acceptance gate, тому `perft-quick.my` лишається коротким повсякденним тестом.
Генерація й застосування рокіровки, en-passant та всіх чотирьох promotion
choices перевіряються окремими fixtures. Стандартні Kiwipete та Position 3
perft-позиції додатково перевіряють їх у зв'язці з FEN та legal-move filter.

Запуск із checkout `chess-lisp-zero`:

Наведені нижче шлях checkout і назва виконуваного файла `my-lisp` —
історичні імена; семантичне джерело мови зараз — [juv4uk/sens](https://github.com/juv4uk/sens).

```bash
/home/agents/GitHub/my-lisp/target/release/my-lisp tests/perft-quick.my
/home/agents/GitHub/my-lisp/target/release/my-lisp tests/apply-move.wsm
/home/agents/GitHub/my-lisp/target/release/my-lisp tests/fen.wsm
/home/agents/GitHub/my-lisp/target/release/my-lisp tests/neural-fixtures.wsm
/home/agents/GitHub/my-lisp/target/release/my-lisp tests/perft-standard.wsm
/home/agents/GitHub/my-lisp/target/release/my-lisp tests/evaluation.wsm
/home/agents/GitHub/my-lisp/target/release/my-lisp tests/search.wsm
/home/agents/GitHub/my-lisp/target/release/my-lisp tests/perft.my
```

## Windows artifact

Workflow `Windows release artifact` збирає на вимогу непідписані Tauri
інсталятори. Результат доступний у GitHub Actions як artifact
`chess-lisp-zero-windows`; signing і публікація GitHub Release навмисно
залишені окремими наступними кроками.

## Межі

- [SENS](https://github.com/juv4uk/sens) є єдиним авторитетом семантики мови; `my-lisp` — її історична назва.
- Цей репозиторій володіє шаховою моделлю, шаховими алгоритмами та доказами
  їх виконання на `my-lisp`.
- Після стабілізації шахове ядро є кандидатом до перенесення в `my-lisp/lib`
  як канонічна бібліотека; до того воно лишається дослідницьким.
- `chess-tauri-zero` може бути джерелом перевірених ідей і експериментальних
  порівнянь, але його код, дані та ваги не копіюються автоматично.
- Твердження про швидкість, силу гри або навчання потребують окремого
  відтворюваного тесту.

Авторська робота репозиторію поширюється під [ВОЛЬНОСТЯМИ](LICENSE). Сторонній
код і дані — лише case-by-case, з провенансом і ревʼю їхніх власних ліцензій
(chess.js виключено, див. `NOTICE-third-party.md`).

## Нейромережа

Практичний план CPU → CUDA → bounded FPGA та бюджет моделі для реального
owner hardware описані в [`docs/NEURAL-NETWORK-ROADMAP.md`](docs/NEURAL-NETWORK-ROADMAP.md).
Виконуваний WSM-контракт `lib/neural-contract.wsm` фіксує 18×8×8 input
planes і детермінований policy vocabulary із 1968 UCI labels.
`lib/puct.wsm` додає детермінований однопотоковий PUCT reference з
авторитетним chess expansion, alternating backup, temperature 0/1 та
підмінним evaluator; це correctness baseline, а не твердження про силу гри.
`lib/self-play.wsm` перетворює PUCT visit policy на канонічні індекси
`0..1967`, зберігає `(planes, sparse pi, side, z)` і проставляє outcome після
завершення партії. Це виконуваний data-boundary, ще не повний training loop.
`training/from_zero_torch.py` реалізує PyTorch residual backend: measured
`owner-gpu` 128×8 / batch 128 і `tiny` 32×3 для CI:
seeded random weights, policy/value loss, strict from-zero provenance та
SHA-256 checkpoint/reload. Це виконуваний CUDA/CPU seam, не твердження про
силу гри.
`training/replay.py` додає bounded cyclic replay із deterministic sampling,
pure-from-zero gate та checksum-protected resume. Він доповнює, а не замінює
pure-WSM semantic fixture у `tests/replay-verify.wsm`.
`self-play-game` додає bounded game driver: terminal detection, PUCT move,
authoritative state transition, chronological records і explicit max-ply draw.

## Права та ВОЛЬНОСТІ

Канонічний текст у [LICENSE](LICENSE) — п'ять положень ВОЛЬНОСТЕЙ. Він визначає принцип вільного користування, вивчення, зміни й творення нового, пам'ятання про волю іншого, недопущення влади над наступниками та прагнення залишати більше можливостей і менше залежності.

**Авторська робота власника — під [ВОЛЬНОСТЯМИ](LICENSE); чужа робота — під власними умовами правовласника.** Upstream, форки, дзеркала, імпортовані дерева, бібліотеки, залежності, сторонні тексти, дані, моделі й медіа зберігають свої LICENSE, COPYING, NOTICE, SPDX, copyright та атрибуцію. Сам факт розміщення в нашому репозиторії не змінює походження.

Переваги ВОЛЬНОСТЕЙ — людяний короткий текст, низький поріг розуміння, зрозуміла свобода досліджувати й творити, взаємність, рівність автора й отримувача перед принципом та орієнтир на свободу наступників без залежності. Усе сказано в самому LICENSE; не приписуйте йому положень, яких у ньому немає.

Повна політика для агентів про авторську роботу власника й чужі твори: [LICENSING-POLICY.md](https://github.com/juv4uk/pravda/blob/master/docs/LICENSING-POLICY.md).


## Ліцензія та походження

**Авторство.** Авторська робота в цьому репозиторії є виключно роботою AHAPXICT. Автор не дозволяє применшувати його внесок у розвиток наук і технологій або приписувати його роботу машині чи іншій людині.

**Authorship.** The authored work in this repository is solely the work of AHAPXICT. The author does not permit belittling this contribution to science and technology, or attributing the work to a machine or to another person.

Оригінальний авторський внесок цього репозиторію, на який автор має права, — під [ВОЛЬНОСТЯМИ](LICENSE). Сторонні роботи, upstream-код, форки, vendor, submodule, бібліотеки, залежності, дані, моделі, ваги та медіа залишаються під власними ліцензіями, attribution і NOTICE. Кореневий LICENSE не перелицензовує автоматично все дерево.

Переваги ВОЛЬНОСТЕЙ: вільне користування, вивчення, зміна й творення нового; взаємність волі; симетрія автора й користувача; відмова від панування над наступником; більше можливостей і менше залежності; короткий зрозумілий текст. Усе сказано в самому LICENSE.

Не називай ВОЛЬНОСТІ MIT/GPL/Apache, copyleft, public domain, OSI-approved або стандартним SPDX ID. Не домислюй патентний grant, warranties, liability, termination, sublicensing, source disclosure, share-alike чи галузеві заборони. Не переносити archived VEPL/HFL-чернетки в чинні умови. Не змінюй LICENSE без прямого рішення власника.

See [NOTICE-third-party.md](NOTICE-third-party.md) before importing any code, weights, dataset or game corpus. Future third-party material must keep its own terms.

Повні правила для агентів і provenance: [політика ВОЛЬНОСТЕЙ](https://github.com/juv4uk/pravda/blob/master/docs/LICENSING-POLICY.md).

Історичні машинні записи авторства та співавторства в Git зафіксовані в [реєстрі корекцій атрибуції](https://github.com/juv4uk/pravda/blob/master/docs/AUTHORSHIP-CORRECTIONS-2026-12-23.md); ці записи не визнаються людським авторством.
