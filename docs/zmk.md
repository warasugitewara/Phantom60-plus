# ZMK の設定（ファームウェア）

> **状態: 骨組み（2026-12-16）**
> GitHub Actions で左右のファームウェアのビルドが通るところまで確かめました。実物の基板ではまだ動かしていません。
> キーマップは仮です。追加キーの役割はあとで決めます。

## ファイル

| 場所 | 中身 |
|---|---|
| [build.yaml](../build.yaml) | 何をビルドするか（左・右・設定リセット用の3つ） |
| [.github/workflows/build.yml](../.github/workflows/build.yml) | GitHub Actions でビルドする設定 |
| [config/west.yml](../config/west.yml) | 使う ZMK の版（コミットで固定） |
| [config/phantom60plus.keymap](../config/phantom60plus.keymap) | キーマップ（レイヤーとノブの割り当て） |
| [config/phantom60plus.conf](../config/phantom60plus.conf) | 機能のオンオフ（画面、ノブ、右の電池残量を PC に見せる） |
| [boards/shields/phantom60plus/](../boards/shields/phantom60plus/) | キーボード本体の定義（ピン、マトリクス、ノブ、画面） |
| [zephyr/module.yml](../zephyr/module.yml) | このリポジトリを ZMK のモジュールとして読ませる設定（`boards/` を見つけるため） |
| [design-src/src/gen_zmk_layout.py](../design-src/src/gen_zmk_layout.py) | キーの並びの定義（`phantom60plus-layouts.dtsi`）を基板の配置データから作るスクリプト |

ZMK のビルドに使うのは `config/`、`boards/`、`zephyr/`、`build.yaml`、`.github/` です。基板やケースのデータと同じリポジトリに置いていますが、ビルドには影響しません。

## ボードの指定

- `build.yaml` のボードは `xiao_ble//zmk`（Seeed XIAO nRF52840）です
- XIAO nRF52840 Plus は、通常の XIAO nRF52840 と同じチップ・同じ回路で、裏面に追加のパッド D11〜D19 が増えたものです（Zephyr 本体の Plus のボード説明に「electrically equivalent」とある）
- いまの ZMK（main、Zephyr 4.1）には Plus のボード定義がありません。Zephyr 本体の新しい版には `xiao_nrf52840_plus` があり、追加パッドは `xiao_plus_d` という名前で使えます
- そこで、同じ名前・同じ番号の `xiao_plus_d` を [phantom60plus.dtsi](../boards/shields/phantom60plus/phantom60plus.dtsi) に書きました。`<&xiao_plus_d 17 ...>` が D17 です
- D11〜D19 と nRF52840 のピンの対応は、Zephyr 本体の Plus の定義、Seeed の KiCad 部品（パッド番号 15〜23 = D11〜D19）、この基板の設計データの3つで一致しています
- ZMK が Plus に対応したら、`xiao_plus_d` の定義を消してボード指定を切り替えれば済みます

## ピン（左右共通、COL2ROW）

| 役割 | ピン | nRF52840 | 設定 |
|---|---|---|---|
| 列 COL0〜COL6 | D0〜D6 | P0.02, P0.03, P0.28, P0.29, P0.04, P0.05, P1.11 | `&xiao_d 0`〜`6` |
| 列 COL7（右だけ） | D15 | P0.10 | `&xiao_plus_d 15` |
| 行 ROW0〜ROW4 | D11, D12, D13, D18, D19 | P0.15, P0.19, P1.01, P1.05, P1.07 | `&xiao_plus_d` |
| 行 ROW5 | D14 | P0.09 | `&xiao_plus_d 14` |
| ノブ A / B | D7 / D17 | P1.12 / P1.03 | `&xiao_d 7` / `&xiao_plus_d 17` |
| nice!view SCK / MOSI / CS | D8 / D10 / D9 | P1.13 / P1.15 / P1.14 | SPI（spi2） |

設定で気をつけたところ:

- **NFC のピン:** D14 と D15 は NFC のアンテナ用のピンなので、`&uicr { nfct-pins-as-gpios; }` で普通のピンとして使う設定にしています（NFC は使わない）
- **I2C を止める:** XIAO の初期設定では D4・D5 が I2C ですが、この基板では列に使うので止めています
- **nice!view の SPI:** 初期設定の SPI は D9 を MISO に使いますが、この基板では D9 が画面の CS です。MISO を外したピン設定を自分で書いています
- **ノブ:** EC11 の共通端子は GND につながっているので、A・B は内部プルアップにしています
- **マトリクス:** 列から電流を流して、ダイオードを通って行で読む向き（COL2ROW）。基板のダイオードの向き（カソードが行側）と合っています
- **右の列番号:** 右は列が7から始まる（`col-offset = <7>`）ので、全体では 6行 × 15列 です

## 基板との照合（2026-12-16）

KiCad の基板データ（`pcb/left/left.kicad_pcb`、`pcb/right/right.kicad_pcb`）から、部品ごとのつながりを読み出して設定と照らし合わせました。

- XIAO の各パッドのつながり: 左右とも上の表と一致
- スイッチ: 左38個・右43個すべて、配置データの行・列とつながりが一致（重複なし）
- ノブの押し込み: 左右とも ROW5・COL3 で、ほかのキーと重なりなし
- ダイオード: 全部カソードが行側（COL2ROW と一致）
- nice!view のソケット: 1番から MOSI, SCK, 3V3, GND, CS

ずれは見つかりませんでした。

## キーマップ（仮）

| レイヤー | 入り方 | 中身 |
|---|---|---|
| Base | いつも | Mint60 と同じ並び。2つに分けた横長キー（スペース、Enter、Shift、BackSpace）は両方とも同じキー。追加キーは未定（何もしない） |
| F-keys | 左サイドの真ん中を押している間 | 数字の段が F1〜F12、Esc の位置が `` ` ``、BackSpace の位置が Delete。ほかは Base のまま（透過） |
| System | 右下の Fn を押している間 | 数字の段で Bluetooth の切り替え（1〜5台目）と登録の削除、USB/Bluetooth の切り替え。WASD が矢印。左右のサイド上で書き込みモード、サイド真ん中で再起動 |

ノブは、左が音量、右が Page Up / Page Down。押し込みは左がミュート、右が再生/一時停止です。

キーの並びを変えたとき（基板の配置を変えたとき）は、リポジトリの一番上で次を実行すると `phantom60plus-layouts.dtsi` が作り直されます。

```
python3 design-src/src/gen_zmk_layout.py
```

## ファームウェアの入手と書き込み

1. `config/` などを変えて push すると、GitHub Actions がビルドします（Actions のタブ → いちばん新しい実行 → `firmware` をダウンロード）
2. 中に `phantom60plus_left.uf2`、`phantom60plus_right.uf2`、`settings_reset.uf2` が入っています
3. XIAO を USB でつなぎ、リセットボタンを素早く2回押すと USB ドライブとして見えるので、そこへ `.uf2` をコピーします
4. 初めて書くときや、左右がつながらないときは、先に左右両方に `settings_reset.uf2` を書いてから、左右それぞれのファームを書きます

## 実物でしか確かめられないこと

- 左右が Bluetooth でつながるか、PC とのペアリング
- NFC のピンを普通のピンにする設定が効くか（初回起動時に設定を書き込んで再起動する仕組み。UF2 での書き込みでも効く想定）
- nice!view の表示の向き（基板にはピンが上に来る向きで付けるので、逆さまに見える可能性がある）
- ノブの回す向きと、1クリックあたりの反応（逆なら、キーマップの `sensor-bindings` の2つのキーを入れ替える）
- 電池残量の表示と、電池の持ち
- 全キーが反応するか（はんだ付け後に1つずつ確認）
