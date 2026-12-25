# こだち配列

Keyball39 用の QMK キーマップです。Vim での操作を意識した英語配列と、薙刀式を参考にした日本語配列を切り替えて使います。記号は主に JIS 配列、日本語は IME のローマ字入力を想定しています。

## 基本操作

最下段の **英 / 日** で入力を切り替えます。長押し中は **Tab → CMD**、**Space → NUM**、**Backspace → SYM** に切り替わります。

## キー配列

最下段は親指キーです。右トラックボール構成では「替」の位置にキーがありません。

- 制＝Tab、空＝Space、削＝Backspace、改＝Enter、替＝Alt
- 取＝Esc、消＝Delete、昇＝Page Up、降＝Page Down、選＝Menu、左・右＝マウスクリック
- ⌃＝Ctrl、⇧＝Shift、◆＝GUI、▽＝下のレイヤーを引き継ぐ、—＝割り当てなし

### ENG · 英語

|    |    |    |    |    |    |    |    |    |    |    |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Ｑ | Ｖ | Ｓ | Ｆ | ： |    | ； | Ｕ | Ｉ | Ｒ | Ｋ |
| Ｇ | Ｔ | ， | Ｅ | Ｏ |    | Ｃ | Ａ | ． | Ｎ | Ｊ |
| Ｂ | Ｌ | Ｍ | Ｈ | Ｗ |    | Ｘ | Ｄ | Ｐ | Ｙ | Ｚ |
| 英 |    |    | 制 | 空 |    | 削 | 改 | 替 |    | 日 |

Enter の長押しは Shift、英語配列の `,` と `.` の長押しは Ctrl です。英字は 250 ms の長押しで大文字になります。

### JPN · 日本語（単打）

|    |    |    |    |    |    |    |    |    |    |    |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| ← | こ | き | を | ／ |    | ＊ | ま | な | る | → |
| と | し | 、 | か | に |    | く | い | 。 | ん | ー |
| お | も | っ | て | は |    | つ | の | う | た | そ |
| 英 |    |    | 制 | 空 |    | 削 | 改 | 替 |    | 日 |

「←」「→」はカーソル移動ではなく、指定の記号列（`<-` または `->`）に続けて Space を送ります。変換結果や句読点は IME の設定に依存します。

### JPN · かなシフト

|    |    |    |    |    |    |    |    |    |    |    |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| — | り | え | ち | — |    | — | へ | や | さ | — |
| み | ら | れ | あ | け |    | ろ | す | れ | よ | ～ |
| せ | ふ | ひ | わ | め |    | む | ほ | ね | ゆ | ぬ |
| 英 |    |    | 制 | 空 |    | 削 | 改 | 替 |    | 日 |

左手の「、」を押しながら右手のキー、または右手の「。」を押しながら左手のキーを押します。例として「、」＋「ま」で「へ」、「。」＋「こ」で「り」を入力します。— はシフト側に文字の割り当てがない位置です。

「、」「。」は単打後の濁音・半濁音や定型文の入力にも使います。組み合わせは [かな変換と定型文のテーブル](lib/co_touch.c) を参照してください。

### SYM · Backspace 長押し

|    |    |    |    |    |    |    |    |    |    |    |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| ＜ | ［ | （ | ｛ | ▽ |    | ｀ | ｝ | ） | ］ | ＞ |
| ▽ | ▽ | ⌃／ | ⇧↑ | ⌃昇 |    | ＂ | ＃ | ？ | ｜ | ～ |
| ▽ | ⇧← | ⇧→ | ⇧↓ | ⌃降 |    | ＇ | ＆ | ＾ | ＠ | ▽ |
| — |    |    | 取 | ⇧制 |    | ▽ | ▽ | ▽ |    | ▽ |

SYM が最上位の間はトラックボールでスクロールできます。

### NUM · Space 長押し

|    |    |    |    |    |    |    |    |    |    |    |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| ▽ | ／ | ＊ | ▽ | ▽ |    | ▽ | ４ | ５ | ６ | ７ |
| ＼ | ＝ | ！ | ＋ | ▽ |    | ８ | ９ | １ | ２ | ３ |
| ▽ | ％ | ＄ | － | ＿ |    | ▽ | ▽ | ▽ | ▽ | ▽ |
| ▽ |    |    | ▽ | ▽ |    | ⌃Ｓ | ０ | ⌃Ｘ |    | ▽ |

### CMD · Tab 長押し

|    |    |    |    |    |    |    |    |    |    |    |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| ◆Ｅ | ⌃Ｗ | ⌃Ｓ | ⌃Ｆ | ◆Ｌ |    | ⌃⇧Ｖ | F4 | F5 | F6 | F7 |
| 右 | 選 | 左 | ↑ | 昇 |    | F8 | F9 | F1 | F2 | F3 |
| ⌃Ｚ | ← | → | ↓ | 降 |    | ⌃⇧Ｘ | ⌃Ｘ | ⌃Ｖ | ⌃Ｃ | ⌃⇧Ｃ |
| ▽ |    |    | ▽ | ▽ |    | 消 | ⌃改 | ⇧改 |    | — |

左上段の GUI+L は Windows の画面ロック用です。CMD はレイヤー名です。macOS でも表の Ctrl は Ctrl として送信されます。Ctrl+Shift+X/C/V はそれぞれ履歴・定型文・ダイレクト用の割り当てで、実際の動作は接続先の設定に依存します。

### IME の切り替え

- ENG に切り替えると `KC_LNG2`、JPN に切り替えると `KC_LNG1` を送ります。
- SYM・NUM・CMD から同じ入力レイヤーに戻るときは、IME 切り替えを再送しません。
- SYM の Esc は英語入力に戻し、`KC_LNG2` に続いて Esc を送ります。

レイヤーやショートカットは [keymap.c](keyball39/keymap.c)、長押しの設定は [config.h](keyball39/config.h) で変更できます。

## macOS でのビルド

Apple Silicon で HEX 生成まで確認しています。実機への書き込みと動作確認は未実施です。

### 初回セットアップ

Git、uv、Python 3.9、GNU Make、AVR 用の GCC・binutils・avr-libc を用意します。確認環境は Python 3.9.6、avr-gcc 8.5.0 です。以下は新規環境向けです。既に取得済みのディレクトリや作成済みのリンクは再作成不要です。

```bash
mkdir -p ~/Projects/keyboards
cd ~/Projects/keyboards
git clone https://github.com/toto0003/co_touch.git co_touch
git clone https://github.com/Yowkees/keyball.git keyball
git -C keyball checkout --detach f78a2585a941d011d2dee94484c33fc85be3d453
git clone --depth 1 --branch 0.22.14 https://github.com/qmk/qmk_firmware.git qmk
git -C qmk submodule update --init --depth 1 lib/lufa

uv venv --python 3.9
source .venv/bin/activate
uv pip install 'qmk==1.1.5' 'milc<1.9' 'setuptools<81' -r qmk/requirements.txt

kb="$PWD/keyball/qmk_firmware/keyboards/keyball"
ln -s "$kb" qmk/keyboards/keyball
ln -s "$PWD/co_touch/keyball39" "$kb/keyball39/keymaps/co_touch"
ln -s "$PWD/co_touch/lib" "$kb/lib/co_touch"
```

### ビルド

`co_touch` 内で編集したファイルはリンク経由でビルドに反映されます。以下の `make` は GNU Make です。環境によっては `gmake` に置き換えてください。

```bash
cd ~/Projects/keyboards
source .venv/bin/activate
cd qmk
make -j4 SKIP_GIT=yes keyball/keyball39:co_touch
```

生成物は `~/Projects/keyboards/qmk/keyball_keyball39_co_touch.hex` です。このコマンドでは実機への書き込みは行いません。
