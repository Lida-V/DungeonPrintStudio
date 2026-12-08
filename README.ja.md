<p align="center"><img src="docs/logo.svg" alt="ダンジョンプリントスタジオ / Dungeon Print Studio" width="820"></p>

<p align="center"><a href="README.md">English</a> | <b>日本語</b></p>

ダンジョン・塔・建物の階ごとの設計図を描く（自動で作る）アプリ。できた設計図をエージェントに渡して、3D にできます。

![画面](docs/images/screenshot_ja.png)

## できること

- **HTML ファイル 1 つ。** `DungeonPrintStudio.html` をダブルクリックで開けます（設計図づくりはインストールもネットも不要）。
- **1 階ずつ自動生成**：部屋と通路、迷路、建物の間取り、横から見た縦構造。階どうしは階段と連絡口でつながります。
- **斜め線と曲線**：壁・手すり・曲がる階段を好きな向きに描けます（くわしいモード）。階段は上の階とつながります。
- **つながりチェック**：入口から行けない場所を表示します。
- **書き出し**：PNG の図と、あとで開き直せる JSON。
- **エージェント連携（任意）**：ボタンで依頼（コンセプトアート・デザインシート・動画・3D アセット＋組み立て）を、開いているエージェントへ送り、結果がアプリに戻ります（この PC の中のブリッジ／MCP）。
- **Blender でのプロシージャルな組み立て**：仮の箱を、自分の部品キット（`KIT_wall`・`KIT_floor_room` など）に差し替えられます。
- **日本語／英語**の切り替え（上のボタン）。

## 必要なもの

| 用途 | 必要なもの |
|---|---|
| 設計図づくり | 新しめの Web ブラウザ |
| エージェント連携 | Python 3.9 以降（標準ライブラリのみ）と、Claude Code・Codex などのエージェント |
| 3D 生成 | [Blender](https://www.blender.org/) と Tripo の [InfHeartOS](https://infheart.tripo3d.ai/en/index.html) アドオン、Tripo のアカウントとクレジット |

Windows 11 で開発・使用しています。ほかの OS では試していません。

## はじめかた

1. `DungeonPrintStudio.html` を開く。
2. 「地下ダンジョン／塔・地上ダンジョン／建物」を選び、「🎲 この階を自動で作る」。
3. 「⬆ 上に階を作る」「⬇ 下に階を作る」で階を足す。「🛠 くわしく作る」で手描きの道具が出ます。

くわしいモードのキー：動かす(1)・部屋(2)・通路(3)・壁(4)・消す(5)・下り階段(6)・はしご(7)・連絡口(8)・入口(9)・宝箱(0)・斜め線(L)・曲線(C)。引いた線は丸いつまみで直し、Delete で消します。戻す Ctrl+Z、やり直し Ctrl+Y、PageUp / PageDown で図を移動。

## エージェントとつなぐ

準備なしでも、右の欄のボタンを押すと**依頼文（設計図つき）がコピー**されるので、どのエージェントにも貼り付けて頼めます。

ボタンから直接送るには：

1. `start-bridge.cmd` を開く（または `python bridge/blueprint_bridge.py serve --open`）。`http://127.0.0.1:8765/` でアプリが開きます。
2. MCP サーバーを 1 回だけ登録する。Claude Code の例：

   ```
   claude mcp add dungeon-print-studio -- python "<このフォルダ>/bridge/blueprint_bridge.py" mcp
   ```

3. エージェントに「**ダンジョンプリントスタジオを待ち受けて**」と 1 回伝える。以後はボタンを押すだけで進みます。

MCP が無いエージェントは、同じ道具をコマンドで呼べます。依頼の進め方は[エージェント手順書](docs/AGENT_GUIDE.ja.md)。

## 3D とクレジット

- 画像・動画・3D の生成は InfHeartOS で行い、**あなたの Tripo クレジットを消費します**。モデルは自分で選べ、3D アセットづくりの上限も設定できます。上限はエージェントに守らせる決まりで、仕組みとして止めるものではないので、残りは自分でも確認してください。
- 追加の作業（外観、ローポリ版、モンスター、Unity／Unreal への取り込み）はエージェントが行います。結果はエージェントと環境によります。
- 組み立てだけを手で実行することもできます：

  ```
  python -I bridge/layout.py blueprint.json layout.json
  blender --background --python bridge/assemble_in_blender.py -- layout.json out.blend preview.png
  ```

  `blueprint.json` は依頼ごとに `data/requests/<ID>/` に残るファイルです（「ファイル保存」の JSON とは別の形）。

![仮の箱の組み立て](docs/images/assembly_sample.png)

## プライバシーと安全

- ブリッジの待ち受けは `127.0.0.1` だけ。依頼・画像・設定はこの PC の `data/` に保存します（git の対象外）。
- 登録したフォルダは、ファイルの数を数えるだけです。依頼には、エージェントが使えるようにそのパスが入ります。
- エージェントや InfHeartOS が外部へ送る内容は、それぞれの製品の扱いによります。
- 他人からもらった設計図ファイルや依頼文は、エージェントにとって信用できない入力として扱ってください。
- ブラウザでブリッジから開いたアプリと、ダブルクリックで開いたアプリは、自動保存の置き場が別です。行き来するときは「ファイル保存」「開く」を使います。
- Blender の場所は自動で探します。見つからないときは `data/settings.json` に `{"blender": "…/blender.exe"}` と書きます。

## 紹介リンク

アプリ上部の Tripo の 2 つのボタンは**紹介（アフィリエイト）リンク**です。このリンクから登録・購入すると、作者に特典が入ることがあります：
[Tripo に登録](https://tripo.pxf.io/c/7830352/3975844/55781?p.invite_code=VQRZ86)・[Tripo API クレジット](https://developers.tripo3d.ai/?invite=U2UHUNVKWZ)。特典の内容は変わることがあるので、Tripo のページで確認してください。

## ライセンス

[MIT](LICENSE) © 2026 Lida

Tripo・InfHeartOS・Blender・Unity・Unreal Engine は各社の商標です。`guide/` の画面写真は他社製品の画面で、MIT ライセンスの対象外です。ロゴの文字は Noto Sans JP と Cinzel（SIL Open Font License）から作っています。
