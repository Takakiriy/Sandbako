#!/usr/bin/env python3
# AI-generated code
# アドオン「アドレス」を試すためのページ（Address_test_app.html）を、日本語版のテンプレートとアドオンのマスターから作る
# Builds a page for testing the "address" add-on (Address_test_app.html) from the Japanese template and the add-on master
import re
import sys

import comment_language

#region: Main

def main():
    folder = sys.argv[1]  # テンプレートとアドオンのマスターがあり、試験のページを書き出すフォルダー / Folder with the template and the master, where the test page is written
    page = read_text(folder + "/Sandbako_safety_template_Japanese.html")
    addon = read_text(folder + "/Sandbako_addon_address_Japanese.html")

    page = re.sub(r'(<template id="safety-app">).*?(</template>)', lambda m: m.group(1) + "\n" + APP + "\n" + m.group(2), page, count=1, flags=re.S)
    page = page.replace("<title>__PageTitle__</title>", "<title>アドレスの試験</title>")
    page = replace_slot(page, "アプリのチェック項目", CHECK_ITEMS)
    page = comment_language.select(page, "ja")  # 日本語版なので、アプリのコメントも日本語のみにする。アドオンは、日本語版をこの後にそのまま足す / A Japanese edition, so the app comments are Japanese only too. The Japanese edition of the add-on is appended as is after this
    page = page.replace("</body>", addon_block(addon) + "\n</body>")
    write_text(folder + "/Address_test_app.html", page)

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

CHECK_ITEMS = """     クリップボードへのコピー: 使わない
       Copy to the clipboard: Not used
     画面の表示: 入力欄と、アドレスから読んだ値だけ
       On-screen display: only the input field and the value read from the address
     アドレス: 入力欄の文字だけ。ほかの値を混ぜない
       Address: only the text in the input field. No other values mixed in
     その他: 試験のためのページで、長すぎる値や safety で始まる値の依頼も、わざと出せる
       Other: a test page that can deliberately send requests with values that are too long or start with \"safety\""""

APP = """<style>
    :root {
        color-scheme: light dark;
    }
    body {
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
    .content input {
        box-sizing: border-box;
        width: 100%;
        font: inherit;
    }
    .content button {
        margin: 0.3em 0.5em 0.3em 0;
        font: inherit;
    }
    .value {
        overflow-wrap: anywhere;
        font-family: Iosevka, monospace;
    }
</style>
<main class="content">
<h1>アドレスの試験</h1>
<p>ボタンを押すと、アプリが親のページに、アドレスの # の後ろの読み書きを頼みます。アドレス欄と、下の「アドレスから読んだ値」を確かめてください。</p>
<p><label>書く値<br><input id="text" value="length=16&amp;symbols=1"></label></p>
<p>
<button type="button" id="write">書く</button>
<button type="button" id="read">読む</button>
<button type="button" id="clear">消す</button>
<button type="button" id="japanese">日本語と # を書く</button>
<button type="button" id="long">長すぎる値を書く</button>
<button type="button" id="safety">safety で始まる値を書く</button>
</p>
<p>アドレスから読んだ値: <span class="value" id="value">（まだ読んでいません）</span></p>
<p id="status"></p>
</main>
<script>
(function  addressTestMain() {
    // ボタンで、アドレスの読み書きの依頼をいろいろな形で親に送り、返事を表示する / Sends address read and write requests to the parent in various forms with buttons, and shows replies
    const  status = document.getElementById("status");
    const  write = (value) => {
        parent.postMessage({ "safetyAddressWrite": value }, "*");
        status.textContent = "書くよう頼みました（" + value.length + " 文字）";
    };
    window.addEventListener("message", (event) => {
        if (event.source === parent  &&  event.data !== null  &&  typeof event.data === "object"  &&  typeof event.data.safetyAddress === "string") {

            document.getElementById("value").textContent = JSON.stringify(event.data.safetyAddress);
        }
    });
    document.getElementById("write").addEventListener("click", () => write(document.getElementById("text").value));
    document.getElementById("read").addEventListener("click", () => parent.postMessage({ "safetyAddressRead": true }, "*"));
    document.getElementById("clear").addEventListener("click", () => write(""));
    document.getElementById("japanese").addEventListener("click", () => write("名前=山田 #1 100%"));
    document.getElementById("long").addEventListener("click", () => write("x".repeat(2001)));
    document.getElementById("safety").addEventListener("click", () => write("safety"));
    parent.postMessage({ "safetyAddressRead": true }, "*");
})();
</script>"""

#endregion:

main()
