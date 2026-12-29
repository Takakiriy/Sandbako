#!/usr/bin/env python3
# AI-generated code
# アドオン「タブの題名」を試すためのページ（Title_test_app.html）を、
# 日本語版のテンプレートとアドオンのマスターから作る
# Builds a page for testing the "tab title" add-on (Title_test_app.html)
# from the Japanese template and the add-on masters
import re
import sys

import comment_language

#region: Main

def main():
    folder = sys.argv[1]  # テンプレートとアドオンのマスターがあり、試験のページを書き出すフォルダー / Folder with the template and the masters, where the test pages are written
    template = read_text(folder + "/Sandbako_safety_template_Japanese.html")

    for name, title, addon, check_items, app in PAGES:
        page = re.sub(r'(<template id="safety-app">).*?(</template>)', lambda m: m.group(1) + "\n" + STYLE + app + "\n" + m.group(2), template, count=1, flags=re.S)
        page = page.replace("<title>__PageTitle__</title>", "<title>" + title + "</title>")
        page = replace_slot(page, "アプリのチェック項目", check_items)
        page = comment_language.select(page, "ja")  # 日本語版なので、アプリのコメントも日本語のみにする。アドオンは、日本語版をこの後にそのまま足す / A Japanese edition, so the app comments are Japanese only too. The Japanese edition of the add-on is appended as is after this
        page = page.replace("</body>", addon_block(read_text(folder + "/" + addon)) + "\n</body>")
        write_text(folder + "/" + name, page)

#endregion:

#region: Text

def addon_block(addon):
    # アドオンのマスターから、塊（「ここから」から「ここまで」まで）だけを取り出す
    # Takes only the block (from "begins" to "ends") from the add-on master
    start = addon.index("<!-- ━")
    return addon[start:].rstrip("\n")


def replace_slot(page, name, content):
    pattern = r"(┌─ このファイル固有: " + re.escape(name) + r"[^\n]*\n)(.*?)(\n[ ]*└─ このファイル固有ここまで)"
    if len(re.findall(pattern, page, re.S)) != 1:
        raise RuntimeError("slot not found once: " + name)
    return re.sub(pattern, lambda m: m.group(1) + content + m.group(3), page, count=1, flags=re.S)


def read_text(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)

#endregion:

#region: Contents

STYLE = """<style>
    :root {
        color-scheme: light dark;
    }
    body {
        position: relative;
        margin: 0;
        font-family: Arial, "BIZ UDGothic", sans-serif;
        line-height: 1.7;
    }
    .content {
        box-sizing: border-box;
        max-width: 40em;
        margin: 0 auto;
        padding: 1em 16px 2em;
    }
    .content button, .content label {
        font: inherit;
    }
</style>
"""

TITLE_APP = """<main class="content">
<h1>タブの題名の試験</h1>
<p>ボタンを押して、ブラウザーのタブの題名が変わるかを確かめてください。iPhone では、タブの一覧で題名を見てください。</p>
<p><label>題名<br><input id="title" value="Rocky Linux の設定手順"></label> <button type="button" id="change">変える</button></p>
<p>
<button type="button" id="restore">元に戻す</button>
<button type="button" id="disguise">向きを変える文字と改行を入れる</button>
<button type="button" id="long">長すぎる題名にする</button>
</p>
<p id="status"></p>
</main>
<script>
(function  titleTestMain() {
    // ボタンで、題名を変える依頼をいろいろな形で親に送る / Sends requests to change the title to the parent in various forms with buttons
    const  request = (title) => {
        parent.postMessage({ "safetyTitle": title }, "*");
        document.getElementById("status").textContent = "頼みました（" + title.length + " 文字）";
    };
    document.getElementById("change").addEventListener("click", () => request(document.getElementById("title").value));
    document.getElementById("restore").addEventListener("click", () => request(""));
    document.getElementById("disguise").addEventListener("click", () => request("  手順\\u202Etxt\\n\\n  2行目 "));
    document.getElementById("long").addEventListener("click", () => request("😀".repeat(150)));
})();
</script>"""

PAGES = [
    ("Title_test_app.html", "タブの題名の試験", "Sandbako_addon_title_Japanese.html", """     クリップボードへのコピー: 使わない
       Copy to the clipboard: Not used
     画面の表示: 本文と、題名の文字数だけ
       On-screen display: only the body text and the number of characters in the title
     タブの題名: 入力欄の文字と、試験のための決まった文字だけ
       Tab title: only the text in the input field and fixed text for testing
     その他: 無し
       Other: None""", TITLE_APP),
]

#endregion:

main()
