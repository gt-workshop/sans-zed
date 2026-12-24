# Sans Zed

Sans Zed is a font that shows American English in British spelling. The text you type does not change. The font substitutes the glyphs with OpenType contextual rules.

| You type | You see |
| --- | --- |
| What is your favorite color? | What is your favourite colour? |
| The elevator is broken. | The lift is broken. |
| December 25, 2026 | 25 December 2026 |
| It is 72°F today. | It is 22°C today. |

You can try it at https://workshop.generaltranslation.dev/sans-zed.

## Use

```css
@font-face { font-family: "Sans Zed"; src: url("SansZed.woff2"); }
p { font-family: "Sans Zed"; }
```

- `font-variant-ligatures: no-contextual` turns the rules off.
- Safari draws ordinary spaces at full width whatever the font says, so gaps can come out double. A page can send U+202F for each space and U+2011 for each hyphen.
- Screen readers and copied text get the original words.

## How it works

`sources/spellings.txt` holds 4,180 pairs. A spelling changes letter by letter, so `color` gains a `u` and the cursor still moves through the word. `sources/words_zed.py` holds about 300 words that have another name in Britain, and those are replaced whole. Dates change order, and Fahrenheit becomes Celsius.

Each letter knows its place in a word, so `color` never changes inside `Colorado`.

## Limits

- Some American words have several British meanings, and the font chooses from the neighboring words only. "I want to bill the check" becomes "I want to bill the bill".
- The spelling test compares the font with the list in this repository. It finds build errors and cannot find words that the list is missing.

## Build and test

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python sources/zed.py          # fonts/SansZed.ttf and .woff2
.venv/bin/python tests/shape.py          # whole lines, through HarfBuzz
.venv/bin/python tests/spellings.py      # every pair in three letter cases, and other common words
```

`tests/spellings.py` reads `/usr/share/dict/words`, which macOS and most Linux systems have.

## License

The letters are Katagami Sans. The font is under the SIL Open Font License 1.1, in `OFL.txt`.
