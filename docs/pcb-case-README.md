# 分割キーボード 基板とケース v0.1（2026-12-15）

まだ何も発注していません。

## 中身
- [pcb/left/](../pcb/left/), [pcb/right/](../pcb/right/): KiCad 9 の基板データ（`.kicad_pcb`）、製造用ガーバー一式の zip（`*_gerber.zip`）、表裏の図（svg）、全体の図（`*_preview.png`）、DRC 結果（`drc.txt`）
- [case/](../case/): 3Dプリント用 STL と、寸法を変えられる OpenSCAD の元データ（`.scad`）。左は1個、右は2個（part1 がXIAO側、part2 が外側）
- [docs/BOM.md](BOM.md): 部品リスト
- [design-src/](../design-src/): データを作り直すためのスクリプトと自作フットプリント

## 使った道具
- KiCad 9.0.9（公式の Docker イメージ）で配置・DRC・ガーバー出力
- Freerouting 2.5.0 で自動配線（配線もれ0、DRC エラー0）
- OpenSCAD 2021.01 でケース

## 基板の決めごと
- 2層、1.6mm、配線 0.2〜0.25mm（電源とGNDは0.4mm）、すき間 0.2mm、ビア 0.6/0.3mm、両面GNDベタ
- キーは Choc V2 ホットスワップ（ソケットとダイオードは裏面）、19mm ピッチ
- XIAO は表面に直付け、USB-C は基板の上端（左右とも。右も充電に使う）
- nice!view はXIAOの下、ピンが上に来る向き
- 電源スイッチは上端（ケースの切り欠きから操作）。電池用コネクタは裏面
- リセットは XIAO 本体のボタンを使う（外付けのリセットボタンはなし）
- ネジ穴 M2 各8か所。キーの間で、スイッチ本体から0.3mm以上離れた所だけを選んだ

### スイッチ穴を公式図面に合わせた（2026-12-16）
- 照合した図面: Kailh の公式図面 PG1353（料号 CPG1353S01D01-21、Purple Iris）の Recommended PCB Layout（Pattern Side）。図面そのものは Kailh のものなので、このレポには入れていない。Purple Iris 以外の Choc V2 も同じ穴で使える前提の図公式図面 PDF は https://files.keeb.supply/products/purple-iris-low-profile-switches/PurpleIris-CPG1353S01D01-21.pdf で公開されている（keeb.supply）。（図中の注記「此孔开成此形状便于所有此系列轴共用」＝この形の穴にするとこのシリーズの軸すべてで共用できる）
- 中心穴 ø5.00、足の穴2つ、ソケット位置は、今までの基板と0.05mm以内で一致していた（変更なし）
- 変えたのは角の突起用の穴だけ: ø1.6 の丸穴 → 図面どおり 2×1.5mm の長穴（めっきなし）。位置は同じ (-5, 5.15)、長い方が基板の上下方向。左38個・右43個すべて
- 長穴が丸穴より上下に0.2mmずつ伸びたので、近くを通っていた配線が近すぎになった。左右とも配線を全部引き直した（Freerouting、配線もれ0）。そのあと ENC1 の GND 足をベタに直結、左の ENC_B の短い配線2本を 0.19mm に細くして、DRC エラー0（左右とも）
- ガーバーの穴データでは長穴は 1.5mm ドリルで0.5mm動かす形（G85）で入っている

## ピン割り当て（ZMK 用、COL2ROW）
| 役割 | 左 | 右 |
|---|---|---|
| 列 COL0〜COL6 | D0〜D6 | D0〜D6 |
| 列 COL7 | なし | D15（P0.10、NFC ピンを GPIO にする設定が必要） |
| 行 ROW0〜ROW5 | D11, D12, D13, D18, D19, D14 | 同じ |
| エンコーダー A / B | D7 / D17 | 同じ |
| nice!view SCK / MOSI / CS | D8 / D10 / D9 | 同じ |

D14（P0.09）も NFC ピンなので、左右とも `nfct-pins-as-gpios` の設定が必要です。
ROW5 はサイドの3キー、エンコーダーの押し込み、行に入りきらないキーに使っています。
各キーの行と列は [design-src/build/left.json](../design-src/build/left.json), [right.json](../design-src/build/right.json) の `matrix` にあります。

## ケース
- 底2mm、基板の下に7mmの空間（電池4.6mm＋ソケット1.8mm＋余裕）、壁2mm、基板の上に1.5mm出る高さ
- 基板は M2 ネジで上から留め、ケース側の柱には M2 の熱圧入インサートを入れる想定（`.scad` の `insert_d` を1.7にすると M2 タッピングネジ用の下穴になる）
- 電池はXIAOの下の空間に置き、低い仕切りで位置を決める
- Ender 3（造形範囲 220×220mm）で刷れる大きさにしてある
  - 左: 約196×106mm、1個で印刷
  - 右: 全体で約243mm あり、斜めに置いても最小約225mm角になって入らないので2個に分けた。part1 約124×106mm、part2 約127×102mm
  - 右の2個は床のアリ溝（2か所、すき間0.15mm）でかみ合わせ、接着剤で固定する。上に載せた基板を両側の柱にネジ留めするので、基板もつなぎの役をする
  - アリ溝がきつい・ゆるい場合は part1・part2 の `.scad` にある `dt_fit` を同じ値に変えて出し直せる
  - 印刷サービス（JLC3DP など）に出すとき用に、分けていない一体版 [case/case_right_onepiece.stl](../case/case_right_onepiece.stl)（約243×106×12mm、`.scad` もあり）も作った（2026-12-16）。中身は part1＋part2 と同じ形で、Ender 3 には入らない。素材と値段の目安は [ordering.md](ordering.md) の4
- 高さはどれも12.1mm（底が平らな状態）

### 傾斜（2026-12-16 追加）
- ケースの底は平らなまま。奥の端に棒状の脚を1本ずつ（左1本、右は part1・part2 に1本ずつ）ネジで付けて傾ける。手前の下の角は机に付いたまま
- 脚は [case/tilt/](../case/tilt/) に 2.5・3・5・7・9度の5種類（2.5度が Mint60 に近い角度）。脚の `.scad` の `deg` を変えれば好きな角度で出し直せる（[design-src/src/legs.py](../design-src/src/legs.py) でまとめて出力）
- 付け方: ケースの床に脚用の柱（直径6mm、高さ5mm）があり、M2 インサートを底から押し込む。脚の下側から M2×6mm のネジで留める（ネジ頭は脚の座ぐりに沈む）
- 脚用の柱の位置は奥の壁から6mm内側、キーの列のあいだ。左 x=19・114、右 x=19・57・95・161（基板の座標）。電池と仕切り、ノブの下は避けた。柱の上と基板の裏のソケットのあいだは約2.2mm
- 脚の長さ: 左190mm、右 part1 用111mm、part2 用122mm。どれも Ender 3 の220mm以内。平らな面を下にして刷れる（サポート不要）
- 角度ごとの数字（奥の上端の高さは机から、ノブの上がり分は平らなときとの差）

| 角度 | 脚の厚さ（ネジの所） | ケース奥の上端の高さ | ノブの上がり分 |
|---|---|---|---|
| 0度（脚なし） | なし | 12.1mm | 0 |
| 2.5度（Mint60 相当） | 4.1mm | 16.7mm | 3.9mm |
| 3度 | 4.9mm | 17.6mm | 4.6mm |
| 5度 | 8.2mm | 21.3mm | 7.7mm |
| 7度 | 11.5mm | 24.9mm | 10.8mm |
| 9度 | 14.8mm | 28.5mm | 13.9mm |

- 脚は外側だけに付くので、電池・nice!view・ノブ・USB-C の穴の位置は変わらない。傾けると奥にあるノブと画面がそのぶん高くなる
- Mint60 の傾斜角は、公式のリポジトリ、Mint60 の作者のビルドガイド、遊舎工房の商品ページには数字が書かれていなかった
- Phantom60+ の作者が使っている Mint60 は、奥にアクリル2枚分を足して傾けている。アクリルの厚さは個人の計測記事（zenn.dev/riontomys「キーボードのモデル別高さのサンプル」）で2mm、同じ表で Mint60 の高さは最低25.0mm・最高29.0mm（差4mm＝2枚分と一致）。奥行きを約95〜110mm とすると atan(4/奥行き) で約2.1〜2.4度 → 2.5度の脚を追加。奥行きと板の厚さは公式資料では未確認

## まだ確かめていないこと（作る前に確認）
（Choc V2 の中心穴 5.0mm は 2026-12-16 に公式図面 ø5.00 で確認済み。上の「スイッチ穴を公式図面に合わせた」を参照）
- nice!view のピン順（MOSI, SCK, VCC, GND, CS）は公開されているフットプリントに合わせたもので、公式資料では未確認
- nice!view をピンが上に来る向きで付けるので、表示が逆さまになる場合はファームウェア側で回す必要があるかもしれない
- 電池 DTP443442(PHR) のコネクタの赤黒の向き。基板側は1番ピンがプラス
- XIAO nRF52840 Plus 用の ZMK のボード指定 → `xiao_ble//zmk` に、追加パッド D11〜D19 を shield 側で足す形にして、ビルドは通った（2026-12-16、[zmk.md](zmk.md)）。実物での動作は未確認
- M2 ネジの頭とキーキャップの角が当たらないか（低頭ネジを推奨）
- 右ケースのアリ溝のはまり具合（プリンターごとに差が出るので、まず小さく試し刷りすると安心）
- 傾斜の脚がぐらつかないか。手前だけにゴム足を貼ると角度がゆるくなる（2mmで約1度）。脚の下にも同じ厚さのゴム足を貼ればほぼ変わらない

## 作り直す手順（design-src）
どれも `design-src/` フォルダの中で実行します。出力は `design-src/out/` に出るので、できたものを `pcb/`・`case/` にコピーします（`out/` はレポに入れていません）。

1. `python3 src/layout.py` → `src/route_outline.py` → `src/final_outline.py` → `src/footprints.py`（shapely が必要）
2. KiCad 9 の Python で `src/build_pcb.py left`（right も）→ `build/*.dsn` を Freerouting で配線 → `src/finish_pcb.py left` → `src/post_fix.py left` → `src/export.sh left`（`finish_pcb.py`・`post_fix.py`・`export.sh` は KiCad の Docker コンテナの中で、`design-src` を `/work` に置いて動かす前提）
   - 長穴は KiCad の DSN 書き出しで配線禁止の形にならないので、今回は `build/route/*.dsn`（長穴の所を幅2.1mmの配線禁止にしたもの）で配線した。作り直すときはこの DSN を使う
3. `python3 src/case.py`（OpenSCAD が必要）
4. `python3 src/legs.py`（傾斜の脚、OpenSCAD が必要）
5. `python3 src/render_scene.py` → `render/scene.scad` を OpenSCAD で開くと完成イメージになる（[images/finished_scene.scad](../images/finished_scene.scad) はこれをレポ内のケースSTLを読む形にしたもの）
