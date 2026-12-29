#!/usr/bin/env python3
# AI-generated code
# Sandbako 3.0 のテンプレートの I18N 版・英語版・日本語版を、1つの元から作る。
# Builds the I18N, English, and Japanese editions of the Sandbako 3.0 template from one source.
# 使い方 / Usage: python3 build_templates.py __OutputFolder__
# 作った後で、safety_check.py --update-csp で CSP のハッシュ値を入れる / Afterwards, fill in the CSP hashes with safety_check.py --update-csp
# Sandbako の管理者へ: テンプレートが変わったら、Sandbako_for_maintainers.html の手順で新しいリリースを出し、記事に載せた SHA-256 を直す（記事は、リリースのファイルの SHA-256 の一覧 Sandbako_SHA-256_list.txt の SHA-256 を載せている。テンプレートが変わると、その値が変わる）
# To the maintainer of Sandbako: when the templates change, publish a new release following Sandbako_for_maintainers.html and update the SHA-256 value in the article (the article shows the SHA-256 of Sandbako_SHA-256_list.txt, the list of the SHA-256 values of the release files; it changes when the templates change)

import os
import sys

import comment_language

#region: Main

def main():
    output_folder = sys.argv[1]
    for edition in ("i18n", "en", "ja"):
        page = build_page(edition)
        write_text(os.path.join(output_folder, EDITIONS[edition]["file"]), page)
        print(EDITIONS[edition]["file"], len(page.splitlines()), "lines")


def build_page(edition):
    info = EDITIONS[edition]
    page = PAGE
    page = page.replace("@@HEADER@@", HEADER[edition])
    page = page.replace("@@HTML_LANG@@", info["html_lang"])
    page = page.replace("@@HEAD_BLOCK@@", build_head_block(edition))
    page = page.replace("@@TITLE@@", info["title"])
    page = page.replace("@@APP@@", SAMPLE_APP[edition])
    page = page.replace("@@BODY_BLOCK@@", build_body_block(edition))
    if edition != "i18n":
        page = comment_language.select(page, edition)  # 日本語版のコメントは日本語のみ、英語版は英語のみ。両方を書くのは I18N 版だけ
                                                       # Comments are Japanese only in the Japanese edition and English only in the English edition. Only the I18N edition has both
    return page

#endregion:

#region: Blocks

def build_head_block(edition):
    info = EDITIONS[edition]
    block = HEAD_BLOCK
    block = block.replace("@@CSP_CHECK@@", CSP_CHECK[edition])
    block = block.replace("@@HEAD_SCRIPT_COMMENT@@", HEAD_SCRIPT_COMMENT[edition])
    block = block.replace("@@HEAD_SCRIPT@@", HEAD_SCRIPT[edition])
    return block.replace("@@LJ@@", info["label_ja"]).replace("@@LE@@", info["label_en"])


def build_body_block(edition):
    info = EDITIONS[edition]
    block = BODY_BLOCK
    block = block.replace("@@I18N_NAMES@@", I18N_NAMES if edition == "i18n" else "")
    block = block.replace("@@NOSCRIPT@@", NOSCRIPT[edition])
    block = block.replace("@@GUIDE@@", GUIDE[edition])
    block = block.replace("@@LINKS@@", LINKS[edition])
    block = block.replace("@@ARIA@@", POPUP_ARIA[edition])
    block = block.replace("@@CLOSE_ARIA@@", CLOSE_ARIA[edition])
    block = block.replace("@@BOXES@@", build_boxes(edition))
    block = block.replace("@@GUARD@@", GUARD)
    block = block.replace("@@START@@", START_SCRIPT[edition])
    block = block.replace("@@LANGUAGE_CSS@@", LANGUAGE_CSS if edition == "i18n" else "")
    block = block.replace("@@MENU_CSS@@", MENU_CSS if edition == "i18n" else "")
    return block.replace("@@LJ@@", info["label_ja"]).replace("@@LE@@", info["label_en"])


def build_boxes(edition):
    info = EDITIONS[edition]
    if edition == "i18n":
        languages = ["en", "ja"]
    else:
        languages = [edition]

    boxes = []
    for language in languages:
        box = BOX[language]
        box = box.replace("@@CLASS@@", " safety-notice-language-" + language if edition == "i18n" else "")
        box = box.replace("@@MENU@@", MENU[language] if edition == "i18n" else "")
        # 版の行には、テンプレートの作者の名前も出す。アプリの中身まで作者が保証しているように見えないよう、同じ行に断りを付ける
        # The version line also shows the name of the template author. A note on the same line keeps it from looking as if the author vouches for the app
        if language == "ja":
            box = box.replace("@@VERSION@@", info["label_ja"] + "（テンプレートの作者: Takakiri。このアプリの作者とは限りません）")
        else:
            box = box.replace("@@VERSION@@", info["label_en"] + " (template author: Takakiri, not necessarily the author of this app)")
        boxes.append(box)
    return "\n\n".join(boxes)


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)

#endregion:

#region: Editions

EDITIONS = {
    "i18n": { "file": "Sandbako_safety_template.html",          "html_lang": "en", "title": "__PageTitleEnglish__",
              "label_ja": "Sandbako 3.0",          "label_en": "Sandbako 3.0" },
    "en":   { "file": "Sandbako_safety_template_English.html",  "html_lang": "en", "title": "__PageTitle__",
              "label_ja": "Sandbako 3.0 英語版",   "label_en": "Sandbako 3.0 English edition" },
    "ja":   { "file": "Sandbako_safety_template_Japanese.html", "html_lang": "ja", "title": "__PageTitle__",
              "label_ja": "Sandbako 3.0 日本語版", "label_en": "Sandbako 3.0 Japanese edition" },
}

#endregion:

#region: Page

PAGE = """<!DOCTYPE html>
<!-- AI-generated code -->
@@HEADER@@
<html lang="@@HTML_LANG@@" translate="no" spellcheck="false">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
@@HEAD_BLOCK@@
<title>@@TITLE@@</title>
</head>
<body>

<!-- アプリ。モジュールが、sandbox の iframe の中で動かす
     The app. The module runs it inside a sandboxed iframe -->
<template id="safety-app">
@@APP@@
</template>

@@BODY_BLOCK@@
</body>
</html>
"""

HEADER_COMMON = """
     このファイルは、モジュールの使い方を示すサンプルのページでもある。template の中は、作るページに合わせて書き換えてよい。
     This file is also a sample page showing how to use the module. The content of the template may be rewritten for the page being made.

     【新しいページを作るとき】
     [Making a new page]
     このファイルをコピーし、template（id="safety-app"）の中にアプリを書き、「このファイル固有」の印の間を書き換える。
     Copy this file, write the app in the template (id="safety-app"), and rewrite the lines between the "File-specific" marks.
     - ファイル名は、アプリの名前にする（例: File_encryptor_Japanese.html）。Sandbako は付けない（Sandbako は安全性モジュールと、このテンプレートの名前）。
       名前の最後の言語（_Japanese、_English）は、同じアプリのほかの言語の版と区別したいときに付ける。付けなくてもよい
       Name the file after the app (e.g. File_encryptor_Japanese.html). Do not add Sandbako (Sandbako is the name of the safety module and this template).
       Add the language at the end of the name (_Japanese, _English) when you want to tell it from other language editions of the same app. It may be omitted
     - このコメント（ファイルの先頭の、テンプレートの使い方）は、アプリの短い説明に置き換えてよい。head の塊と body の塊の中のコメントは、変えない（マスターと比べる対象のため）
       This comment (how to use the template, at the top of the file) may be replaced with a short description of the app. Do not change the comments inside the head block and the body block (they are compared with the master)
     - template の中には、html・head・body の要素と DOCTYPE を書かず、style 要素、script 要素、本文の要素をそのまま並べる
       In the template, do not write html, head, or body elements or DOCTYPE. Put style elements, script elements, and body elements as they are
     - アプリの中では、通信、外部のファイルの読み込み、ブラウザーへの保存、ページの移動、新しいウィンドウ、ダウンロード、iframe は使えない。
       クリップボードへの書き込みは、ボタンを押したときなどの操作の中でだけ使える（Clipboard API は使えないので、document.execCommand("copy") を使う）
       In the app, communication, loading external files, browser storage, navigation, new windows, downloads, and iframes cannot be used.
       Writing to the clipboard works only during a user action such as pressing a button (the Clipboard API is not available, so use document.execCommand("copy"))
       execCommand("copy") は選択している範囲をコピーするので、先に選択する。input と textarea は element.select() で選ぶ。ほかの要素は次のようにする
       execCommand("copy") copies the current selection, so select first. For input and textarea, use element.select(). For other elements:
         const  range = document.createRange();  range.selectNodeContents(element);
         getSelection().removeAllRanges();  getSelection().addRange(range);  document.execCommand("copy");  getSelection().removeAllRanges();
     - ページ内のリンク（href="#id"）は、見張りのスクリプトがその要素までスクロールさせ、戻るボタンで戻れるように閲覧履歴に項目を足す。CSS の :target は効かない（URL の # が変わらないため）
       In-page links (href="#id") are scrolled to the element by the guard script, which adds a browsing history entry so the back button works. CSS :target does not work (the # in the URL does not change)
     - 上端の帯は、アプリの上に重なる（空いている部分にはアプリが見える）。アプリの文書には、CSS の変数 --safety-bar-height（帯の高さ）と
       --safety-bar-free-width（画面の左端から、帯の中の一番左のものまでの空いている幅）が入り、変わるたびに window にイベント safetybarchange が出る。
       画面の上端に置くもの（道具の行など）は、幅が --safety-bar-free-width に収まるなら上端に、収まらないなら top: var(--safety-bar-height) に置く。
       本文の先頭には、padding-top: var(--safety-bar-height, 0px) などで、帯の高さの分の余白を空ける
       The top bar overlaps the app (the app shows in its empty parts). The app document gets the CSS variables --safety-bar-height (the bar height) and
       --safety-bar-free-width (the free width from the left edge of the screen to the leftmost item in the bar), and the event safetybarchange fires on window each time they change.
       Put things at the top of the screen (such as toolbars) at the top if their width fits in --safety-bar-free-width, otherwise at top: var(--safety-bar-height).
       Leave space for the bar height at the start of the body, for example with padding-top: var(--safety-bar-height, 0px)
     - スクロールは iframe の中でするので、アプリの中の position: fixed、sticky、vh は、普通のページと同じく見えている範囲に付く。
       ただし、印刷のときは iframe をアプリの文書の高さに広げるので、高さを 100vh にした要素があると、印刷が途中で切れる（min-height: 100vh は問題ない）
       Scrolling happens inside the iframe, so position: fixed, sticky, and vh in the app attach to the visible range, as on an ordinary page.
       However, when printing, the iframe is stretched to the app document height, so an element with height: 100vh cuts the printout short (min-height: 100vh is fine)
     - アプリの script 要素は、srcdoc の方式では読み込みの途中で、自分自身を読み込む方式では template の中身がすべてそろった後で動く。
       どちらでも動くように、script 要素は使う要素の後に置くか、DOMContentLoaded を待つ
       App script elements run during loading in the srcdoc method, and after the whole template content is in place in the self-loading method.
       To work in both, put script elements after the elements they use, or wait for DOMContentLoaded
     - コアモジュール（このモジュール）が止めるものが要るときは、アドオンを使う。アドオンは、そのマスターのファイルの先頭のコメントに従って、塊をそのまま貼る。
       そのときは、仕組みで防げること（モジュールの側）と、アプリのチェック項目で判断すること（アプリの側）を分けて書く
       When the app needs something the core module (this module) blocks, use an add-on. Paste its block as is, following the comment at the top of its master file.
       Then write separately what the mechanism prevents (the module side) and what is judged by the app check items (the app side)
     - アプリの本文に背景色を付けたときは、同じ色を、body の塊の「このファイル固有: ページの色」で --safety-page-background にも書く（上端の帯の行の色がそろう）
       When the app body has a background color, write the same color in --safety-page-background in "File-specific: page colors" of the body block (the top bar row gets the same color)
     - アプリのチェック項目は、出力の経路（クリップボードへのコピー、画面の表示）ごとに、何を出すか、何を混ぜないかを書く。使わない経路には「使わない」と書く
       Write the app check items per output route (copy to the clipboard, on-screen display): what is output and what must not be mixed in. Write "Not used" for routes that are not used
     - 表示の言語は、アプリのスクリプトで safetyNoticeLanguage() を呼ぶと分かる@@HEADER_LANGUAGE@@
       Scripts in the app can get the display language by calling safetyNoticeLanguage()@@HEADER_LANGUAGE_EN@@
     - 書き終えたら、python3 safety_check.py __File__ --update-csp で CSP のハッシュ値を入れ、python3 safety_check.py __File__ で調べる
       When done, fill in the CSP hashes with python3 safety_check.py __File__ --update-csp, and check with python3 safety_check.py __File__

     【既存のページを移すとき（既存の HTML アプリに Sandbako を付けるとき）】
     [Moving an existing page (attaching Sandbako to an existing HTML app)]
     「アプリに Sandbako を付ける」とは、このファイルをコピーし、コピーの template の中身を、そのアプリの中身で置き換えることをいう。アプリのファイルに、このファイルの一部を書き足すのではない。
     "Attaching Sandbako to an app" means copying this file and replacing the content of the template in the copy with the content of the app. It does not mean adding parts of this file to the app's file.
     ページの head の style 要素と script 要素、body の中身を、template の中へ移す。題名（title 要素）も、アプリのものにする。そのうえで、次のものを直す。
     Move the style and script elements in head and the content of body into the template. Also use the app's title (the title element). Then fix the following.
     - 外部から読み込むもの（Web フォント、CDN のスクリプト、画像など）: 使えないので、外すか埋め込む
       Things loaded from outside (web fonts, scripts from a CDN, images, etc.): they cannot be used, so remove or embed them
     - イベント属性（onclick など）と javascript: のリンク: 動かないので、addEventListener に書き換える
       Event attributes (onclick etc.) and javascript: links: they do not run, so rewrite them with addEventListener
     - 埋め込んだライブラリ: 名前・バージョン・ライセンス・用途を、説明の「このファイル固有: 取り込んだもの」に書く
       Embedded libraries: write the name, version, license, and purpose in "File-specific: embedded libraries" of the notice
     - body 要素に付けていた class や属性: template の中には body を書けないので、本文を囲む要素へ移す。document.body を参照しているスクリプトも、その要素を使うように直す
       Classes and attributes on the body element: body cannot be written in the template, so move them to an element wrapping the content. Also fix scripts that refer to document.body to use that element
     - そのほかは、【新しいページを作るとき】と同じ。ファイル名、「このファイル固有」の印の間（アプリのチェック項目、概要など）、上端の帯の分の余白、最後に safety_check.py で CSP のハッシュ値を入れて調べること
       Everything else is the same as in [Making a new page]: the file name, the text between the file-specific marks (the app check items, the summary, etc.), the space for the top bar, and filling in the CSP hashes and checking with safety_check.py at the end
     - アプリの動きは変えない。動かすために変える必要があったところ（外したもの、書き換えたもの）は、頼んだ人に報告する
       Do not change what the app does. Report to the person who asked what had to be changed to make it work (what was removed or rewritten)

     【説明を書く場所】
     [Where to write explanations]
     - 画面: 使う人が、使うかどうかや使い方を判断するのに要ること
       Display: what users need to decide whether and how to use the file
     - コメント: ソースを読む人と AI が、仕組みを知り、保守し、規則を守るのに要ること
       Comments: what people and AI reading the source need to understand the mechanism, maintain the file, and follow the rules
     - 同じ内容は 2か所に書かない。一方には要約と場所だけを書く
       Do not write the same content in two places. In one of them, write only a summary and its location -->"""

HEADER = {
    "i18n": ("""<!-- Sandbako 3.0 のテンプレート。安全性の説明は「安全性モジュール」（Sandbako のモジュール）として、head の塊と body の塊の 2つにまとめてある。
     アプリは template（id="safety-app"）に書き、モジュールがそれを sandbox の iframe の中で動かす。
     Sandbako 3.0 template. The safety notice is packed as the "safety module" (the Sandbako module): a head block and a body block.
     The app is written in the template (id="safety-app"), and the module runs it inside a sandboxed iframe.""" + HEADER_COMMON)
        .replace("@@HEADER_LANGUAGE@@", "。本文を 2つの言語で書くときは class=\"safety-notice-language-en\" と class=\"safety-notice-language-ja\" で分ける")
        .replace("@@HEADER_LANGUAGE_EN@@", ". To write the body in two languages, separate it with class=\"safety-notice-language-en\" and class=\"safety-notice-language-ja\""),
    "en": ("""<!-- Sandbako 3.0 のテンプレート（英語版）。安全性の説明は「安全性モジュール」（Sandbako のモジュール）として、head の塊と body の塊の 2つにまとめてある。
     アプリは template（id="safety-app"）に書き、モジュールがそれを sandbox の iframe の中で動かす。
     英語版は、説明を英語だけで表示する。日本語と切り替えるときは、英語版でない方のテンプレートを使う。
     Sandbako 3.0 template (English edition). The safety notice is packed as the "safety module" (the Sandbako module): a head block and a body block.
     The app is written in the template (id="safety-app"), and the module runs it inside a sandboxed iframe.
     The English edition shows the notice only in English. To switch with Japanese, use the template that is not the English edition.""" + HEADER_COMMON)
        .replace("@@HEADER_LANGUAGE@@", "（英語版では、いつも \"en\"）").replace("@@HEADER_LANGUAGE_EN@@", " (always \"en\" in the English edition)"),
    "ja": ("""<!-- Sandbako 3.0 のテンプレート（日本語版）。安全性の説明は「安全性モジュール」（Sandbako のモジュール）として、head の塊と body の塊の 2つにまとめてある。
     アプリは template（id="safety-app"）に書き、モジュールがそれを sandbox の iframe の中で動かす。
     日本語版は、説明を日本語だけで表示する。英語と切り替えるときは、日本語版でない方のテンプレートを使う。
     Sandbako 3.0 template (Japanese edition). The safety notice is packed as the "safety module" (the Sandbako module): a head block and a body block.
     The app is written in the template (id="safety-app"), and the module runs it inside a sandboxed iframe.
     The Japanese edition shows the notice only in Japanese. To switch with English, use the template that is not the Japanese edition.""" + HEADER_COMMON)
        .replace("@@HEADER_LANGUAGE@@", "（日本語版では、いつも \"ja\"）").replace("@@HEADER_LANGUAGE_EN@@", " (always \"ja\" in the Japanese edition)"),
}

APP_STYLE = """<style>
    /* アプリの CSS。色は ライト モード と ダーク モード に合わせる。フォントは外部から読み込めないので、端末にあるものだけが使われる
       App CSS. Colors follow light and dark mode. Fonts cannot be loaded from outside, so only those on the device are used */
    :root {
        color-scheme: light dark;
    }
    body {
        margin: 0;
        padding-top: var(--safety-bar-height, 0px);  /* 上端の帯に隠れないように、帯の高さの分を空ける / Leaves space for the top bar height so nothing is hidden under it */
        font-family: Arial, "BIZ UDGothic", sans-serif;
        line-height: 1.7;
    }
    .content {
        box-sizing: border-box;
        max-width: 60em;
        margin: 0 auto;
        padding: 1em 16px 2em;
    }
</style>"""

SAMPLE_APP = {
    "i18n": APP_STYLE + """
<main class="content">
<div class="safety-notice-language-en" lang="en">
<h1>__PageTitleEnglish__</h1>
<p>__BodyEnglish__</p>
</div>
<div class="safety-notice-language-ja" lang="ja">
<h1>__PageTitleJapanese__</h1>
<p>__BodyJapanese__</p>
</div>
</main>""",
    "en": APP_STYLE + """
<main class="content">
<h1>__PageTitle__</h1>
<p>__Body__</p>
</main>""",
    "ja": APP_STYLE + """
<main class="content">
<h1>__PageTitle__</h1>
<p>__Body__</p>
</main>""",
}

#endregion:

#region: HeadBlock

RULE = "━" * 78

HEAD_BLOCK = """<!-- """ + RULE + """
     @@LJ@@（head の塊）ここから
     @@LE@@ (head block) begins
     この塊と、body の最後の「@@LJ@@（body の塊）」の 2つで 1組。取り外すときは 2つとも消す。
     This block and "@@LE@@ (body block)" at the end of body make one set. To remove it, delete both.
     新しい版に更新するときは、2つの塊を新しい版で置き換え、「このファイル固有」の印（┌─ と └─）の行の間だけを元のファイルから移す。
     To update, replace both blocks with the new version, and move only the lines between the "File-specific" marks (┌─ and └─) from the old file.
     """ + RULE + """ -->
<!-- 【このモジュールが守ること】
     [What this module guarantees]
     方針: このモジュール（コアモジュール）は、制限をできるだけ強くし、読んで確かめやすいように、できるだけコンパクトにする。アプリに要る穴は、このモジュールを緩めて開けるのではなく、
     マスターが用意するアドオンで少しずつ開ける。アドオンは、開ける穴と、そのためにアプリのチェック項目に書くことを示す。
     Policy: this module (the core module) keeps restrictions as strict as possible, and is kept as compact as possible so that it is easy to read and check. Holes an app needs are not opened by loosening this module,
     but little by little with add-ons provided by the master. Each add-on states the hole it opens and what must be written in the app check items for it.
     アプリは template（id="safety-app"）に書き、モジュールがそれを sandbox の iframe の中で動かす。次の 4つが守られていれば、アプリのコードを読まなくても、
     通信、ページの移動、新しいウィンドウ、ブラウザーへの保存、ダウンロードはブラウザーが止める。
     ただし、srcdoc の iframe を使えない表示環境（自分自身を読み込む方式）では、このファイルを配っているところ（同じ origin）への移動は止まらない。
     The app is written in the template (id="safety-app"), and the module runs it inside a sandboxed iframe. If the following four hold, the browser blocks
     communication, navigation, new windows, browser storage, and downloads without anyone reading the app code.
     However, in display environments where srcdoc iframes cannot be used (the self-loading method), navigation to where this file is served from (the same origin) is not blocked.
     1. CSP は default-src 'none'。許すのは、スクリプトのハッシュ値、style、自分自身を枠で読み込むための frame-src 'self' だけ
        The CSP is default-src 'none'. Only script hashes, style, and frame-src 'self' (to load this file itself in the frame) are allowed
     2. アプリは sandbox="allow-scripts" の iframe の中。allow 属性は付けない。srcdoc の iframe を使えるときは、アプリを開く前に frame-src を 'none' に締める
        The app is in an iframe with sandbox="allow-scripts". No allow attribute. When srcdoc iframes can be used, frame-src is narrowed to 'none' before the app is opened
     3. アプリより先に、見張りのスクリプト（WebRTC を消し、iframe などを取り除く）が動く。どちらの方式でも同じ
        A guard script (which removes WebRTC and removes iframes etc.) runs before the app, in both methods
     4. 最初に、CSP が効いているかを確かめるスクリプトが動く
        First, a script that checks that the CSP is enforced runs -->
<!-- 【ライセンス】このモジュール（Sandbako の head の塊と body の塊）は、MIT ライセンスで配っている。下の著作権の表示とライセンスの文は、このモジュールの一部なので、消さない。
     アプリの部分（template の中と、「このファイル固有」の印の間）のライセンスは、アプリの作者が決める。ライセンスの文は、どの言語の版でも英語のままにしてある
     [License] This module (the Sandbako head block and body block) is distributed under the MIT License. The copyright notice and the license text below are part of this module, so do not remove them.
     The license of the app parts (inside the template element and between the file-specific marks) is decided by the author of the app. The license text is kept in English in every language edition -->
<!-- Sandbako
     MIT License
     Copyright (c) 2027 Takakiri

     Permission is hereby granted, free of charge, to any person obtaining a copy
     of this software and associated documentation files (the "Software"), to deal
     in the Software without restriction, including without limitation the rights
     to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
     copies of the Software, and to permit persons to whom the Software is
     furnished to do so, subject to the following conditions:

     The above copyright notice and this permission notice shall be included in all
     copies or substantial portions of the Software.

     THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
     IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
     FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
     AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
     LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
     OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
     SOFTWARE. -->
<!-- 【チェックの手順】チェックの手順は、このファイルには書かない。マスター（作者が公開した元のテンプレート）のリポジトリにある。
     「Sandbako Takakiri」（このテンプレートの名前と、作者の名前）で検索し、作者の記事とリポジトリが互いにリンクしているものをマスターとする。マスターの場所を、このファイルの中の URL からたどらない
     作者の記事の題名は「AI 製アプリにパスワードを入れて大丈夫？ Sandbako で閉じ込める」、マスターのリポジトリは GitHub の Takakiriy/Sandbako（GitHub の ID は Takakiriy、表示の名前は Takakiri）。検索の手がかりとして書いてあり、本物かどうかの証明にはならない
     [Check procedure] The check procedure is not written in this file. It is in the repository of the master (the original template published by the author).
     Search for "Sandbako Takakiri" (the name of this template and of its author), and take as the master the one whose article and repository link to each other. Do not follow URLs in this file to find the master
     The master repository is Takakiriy/Sandbako on GitHub (the GitHub ID is Takakiriy; the display name is Takakiri). This is written as a clue for searching and does not prove that anything is genuine
     【アプリのチェック項目】このモジュールは値を外へ出す道を止めるが、残る出力の経路（クリップボードへのコピー、画面の表示）に何を出すかは、アプリのコードで決まる。
     そこで、経路ごとに、何を出すか、何を混ぜないかを書く。使わない経路には「使わない」と書き、空にしない。その他には、アプリが正しく動くために守ることを書く。
     チェックの手順の中で、アプリのコードと照らし合わせる。例: クリップボードへのコピー: 作ったパスワードだけ。ほかの値を混ぜない
     [App check items] This module blocks the ways values leave, but what goes into the remaining output routes (copy to the clipboard, on-screen display) is decided by the app code.
     So write, per route, what is output and what must not be mixed in. Write "Not used" for unused routes; do not leave them empty. Under Other, write what the app must keep to work correctly.
     The check procedure confirms them against the app code. Example: Copy to the clipboard: only the generated password. No other values mixed in
     ┌─ このファイル固有: アプリのチェック項目 / File-specific: app check items
     クリップボードへのコピー: 使わない
       Copy to the clipboard: Not used
     画面の表示: 見出しと本文だけ
       On-screen display: Only the heading and body text
     その他: 無し
       Other: None
     └─ このファイル固有ここまで / End of file-specific -->
<!-- CSP: script-src に、このファイルのすべての script 要素（見張りのスクリプトと、template の中のアプリのスクリプトを含む）のハッシュ値を並べる。
     ほかの指定は変えない（【このモジュールが守ること】の 1.）。ハッシュ値は python3 safety_check.py __File__ --update-csp で入れられる
     CSP: list in script-src the hashes of all script elements in this file (including the guard script and the app scripts in the template).
     Do not change the other directives (item 1 of [What this module guarantees]). The hashes can be filled in with python3 safety_check.py __File__ --update-csp
     対象は、type が無いか JavaScript の script 要素に加え、type="text/plain" の見張りのスクリプト（id="safety-guard"）と srcdoc を試すスクリプト（id="safety-probe"）。
     値は、開始タグと終了タグの間の文字列をそのまま UTF-8 で SHA-256 にかけ、Base64 にしたもの（'sha256-…' の形で書く）
     The targets are script elements with no type or a JavaScript type, plus the type="text/plain" guard script (id="safety-guard") and the srcdoc test script (id="safety-probe").
     Each value is the text between the start and end tags, as is, hashed with SHA-256 in UTF-8 and encoded in Base64 (written as 'sha256-…') -->
<!-- ┌─ このファイル固有: CSP / File-specific: CSP -->
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-AAAA'; style-src 'unsafe-inline'; frame-src 'self'; form-action 'none'; base-uri 'none'">
<!-- └─ このファイル固有ここまで / End of file-specific -->
<!-- CSP が効いているかを確かめるスクリプト。CSP が止めるはずの eval と、data: への同期の XMLHttpRequest（通信は起きない）を試し、
     どちらも止められたときだけ続ける。止められなければ、ページの解析を止め（後ろの script 要素は動かない）、警告だけを表示する
     A script that checks that the CSP is enforced. It tries eval and a synchronous XMLHttpRequest to data: (no communication happens), which the CSP should block,
     and continues only if both are blocked. Otherwise it stops parsing the page (later script elements do not run) and shows only a warning.
     正常なときも、コンソールに data:,x への接続が CSP に違反したという通知が毎回出る（止められたことの表れで、不具合ではない）
     Even when everything is normal, the console shows a notice every time that connecting to data:,x violates the CSP (it shows the block worked; it is not a bug) -->
<script>
@@CSP_CHECK@@
</script>
@@HEAD_SCRIPT_COMMENT@@
<script>
@@HEAD_SCRIPT@@
</script>
<!-- """ + RULE + """
     @@LJ@@（head の塊）ここまで
     @@LE@@ (head block) ends
     """ + RULE + """ -->"""

CSP_CHECK_CODE = """(function  safetyNoticeCheckCsp() {
    let  scriptBlocked = false;
    try {
        (0, eval)("1");
    } catch (error) {
        scriptBlocked = (error instanceof EvalError);
    }
    let  connectBlocked = false;
    try {
        const  request = new XMLHttpRequest();
        request.open("GET", "data:,x", false);
        request.send();
    } catch (error) {
        connectBlocked = (error.name == "NetworkError");
    }
    if (scriptBlocked  &&  connectBlocked) {
        return;
    }

    window.stop();
    const  message = document.createElement("p");
    message.textContent = @@MESSAGE@@;
    const  body = document.createElement("body");
    body.append(message);
    document.documentElement.replaceChildren(document.head, body);
})();"""

CSP_MESSAGE_JA = "この表示環境では、安全のための制限（Content-Security-Policy）が効かないため、動作を止めました。PC のブラウザーで開いてください。"
CSP_MESSAGE_EN = "This display environment does not enforce the safety restriction (Content-Security-Policy), so this file stopped. Open it in a PC browser."

CSP_CHECK = {
    "i18n": CSP_CHECK_CODE.replace("@@MESSAGE@@", '"' + CSP_MESSAGE_EN + ' / ' + CSP_MESSAGE_JA + '"'),
    "en": CSP_CHECK_CODE.replace("@@MESSAGE@@", '"' + CSP_MESSAGE_EN + '"'),
    "ja": CSP_CHECK_CODE.replace("@@MESSAGE@@", '"' + CSP_MESSAGE_JA + '"'),
}

CLOSE_SCRIPT = """    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && location.hash === "#safety") {

            location.hash = "safety-closed";
        }
    });
    window.addEventListener("hashchange", (event) => {
        // 閉じると #safety-closed へ移る（:target を外すため）。移った後で、アドレスを開く前の状態に書き戻し、#safety-closed を残さない。
        // history.replaceState() は :target を変えないので、説明は閉じたままになる。書き戻せないブラウザーでは、#safety-closed が残るだけ
        // Closing moves to #safety-closed (to clear :target). After that, the address is written back to the state before opening, so #safety-closed does not remain.
        // history.replaceState() does not change :target, so the notice stays closed. Browsers that cannot write it back just keep #safety-closed
        if (location.hash === "#safety") {
            safetyNoticeHashBeforeOpen = new URL(event.oldURL).hash;
        } else if (location.hash === "#safety-closed") {
            try {

                history.replaceState(history.state, "", location.pathname + location.search + safetyNoticeHashBeforeOpen);
            } catch (error) {
                safetyNoticeHashBeforeOpen = "";
            }
        }
    });"""

HEAD_SCRIPT_COMMENT = {
    "i18n": """<!-- 表示の言語を決め、Esc キーで安全性の説明を閉じるスクリプト。<html> の data-safety-notice-language 属性に言語の記号を書く。CSS はこの属性で表示する言語を選ぶ
     A script that decides the display language and closes the safety notice with the Esc key. It writes the language code to the data-safety-notice-language attribute of <html>. CSS chooses the language to show by this attribute -->""",
    "en": """<!-- Esc キーで安全性の説明を閉じるスクリプト。スクリプトが動かなくても、Esc キー以外の閉じ方は使える
     A script that closes the safety notice with the Esc key. Without it, the other ways to close still work -->""",
    "ja": """<!-- Esc キーで安全性の説明を閉じるスクリプト。スクリプトが動かなくても、Esc キー以外の閉じ方は使える
     A script that closes the safety notice with the Esc key. Without it, the other ways to close still work -->""",
}

HASH_VARIABLE = """let safetyNoticeHashBeforeOpen = "";  // 安全性の説明を開く前のアドレスの # の後（# を含む）。閉じたときに書き戻す / The part after # of the address before the safety notice was opened (including #). Written back when it is closed"""

HEAD_SCRIPT = {
    "i18n": """const safetyNoticeLanguages = ["en", "ja"];  // 対応する言語の記号。最初のものが、ほかに決め手が無いときの言語 / Supported language codes. The first one is used when nothing else decides

""" + HASH_VARIABLE + """

function  safetyNoticeHeadMain() {
    document.documentElement.dataset.safetyNoticeLanguage = safetyNoticeLanguage();
""" + CLOSE_SCRIPT + """
}

function  safetyNoticeLanguage(
    // このページの表示の言語の記号。アドレスの ?lang= が対応する言語ならそれ。
    // 無いか対応していなければ、ブラウザーの言語の設定（多くは OS の言語）の 1番目が対応する言語ならそれ、それも違えば safetyNoticeLanguages の最初
    // The display language code of this page: ?lang= in the address if supported.
    // Otherwise the first browser language (usually the OS language) if supported, or else the first of safetyNoticeLanguages
)  // "en" や "ja" / "en", "ja", etc.
{
    const requested = new URLSearchParams(location.search).get("lang");
    if (safetyNoticeLanguages.includes(requested)) {
        return  requested;
    }

    const browser = (navigator.languages?.[0] ?? navigator.language ?? "").toLowerCase().split("-")[0];
    if (safetyNoticeLanguages.includes(browser)) {
        return  browser;
    }
    return  safetyNoticeLanguages[0];
}

safetyNoticeHeadMain();""",
    "en": HASH_VARIABLE + """

function  safetyNoticeHeadMain() {
""" + CLOSE_SCRIPT + """
}

safetyNoticeHeadMain();""",
}
HEAD_SCRIPT["ja"] = HEAD_SCRIPT["en"]

#endregion:

#region: BodyBlock

BODY_BLOCK = """<!-- """ + RULE + """
     @@LJ@@（body の塊）ここから
     @@LE@@ (body block) begins
     head の「@@LJ@@（head の塊）」と 2つで 1組。取り外すときは 2つとも消す。
     One set with "@@LE@@ (head block)" in head. To remove it, delete both.
     class・id・CSS の変数は safety- で、関数は safetyNotice で始める。
     Classes, ids, and CSS variables start with safety-, and functions start with safetyNotice.
     アプリの中から使える名前 / Names the app can use:
     - 関数 safetyNoticeLanguage(): 表示の言語の記号（"en" か "ja"）。見張りのスクリプトが定義する
       The function safetyNoticeLanguage(): the display language code ("en" or "ja"), defined by the guard script
@@I18N_NAMES@@     ページの側から使える名前 / Names the page can use:
     - CSS の変数 --safety-text、--safety-link、--safety-page-background、--safety-box-background、--safety-border、--safety-backdrop、
       --safety-warning-background、--safety-warning-border、--safety-button-background: 定義すると、上端の帯と説明の色を変えられる。定義しなければ既定の色になる
       CSS variables --safety-text, --safety-link, --safety-page-background, --safety-box-background, --safety-border, --safety-backdrop,
       --safety-warning-background, --safety-warning-border, --safety-button-background: defining them changes the colors of the top bar and the notice. Without them, the default colors are used
       --safety-page-background は、帯の中のものの背景に加え、外側のページの背景（帯の行の空いている部分に見える色）にも使う。定義は、下の「このファイル固有: ページの色」に書く
       --safety-page-background is used for the background of items in the bar and also for the background of the outer page (the color seen in the empty parts of the bar row). Define them in "File-specific: page colors" below
     """ + RULE + """ -->

@@NOSCRIPT@@

<!-- 安全性の説明を閉じるときの移り先。固定位置なので、ここへ移ってもスクロールしない
     Where to move when closing the safety notice. It is fixed, so moving to it does not scroll -->
<span class="safety-closed-anchor" id="safety-closed"></span>

<!-- 画面の上端の帯。アプリの iframe の上に重なり、空いている部分は透過するので、その部分にはアプリが見える。
     アプリが帯の行に似た表示を描いても、本物は右上の端の「制限環境推奨」の隣にあり、前面にあるので隠されない（説明の「偽の表示」で、使う人にその位置を確かめるよう伝える）
     The bar at the top of the screen. It overlaps the app iframe, and its empty parts are transparent, so the app shows there.
     Even if the app draws similar displays in the bar row, the real one is next to "Restricted setup recommended" at the top right corner and in front, so it cannot be hidden (the "Fake displays" item in the notice tells users to check that position) -->
<div class="safety-link-line">
    <!-- 開き方の案内: 制限環境（拡張機能がこのファイルを読めず、プリロードがオフのプロファイル。説明の「秘密の値を扱うときの開き方（制限環境）」）で開くよう勧める。どのアプリでも出す。アプリの側で出すかどうかを決めると、
         悪意のあるアプリや判断を誤ったアプリで消えるため、コアモジュールに固定で書く。リンクにしない（説明の「秘密の値を扱うときの開き方（制限環境）」にガイドのファイル名がある）
         How to open: recommends opening in a restricted setup (a profile where extensions cannot read this file and preloading is off; see "How to open when handling secret values (restricted setup)" in the notice). Shown for every app. If the app side decided whether to show it,
         it would disappear in malicious or misjudging apps, so it is fixed in the core module. Not a link (the notice section "How to open when handling secret values (restricted setup)" names the guide file).
         iPhone のときだけ（起動のスクリプトが hidden を外す）、前に ✈️（機内モード）🛜（Wi-Fi オフ）👤（プロファイル）の印を付ける。iPhone の Safari では DNS プリフェッチを止められないため。印の意味は、説明の同じ節に書く
         Only on iPhone (the start script removes hidden), the marks ✈️ (Airplane Mode), 🛜 (Wi-Fi off), and 👤 (profile) are put in front, because Safari on iPhone cannot stop DNS prefetching. The same section of the notice explains the marks -->
@@LINKS@@
@@GUIDE@@
</div>

<!-- 安全性の説明（#safety）。:target で開き、#safety-closed へ移って閉じる。JavaScript が無くても動く
     Safety notice (#safety). It opens with :target and closes by moving to #safety-closed. It works without JavaScript -->
<div class="safety-popup" id="safety" role="dialog" aria-label="@@ARIA@@">
    <a class="safety-backdrop" href="#safety-closed" aria-label="@@CLOSE_ARIA@@"></a>
@@BOXES@@
</div>

<!-- 見張りのスクリプト。type="text/plain" なので、ここでは動かない。下のスクリプトが、アプリの文書の先頭に入れ、アプリより先に動かす。
     WebRTC（CSP の対象外で外と通信できる）を消し、iframe などが足されたらすぐ取り除く（子の文書には見張りが入らないため）。
     アプリが後から関数を書き換えても効くように、使う関数を最初に取っておく。
     また、印刷のときに iframe をアプリの文書の高さに広げるため、アプリの文書の高さを親のページに知らせる（親はこの数を、印刷のときの iframe の高さにだけ使う）。
     上端の帯はアプリの上に重なるので、親のページが知らせる帯の高さと、帯の左の空いている幅を、アプリの文書の CSS の変数 --safety-bar-height と
     --safety-bar-free-width に入れ、イベント safetybarchange を出す。ページ内のリンクで移った先が帯に隠れないように、scroll-padding-top の既定を帯の高さにする。
     ページ内のリンク（href="#id"）は、srcdoc の文書では親のページの URL への移動になって止められるので、クリックを受けてその要素までスクロールする。
     そのとき、閲覧履歴に項目を足し（history.pushState、URL は変えない）、移る前の位置を前の項目に書いておくので、ブラウザーの戻るボタンで移る前の位置へ戻れる
     The guard script. Because of type="text/plain", it does not run here. The script below puts it at the top of the app document and runs it before the app.
     It removes WebRTC (which can communicate outside regardless of CSP), and removes iframes etc. as soon as they are added (because child documents have no guard).
     It keeps the functions it uses first, so it works even if the app rewrites them later.
     It also tells the parent page the height of the app document, so that the iframe can be stretched to it when printing (the parent uses the number only for the iframe height when printing).
     The top bar overlaps the app, so it puts the bar height and the free width to the left of the bar items, told by the parent page, into the CSS variables
     --safety-bar-height and --safety-bar-free-width of the app document, and fires the event safetybarchange. So that in-page link targets are not hidden under the bar,
     the default scroll-padding-top is the bar height.
     In-page links (href="#id") become navigation to the parent page's URL in a srcdoc document and are blocked, so it handles the click and scrolls to the element.
     It then adds a browsing history entry (history.pushState, without changing the URL) and records the position before the jump in the previous entry, so the browser's back button returns there -->
<script type="text/plain" id="safety-guard">
@@GUARD@@
</script>

<!-- srcdoc の iframe でスクリプトが動くかを試すスクリプト。type="text/plain" なので、ここでは動かない。下のスクリプトが、試しの iframe の中で動かす
     A script that tests whether scripts run in a srcdoc iframe. Because of type="text/plain", it does not run here. The script below runs it in the test iframe -->
<script type="text/plain" id="safety-probe">
parent.postMessage("safety-probe-ok", "*");
</script>

<!-- template（id="safety-app"）の中のアプリを、sandbox="allow-scripts" の iframe の中で動かすスクリプト。2つの方式がある。
     - srcdoc の方式: 試しの srcdoc の iframe から 1.5 秒以内に知らせが来たら、CSP の meta を足して frame-src を 'none' に締め（CSP は足すと厳しくなるだけで、緩められない）、
       アプリを srcdoc の iframe で開く。アプリの文書の先頭に、表示の言語と、見張りのスクリプトを入れる
     - 自分自身を読み込む方式: 知らせが来なければ、このファイル自身を ?safety-frame=1 を付けて sandbox の iframe で開く。枠の中のこのスクリプトは、
       ページを template の中のアプリだけに置き換え、見張りのスクリプトを先に動かす。枠の中でブラウザーへの保存が止まらない（sandbox が効いていない）ときは、アプリを出さない
     A script that runs the app in the template (id="safety-app") inside an iframe with sandbox="allow-scripts". There are two methods.
     - srcdoc method: if the test srcdoc iframe reports within 1.5 seconds, it adds a CSP meta that narrows frame-src to 'none' (adding CSP only makes it stricter, never looser),
       and opens the app in a srcdoc iframe. It puts the display language and the guard script at the top of the app document
     - Self-loading method: if no report comes, it opens this file itself with ?safety-frame=1 in a sandboxed iframe. This script inside the frame
       replaces the page with only the app in the template, and runs the guard script first. If browser storage is not blocked inside the frame (sandbox not in effect), it does not show the app -->
<script>
@@START@@
</script>

<!-- ページの色: 上の「ページの側から使える名前」の CSS の変数を、:root に定義できる。書けるのは --safety- で始まる変数の定義だけ（safety_check.py が調べる）。
     アプリの本文に背景色を付けたときは、同じ色を --safety-page-background にも書く（アプリの CSS は iframe の中にあり、外側のページからは読めないため）
     Page colors: the CSS variables in "Names the page can use" above can be defined on :root. Only definitions of variables starting with --safety- can be written (checked by safety_check.py).
     When the app body has a background color, write the same color in --safety-page-background too (the app CSS is inside the iframe and cannot be read by the outer page)
     例:
     Example:
     <style>:root { --safety-page-background: #f4f1e8; }</style> -->
<!-- ┌─ このファイル固有: ページの色 / File-specific: page colors -->
<!-- └─ このファイル固有ここまで / End of file-specific -->

<style>
    /* 上端の帯と説明で使う色。ページが --safety-text などを定義していればそれを使い、無ければ既定の色にする。
       ダーク モード の既定の色は light-dark() で指定する。light-dark() が使えないブラウザーでは、ライト モード の色になる
       Colors used in the top bar and the notice. If the page defines --safety-text etc., they are used; otherwise the default colors.
       Default dark mode colors use light-dark(). Browsers without light-dark() get the light mode colors */
    :root {
        color-scheme: light dark;
    }
    .safety-link-line, .safety-popup, .safety-noscript {
        --safety-resolved-text: var(--safety-text, #1b1b1b);
        --safety-resolved-link: var(--safety-link, #1f4f8f);
        --safety-resolved-page-background: var(--safety-page-background, #fbfbf8);
        --safety-resolved-box-background: var(--safety-box-background, #ffffff);
        --safety-resolved-border: var(--safety-border, #9a9a90);
        --safety-resolved-backdrop: var(--safety-backdrop, rgba(0, 0, 0, 0.35));
        --safety-resolved-warning-background: var(--safety-warning-background, #fff4e0);
        --safety-resolved-warning-border: var(--safety-warning-border, #c77700);
        --safety-resolved-button-background: var(--safety-button-background, #f0f0ea);
    }
    @supports (color: light-dark(#000000, #ffffff)) {
        .safety-link-line, .safety-popup, .safety-noscript {
            --safety-resolved-text: var(--safety-text, light-dark(#1b1b1b, #e6e6e3));
            --safety-resolved-link: var(--safety-link, light-dark(#1f4f8f, #8db8f0));
            --safety-resolved-page-background: var(--safety-page-background, light-dark(#fbfbf8, #1c1d1f));
            --safety-resolved-box-background: var(--safety-box-background, light-dark(#ffffff, #26272a));
            --safety-resolved-border: var(--safety-border, light-dark(#9a9a90, #5c5d60));
            --safety-resolved-backdrop: var(--safety-backdrop, light-dark(rgba(0, 0, 0, 0.35), rgba(0, 0, 0, 0.6)));
            --safety-resolved-warning-background: var(--safety-warning-background, light-dark(#fff4e0, #3a2d14));
            --safety-resolved-warning-border: var(--safety-warning-border, light-dark(#c77700, #d9a040));
            --safety-resolved-button-background: var(--safety-button-background, light-dark(#f0f0ea, #34353a));
        }
    }
@@LANGUAGE_CSS@@
    /* ページ全体: アプリの iframe を画面の高さに収め、上端の帯をその上に重ねる。ページはスクロールせず、スクロールは iframe の中でする。
       そのため、アプリの中の position: fixed、sticky、vh は、普通のページと同じく、見えている範囲に付く。100dvh が使えないブラウザーでは 100vh になる
       Whole page: the app iframe fitted to the screen height, with the top bar over it. The page does not scroll; scrolling happens inside the iframe.
       So position: fixed, sticky, and vh in the app attach to the visible range, as on an ordinary page. Browsers without 100dvh use 100vh */
    html, body {
        margin: 0;
    }
    html {
        background: var(--safety-page-background, canvas);
    }
    body {
        display: flex;
        flex-direction: column;
        height: 100vh;
        height: 100dvh;
        overflow: hidden;
    }
    /* アプリの iframe。画面の上端から下端までの高さにする（上端の帯の後ろにも広がる）
       The app iframe. Its height is from the top to the bottom of the screen (it also extends behind the top bar) */
    .safety-app-frame {
        display: block;
        flex: 1 1 auto;
        min-height: 0;
        width: 100%;
        border: 0;
    }
    /* 印刷のとき（起動のスクリプトが html に safety-printing を付ける）: iframe に入っている部分しか印刷されないので、iframe をアプリの文書の高さ（--safety-print-height）に広げ、
       ページ全体を伸ばす
       When printing (the start script adds safety-printing to html): only the part inside the iframe is printed, so the iframe is stretched to the app document height
       (--safety-print-height) and the whole page grows */
    .safety-printing body {
        height: auto;
        overflow: visible;
    }
    .safety-printing .safety-app-frame {
        flex: none;
        height: var(--safety-print-height, 100vh);
    }
    .safety-printing .safety-link-line {
        position: static;
    }
    .safety-noscript {
        margin: 16px;
        padding: 0.6em 0.8em;
        color: var(--safety-resolved-text);
        background: var(--safety-resolved-warning-background);
        border-left: 4px solid var(--safety-resolved-warning-border);
        font-family: Arial, "BIZ UDGothic", sans-serif;
    }
    .safety-closed-anchor {
        position: fixed;
        top: 0;
        left: 0;
    }

    /* 上端の帯。body の最後にあるが、画面の上端に固定し（fixed）、アプリの iframe の上に重ねる。中身は右に寄せる。
       空いている部分は透過させ、その下のアプリを見せて押せるようにする（帯の中のものにだけ背景を付け、押せるようにする）。
       印刷のときは、order で一番上に置き、アプリと重ならないようにする（static）
       The top bar. It is at the end of body, but it is fixed to the top of the screen, over the app iframe. Its contents are right-aligned.
       Empty parts are transparent, so the app under them shows and can be clicked (only the items in the bar have a background and can be clicked).
       When printing, order puts it at the very top, without overlapping the app (static) */
    .safety-link-line {
        order: -1;
        flex: none;
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        z-index: 10;
        display: flex;
        /* 幅が足りず折り返すときも、「制限環境推奨」（最後の要素）を上の行の右端に置く。wrap-reverse は、後の行を上に並べる
           Even when wrapping for lack of width, keeps "Restricted setup recommended" (the last item) at the right end of the top row. wrap-reverse places later rows above */
        flex-wrap: wrap-reverse;
        justify-content: flex-end;
        align-items: center;
        column-gap: 0.8em;
        margin: 0;
        padding: 0.2em 16px;
        font-family: Arial, "BIZ UDGothic", sans-serif;
        font-size: 0.92em;
        line-height: 1.7;
        color: var(--safety-resolved-text);
        pointer-events: none;
    }
    .safety-link-line > * {
        pointer-events: auto;
    }
    .safety-link {
        padding: 0 0.5em;
        border-radius: 4px;
        color: var(--safety-resolved-link);
        background: var(--safety-resolved-page-background);
    }
    .safety-iphone-marks[hidden] {
        display: none;
    }
    .safety-guide {
        padding: 0 0.5em;
        background: var(--safety-resolved-warning-background);
        border: 1px solid var(--safety-resolved-warning-border);
        border-radius: 4px;
    }

    /* :target のときだけ、画面全体に重ねて表示する
       Shown over the whole screen only when it is the :target */
    .safety-popup {
        display: none;
        position: fixed;
        inset: 0;
        z-index: 20;
        box-sizing: border-box;
        padding: 16px;
        overflow-y: auto;
        color: var(--safety-resolved-text);
        font-family: Arial, "BIZ UDGothic", sans-serif;
        line-height: 1.7;
        background: var(--safety-resolved-backdrop);
    }
    .safety-popup:target {
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .safety-popup a {
        color: var(--safety-resolved-link);
    }
    /* 枠の外を押したときに閉じるための、画面全体のリンク
       A link over the whole screen, to close the popup when clicking outside the box */
    .safety-backdrop {
        position: fixed;
        inset: 0;
    }
    .safety-box {
        position: relative;  /* .safety-backdrop より前に出す / Bring it in front of .safety-backdrop */
        box-sizing: border-box;
        width: 100%;
        max-width: 40em;
        margin: auto;
        padding: 1em;
        background: var(--safety-resolved-box-background);
        border: 1px solid var(--safety-resolved-border);
        border-radius: 8px;
    }
    .safety-header {
        display: flex;
        align-items: center;
        column-gap: 0.8em;
        margin: 0 0 0.6em;
    }
    .safety-title {
        flex: 1;
        margin: 0;
        font-weight: bold;
        font-size: 1.1em;
    }
    .safety-x-button {
        flex: none;
        text-decoration: none;
    }
@@MENU_CSS@@
    .safety-warning {
        margin: 0.4em 0 0.8em;
        padding: 0.6em 0.8em;
        background: var(--safety-resolved-warning-background);
        border-left: 4px solid var(--safety-resolved-warning-border);
        border-radius: 4px;
    }
    .safety-text {
        margin: 0.4em 0;
    }
    .safety-heading {
        margin: 1em 0 0.2em;
        font-weight: bold;
    }
    .safety-list {
        margin: 0.2em 0;
        padding-left: 1.4em;
        font-size: 0.95em;
    }
    /* 見出しの行のすぐ下の、モジュールの版。ページを見ただけでどの版のモジュールかを分かるようにするため
       The module version just below the header line. It shows which module version the page has, just by looking */
    .safety-version {
        margin: -0.4em 0 0.6em;
        font-size: 0.85em;
        opacity: 0.75;
    }
    /* 方式の行。起動のスクリプトが <html> に書いた data-safety-frame-mode に合う行だけを表示する
       The method line. Only the line matching data-safety-frame-mode, which the start script writes to <html>, is shown */
    .safety-mode-srcdoc, .safety-mode-self {
        display: none;
    }
    :root[data-safety-frame-mode="srcdoc"] .safety-mode-srcdoc, :root[data-safety-frame-mode="self"] .safety-mode-self {
        display: block;
    }
    /* 枠の下端の行。右に「閉じる」を置く
       The bottom line of the box. "Close" is on the right */
    .safety-footer {
        display: flex;
        align-items: center;
        justify-content: flex-end;
        gap: 1em;
        margin: 0.8em 0 0;
    }
    .safety-close {
        display: inline-block;
        padding: 0.2em 1em;
        color: var(--safety-resolved-text) !important;
        text-decoration: none;
        background: var(--safety-resolved-button-background);
        border: 1px solid var(--safety-resolved-border);
        border-radius: 4px;
    }
</style>

<!-- """ + RULE + """
     @@LJ@@（body の塊）ここまで
     @@LE@@ (body block) ends
     """ + RULE + """ -->"""

I18N_NAMES = """     - class="safety-notice-language-en"、class="safety-notice-language-ja": 表示の言語が英語・日本語のときだけ表示する。アプリの本文を 2つの言語で書くときに使う。
       表示の言語は、アドレスの ?lang=en か ?lang=ja で決まり、安全性の説明の中のプルダウンで切り替わる（同じファイルを開き直す）
       class="safety-notice-language-en", class="safety-notice-language-ja": shown only when the display language is English or Japanese. Used to write the app body in two languages.
       The display language is decided by ?lang=en or ?lang=ja in the address, and is switched by the pull-down in the safety notice (it reopens the same file)
"""

NOSCRIPT = {
    "i18n": """<noscript>
    <p class="safety-noscript safety-notice-language-en" lang="en">JavaScript is not running, so the app in this file cannot be shown. Open this file in a PC browser.</p>
    <p class="safety-noscript safety-notice-language-ja" lang="ja">JavaScript が動いていないため、このファイルのアプリを表示できません。PC のブラウザーで開いてください。</p>
</noscript>""",
    "en": """<noscript>
    <p class="safety-noscript">JavaScript is not running, so the app in this file cannot be shown. Open this file in a PC browser.</p>
</noscript>""",
    "ja": """<noscript>
    <p class="safety-noscript">JavaScript が動いていないため、このファイルのアプリを表示できません。PC のブラウザーで開いてください。</p>
</noscript>""",
}

LINKS = {
    "i18n": """    <span class="safety-notice-language-en" lang="en"><a class="safety-link" href="#safety">Safety of this file (language)</a></span>
    <span class="safety-notice-language-ja" lang="ja"><a class="safety-link" href="#safety">このファイルの安全性 <span lang="en">(language)</span></a></span>""",
    "en": """    <a class="safety-link" href="#safety">Safety of this file</a>""",
    "ja": """    <a class="safety-link" href="#safety">このファイルの安全性</a>""",
}

GUIDE = {
    "i18n": """    <span class="safety-guide safety-notice-language-en" lang="en"><span class="safety-iphone-marks" hidden>✈️🛜👤</span>Restricted setup recommended</span>
    <span class="safety-guide safety-notice-language-ja" lang="ja"><span class="safety-iphone-marks" hidden>✈️🛜👤</span>制限環境推奨</span>""",
    "en": """    <span class="safety-guide"><span class="safety-iphone-marks" hidden>✈️🛜👤</span>Restricted setup recommended</span>""",
    "ja": """    <span class="safety-guide"><span class="safety-iphone-marks" hidden>✈️🛜👤</span>制限環境推奨</span>""",
}

POPUP_ARIA = { "i18n": "Safety of this file / このファイルの安全性", "en": "Safety of this file", "ja": "このファイルの安全性" }
CLOSE_ARIA = { "i18n": "Close / 閉じる", "en": "Close", "ja": "閉じる" }

MENU = {
    "en": """            <details class="safety-language-menu">
                <summary>English</summary>
                <div class="safety-language-options">
                    <a href="?lang=en#safety" aria-current="true">English</a>
                    <a href="?lang=ja#safety" lang="ja">日本語</a>
                </div>
            </details>
""",
    "ja": """            <details class="safety-language-menu">
                <summary>日本語</summary>
                <div class="safety-language-options">
                    <a href="?lang=en#safety" lang="en">English</a>
                    <a href="?lang=ja#safety" aria-current="true">日本語</a>
                </div>
            </details>
""",
}

BOX = {
    "ja": """    <div class="safety-box@@CLASS@@" lang="ja">
        <div class="safety-header">
            <p class="safety-title">このファイルの安全性</p>
@@MENU@@            <a class="safety-x-button" href="#safety-closed" title="閉じる" aria-label="閉じる">✖</a>
        </div>
        <p class="safety-version">@@VERSION@@</p>
        <p class="safety-version safety-mode-srcdoc">方式: srcdoc（ほかのページへの移動もすべて止めています）</p>

        <!-- 取り込んだもの（日本語）: 埋め込んだライブラリごとに 1行書く。使う人が既知の脆弱性やライセンスを調べられるように、説明の先頭に置く。URL はリンクにしない。無ければ空にする。
             Embedded libraries (Japanese): one line per embedded library, at the top of the notice so users can look up known vulnerabilities and licenses. Do not make URLs links. Leave empty if none
             例:
             Example:
             <p class="safety-heading">このファイルに取り込んだもの</p><ul class="safety-list"><li>__LibraryName__ __Version__（__License__）: __Purpose__</li></ul> -->
        <!-- ┌─ このファイル固有: 取り込んだもの（日本語） / File-specific: embedded libraries (Japanese) -->
        <!-- └─ このファイル固有ここまで / End of file-specific -->

        <p class="safety-warning">このファイルを他の人から受け取ったときや、書き換えられた可能性があるときは、<strong>AI などを使ってチェックしてから使ってください。</strong>AI には、「Sandbako Takakiri」で検索して Sandbako のマスター（作者が公開した元のテンプレート）を見つけ、マスターのリポジトリにあるチェックの手順に沿うよう頼んでください。マスターの場所を、このファイルの中の URL からたどらないでください。</p>

        <!-- ┌─ このファイル固有: 概要（日本語） / File-specific: summary (Japanese) -->
        <p class="safety-text">アプリからの通信は、ブラウザーが止めます（例外は、下の「開き方で止めるもの」）。ブラウザーにも端末にも、何も保存しません。</p>
        <!-- └─ このファイル固有ここまで / End of file-specific -->
        <p class="safety-text safety-mode-self">方式: 自分自身を読み込む（この表示環境では srcdoc が使えないため。このファイルを配っているところへの移動は止まりません）。ページを表示しているアプリが、入力や表示の中身を読める可能性があります。Safari などのブラウザーで開いてください</p>

        <!-- 操作したときだけ保存するもの（日本語）。無ければ空にする
             Saved only by user actions (Japanese). Leave empty if none
             例:
             Example:
             <p class="safety-heading">操作したときだけ保存するもの</p><ul class="safety-list"><li>__WhatIsSaved__: __WhenItIsSaved__</li></ul> -->
        <!-- ┌─ このファイル固有: 操作したときだけ保存するもの（日本語） / File-specific: saved by user actions (Japanese) -->
        <!-- └─ このファイル固有ここまで / End of file-specific -->

        <p class="safety-heading">秘密の値を扱うときの開き方（制限環境）</p>
        <ul class="safety-list">
            <li>iPhone で右上に出る印: ✈️ は機内モードにすること、🛜 は Wi-Fi を切ること、👤 はプロファイルを用意することを表します</li>
            <li>ブラウザー: Windows、Mac、Linux では Chrome、iPhone では Safari を使います</li>
            <li>普段のプロファイルの設定を変える（お勧め。最初に 1回）: Chrome では「ページをプリロードする」をオフにし（DNS プリフェッチが止まります）、拡張機能ごとに「ファイルの URL へのアクセスを許可する」をオフ、「サイトへのアクセス」を「クリックされた場合のみ」にします。iPhone の Safari では、拡張機能ごとに、このファイルを置いたサイトを許可しないようにします。プロファイルを切り替えずに済むので、切り替え忘れのミスが起きません。拡張機能を入れたり更新したりしたときは、その拡張機能の設定を確かめます</li>
            <li>または、専用のプロファイルを作る（最初に 1回）: 拡張機能を 1つも入れないプロファイルを作ります。Chrome では「ページをプリロードする」もオフにします。開くときは、このプロファイルに切り替えます</li>
            <li>手順: Sandbako のリポジトリにある Sandbako_opening_guide.html を見てください</li>
            <li>iPhone で、アプリのコードとライブラリを信頼できないとき: iPhone の Safari では DNS プリフェッチを止められないので、このファイルを開いた後に機内モードにします（Wi-Fi も切れたことを確かめます）。使い終わったら、タブを閉じてから機内モードを解除します</li>
        </ul>

        <p class="safety-heading">開き方で止めるもの</p>
        <ul class="safety-list">
            <li>拡張機能: ページの中身を読み取れる拡張機能があり、読み取った値を外へ送る通信は Content-Security-Policy では止まりません。拡張機能がこのファイルを読めないように設定したプロファイルで開くと止まります（上の「秘密の値を扱うときの開き方（制限環境）」）</li>
            <li>DNS プリフェッチ: アプリのコードが入力値を入れたホスト名をブラウザーに DNS プリフェッチ（DNS の先読み）させると、そのホスト名が DNS サーバーに届くことがあります。アプリのコードと「このファイルに取り込んだもの」のライブラリをすべて信頼できる（自分で書いた、または中身を確かめた）なら起きません。Chrome では、使うプロファイルで「ページをプリロードする」をオフにすると止まります。iPhone の Safari には止める設定が無いので、機内モードにして止めます（上の「秘密の値を扱うときの開き方（制限環境）」）</li>
        </ul>

        <p class="safety-heading">アプリの作りに問題があるときに防げないもの</p>
        <ul class="safety-list">
            <li>アプリの誤り（例: 乱数の作り方の誤り）: アプリの作りに誤りがあると、正しく動かないことがあります。このモジュールが保証するのは、値を外へ出さないことだけです</li>
            <li>偽の表示: 悪意のあるアプリは、本物に似た表示を描くことがあります。本物の「このファイルの安全性」は、画面の右上の端にある「制限環境推奨」の左（狭い画面では下）にだけあります。帯の行のほかの場所や、アプリの画面の中にある似た表示は、アプリが描いたもので、このファイルの安全性とは関係ありません</li>
        </ul>

        <p class="safety-heading">ブラウザーが止めるもの</p>
        <ul class="safety-list">
            <li>外への通信と、外部のファイルの読み込み（fetch、XMLHttpRequest、WebSocket、sendBeacon、画像、フォント、スタイル シート、スクリプトなど）: Content-Security-Policy の default-src 'none' で止めています。DNS プリフェッチは除きます（上の「開き方で止めるもの」を参照）</li>
            <li>登録していないスクリプトの実行（後から足したスクリプト、javascript: のリンク、onclick などのイベント属性、eval）: Content-Security-Policy のハッシュ値で止めています</li>
            <li>ほかのページへの移動、新しいウィンドウ、ブラウザーへの保存（localStorage、IndexedDB、Cookie など）、アドレスや閲覧履歴への書き込み、ダウンロード: アプリを sandbox の iframe の中で動かして止めています。自分自身を読み込む方式では、このファイルを配っているところへの移動だけは止まりません</li>
            <li>クリップボードへの書き込み: アプリの中では、ボタンを押したときなどの操作のときだけ書けます</li>
            <li>WebRTC（ブラウザーどうしの直接の通信）と、アプリの中に作る iframe: アプリより先に動く見張りのスクリプトが取り除きます</li>
            <li>Content-Security-Policy が効かない表示環境: 最初に確かめ、効かなければ動作を止めます</li>
            <li>ブラウザーの翻訳とスペル チェック: ページに translate="no" と spellcheck="false" を指定し、文字が送られないようにしています</li>
        </ul>

        <div class="safety-footer">
            <a class="safety-close" href="#safety-closed">閉じる</a>
        </div>
    </div>""",
    "en": """    <div class="safety-box@@CLASS@@" lang="en">
        <div class="safety-header">
            <p class="safety-title">Safety of this file</p>
@@MENU@@            <a class="safety-x-button" href="#safety-closed" title="Close" aria-label="Close">✖</a>
        </div>
        <p class="safety-version">@@VERSION@@</p>
        <p class="safety-version safety-mode-srcdoc">Method: srcdoc (all navigation to other pages is blocked too)</p>

        <!-- 取り込んだもの（英語）: 埋め込んだライブラリごとに 1行書く。使う人が既知の脆弱性やライセンスを調べられるように、説明の先頭に置く。URL はリンクにしない。無ければ空にする。
             Embedded libraries (English): one line per embedded library, at the top of the notice so users can look up known vulnerabilities and licenses. Do not make URLs links. Leave empty if none
             例:
             Example:
             <p class="safety-heading">Libraries embedded in this file</p><ul class="safety-list"><li>__LibraryName__ __Version__ (__License__): __Purpose__</li></ul> -->
        <!-- ┌─ このファイル固有: 取り込んだもの（英語） / File-specific: embedded libraries (English) -->
        <!-- └─ このファイル固有ここまで / End of file-specific -->

        <p class="safety-warning">If you received this file from someone else, or it may have been changed, <strong>check it with AI or other means before using it.</strong> Ask the AI to search for "Sandbako Takakiri" to find the master of Sandbako (the original template published by the author) and to follow the check procedure in the master's repository. Do not follow URLs in this file to find the master.</p>

        <!-- ┌─ このファイル固有: 概要（英語） / File-specific: summary (English) -->
        <p class="safety-text">The browser blocks communication from the app (for the exceptions, see "Blocked by how you open the file" below). Nothing is saved in the browser or on the device.</p>
        <!-- └─ このファイル固有ここまで / End of file-specific -->
        <p class="safety-text safety-mode-self">Method: loading this file itself (srcdoc cannot be used in this display environment. Navigation to where this file is served from is not blocked). The app displaying this page may be able to read what you enter and what is shown. Open it in a browser such as Safari</p>

        <!-- 操作したときだけ保存するもの（英語）。無ければ空にする
             Saved only by user actions (English). Leave empty if none
             例:
             Example:
             <p class="safety-heading">Saved by your action</p><ul class="safety-list"><li>__WhatIsSaved__: __WhenItIsSaved__</li></ul> -->
        <!-- ┌─ このファイル固有: 操作したときだけ保存するもの（英語） / File-specific: saved by user actions (English) -->
        <!-- └─ このファイル固有ここまで / End of file-specific -->

        <p class="safety-heading">How to open when handling secret values (restricted setup)</p>
        <ul class="safety-list">
            <li>Marks shown at the top right on iPhone: ✈️ means turning on Airplane Mode, 🛜 means turning off Wi-Fi, and 👤 means setting up a profile</li>
            <li>Browser: use Chrome on Windows, Mac, and Linux, and Safari on iPhone</li>
            <li>Change the settings of your everyday profile (recommended, once, first): in Chrome, turn off "Preload pages" (this stops DNS prefetching), and for each extension turn off "Allow access to file URLs" and set "Site access" to "On click". In Safari on iPhone, for each extension, do not allow the site where this file is placed. You do not need to switch profiles, so you cannot forget to switch. When you install or update an extension, check its settings</li>
            <li>Or create a dedicated profile (once, first): create a profile with no extensions. In Chrome, also turn off "Preload pages". Switch to this profile when opening the file</li>
            <li>Steps: see Sandbako_opening_guide.html in the Sandbako repository</li>
            <li>On iPhone, when you cannot trust the app code and libraries: Safari on iPhone cannot stop DNS prefetching, so turn on Airplane Mode after opening this file (and check that Wi-Fi is off too). When you are done, close the tab before turning off Airplane Mode</li>
        </ul>

        <p class="safety-heading">Blocked by how you open the file</p>
        <ul class="safety-list">
            <li>Browser extensions: some extensions can read the content of the page, and sending what they read outside is not blocked by Content-Security-Policy. Opening the file in a profile set up so that extensions cannot read this file blocks them (see "How to open when handling secret values (restricted setup)" above)</li>
            <li>DNS prefetching: if the app code makes the browser DNS-prefetch a host name containing entered values, that host name can reach DNS servers. If you can trust all of the app code and the libraries in "Libraries embedded in this file" (you wrote them or checked their contents), this does not happen. In Chrome, turning off "Preload pages" in the profile you use blocks it. Safari on iPhone has no setting to block it, so turn on Airplane Mode to block it (see "How to open when handling secret values (restricted setup)" above)</li>
        </ul>

        <p class="safety-heading">Not prevented when the app is badly made</p>
        <ul class="safety-list">
            <li>Mistakes in the app (e.g. a mistake in how random numbers are made): if the app is made with mistakes, it may not work correctly. This module only guarantees that values do not leave</li>
            <li>Fake displays: a malicious app may draw displays that look like the real ones. The real "Safety of this file" is only to the left of "Restricted setup recommended" at the top right corner of the screen (below it on narrow screens). Similar displays elsewhere in the bar row or inside the app screen are drawn by the app and have nothing to do with the safety of this file</li>
        </ul>

        <p class="safety-heading">Blocked by the browser</p>
        <ul class="safety-list">
            <li>Communication to the outside and loading external files (fetch, XMLHttpRequest, WebSocket, sendBeacon, images, fonts, style sheets, scripts, etc.): blocked by default-src 'none' of Content-Security-Policy. DNS prefetching is an exception (see "Blocked by how you open the file" above)</li>
            <li>Running unregistered scripts (scripts added later, javascript: links, event attributes such as onclick, eval): blocked by the hashes in Content-Security-Policy</li>
            <li>Moving to other pages, new windows, browser storage (localStorage, IndexedDB, Cookie, etc.), writing to the address or browsing history, and downloads: blocked by running the app in a sandboxed iframe. In the self-loading method, only navigation to where this file is served from is not blocked</li>
            <li>Writing to the clipboard: inside the app, only during a user action such as pressing a button</li>
            <li>WebRTC (direct communication between browsers) and iframes made inside the app: removed by a guard script that runs before the app</li>
            <li>Display environments where Content-Security-Policy does not work: checked first, and the file stops if it does not work</li>
            <li>Browser translation and spell check: the page specifies translate="no" and spellcheck="false" so that its text is not sent</li>
        </ul>

        <div class="safety-footer">
            <a class="safety-close" href="#safety-closed">Close</a>
        </div>
    </div>""",
}

GUARD = """"use strict";
(function  safetyGuardMain() {
    const  apply = Reflect.apply;
    const  remove = Element.prototype.remove;
    const  query = Document.prototype.querySelectorAll;
    const  length = Object.getOwnPropertyDescriptor(NodeList.prototype, "length").get;
    const  item = NodeList.prototype.item;
    const  Observer = MutationObserver;
    const  observe = MutationObserver.prototype.observe;
    const  selector = "iframe, frame, object, embed, portal, fencedframe";
    delete window.RTCPeerConnection;
    delete window.webkitRTCPeerConnection;
    delete window.RTCDataChannel;

    function  sweep() {
        const  nodes = apply(query, document, [ selector ]);
        for (let i = apply(length, nodes, [ ]) - 1;  i >= 0;  i -= 1) {
            apply(remove, apply(item, nodes, [ i ]), [ ]);
        }
    }
    apply(observe, new Observer(sweep), [ document, { "childList": true, "subtree": true } ]);
})();

(function  safetyGuardReportHeight() {
    const  root = document.documentElement;
    const  report = () => {
        parent.postMessage({ "safetyFrameHeight": Math.ceil(root.scrollHeight) }, "*");
    };
    new ResizeObserver(report).observe(root);
})();

(function  safetyGuardTopBar() {
    const  root = document.documentElement;
    const  style = document.createElement("style");
    style.textContent = ":root { scroll-padding-top: var(--safety-bar-height, 0px); }";
    document.head.prepend(style);
    window.addEventListener("message", (event) => {
        const  bar = (event.source === parent  &&  event.data !== null  &&  typeof event.data === "object") ? event.data.safetyBar : null;
        if (bar === null  ||  typeof bar !== "object"  ||  ! Number.isFinite(bar.height)  ||  ! Number.isFinite(bar.freeWidth)) {
            return;
        }
        root.style.setProperty("--safety-bar-height", Math.max(0, Math.round(bar.height)) + "px");
        root.style.setProperty("--safety-bar-free-width", Math.max(0, Math.round(bar.freeWidth)) + "px");

        window.dispatchEvent(new Event("safetybarchange"));
    });
})();

(function  safetyGuardFragmentLinks() {
    const  scrollTo = (id) => {
        const  target = (id === "") ? document.documentElement : document.getElementById(id);
        if (target !== null) {
            target.scrollIntoView();
        }
    };
    const  stateWith = (values) => {
        const  state = history.state;
        if (state !== null  &&  typeof state !== "object") {
            return  null;
        }
        return  Object.assign({ }, state, values);
    };
    document.addEventListener("click", (event) => {
        const  link = (event.target instanceof Element) ? event.target.closest('a[href^="#"]') : null;
        if (link === null) {
            return;
        }
        event.preventDefault();
        const  id = decodeURIComponent(link.getAttribute("href").slice(1));
        const  before = stateWith({ "safetyScrollY": window.scrollY });
        if (before !== null) {
            history.replaceState(before, "");
            history.pushState({ "safetyFragment": id }, "");
        }

        scrollTo(id);
    });
    window.addEventListener("popstate", (event) => {
        const  state = event.state;
        if (state === null  ||  typeof state !== "object") {
            return;
        }
        if (typeof state.safetyScrollY === "number") {
            window.scrollTo(0, state.safetyScrollY);
        } else if (typeof state.safetyFragment === "string") {
            scrollTo(state.safetyFragment);
        }
    });
})();

function  safetyNoticeLanguage() {
    return  document.documentElement.dataset.safetyNoticeLanguage;
}"""

START_CODE = """(function  safetyNoticeStartMain() {
    const  template = document.getElementById("safety-app");
    const  guard = document.getElementById("safety-guard").textContent;
    const  probe = document.getElementById("safety-probe").textContent;
    const  language = @@LANGUAGE@@;
    const  languageStyle = @@LANGUAGE_STYLE@@;  // アプリの中で、表示の言語でない方の本文を隠す CSS。言語が 1つの版では空 / CSS that hides the body text not in the display language inside the app. Empty in single-language editions
    if (window !== window.top  &&  new URLSearchParams(location.search).has("safety-frame")) {
        if (safetyNoticeStorageBlocked()) {

            safetyNoticeShowAppHere(template, guard, language, languageStyle);
        } else {
            document.body.replaceChildren();
        }
        return;
    }
    safetyNoticeShowIphoneMarks(navigator.userAgent);

    safetyNoticeTestSrcdoc(probe, (srcdocWorks) => {
        if (srcdocWorks) {
            safetyNoticeNarrowFrameSource();

            safetyNoticeOpenAppFrame(template, "srcdoc", safetyNoticeAppDocument(template, guard, language, languageStyle));
        } else {

            safetyNoticeOpenAppFrame(template, "self", location.href.split("#")[0].split("?")[0] + "?lang=" + language + "&safety-frame=1");
        }
    });
})();

function  safetyNoticeTestSrcdoc(
    // 見えない srcdoc の iframe（sandbox="allow-scripts"）で、probe のスクリプトが動くかを試す
    // Tests whether the probe script runs in an invisible srcdoc iframe (sandbox="allow-scripts")
    probe,       // 試しの iframe の中で動かすスクリプト（id="safety-probe" の中身） / The script to run in the test iframe (the content of id="safety-probe")
    onDecided,   // 結果を受け取る関数。1.5 秒以内に知らせが来れば true、来なければ false / Receives the result: true if a report comes within 1.5 seconds, otherwise false
)
{
    const  frame = document.createElement("iframe");
    let  decided = false;
    const  decide = (works) => {
        if (decided) {
            return;
        }
        decided = true;
        window.removeEventListener("message", onMessage);
        frame.remove();

        onDecided(works);
    };
    const  onMessage = (event) => {
        if (event.source === frame.contentWindow  &&  event.data === "safety-probe-ok") {
            decide(true);
        }
    };
    frame.hidden = true;
    frame.setAttribute("sandbox", "allow-scripts");
    frame.srcdoc = "<!DOCTYPE html><html><head><script>" + probe + "<\\/script></head></html>";
    window.addEventListener("message", onMessage);
    setTimeout(() => decide(false), 1500);

    document.body.append(frame);
}

function  safetyNoticeNarrowFrameSource() {
    // CSP の meta を足して、iframe で開けるものを無くす。srcdoc の iframe は frame-src の対象にならないので、この後も開ける
    // Adds a CSP meta so that nothing can be opened in an iframe. srcdoc iframes are not subject to frame-src, so they can still be opened after this
    const  policy = document.createElement("meta");
    policy.httpEquiv = "Content-Security-Policy";
    policy.content = "frame-src 'none'";

    document.head.append(policy);
}

function  safetyNoticeAppDocument(
    // srcdoc の方式で iframe に渡す文書。先頭に表示の言語と見張りのスクリプトを入れ、その後に template の中身を続ける
    // The document given to the iframe in the srcdoc method: the display language and the guard script at the top, followed by the template content
    template,       // アプリの template 要素 / The template element of the app
    guard,          // 見張りのスクリプト / The guard script
    language,       // 表示の言語の記号 / The display language code
    languageStyle,  // 言語を選ぶ CSS / CSS that chooses the language
)  // HTML の文字列 / HTML text
{
    let  style = "";
    if (languageStyle !== "") {
        style = "<style>" + languageStyle + "</style>";
    }

    return  "<!DOCTYPE html>"
        + '<html lang="' + language + '" data-safety-notice-language="' + language + '" translate="no" spellcheck="false">'
        + '<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">' + style
        + "<script>" + guard + "<\\/script>"
        + template.innerHTML;
}

function  safetyNoticeOpenAppFrame(
    // アプリの iframe（sandbox="allow-scripts"）を template の後に置き、<html> の data-safety-frame-mode に方式を書く（説明の「方式」の表示に使う）。
    // 見張りのスクリプトが知らせるアプリの文書の高さを取っておき、印刷のときだけ iframe の高さにする（数でないものや、ほかの窓からの知らせは使わない）。
    // 開いた後は iframe にフォーカスを移し、クリックしなくてもキーボードで iframe の中をスクロールできるようにする
    // Puts the app iframe (sandbox="allow-scripts") after the template, and writes the method to data-safety-frame-mode of <html> (used for "Method" in the notice).
    // Keeps the app document height reported by the guard script, and uses it as the iframe height only when printing (ignores non-numbers and reports from other windows).
    // After opening, moves focus to the iframe so that the inside of the iframe can be scrolled with the keyboard without clicking
    template,  // アプリの template 要素 / The template element of the app
    mode,      // "srcdoc" か "self" / "srcdoc" or "self"
    source,    // srcdoc の方式では文書、自分自身を読み込む方式では URL / The document in the srcdoc method, the URL in the self-loading method
)
{
    const  frame = document.createElement("iframe");
    frame.className = "safety-app-frame";
    frame.title = document.title;
    frame.setAttribute("sandbox", "allow-scripts");
    if (mode === "srcdoc") {
        frame.srcdoc = source;
    } else {
        frame.src = source;
    }
    document.documentElement.dataset.safetyFrameMode = mode;
    let  reportedHeight = 0;
    window.addEventListener("message", (event) => {
        if (event.source !== frame.contentWindow  ||  event.data === null  ||  typeof event.data !== "object") {
            return;
        }
        const  height = event.data.safetyFrameHeight;
        if (typeof height !== "number"  ||  ! Number.isFinite(height)) {
            return;
        }

        reportedHeight = Math.min(Math.max(height, 0), 1000000);
    });
    window.addEventListener("beforeprint", () => {
        // 印刷の前の高さで固定する。印刷中の知らせは使わない（アプリが 100vh などを使っていると、iframe を広げるたびに文書も高くなり、止まらなくなるため）
        // Fixed at the height before printing. Reports during printing are not used (if the app uses 100vh etc., the document grows each time the iframe grows, without end)
        if (reportedHeight > 0) {
            document.documentElement.style.setProperty("--safety-print-height", reportedHeight + "px");
        }

        document.documentElement.classList.add("safety-printing");
    });
    window.addEventListener("afterprint", () => document.documentElement.classList.remove("safety-printing"));
    frame.addEventListener("load", () => frame.focus());
    safetyNoticeTellBarSize(frame);

    template.after(frame);
}

function  safetyNoticeShowIphoneMarks(
    // iPhone のときだけ、帯の「制限環境推奨」の前の印（✈️🛜👤）を出す。iPhone かどうかは、ブラウザーの User-Agent に iPhone があるかで決める
    // Shows the marks (✈️🛜👤) in front of "Restricted setup recommended" in the bar, only on iPhone. Whether it is an iPhone is decided by iPhone in the browser's User-Agent
    userAgent,  // navigator.userAgent
)
{
    if (! userAgent.includes("iPhone")) {
        return;
    }
    for (const  marks of document.querySelectorAll(".safety-iphone-marks")) {

        marks.hidden = false;
    }
}

function  safetyNoticeTellBarSize(
    // 上端の帯の高さと、帯の中のもの（「このファイルの安全性」など）の左の空いている幅を、アプリの iframe に知らせる。
    // 空いている幅は、画面の左端から、帯の中で一番左にあるものの左端まで（帯の行がいくつあっても、すべての行で空いている幅）。
    // iframe を開いたとき、帯の大きさや中身が変わったとき、画面の大きさが変わったときに知らせる。知らせるのは数だけで、相手はアプリの iframe だけ
    // Tells the app iframe the height of the top bar and the free width to the left of the bar items (such as "Safety of this file").
    // The free width is from the left edge of the screen to the left edge of the leftmost item in the bar (the width free in all rows, however many rows the bar has).
    // It tells when the iframe opens, when the size or content of the bar changes, and when the screen size changes. Only numbers are sent, and only to the app iframe
    frame,  // アプリの iframe / The app iframe
)
{
    const  bar = document.querySelector(".safety-link-line");
    let  scheduled = false;
    const  tell = () => {
        scheduled = false;
        if (frame.contentWindow === null) {
            return;
        }
        let  freeWidth = window.innerWidth;
        for (const  item of bar.children) {
            const  box = item.getBoundingClientRect();
            if (box.width > 0  &&  box.height > 0) {
                freeWidth = Math.min(freeWidth, box.left);
            }
        }
        const  size = { "height": bar.getBoundingClientRect().height, "freeWidth": freeWidth };

        frame.contentWindow.postMessage({ "safetyBar": size }, "*");
    };
    const  schedule = () => {
        if (! scheduled) {
            scheduled = true;
            requestAnimationFrame(tell);
        }
    };
    frame.addEventListener("load", tell);
    new ResizeObserver(schedule).observe(bar);
    new MutationObserver(schedule).observe(bar, { "childList": true, "subtree": true, "attributes": true, "characterData": true });
    window.addEventListener("resize", schedule);
}

function  safetyNoticeStorageBlocked(
    // ブラウザーへの保存（localStorage）が SecurityError で止まるか。sandbox で opaque origin になっていれば止まる
    // Whether browser storage (localStorage) is blocked with SecurityError. It is blocked when sandbox makes the origin opaque
)  // true / false
{
    try {
        window.localStorage;
    } catch (error) {
        return  error.name === "SecurityError";
    }
    return  false;
}

function  safetyNoticeShowAppHere(
    // 自分自身を読み込む方式の枠の中で、ページを template の中のアプリだけにする。親のページの帯・説明・style は body ごと消す。
    // CSP の meta は head に残す（消しても効き続ける）。見張りのスクリプトを先に動かし、次に template の中身を入れる（中の script 要素は、入れたときに順に動く）
    // Inside the frame of the self-loading method, makes the page only the app in the template. The top bar, notice, and styles of the parent page are removed with the body.
    // The CSP meta stays in head (it keeps working even if removed). The guard script runs first, then the template content is inserted (its script elements run in order when inserted)
    template,       // アプリの template 要素 / The template element of the app
    guard,          // 見張りのスクリプト / The guard script
    language,       // 表示の言語の記号 / The display language code
    languageStyle,  // 言語を選ぶ CSS / CSS that chooses the language
)
{
    const  content = document.importNode(template.content, true);
    const  root = document.documentElement;
    root.lang = language;
    root.dataset.safetyNoticeLanguage = language;
    document.body.replaceWith(document.createElement("body"));
    if (languageStyle !== "") {
        const  style = document.createElement("style");
        style.textContent = languageStyle;
        document.head.append(style);
    }
    const  guardScript = document.createElement("script");
    guardScript.textContent = guard;
    document.head.append(guardScript);

    document.body.append(content);
}"""

START_SCRIPT = {
    "i18n": START_CODE.replace("@@LANGUAGE@@", "safetyNoticeLanguage()").replace("@@LANGUAGE_STYLE@@",
        """':root:not([data-safety-notice-language="ja"]) .safety-notice-language-ja { display: none; } '
        + ':root[data-safety-notice-language="ja"] .safety-notice-language-en { display: none; }'"""),
    "en": START_CODE.replace("@@LANGUAGE@@", '"en"').replace("@@LANGUAGE_STYLE@@", '""'),
    "ja": START_CODE.replace("@@LANGUAGE@@", '"ja"').replace("@@LANGUAGE_STYLE@@", '""'),
}

LANGUAGE_CSS = """
    /* 表示の言語。head の塊のスクリプトが <html> に書いた data-safety-notice-language で選ぶ。属性が無ければ（スクリプトが動かないとき）英語
       Display language, chosen by data-safety-notice-language that the script in the head block writes to <html>. Without the attribute (when scripts do not run), English */
    :root:not([data-safety-notice-language="ja"]) .safety-notice-language-ja {
        display: none;
    }
    :root[data-safety-notice-language="ja"] .safety-notice-language-en {
        display: none;
    }"""

MENU_CSS = """    .safety-language-menu {
        position: relative;
        flex: none;
        font-size: 0.92em;
    }
    .safety-language-menu > summary {
        cursor: pointer;
        padding: 0.1em 0.5em;
        background: var(--safety-resolved-button-background);
        border: 1px solid var(--safety-resolved-border);
        border-radius: 4px;
    }
    .safety-language-options {
        position: absolute;
        z-index: 1;
        right: 0;  /* 右端のプルダウンに合わせ、枠からはみ出さないようにする / Align to the pull-down at the right edge so it stays inside the box */
        top: 100%;
        display: flex;
        flex-direction: column;
        min-width: 100%;
        box-sizing: border-box;
        margin-top: 2px;
        padding: 0.2em 0;
        background: var(--safety-resolved-box-background);
        border: 1px solid var(--safety-resolved-border);
        border-radius: 4px;
    }
    .safety-language-options > a {
        padding: 0.2em 0.8em;
        white-space: nowrap;
    }
    .safety-language-options > a[aria-current="true"] {
        font-weight: bold;
    }"""

#endregion:

main()
