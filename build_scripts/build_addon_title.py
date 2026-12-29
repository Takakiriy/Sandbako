#!/usr/bin/env python3
# AI-generated code
# Sandbako 3.0 のアドオン「タブの題名」のマスターの I18N 版・英語版・日本語版を作る
# Builds the I18N, English, and Japanese editions of the master of the Sandbako 3.0 add-on "tab title"
import sys

import comment_language

#region: Main

def main():
    output_folder = sys.argv[1]  # 書き出すフォルダー / Output folder

    for edition, suffix in (("i18n", ""), ("en", "_English"), ("ja", "_Japanese")):
        file_name = "Sandbako_addon_title" + suffix + ".html"
        page = MASTER_FILE.replace("@@BLOCK@@", BLOCK).replace("Sandbako_addon_title.html", file_name)
        if edition != "i18n":
            page = comment_language.select(page, edition)  # 日本語版のコメントは日本語のみ、英語版は英語のみ。両方を書くのは I18N 版だけ
                                                           # Comments are Japanese only in the Japanese edition and English only in the English edition. Only the I18N edition has both
        write_text(output_folder + "/" + file_name, page)

#endregion:

#region: Files

def write_text(path, text):
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)

#endregion:

#region: Contents

RULE = "━" * 78

MASTER_FILE = """<!-- AI-generated code -->
<!-- Sandbako 3.0 のアドオン「タブの題名」のマスター。この下の塊（「ここから」から「ここまで」まで）を、使うページの body の最後、
     安全性モジュール（コアモジュール）の body の塊の後にそのまま貼る。ほかのアドオンも使うときは、その塊と並べる（順は問わない）。
     塊の中には「このファイル固有」の部分は無いので、書き換えない。
     アドオンには、I18N 版、英語版（_English）、日本語版（_Japanese）がある。違いはコメントの言語だけ。テンプレートと同じ言語の版を使う。
     貼った後は、python3 safety_check.py __File__ --update-csp で CSP のハッシュ値を入れ、
     python3 safety_check.py __File__ --master __CoreMaster__ --addon-master Sandbako_addon_title.html で確かめる。
     The master of the Sandbako 3.0 add-on "tab title". Paste the block below (from "begins" to "ends") as is at the end of body of the page that uses it,
     after the body block of the safety module (the core module). When also using other add-ons, place it next to their blocks (in any order).
     The block has no file-specific parts, so do not rewrite it.
     The add-on has an I18N edition, an English edition (_English), and a Japanese edition (_Japanese). Only the comment language differs. Use the edition of the same language as the template.
     After pasting, fill in the CSP hashes with python3 safety_check.py __File__ --update-csp,
     and check with python3 safety_check.py __File__ --master __CoreMaster__ --addon-master Sandbako_addon_title.html -->
@@BLOCK@@
"""

BLOCK = """<!-- """ + RULE + """
     Sandbako 3.0 アドオン: タブの題名（body の塊）ここから
     Sandbako 3.0 add-on: tab title (body block) begins
     【要る理由】ブラウザーのタブに出るのは、いちばん外側の文書（親のページ）の題名なので、アプリが iframe の中で document.title を変えても、タブの題名は変わらない。
     このアドオンは、アプリが渡した文字列を、親のページの題名にする
     [Why it is needed] The browser tab shows the title of the outermost document (the parent page), so changing document.title inside the iframe does not change the tab title.
     This add-on sets the string passed by the app as the title of the parent page
     【開ける穴】アプリが決めた文字列が、iframe の外（タブの題名）に出る。題名は、閲覧履歴とブックマークに残り、ブラウザーの同期で送られることがある。
     そのため、アプリのチェック項目に「タブの題名:」の行を書き、何を題名にするか、何を入れないかを示す
     [Hole opened] A string decided by the app goes outside the iframe (the tab title). The title remains in the browsing history and bookmarks, and may be sent by browser sync.
     So write a "Tab title:" line in the app check items, stating what is used as the title and what is not included
     【仕組みで防ぐこと】 / [What the mechanism prevents]
     - アプリの iframe 以外からの依頼は受け付けない / Requests from anything other than the app iframe are not accepted
     - 目に見えない制御文字・書式文字（表示の向きを変える U+202E など）を取り除き、改行と続いた空白は空白 1つにし、100文字までにする
       Invisible control and format characters (such as U+202E, which changes the display direction) are removed, line breaks and repeated spaces become one space, and the title is cut to 100 characters
     【仕組みで防げないこと】 / [What the mechanism cannot prevent]
     - 題名が、閲覧履歴、ブックマーク、それらの同期先に残ること。また、"tabs" 権限を持つ拡張機能は、ページの中身を読む許可が無くても題名を読める。
       秘密の値は題名に入れないことを、アプリのチェック項目の「タブの題名:」の行に書く
       The title remains in the browsing history, bookmarks, and where they are synced. Also, extensions with the "tabs" permission can read the title even without permission to read the page content.
       State in the "Tab title:" line of the app check items that secret values are not included in the title
     - 悪いアプリは、ほかのサイトに見せかけた題名を出せる。タブを開けば、上端の帯の「このファイルの安全性」が見える
       A bad app can show a title that looks like another site. When the tab is opened, "Safety of this file" is visible in the top bar
     【アプリから使う方法】 / [How the app uses it]
     - 変える:
       Change:
         parent.postMessage({ "safetyTitle": __Title__ }, "*");
     - 元に戻す: __Title__ を空文字列にすると、ファイルを開いたときの題名（head の title 要素）に戻る
       Restore: an empty string for __Title__ returns to the title at the time of opening the file (the title element in head)
     - 題名は、印刷のヘッダーと、PDF に保存するときのファイル名にも使われる / The title is also used in print headers and as the file name when saving as PDF
     - 自分自身を読み込む方式でも同じように使える / Works the same in the self-loading method
     - アプリのチェック項目（head の塊の「このファイル固有: アプリのチェック項目」）に書く行の例。「タブの題名:」（英語では「Tab title:」）の行が無いと safety_check.py が NG にする
       Example lines for the app check items ("File-specific: app check items" in the head block). safety_check.py reports NG if the "Tab title:" line is missing
         タブの題名: 本文の Markdown の最初の # の見出しだけ。変数の値は入れない
           Tab title: Only the first # heading of the Markdown body. Variable values are not included
     関数は safetyTitle で始める / Functions start with safetyTitle
     """ + RULE + """ -->
<!-- Copyright (c) 2027 Takakiri
     MIT License. The full license text is in the head block of the Sandbako core module in the same file. -->
<script>
function  safetyTitleMain() {
    // 親のページで、アプリから届いた文字列をタブの題名にする。自分自身を読み込む方式の枠の中（アプリの側）では何もしない
    // In the parent page, sets the string from the app as the tab title. Does nothing inside the frame of the self-loading method (the app side)
    if (window !== window.top) {
        return;
    }
    const  originalTitle = document.title;
    window.addEventListener("message", (event) => {
        const  frame = document.querySelector(".safety-app-frame");
        if (frame === null  ||  event.source !== frame.contentWindow  ||  event.data === null  ||  typeof event.data !== "object"  ||  typeof event.data.safetyTitle !== "string") {
            return;
        }

        document.title = safetyTitleSanitize(event.data.safetyTitle)  ||  originalTitle;
    });
    safetyTitleAddNotice();
}

function  safetyTitleSanitize(
    // 題名から、目に見えない文字を取り除き、改行と続いた空白を空白 1つにし、100文字までにする
    // Removes invisible characters from the title, turns line breaks and repeated spaces into one space, and cuts to 100 characters
    rawTitle,  // アプリが渡した文字列 / The string passed by the app
)  // 題名に使う文字列。残る文字が無ければ "" / The string used as the title. "" if no characters remain
{
    let  title = rawTitle.slice(0, 10000).replace(/\\s+/g, " ");
    title = title.replace(/[\\u0000-\\u001F\\u007F-\\u009F\\u00AD\\u061C\\u180E\\u200B-\\u200F\\u202A-\\u202E\\u2060-\\u2069\\uFEFF]/g, "");
    return  Array.from(title.trim()).slice(0, 100).join("");
}

function  safetyTitleAddNotice() {
    // 説明の画面（.safety-box）の最後に、このアドオンの説明を足す。言語は、それぞれの説明の lang に合わせる
    // Adds the explanation of this add-on at the end of the notice (.safety-box). The language follows the lang of each notice
    for (const  box of document.querySelectorAll(".safety-box")) {
        const  texts = safetyTitleNoticeTexts[box.getAttribute("lang")]  ||  safetyTitleNoticeTexts["en"];
        const  heading = document.createElement("p");
        heading.className = "safety-heading";
        heading.textContent = texts.heading;
        const  list = document.createElement("ul");
        list.className = "safety-list";
        for (const  item of texts.items) {
            const  line = document.createElement("li");
            line.textContent = item;
            list.append(line);
        }

        box.querySelector(".safety-footer").before(heading, list);
    }
}

const  safetyTitleNoticeTexts = {
    "ja": {
        "heading": "アドオン: タブの題名",
        "items": [
            "このファイルは、タブの題名のアドオンを使っています。アプリは、ブラウザーのタブの題名を変えられます。何を題名にするかは、アプリのコードで決まります",
            "題名は、閲覧履歴とブックマークに残ります。これらは、ブラウザーの同期（iPhone の Safari の iCloud など）で送られることがあります。また、拡張機能の中には、ページの中身を読む許可が無くても題名を読めるものがあります"
        ]
    },
    "en": {
        "heading": "Add-on: tab title",
        "items": [
            "This file uses the tab title add-on. The app can change the title of the browser tab. What is used as the title is decided by the app code",
            "The title remains in the browsing history and bookmarks, which may be sent by browser sync (such as iCloud for Safari on iPhone). Some extensions can also read the title even without permission to read the page content"
        ]
    }
};

safetyTitleMain();  // 上の定数を定義した後で呼ぶ / Called after the constants above are defined
</script>
<!-- """ + RULE + """
     Sandbako 3.0 アドオン: タブの題名（body の塊）ここまで
     Sandbako 3.0 add-on: tab title (body block) ends
     """ + RULE + """ -->"""

#endregion:

main()
