# Sandbako

Sandbako（サンドバコ）は、AI が作った 1つの HTML ファイルのアプリに、パスワードなどの秘密の値を入れても、その値が外へ出ないようにするためのテンプレートです。
アプリを、通信できない枠の中に閉じ込めます。値を止めるのは、アプリのコードではなく、ブラウザーです。

名前は、sandbox の box を、日本語の「箱」に替えた造語です。

- 作者: Takakiri（GitHub の ID は Takakiriy）
- ライセンス: MIT（[LICENSE.txt](LICENSE.txt)）
- 版: 3.0（公開の準備中です。リリースは、まだありません）

## 使い方を書いた記事

使い方は、次の記事に書きます。記事を公開したら、ここにリンクを入れます。

- Qiita: 「AI 製アプリにパスワードを入れて大丈夫？ Sandbako で閉じ込める」（公開の準備中）
- Zenn: 同じ題名の記事（公開の準備中）

本物のリポジトリは、作者の記事と互いにリンクしています。記事からこのリポジトリへのリンクと、このページから記事へのリンクの両方があることを確かめてください。

## サンプルのページ

ブラウザーで、そのまま開いて試せます。

- [サンプルのパスワード生成アプリ](https://takakiriy.github.io/Sandbako/samples/Password_generator_Japanese.html): Sandbako を使ったアプリの例です。右上の「このファイルの安全性」を押すと、何を止めているかの説明が開きます。
- [値を外へ送ろうとするサンプル](https://takakiriy.github.io/Sandbako/samples/Leak_test_app_Japanese.html): 入力した値を、実在しない宛先へ 5つの方法で送ろうとするアプリです。ブラウザーが止めることを、自分の目で確かめられます。
- [Sandbako を付けていないパスワード生成アプリ](https://takakiriy.github.io/Sandbako/samples/Password_generator_without_Sandbako_Japanese.html): AI に Sandbako を付けてもらう手順を、試すためのサンプルです。ファイルは [samples/3.0](samples/3.0) からダウンロードできます。
- [開き方のガイド](https://takakiriy.github.io/Sandbako/release_files/Sandbako_opening_guide.html): 秘密の値を扱うときの、ファイルの開き方です。

## 何がどこにあるか

| 知りたいこと、したいこと                     | 見るところ                                                                          |
|----------------------------------------------|-------------------------------------------------------------------------------------|
| テンプレートを使って、アプリを作る           | [release_files](release_files) の Sandbako_safety_template で始まるファイル         |
| 受け取ったアプリを、使ってよいかチェックする | [Sandbako_check_procedure.md](release_files/Sandbako_check_procedure.md)            |
| 秘密の値を扱うときの、ファイルの開き方       | [Sandbako_opening_guide.html](release_files/Sandbako_opening_guide.html)            |
| サンプルのアプリの HTML ファイル             | [samples](samples)                                                                  |
| 値が外へ出ない仕組みと、設計の理由           | [Sandbako_design.md](Sandbako_design.md)                                            |
| 版ごとに直したこと                           | [history.md](history.md)                                                            |
| このリポジトリを更新する手順（管理者向け）   | [Sandbako_for_maintainers.html](Sandbako_for_maintainers.html)                      |

テンプレートは、コメントの言語が違う 3つの版があります。コードは同じです。

- Sandbako_safety_template_Japanese.html: 日本語だけ
- Sandbako_safety_template_English.html: 英語だけ
- Sandbako_safety_template.html: 日本語と英語の両方（I18N 版）

## 止められないもの

Sandbako は、すべてを止めるものではありません。ブラウザーの拡張機能、DNS プリフェッチ、コピーした値の 3つは、仕組みでは止められません。
初めの 2つは、ファイルの開き方で止めます。くわしくは、開き方のガイドと、仕組みの資料にあります。

## English

Sandbako is a template that keeps secret values, such as passwords, from leaving a single-file HTML app made by AI.
It confines the app in a frame that cannot communicate. The browser, not the app code, blocks the values.

- Author: Takakiri (GitHub ID: Takakiriy)
- License: MIT ([LICENSE.txt](LICENSE.txt))
- Version: 3.0 (in preparation; there is no release yet)

The templates are in [release_files](release_files). The comments in Sandbako_safety_template_English.html are in English.
The article that explains how to use it is in Japanese and is in preparation. The other documents in this repository are in Japanese.
