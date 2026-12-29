#!/usr/bin/env python3
# AI-generated code
# アドオン「保存」を試すためのページ（Save_test_app.html）を、日本語版のテンプレートとアドオンのマスターから作る
# Builds a page for testing the "save" add-on (Save_test_app.html) from the Japanese template and the add-on master
import re
import sys

import comment_language

#region: Main

def main():
    folder = sys.argv[1]  # テンプレートとアドオンのマスターがあり、試験のページを書き出すフォルダー / Folder with the template and the master, where the test page is written
    page = read_text(folder + "/Sandbako_safety_template_Japanese.html")
    addon = read_text(folder + "/Sandbako_addon_save_Japanese.html")

    page = re.sub(r'(<template id="safety-app">).*?(</template>)', lambda m: m.group(1) + "\n" + APP + "\n" + m.group(2), page, count=1, flags=re.S)
    page = page.replace("<title>__PageTitle__</title>", "<title>保存の試験</title>")
    page = replace_slot(page, "アプリのチェック項目", CHECK_ITEMS)
    page = comment_language.select(page, "ja")  # 日本語版なので、アプリのコメントも日本語のみにする。アドオンは、日本語版をこの後にそのまま足す / A Japanese edition, so the app comments are Japanese only too. The Japanese edition of the add-on is appended as is after this
    page = page.replace("</body>", addon_block(addon) + "\n</body>")
    write_text(folder + "/Save_test_app.html", page)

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
     画面の表示: 入力欄と結果の文だけ
       On-screen display: only the input fields and result messages
     保存: 入力欄の文字だけ。ほかの値を混ぜない
       Save: only the text in the input field. No other values mixed in
     その他: 試験のためのページで、ファイル名を偽る依頼や大きすぎるファイルの依頼も、わざと出せる
       Other: a test page that can deliberately send requests with disguised file names or files that are too large"""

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
    .content textarea, .content input {
        box-sizing: border-box;
        width: 100%;
        font: inherit;
    }
    .content button {
        margin: 0.3em 0.5em 0.3em 0;
        font: inherit;
    }
</style>
<main class="content">
<h1>保存の試験</h1>
<p>ボタンを押すと、アプリが親のページに保存を頼みます。「保存を頼む」は、押すとすぐにダウンロードされるはずです。「7秒後に頼む」と、「続けて 2回頼む」の 2つ目は、すぐには保存されず、上端の帯にファイル名とサイズが出るので、帯の「保存」を押してください。</p>
<p><label>保存する文字<br><textarea id="text" rows="3">保存の試験です。</textarea></label></p>
<p><label>ファイル名<br><input id="name" value="test.txt"></label></p>
<p>
<button type="button" id="save">保存を頼む</button>
<button type="button" id="disguise">偽ったファイル名で頼む</button>
<button type="button" id="swap">続けて 2回頼む</button>
<button type="button" id="late">7秒後に頼む</button>
<button type="button" id="large">大きすぎるファイルを頼む</button>
</p>
<p id="status"></p>
</main>
<script>
(function  saveTestMain() {
    // 5つのボタンで、保存の依頼をいろいろな形で親に送る / Sends save requests to the parent in various forms with five buttons
    const  status = document.getElementById("status");
    const  request = (blob, name) => {
        parent.postMessage({ "safetySave": { "blob": blob, "name": name } }, "*");
        status.textContent = "頼みました: " + name + "（" + blob.size + " バイト）";
    };
    const  textBlob = () => new Blob([ document.getElementById("text").value ], { "type": "text/plain" });
    document.getElementById("save").addEventListener("click", () => request(textBlob(), document.getElementById("name").value));
    document.getElementById("disguise").addEventListener("click", () => request(textBlob(), "report\\u202Etxt.exe"));
    document.getElementById("swap").addEventListener("click", () => {
        request(textBlob(), "first.txt");
        setTimeout(() => request(new Blob([ "二つ目" ], { "type": "text/plain" }), "second.txt"), 300);
    });
    document.getElementById("late").addEventListener("click", () => {
        status.textContent = "7秒待っています。その間、画面に触らないでください";
        setTimeout(() => request(textBlob(), "late.txt"), 7000);
    });
    document.getElementById("large").addEventListener("click", () => request(new Blob([ new Uint8Array(257 * 1024 * 1024) ]), "large.bin"));
})();
</script>"""

#endregion:

main()
