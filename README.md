# Phantom60+

Mint60 風の 60% 配列を真ん中で左右に分けて、キーを足した無線の分割キーボードです。
名前の「60+」は、60% 配列が土台でそこにキーを追加した、という意味です。

![Phantom60+ 完成イメージ（斜めから）](images/finished_angled.png)

> **状態: 設計 v0.1（未発注・未検証）**
> 基板もケースもまだ一度も作っていません。データはそろっていますが、実物での確認はこれからです。
> 作る前に確かめることの一覧は [docs/pcb-case-README.md の「まだ確かめていないこと」](docs/pcb-case-README.md#まだ確かめていないこと作る前に確認) にあります。

## 特徴

| 項目 | 内容 |
|---|---|
| 配列 | Mint60 風の 60%（数字の段あり）を 6 と 7 の間で分割、ロウスタッガード、19mm ピッチ |
| キー数 | 81（左38・右43）。外側サイドに3、内側に3、スペースの横に1キーを追加 |
| 横長キー | スペース・Enter・右Shift・BackSpace は2つに分割（最大1.75u、スタビライザー不要） |
| マイコン | Seeed Studio XIAO nRF52840 Plus（左右に1個ずつ） |
| スイッチ | Kailh Choc V2 互換（ロープロファイル）、ホットスワップ。使う予定なのは Kailh Purple Iris（[下を参照](#使う予定のスイッチ)） |
| ファームウェア | ZMK。普段用と、キーの反応待ちを短くしたゲーム用の2種類を GitHub Actions でビルド（[docs/zmk.md](docs/zmk.md#ゲーム向けの設定入力の遅れ)） |
| 画面 | nice!view を左右に1枚ずつ（電池残量など） |
| ノブ | EC11 互換のロータリーエンコーダー（押せる）を左右に1個ずつ |
| 電池 | 640mAh（DTP443442）を左右に1個ずつ |
| 接続 | 左右間は無線。左を USB-C で PC につなぐと有線（1000Hz）でも使える |
| ケース | 3D プリント（Ender 3 の 220×220mm で刷れる大きさ）。右は2個に分けてアリ溝＋接着でつなぐ |
| 傾斜 | 差し替え式の脚で 2.5・3・5・7・9 度（2.5度が Mint60 に近い） |

## 見た目

### 完成イメージ

![Phantom60+ 完成イメージ（上から）](images/finished_top.png)

オレンジは役割をあとで決める追加キー、灰色は修飾キーです。キーキャップの形や色、画面の表示は見た目の例で、寸法は設計データと同じです。

### 配列の叩き台（初期案のモック）

![配列の叩き台](images/layout-draft-v1.svg)

最初に作った配置の図です。このあと、横長キーを2つに分けるなどの変更をしています（今の形は上の完成イメージ）。

### 基板

| 左 | 右 |
|---|---|
| ![左の基板](pcb/left/left_preview.png) | ![右の基板](pcb/right/right_preview.png) |

2層・1.6mm。KiCad 9 で作り、Freerouting で配線。DRC エラー0、配線もれ0（[左](pcb/left/drc.txt)・[右](pcb/right/drc.txt)）。

### ケース

| 左（1個で印刷） | 右（2個に分けて印刷） |
|---|---|
| ![左のケース](case/case_left_preview.png) | ![右のケース](case/case_right_parts_preview.png) |

右は全体で約243mm あって Ender 3 に入らないので、2個に分けています。床のアリ溝でかみ合わせて接着し、上に載せた基板をネジ留めしてつなぎます。

### 傾斜

![傾斜の比較（横から）](images/tilt_side.png)

ケースの底は平らなままで、奥に棒状の脚をネジで付けて角度を変えます。図は 0・3・5・7・9 度で、2.5 度の脚も用意しています。数字は [docs/pcb-case-README.md の「傾斜」](docs/pcb-case-README.md#傾斜2026-12-16-追加) にあります。

## 使う予定のスイッチ

スイッチは **Kailh Purple Iris**（型番 CPG1353S01D01-21、静音タイプ）を使うつもりです。Choc V2 と同じ足の形なので、この基板のホットスワップソケットにそのまま挿せる想定です。

- Kailh の図面に書かれた値: 押す力 30±10gf、反応するまで 0.8mm、いちばん下まで 1.8mm
- 基板の穴は、この図面の推奨パターン（Recommended PCB Layout）に合わせてあります。角の突起用の穴は図面どおり 2×1.5mm の長穴です
- 公式図面（PDF）: [PurpleIris-CPG1353S01D01-21.pdf](https://files.keeb.supply/products/purple-iris-low-profile-switches/PurpleIris-CPG1353S01D01-21.pdf)（keeb.supply が公開しているもの）

図面は Kailh の資料なので、このレポには入れていません。このレポのライセンス（CC BY-NC-SA 4.0）の対象外です。

## ファイルの地図

| 場所 | 中身 | いつ使う |
|---|---|---|
| [docs/00_まとめ.md](docs/00_まとめ.md) | 全体のまとめと進み具合 | 迷ったらここ |
| [docs/requirements.md](docs/requirements.md) | 最初の要望メモ | 元の希望を見返すとき |
| [docs/decisions.md](docs/decisions.md) | 決まったことの一覧 | 仕様を確かめるとき |
| [docs/BOM.md](docs/BOM.md) | 部品リストと値段の目安 | 部品を買うとき |
| [docs/ordering.md](docs/ordering.md) | JLCPCB の注文設定、段階に分けた買い物リスト、JLC3DP の素材と目安 | 発注するとき |
| [docs/assembly.md](docs/assembly.md) | 組み立て手順（はんだ付けの順番、電池の向きの確かめ方） | 組み立てるとき |
| [docs/pcb-case-README.md](docs/pcb-case-README.md) | 基板とケースの細かい説明、ピン割り当て、未確認事項、作り直す手順 | 組み立てやファームを書くとき |
| [pcb/left/](pcb/left/), [pcb/right/](pcb/right/) | KiCad の基板データ。`*_gerber.zip` が基板業者に出すファイル | 基板を発注するとき |
| [case/](case/) | ケースの STL と OpenSCAD の元データ。自分で刷るのは `case_left.stl`、`case_right_part1_controller.stl`、`case_right_part2_outer.stl`。印刷サービス用に右の一体版 `case_right_onepiece.stl` もある | 3D プリントするとき |
| [case/tilt/](case/tilt/) | 傾斜の脚。角度ごとに左1本・右2本（例: 5度なら `legs_*_5deg.stl` の3本） | 傾斜を付けるとき |
| [images/](images/) | 完成イメージ、配列の叩き台、傾斜の比較図。`finished_scene.scad` は完成イメージの元データ | 見た目を見るとき |
| [design-src/](design-src/) | 基板・ケース・脚を作り直すためのスクリプトと自作フットプリント | 設計を変えるとき |
| [docs/zmk.md](docs/zmk.md) | ZMK の設定の説明（ボードの指定、ピン、仮のキーマップ、書き込み方、ゲーム向けの設定、ZMK Studio） | ファームを触るとき |
| [config/](config/), [boards/](boards/), [build.yaml](build.yaml) | ZMK の設定一式（キーマップは `config/`、キーボードの定義は `boards/`）。GitHub Actions でビルドされる | キーマップを変えるとき |

## 作るときの流れ（予定）

1. 未確認事項を確かめる（[一覧](docs/pcb-case-README.md#まだ確かめていないこと作る前に確認)）
2. 基板（`pcb/*/*_gerber.zip`）と部品（[docs/BOM.md](docs/BOM.md)）を注文する。設定と順番は [docs/ordering.md](docs/ordering.md)
3. ケースを試し刷りして、右のアリ溝のはまり具合を確かめる
4. はんだ付け（手順は [docs/assembly.md](docs/assembly.md)）
5. ZMK の設定（キーの役割、レイヤー、ノブ、画面）

## キーマップ（仮）

![キーマップ](images/keymap.svg)

キーマップを変えると、GitHub Actions がこの図を描き直します。ZMK Studio を使うと、左を USB でつないで画面からキーの役割を変えられます（[docs/zmk.md](docs/zmk.md)）。

ピン割り当ては [docs/pcb-case-README.md](docs/pcb-case-README.md#ピン割り当てzmk-用col2row) にあります。ZMK の設定は骨組みができていて、GitHub Actions で左右のビルドが通ります（キーマップは仮。[docs/zmk.md](docs/zmk.md)）。

## Special thanks

- [Mint60](https://github.com/eucalyn/mint60)（設計: [Eucalyn](https://github.com/eucalyn) さん）: 配列と傾斜の元にさせてもらいました。Phantom60+ は Mint60 を参考にした個人の作品で、Mint60 の公式のものではありません
- [Anthropic](https://www.anthropic.com/) さん: Claude Duet の体験クレジットのおかげで、設計からファームの骨組みまで一気に進められました。ありがとう！

## ライセンス

このリポジトリの中身（基板データ、ケースのデータ、図、文書、スクリプト）は、すべて
[クリエイティブ・コモンズ 表示 - 非営利 - 継承 4.0 国際（CC BY-NC-SA 4.0）](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ja) で公開しています。全文は [LICENSE](LICENSE) にあります。

- 作者の表示（warasugi）をすれば、使ったり、改変したり、配ったりできます
- 営利目的での利用（販売など）はできません
- 改変したものを配るときは、同じ CC BY-NC-SA 4.0 にしてください

Copyright © 2026 warasugi
