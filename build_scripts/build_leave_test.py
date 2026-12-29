#!/usr/bin/env python3
# AI-generated code
# アドオン「離れるときの確認」を試すためのページ（Leave_confirmation_test_app.html）を、
# 日本語版のテンプレートとアドオンのマスターから作る
# Builds a page for testing the "leave confirmation" add-on (Leave_confirmation_test_app.html)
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

LEAVE_APP = """<main class="content">
<h1>離れるときの確認の試験</h1>
<p>「確認が要る」に印を付けてから、ページを閉じたり、再読み込みしたり、表示の言語を切り替えたりして、ブラウザーの確認が出るかを確かめてください。
印を外したときは、確認が出ないはずです。iPhone の Safari では、どちらでも出ません。</p>
<p><label><input type="checkbox" id="needed"> 確認が要る</label></p>
<p id="status">今は: 確認は要らない</p>
</main>
<script>
(function  leaveTestMain() {
    // 印に合わせて、確認が要るかどうかを親のページに知らせる / Tells the parent page whether confirmation is needed, following the checkbox
    const  needed = document.getElementById("needed");
    needed.addEventListener("change", () => {
        parent.postMessage({ "safetyLeaveConfirmation": needed.checked }, "*");

        document.getElementById("status").textContent = "今は: " + (needed.checked ? "確認が要る" : "確認は要らない");
    });
})();
</script>"""

PAGES = [
    ("Leave_confirmation_test_app.html", "離れるときの確認の試験", "Sandbako_addon_leave_confirmation_Japanese.html", """     クリップボードへのコピー: 使わない
       Copy to the clipboard: Not used
     画面の表示: 本文と、確認が要るかどうかだけ
       On-screen display: only the body text and whether confirmation is needed
     離れるときの確認: 「確認が要る」に印を付けている間だけ
       Confirmation on leaving: only while "確認が要る" is checked
     その他: 無し
       Other: None""", LEAVE_APP),
]

#endregion:

main()
