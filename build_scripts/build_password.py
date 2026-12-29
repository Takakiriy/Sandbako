#!/usr/bin/env python3
# AI-generated code
# サンプルのパスワード生成アプリの 3つの版（I18N 版、英語版、日本語版）を作る。
# アプリの元（build_scripts の Password_generator_app.html、Password_generator_app_English.html、Password_generator_app_Japanese.html）を、
# Sandbako のテンプレートの template の中に入れ、「このファイル固有」の印の間を、このアプリのものにする。
# アプリを直すときは、アプリの元の 3つのファイルを直す（作られたサンプルは直さない）
# Builds the three editions (I18N, English, Japanese) of the sample password generator.
# Puts the app sources (Password_generator_app.html, Password_generator_app_English.html, and Password_generator_app_Japanese.html in build_scripts)
# into the template element of the Sandbako templates, and fills the lines between the "File-specific" marks with those of this app.
# To change the app, edit the three app source files (not the generated samples)
# 使い方 / Usage: python3 build_password.py __AppFolder__ __TemplateFolder__ __OutputFolder__
# 作った後で、safety_check.py --update-csp で CSP のハッシュ値を入れる / Afterwards, fill in the CSP hashes with safety_check.py --update-csp

import os
import re
import sys

import comment_language

#region: Main

def main():
    app_folder = sys.argv[1]
    template_folder = sys.argv[2]
    output_folder = sys.argv[3]
    for edition in ("i18n", "en", "ja"):
        app = app_source(app_folder, edition)
        template = read_text(os.path.join(template_folder, TEMPLATE_FILES[edition]))
        page = fill_template(template, app, edition)
        write_text(os.path.join(output_folder, OUTPUT_FILES[edition]), page)
        print(OUTPUT_FILES[edition], len(page.splitlines()), "lines")

#endregion:

#region: App

def app_source(app_folder, edition):
    # アプリの元のファイルを読み、template の中身にする文字列を返す
    # Reads the app source file and returns the text to put into the template element
    return read_text(os.path.join(app_folder, APP_FILES[edition])).rstrip("\n")

#endregion:

#region: Template

def fill_template(template, app, edition):
    # テンプレートの template の中身と、「このファイル固有」の印の間を、パスワード生成ツールのものにする
    # Fills the template content and the lines between the "File-specific" marks of the template with those of the password generator
    page = re.sub(r'(<template id="safety-app">\n).*?(\n</template>)', lambda match: match.group(1) + app + match.group(2), template, count=1, flags=re.S)
    page = re.sub(r"<title>[^<]*</title>", "<title>" + TITLES[edition] + "</title>", page, count=1)
    page = fill_slot(page, "アプリのチェック項目", CHECK_ITEMS, False)
    page = fill_slot(page, "ページの色", PAGE_COLORS)
    for language in (["en", "ja"] if edition == "i18n" else [edition]):
        suffix = "（日本語）" if language == "ja" else "（英語）"
        page = fill_slot(page, "概要" + suffix, SUMMARIES[language])
        page = fill_slot(page, "操作したときだけ保存するもの" + suffix, SAVED[language])
    if edition != "i18n":
        page = comment_language.select(page, edition)  # 日本語版のコメントは日本語のみ、英語版は英語のみ / Comments are Japanese only in the Japanese edition and English only in the English edition
    return page


def fill_slot(page, name, content, element_slot = True):
    # 「このファイル固有: __Name__」の印の行の間を content にする。element_slot が False なら、コメントの中の印として扱う
    # Replaces the lines between the "File-specific: __Name__" marks with content. If element_slot is False, the marks are inside a comment
    # 印は、日本語版では日本語だけ、英語版では英語だけ、I18N 版では両方で書かれている
    # The marks are written in Japanese only in the Japanese edition, English only in the English edition, and both in the I18N edition
    pattern = (r"(┌─ (?:このファイル固有: " + re.escape(name) + "|File-specific: " + re.escape(SLOT_ENGLISH_NAMES[name]) + r")[^\n]*)(.*?)" +
               r"(\n[ ]*(?:<!-- )?└─ (?:このファイル固有ここまで|End of file-specific))")
    matches = re.findall(pattern, page, re.S)
    if len(matches) != 1  or  "┌─" in matches[0][1]:
        raise RuntimeError("slot not found once: " + name)

    return re.sub(pattern, lambda match: match.group(1) + "\n" + content + match.group(3), page, count=1, flags=re.S)


def read_text(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)

#endregion:

#region: Contents

APP_FILES = { "i18n": "Password_generator_app.html", "en": "Password_generator_app_English.html", "ja": "Password_generator_app_Japanese.html" }
TEMPLATE_FILES = { "i18n": "Sandbako_safety_template.html", "en": "Sandbako_safety_template_English.html", "ja": "Sandbako_safety_template_Japanese.html" }
OUTPUT_FILES = { "i18n": "Password_generator.html", "en": "Password_generator_English.html", "ja": "Password_generator_Japanese.html" }
TITLES = { "i18n": "Password generator", "en": "Password generator", "ja": "パスワード生成" }
SLOT_ENGLISH_NAMES = {
    "アプリのチェック項目": "app check items",
    "ページの色": "page colors",
    "概要（英語）": "summary (English)",
    "概要（日本語）": "summary (Japanese)",
    "操作したときだけ保存するもの（英語）": "saved by user actions (English)",
    "操作したときだけ保存するもの（日本語）": "saved by user actions (Japanese)",
}


# 安全性モジュールの帯の札と、外側のページの色を、アプリの本文の色（body の背景と文字の色）に合わせる
# Matches the colors of the top bar labels and the outer page of the safety module to the app body colors (body background and text colors)
PAGE_COLORS = '<style>:root { --safety-page-background: light-dark(#ffffff, #1c1d1f); --safety-text: light-dark(#111111, #e8e8e8); }</style>'

CHECK_ITEMS = """     クリップボードへのコピー: 作ったパスワードだけ。ほかの値（設定や、前に作ったパスワード）を混ぜない
       Copy to the clipboard: only the generated password. No other values (settings or earlier passwords) mixed in
     画面の表示: 作ったパスワード、その強度、設定だけ
       On-screen display: only the generated password, its strength, and the settings
     その他:
       Other:
     - 乱数は crypto.getRandomValues だけを使う。Math.random、固定の種、時刻から作った値は使わない
       Random values come only from crypto.getRandomValues. Math.random, fixed seeds, and values derived from time are not used
     - 文字は、割り切れない端の範囲の乱数を捨てて引き直す方法で、偏りなく選ぶ
       Characters are chosen without bias by discarding random values in the leftover range and drawing again
     - 選んだ種類をすべて含むまで作り直す。強度は、条件を満たすパスワードの数から計算する
       Passwords are regenerated until they contain every selected type. Strength is computed from the number of passwords that meet the condition"""

SUMMARIES = {
    "ja": '        <p class="safety-text">アプリからの通信は、ブラウザーが止めます（例外は、下の「開き方で止めるもの」）。作ったパスワードは、「コピー」を押したとき（下の「操作したときだけ保存するもの」）を除き、ブラウザーにも端末にも保存しません。</p>',
    "en": '        <p class="safety-text">The browser blocks communication from the app (for the exceptions, see "Blocked by how you open the file" below). Generated passwords are not saved in the browser or on the device, except when you press "Copy" (see "Saved by your action" below).</p>',
}

SAVED = {
    "ja": """        <p class="safety-heading">操作したときだけ保存するもの</p>
        <ul class="safety-list"><li>パスワード: 「コピー」を押したときだけ、端末のクリップボードに書きます。クリップボードの内容は、ほかのアプリからも読めます</li></ul>""",
    "en": """        <p class="safety-heading">Saved by your action</p>
        <ul class="safety-list"><li>Password: written to the clipboard of the device only when you press "Copy". Other apps can also read the clipboard</li></ul>""",
}

#endregion:

main()
