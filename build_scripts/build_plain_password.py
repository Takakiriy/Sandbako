#!/usr/bin/env python3
# AI-generated code
# Sandbako を付けていないパスワード生成アプリ（Password_generator_without_Sandbako_Japanese.html）を作る。
# 記事の「AI に Sandbako を付けてもらう」の手順を、読者が試すためのサンプル。
# Sandbako を付けたサンプル（Password_generator_Japanese.html）の template の中身を取り出し、単独で開ける HTML にする。
# アプリの部分を直すときは、build_password.py の側を直す（このスクリプトの中に、アプリの元は無い）
# Builds the password generator without Sandbako (Password_generator_without_Sandbako_Japanese.html).
# It is a sample for readers to try the step "have an AI attach Sandbako" in the article.
# It takes the content of the template element of the sample with Sandbako (Password_generator_Japanese.html) and makes it an HTML file that opens on its own.
# To change the app parts, change build_password.py (this script holds no source of the app)
# 使い方 / Usage: python3 build_plain_password.py __SampleFolder__
import re
import sys

#region: Main

def main():
    sample_folder = sys.argv[1]  # Password_generator_Japanese.html があるフォルダー / Folder with Password_generator_Japanese.html
    with open(sample_folder + "/Password_generator_Japanese.html", encoding="utf-8") as file:
        page = file.read()

    app = remove_sandbako_features(app_part(page))
    head_part, body_part = split_at_body_content(app)
    with open(sample_folder + "/Password_generator_without_Sandbako_Japanese.html", "w", encoding="utf-8") as file:
        file.write(HEADER + head_part + "</head>\n<body>\n" + body_part + "</body>\n</html>\n")

#endregion:

#region: PlainPage

HEADER = """<!DOCTYPE html>
<!-- AI-generated code -->
<!-- Sandbako を付けていないパスワード生成アプリ。Sandbako を付ける手順を試すためのサンプル。
     このファイルには、値を外へ送れないようにする仕組み（Sandbako）が入っていない。使うときは、Sandbako を付けて、チェックしてから使う -->
<html lang="ja" translate="no" spellcheck="false">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>パスワード生成</title>
"""

def app_part(
    # Sandbako を使ったページから、template（id="safety-app"）の中身を取り出す
    page,  # str;  Sandbako を使ったページの HTML
):  # str;  template の中身
    match = re.search(r'<template id="safety-app">\n(.*?)</template>', page, flags=re.S)
    if match is None:
        raise SystemExit("ERROR: template (id=\"safety-app\") not found")

    return match.group(1)

def remove_sandbako_features(
    # アプリの部分から、Sandbako があるときだけ意味を持つ書き方を取り除く
    app,  # str;  template の中身
):  # str;  取り除いた後の HTML
    bar_padding = r"[^\n]*padding-top: var\(--safety-bar-height, 0px\);[^\n]*\n"
    language_comment = "I18N 版は安全性のモジュールの safetyNoticeLanguage() で決め、英語版と日本語版は固定する"
    if len(re.findall(bar_padding, app)) != 1  or  app.count(language_comment) != 1:
        raise SystemExit("ERROR: the app part is not as expected")
    app = re.sub(bar_padding, "", app)
    app = app.replace(language_comment, "日本語版なので、固定する")
    if "safety" in app.lower():
        raise SystemExit("ERROR: the app part still uses a Sandbako feature")

    return app

def split_at_body_content(
    # 本文の最初の要素（main）の前を head に入れる部分、その後を body に入れる部分として分ける
    app,  # str;  template の中身
):  # tuple[str, str];  head に入れる部分と、body に入れる部分
    position = app.index("<main ")

    return app[:position], app[position:]

#endregion:

main()
