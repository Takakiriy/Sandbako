#!/usr/bin/env python3
# AI-generated code
# Sandbako 3.0 のアドオン「アドレス」のマスターの I18N 版・英語版・日本語版を作る
# Builds the I18N, English, and Japanese editions of the master of the Sandbako 3.0 add-on "address"
import sys

import comment_language

#region: Main

def main():
    output_folder = sys.argv[1]  # 書き出すフォルダー / Output folder

    for edition, suffix in (("i18n", ""), ("en", "_English"), ("ja", "_Japanese")):
        file_name = "Sandbako_addon_address" + suffix + ".html"
        page = MASTER_FILE.replace("@@BLOCK@@", BLOCK).replace("Sandbako_addon_address.html", file_name)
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
<!-- Sandbako 3.0 のアドオン「アドレス」のマスター。この下の塊（「ここから」から「ここまで」まで）を、使うページの body の最後、
     安全性モジュール（コアモジュール）の body の塊の後にそのまま貼る。ほかのアドオンも使うときは、その塊と並べる（順は問わない）。
     塊の中には「このファイル固有」の部分は無いので、書き換えない。
     アドオンには、I18N 版、英語版（_English）、日本語版（_Japanese）がある。違いはコメントの言語だけ。テンプレートと同じ言語の版を使う。
     貼った後は、python3 safety_check.py __File__ --update-csp で CSP のハッシュ値を入れ、
     python3 safety_check.py __File__ --master __CoreMaster__ --addon-master Sandbako_addon_address.html で確かめる。
     The master of the Sandbako 3.0 add-on "address". Paste the block below (from "begins" to "ends") as is at the end of body of the page that uses it,
     after the body block of the safety module (the core module). When also using other add-ons, place it next to their blocks (in any order).
     The block has no file-specific parts, so do not rewrite it.
     The add-on has an I18N edition, an English edition (_English), and a Japanese edition (_Japanese). Only the comment language differs. Use the edition of the same language as the template.
     After pasting, fill in the CSP hashes with python3 safety_check.py __File__ --update-csp,
     and check with python3 safety_check.py __File__ --master __CoreMaster__ --addon-master Sandbako_addon_address.html -->
@@BLOCK@@
"""

BLOCK = """<!-- """ + RULE + """
     Sandbako 3.0 アドオン: アドレス（body の塊）ここから
     Sandbako 3.0 add-on: address (body block) begins
     【開ける穴】コアモジュールは、アドレスや閲覧履歴への書き込みを止め、アプリからはアドレスも読めない。このアドオンは、親のページのアドレスの
     # の後ろ（フラグメント）を、アプリが読み書きできるようにする。書いた値は、閲覧履歴とブックマークに残り、ブラウザーの同期（iPhone の Safari の iCloud など）で
     送られることがある。何を書くかはアプリが決めるので、アプリのチェック項目に「アドレス:」の行を書き、何を書くか、何を書かないかを示す
     [Hole opened] The core module blocks writing to the address and browsing history, and the app cannot read the address either. With this add-on,
     the app can read and write the part after # (the fragment) of the parent page's address. Written values remain in the browsing history and bookmarks,
     and may be sent by browser sync (such as iCloud for Safari on iPhone). The app decides what is written, so write an "Address:" line in the app check items,
     stating what is written and what is not
     【仕組みで防ぐこと】 / [What the mechanism prevents]
     - アプリの iframe 以外からの依頼は受け付けず、値はアプリの iframe にだけ返す / Requests from anything other than the app iframe are not accepted, and values are returned only to the app iframe
     - 書き込みは history.replaceState() で、# の後ろだけを置き換える。ほかのページへの移動と、閲覧履歴の項目を増やすことはしない
       Writing replaces only the part after # with history.replaceState(). It does not move to other pages or add browsing history entries
     - # の後ろが 2000文字（URL の形にした後）を超える値と、safety で始まる値（コアモジュールの #safety と #safety-closed と重なる）は書かない
       Values over 2000 characters after # (in URL form) and values starting with "safety" (overlapping the core module's #safety and #safety-closed) are not written
     - 安全性の説明を開いている間（# の後ろが safety で始まる間）に書かれた値は、説明を閉じた後で書く
       Values written while the safety notice is open (while the part after # starts with "safety") are written after the notice closes
     【仕組みで防げないこと】 / [What the mechanism cannot prevent]
     - 書いた値が、閲覧履歴、ブックマーク、URL を人に送ったときの相手に渡ること。秘密の値は書かないことを、アプリのチェック項目の「アドレス:」の行に書く
       Written values reach the browsing history, bookmarks, and whoever the URL is sent to. State in the "Address:" line of the app check items that secret values are not written
     - 人から受け取った URL で開くと、その URL の # の後ろの値がアプリに渡る。アプリは、読んだ値を、入力欄に打たれた値と同じく信用しない
       Opening a URL received from someone passes the value after # in that URL to the app. The app should not trust the read value, just like a value typed into an input field
     【アプリから使う方法】 / [How the app uses it]
     - 読む:
       Read:
         parent.postMessage({ "safetyAddressRead": true }, "*");
     - 書く（空文字列なら # の後ろを消す）:
       Write (an empty string removes the part after #):
         parent.postMessage({ "safetyAddressWrite": __Text__ }, "*");
     - 返事: 読む依頼と書く依頼のたびに、親のページが、アドレスにある今の値を返す（書けなかったときは前の値のまま）。使う人がアドレスの # の後ろを
       書き換えたり、戻るボタンで戻ったりしたときも返す
       Reply: after each read and write request, the parent page returns the current value in the address (the previous value if it could not be written).
       It also returns it when the user edits the part after # in the address or goes back with the back button
         window.addEventListener("message", (event) => {
             if (event.source === parent  &&  event.data !== null  &&  typeof event.data === "object"  &&  typeof event.data.safetyAddress === "string") {
                 __UseValue__(event.data.safetyAddress);
             }
         });
     - 値の形は自由な文字列。親のページが URL の形に変えて書き、元の文字列に戻して返す。ブックマークで読みやすいように、length=16&symbols=1 のような形が使える
       The value is any string. The parent page converts it to URL form when writing and returns it as the original string. A form such as length=16&symbols=1 is readable in bookmarks
     - 表示の言語を切り替えると、ページを開き直すので、# の後ろの値は消える / Switching the display language reopens the page, so the value after # is lost
     - 自分自身を読み込む方式でも同じように使える / Works the same in the self-loading method
     - アプリのチェック項目（head の塊の「このファイル固有: アプリのチェック項目」）に書く行の例。「アドレス:」（英語では「Address:」）の行が無いと safety_check.py が NG にする
       Example lines for the app check items ("File-specific: app check items" in the head block). safety_check.py reports NG if the "Address:" line is missing
         アドレス: パスワードの長さと、使う文字の種類だけ。生成したパスワードは書かない
           Address: Only the password length and the kinds of characters used. The generated password is not written
     class・id は safety-address で、関数は safetyAddress で始める / Classes and ids start with safety-address, and functions start with safetyAddress
     """ + RULE + """ -->
<!-- Copyright (c) 2027 Takakiri
     MIT License. The full license text is in the head block of the Sandbako core module in the same file. -->
<script>
function  safetyAddressMain() {
    // 親のページで、アプリからアドレスの # の後ろの読み書きの依頼を受け付ける。自分自身を読み込む方式の枠の中（アプリの側）では何もしない
    // In the parent page, accepts requests from the app to read and write the part after # of the address. Does nothing inside the frame of the self-loading method (the app side)
    if (window !== window.top) {
        return;
    }
    let  currentValue = safetyAddressReadHash(location.hash);
    if (currentValue === null) {
        currentValue = "";
    }
    let  writeAfterNotice = false;
    window.addEventListener("message", (event) => {
        const  frame = document.querySelector(".safety-app-frame");
        if (frame === null  ||  event.source !== frame.contentWindow  ||  event.data === null  ||  typeof event.data !== "object") {
            return;
        }
        if (typeof event.data.safetyAddressWrite === "string") {
            const  hash = safetyAddressMakeHash(event.data.safetyAddressWrite);
            if (hash !== null) {
                if (safetyAddressReadHash(location.hash) === null  &&  location.hash !== "") {
                    currentValue = event.data.safetyAddressWrite;
                    writeAfterNotice = true;
                } else if (safetyAddressWriteHash(hash)) {
                    currentValue = event.data.safetyAddressWrite;
                }
            }
        } else if (event.data.safetyAddressRead !== true) {
            return;
        }

        frame.contentWindow.postMessage({ "safetyAddress": currentValue }, "*");
    });
    window.addEventListener("hashchange", () => {
        // コアモジュールの hashchange の処理（説明を閉じた後で、開く前の # の後ろに書き戻す）の後に動く
        // Runs after the core module's hashchange handling (which writes back the part after # from before opening, after the notice closes)
        const  value = safetyAddressReadHash(location.hash);
        if (value === null) {
            return;
        }
        if (writeAfterNotice) {
            writeAfterNotice = false;
            safetyAddressWriteHash(safetyAddressMakeHash(currentValue));
            return;
        }
        if (value === currentValue) {
            return;
        }
        currentValue = value;
        const  frame = document.querySelector(".safety-app-frame");
        if (frame === null) {
            return;
        }

        frame.contentWindow.postMessage({ "safetyAddress": currentValue }, "*");
    });
    safetyAddressAddNotice();
}

function  safetyAddressReadHash(
    // アドレスの # の後ろを、アプリに返す文字列に戻す。コアモジュールの #safety と #safety-closed のときは null
    // Turns the part after # of the address back into the string returned to the app. null for the core module's #safety and #safety-closed
    hash,  // location.hash（# を含む） / location.hash (including #)
)  // アプリに返す文字列か null / The string returned to the app, or null
{
    const  encoded = hash.replace(/^#/, "");
    if (encoded.startsWith("safety")) {
        return  null;
    }
    try {
        return  decodeURIComponent(encoded);
    } catch (error) {
        return  encoded;
    }
}

function  safetyAddressMakeHash(
    // アプリが渡した文字列を、アドレスの # の後ろに書く形にする。書かない値（長すぎる、safety で始まる）なら null
    // Turns the string passed by the app into the form written after # of the address. null for values that are not written (too long, starting with "safety")
    value,  // アプリが渡した文字列 / The string passed by the app
)  // "#" から始まる文字列（空文字列なら ""）か null / A string starting with "#" ("" for an empty string), or null
{
    const  encoded = encodeURI(value).replace(/#/g, "%23");
    if (encoded.length > safetyAddressMaximumLength  ||  encoded.startsWith("safety")) {
        return  null;
    }
    return  (encoded === "") ? "" : "#" + encoded;
}

function  safetyAddressWriteHash(
    // アドレスの # の後ろだけを、history.replaceState() で置き換える。ブラウザーが回数の制限などで止めたときは false
    // Replaces only the part after # of the address with history.replaceState(). false when the browser stops it, such as by a rate limit
    hash,  // safetyAddressMakeHash の戻り値 / The return value of safetyAddressMakeHash
)  // 書けたら true / true if written
{
    try {

        history.replaceState(history.state, "", location.pathname + location.search + hash);
        return  true;
    } catch (error) {
        return  false;
    }
}

function  safetyAddressAddNotice() {
    // 説明の画面（.safety-box）の最後に、このアドオンの説明を足す。言語は、それぞれの説明の lang に合わせる
    // Adds the explanation of this add-on at the end of the notice (.safety-box). The language follows the lang of each notice
    for (const  box of document.querySelectorAll(".safety-box")) {
        const  texts = safetyAddressNoticeTexts[box.getAttribute("lang")]  ||  safetyAddressNoticeTexts["en"];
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

const  safetyAddressMaximumLength = 2000;  // # の後ろの長さ（URL の形にした後）の上限 / The longest part after # (in URL form)
const  safetyAddressNoticeTexts = {
    "ja": {
        "heading": "アドオン: アドレス",
        "items": [
            "このファイルは、アドレスのアドオンを使っています。アプリは、アドレスの # の後ろを読み書きできます（「アドレスや閲覧履歴への書き込み」を止める保証の例外です）",
            "アドレスに書かれた値は、閲覧履歴とブックマークに残ります。閲覧履歴は、ブラウザーの同期（iPhone の Safari の iCloud など）で送られることがあります。何を書くかは、アプリのコードで決まります",
            "人から受け取った URL で開くと、その URL の # の後ろの値がアプリに渡ります",
            "表示の言語を切り替えると、# の後ろの値は消えます"
        ]
    },
    "en": {
        "heading": "Add-on: address",
        "items": [
            "This file uses the address add-on. The app can read and write the part after # of the address (an exception to the guarantee that blocks writing to the address and browsing history)",
            "Values written to the address remain in the browsing history and bookmarks. The browsing history may be sent by browser sync (such as iCloud for Safari on iPhone). What is written is decided by the app code",
            "Opening a URL received from someone passes the value after # in that URL to the app",
            "Switching the display language removes the value after #"
        ]
    }
};

safetyAddressMain();  // 上の定数を定義した後で呼ぶ / Called after the constants above are defined
</script>
<!-- """ + RULE + """
     Sandbako 3.0 アドオン: アドレス（body の塊）ここまで
     Sandbako 3.0 add-on: address (body block) ends
     """ + RULE + """ -->"""

#endregion:

main()
