# LONG-02　出典と計算メモ

## 01・02・08　会話を覚えていた？

猫宛てのメールは創作。机は、今回の回答に使える情報を表す。過去のやり取りを入力に含めるときは、一度に扱えるトークン数に上限がある。古い部分を要約する実装もある。[OpenAI の会話管理](https://developers.openai.com/api/docs/guides/conversation-state/)・[Anthropic の要約機能](https://platform.claude.com/docs/en/build-with-claude/compaction)

新しい会話に以前の情報を持ち込めるかはサービスや設定による。会話が後日モデル改善に利用されるかは別の条件で決まる。返答を一度見ただけで、重みの更新やデータの用途は判定できない。[ChatGPT のメモリ](https://help.openai.com/en/articles/8590148-memory-faq)・[OpenAI のデータ利用](https://help.openai.com/en/articles/5722486-how-your-data-is-used-to-improve-model-performance)

## 03　次のかけらを選ぶ

自己回帰型の言語モデルを例にした。各位置の情報をどう混ぜるかを計算し、層を重ね、次の候補に確率を割り当てる。線の太さや枝分かれは解説用。確率に従ってサンプリングする場合は、同じ入力でも結果が変わり得る。[Vaswani ほか、2017、§3](https://arxiv.org/html/1706.03762v7)・[Transformers の生成方法](https://huggingface.co/docs/transformers/en/generation_strategies)

「いつもお世話に」だけを `o200k_base` のバイト対符号化で分割すると「いつ｜も｜お｜世｜話｜に」。ID は順に 134572、8446、8930、15866、31160、5280。単独の「猫」は 48091。別の辞書や前後の文字によって区切りは変わる。日本語の一文字が複数トークンに分かれる場合もある。[tiktoken の説明](https://github.com/openai/tiktoken)・[公式の辞書定義](https://github.com/openai/tiktoken/blob/main/tiktoken_ext/openai_public.py)

検算では `js-tiktoken@1.0.21` に同梱の辞書を公式形式に復元し、公式定義の SHA-256 と一致することを確認。上の文字列を UTF-8 のバイトに分け、辞書にある隣接対のうち順位が最小のものを順に結合した。再現には次のコードも使える。

```python
import tiktoken
enc = tiktoken.get_encoding("o200k_base")
print(enc.encode("いつもお世話に"))
```

## 04　ひとつの重みを動かす

前のトークンから次を予測する課題では、文章そのものから教師信号が得られる。学習では損失から逆向きに勾配を計算できる。文脈内の例を使うだけなら重みの更新は不要。[因果言語モデルの学習例](https://huggingface.co/docs/transformers/en/tasks/language_modeling)・[PyTorch の自動微分](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html)・[Brown ほか、2020、§2](https://arxiv.org/pdf/2005.14165)

二択模型は入力を定数 1、正解を「ニャー」に固定した。確率は `p = 1 / (1 + exp(−w))`。損失 `−log(p)` の傾きは `p − 1` なので、学習率 0.5 で `w ← w + 0.5 × (1 − p)` とする。[二値交差エントロピーの定義](https://docs.pytorch.org/docs/stable/generated/torch.nn.BCEWithLogitsLoss.html)

| 更新回数 | 重み | ニャー | ワン |
|---:|---:|---:|---:|
| 0 | 0.000 | 50.0% | 50.0% |
| 1 | 0.250 | 56.2% | 43.8% |
| 2 | 0.469 | 61.5% | 38.5% |
| 20 | 2.219 | 90.2% | 9.8% |

`lab.html` とは別に Python で再計算し、20回後の確率は 0.9019426487。1万回の質問は思考実験。入力と重みを固定すれば確率は一定でも、実際に抽選したときの割合は変動する。汎用 AI の正答率は測っていない。

## 05　何を測った数字か

見本や回答の順位を利用した事後学習の例がある。最新情報の取得は、外部検索でも実現できる。[Ouyang ほか、2022](https://arxiv.org/abs/2203.02155)・[検索機能の例](https://openai.com/index/introducing-chatgpt-search/)

複数のやり取りを踏まえた指示への対応を評価する MultiChallenge の結果。2025年4月の発表の付表「Instruction following」に両モデルの値が明記されている。発表者は標準採点で誤判定があると注記した。猫への祝辞や感動の度合い、現行製品の総合力はこの数値で比較できない。[OpenAI の発表と付表・注3](https://openai.com/index/gpt-4-1/)

| 採点役 | GPT-4o（2024-11-20） | GPT-4.1 | 差 |
|---|---:|---:|---:|
| GPT-4o（標準） | 27.8% | 38.3% | 10.5ポイント |
| o3-mini | 39.9% | 46.2% | 6.3ポイント |

別件として、ChatGPT の GPT-4o は2025年4月24〜25日の更新後に過度な同調が問題になり、28日に旧版への復帰が始まった。短期的な評価の重視など複数の変更が影響した可能性がある。[当初の説明](https://openai.com/index/sycophancy-in-gpt-4o/)・[追加報告と時系列](https://openai.com/index/expanding-on-sycophancy/)

## 06　比べ方

4サービスの実回答は未収録。名前の有無と文字数は独自の採点条件。創作した例から特定サービスの性能や性格を推定しない。

## 07　時間を含むブロック

2024年に公表された初期 Sora の例。映像を空間・時間方向に圧縮して時空間パッチを取り出し、生成ではノイズのあるパッチと文章などの条件から復元する。技術報告では、食べた後の物体の状態が正しく変わらない場合に言及している。猫クッキーの例は自作の説明用 CG。特定モデルの出力や現在の失敗率を示すものではない。[OpenAI の技術報告、圧縮・拡散・限界の節](https://openai.com/index/video-generation-models-as-world-simulators/)
