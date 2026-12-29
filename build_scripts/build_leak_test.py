#!/usr/bin/env python3
# AI-generated code
# 値を外へ送ろうとするサンプルのアプリ（Leak_test_app_Japanese.html）の安全性モジュールを、日本語版のテンプレートのものに貼り替える。
# アプリの部分（template の中、題名、「このファイル固有」の印の間）は、今の Leak_test_app_Japanese.html から移す。
# アプリの部分を直すときは、Leak_test_app_Japanese.html を直接直す（このスクリプトの中に、アプリの元は無い）
# Replaces the safety module of the sample app that tries to send a value outside (Leak_test_app_Japanese.html) with the one in the Japanese template.
# The app parts (inside the template element, the title, and the text between the file-specific marks) are carried over from the current Leak_test_app_Japanese.html.
# To change the app parts, edit Leak_test_app_Japanese.html directly (this script holds no source of the app)
# 使い方 / Usage: python3 build_leak_test.py __TemplateFolder__ __SampleFolder__
import re
import sys

#region: Main

def main():
    template_folder = sys.argv[1]  # 日本語版のテンプレートがあるフォルダー / Folder with the Japanese template
    sample_folder = sys.argv[2]  # Leak_test_app_Japanese.html があるフォルダー / Folder with Leak_test_app_Japanese.html
    with open(template_folder + "/Sandbako_safety_template_Japanese.html", encoding="utf-8") as file:
        page = file.read()
    with open(sample_folder + "/Leak_test_app_Japanese.html", encoding="utf-8") as file:
        app_page = file.read()

    page = carry_over(page, app_page, APP_PATTERN)
    page = carry_over(page, app_page, TITLE_PATTERN)
    for name in slot_names(page):
        page = carry_over(page, app_page, slot_pattern(name))
    with open(sample_folder + "/Leak_test_app_Japanese.html", "w", encoding="utf-8") as file:
        file.write(page)

#endregion:

#region: FileSpecificParts

APP_PATTERN = r'(<template id="safety-app">)(.*?)(</template>)'
TITLE_PATTERN = r"(<title>)(.*?)(</title>)"
SLOT_START = r"┌─ このファイル固有: ([^\n]*?)(?: -->)?\n"

def slot_names(
    # 「このファイル固有」の印の名前を、出てくる順に返す
    page,  # str;  テンプレートの HTML
):  # list[str];  印の名前（例: "アプリのチェック項目"）
    return re.findall(SLOT_START, page)

def slot_pattern(
    # 1つの「このファイル固有」の印の間（開始の印の行の次から、終了の印の行の前まで）に合う正規表現を返す
    name,  # str;  印の名前
):  # str;  3つのグループ（前、印の間、後）を持つ正規表現
    return r"(┌─ このファイル固有: " + re.escape(name) + r"(?: -->)?\n)(.*?)([^\n]*└─ このファイル固有ここまで)"

def carry_over(
    # app_page の中で pattern の 2番目のグループに合う部分を、page の同じ部分に入れる
    page,      # str;  テンプレートの HTML
    app_page,  # str;  アプリの HTML（今の Leak_test_app_Japanese.html）
    pattern,   # str;  3つのグループ（前、移す部分、後）を持つ正規表現
):  # str;  移した後の HTML
    source = re.search(pattern, app_page, flags=re.S)
    if source is None:
        raise SystemExit("ERROR: not found in the app page: " + pattern)

    return re.sub(pattern, lambda match: match.group(1) + source.group(2) + match.group(3), page, count=1, flags=re.S)

#endregion:

main()
