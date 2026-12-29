#!/usr/bin/env python3
# AI-generated code
# Sandbako 3.0 のアドオン「離れるときの確認」のマスターの I18N 版・英語版・日本語版を作る
# Builds the I18N, English, and Japanese editions of the master of the Sandbako 3.0 add-on "leave confirmation"
import sys

import comment_language

#region: Main

def main():
    output_folder = sys.argv[1]  # 書き出すフォルダー / Output folder

    for edition, suffix in (("i18n", ""), ("en", "_English"), ("ja", "_Japanese")):
        file_name = "Sandbako_addon_leave_confirmation" + suffix + ".html"
        page = MASTER_FILE.replace("@@BLOCK@@", BLOCK).replace("Sandbako_addon_leave_confirmation.html", file_name)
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
<!-- Sandbako 3.0 のアドオン「離れるときの確認」のマスター。この下の塊（「ここから」から「ここまで」まで）を、使うページの body の最後、
     安全性モジュール（コアモジュール）の body の塊の後にそのまま貼る。ほかのアドオンも使うときは、その塊と並べる（順は問わない）。
     塊の中には「このファイル固有」の部分は無いので、書き換えない。
     アドオンには、I18N 版、英語版（_English）、日本語版（_Japanese）がある。違いはコメントの言語だけ。テンプレートと同じ言語の版を使う。
     貼った後は、python3 safety_check.py __File__ --update-csp で CSP のハッシュ値を入れ、
     python3 safety_check.py __File__ --master __CoreMaster__ --addon-master Sandbako_addon_leave_confirmation.html で確かめる。
     The master of the Sandbako 3.0 add-on "leave confirmation". Paste the block below (from "begins" to "ends") as is at the end of body of the page that uses it,
     after the body block of the safety module (the core module). When also using other add-ons, place it next to their blocks (in any order).
     The block has no file-specific parts, so do not rewrite it.
     The add-on has an I18N edition, an English edition (_English), and a Japanese edition (_Japanese). Only the comment language differs. Use the edition of the same language as the template.
     After pasting, fill in the CSP hashes with python3 safety_check.py __File__ --update-csp,
     and check with python3 safety_check.py __File__ --master __CoreMaster__ --addon-master Sandbako_addon_leave_confirmation.html -->
@@BLOCK@@
"""

BLOCK = """<!-- """ + RULE + """
     Sandbako 3.0 アドオン: 離れるときの確認（body の塊）ここから
     Sandbako 3.0 add-on: leave confirmation (body block) begins
     【要る理由】アプリの iframe の sandbox に allow-modals が無いので、アプリの中の beforeunload では、ページを離れるときの確認が出ない。
     このアドオンは、アプリが「確認が要る」と知らせている間、親のページの beforeunload で確認を出す
     [Why it is needed] The sandbox of the app iframe has no allow-modals, so beforeunload inside the app does not show a confirmation when leaving the page.
     This add-on shows the confirmation with beforeunload of the parent page while the app says "confirmation needed"
     【開ける穴】アプリが、ページを離れるときにブラウザーの確認を出させられる。外へ値を出す経路は増えない。確認を出すかどうかはアプリが決めるが、
     アプリのチェック項目に行は要らない（書いたときは safety_check.py が表示する。例: 離れるときの確認: 値が (メモリー) か (メモリー) (変更) のときだけ）
     [Hole opened] The app can make the browser ask for confirmation when leaving the page. No route for sending values outside is added. The app decides whether to ask,
     but no line is required in the app check items (if written, safety_check.py shows it. Example: Confirmation on leaving: only when a value is (memory) or (memory) (changed))
     【仕組みで防ぐこと】 / [What the mechanism prevents]
     - アプリの iframe 以外からの知らせは受け付けない / Notifications from anything other than the app iframe are not accepted
     - 確認の文は、ブラウザーが決めた文だけ。アプリは文を指定できない / The confirmation text is the browser's own text only. The app cannot specify the text
     - 確認が要らない間は、beforeunload を登録しない（戻る・進むのときのページの保存 bfcache を妨げない）
       While confirmation is not needed, beforeunload is not registered (does not interfere with bfcache, the page cache for back and forward)
     【仕組みで防げないこと】 / [What the mechanism cannot prevent]
     - iPhone の Safari では、beforeunload が動かないので、確認は出ない（ドキュメント: Can I use と WebKit の Bug 219102）
       In Safari on iPhone, beforeunload does not work, so no confirmation is shown (documents: Can I use and WebKit Bug 219102)
     - 確認は、使う人がページを操作した後でないと出ない（ブラウザーの決まり） / The confirmation appears only after the user has interacted with the page (a browser rule)
     - 悪いアプリは、いつも確認を出させて、離れるのをうるさくできる。ブラウザーの確認で「離れる」を選べば、いつでも離れられる
       A bad app can always require confirmation and make leaving annoying. Choosing "Leave" in the browser's confirmation always works
     【アプリから使う方法】 / [How the app uses it]
     - 知らせる（__Needed__ は、確認が要るなら true、要らないなら false）:
       Notify (__Needed__ is true if confirmation is needed, false if not):
         parent.postMessage({ "safetyLeaveConfirmation": __Needed__ }, "*");
     - 値が変わったときだけ知らせればよい。同じ値を何度知らせてもよい / Notify only when it changes. Sending the same value repeatedly is fine
     - 表示の言語を切り替えるときも、ページを開き直すので、確認が出る / Switching the display language also reopens the page, so the confirmation appears
     - 自分自身を読み込む方式でも同じように使える / Works the same in the self-loading method
     class・id は safety-leave-confirmation で、関数は safetyLeaveConfirmation で始める
     Classes and ids start with safety-leave-confirmation, and functions start with safetyLeaveConfirmation
     """ + RULE + """ -->
<!-- Copyright (c) 2027 Takakiri
     MIT License. The full license text is in the head block of the Sandbako core module in the same file. -->
<script>
function  safetyLeaveConfirmationMain() {
    // 親のページで、アプリが確認が要ると知らせている間だけ、beforeunload で確認を出す。自分自身を読み込む方式の枠の中（アプリの側）では何もしない
    // In the parent page, shows a confirmation with beforeunload only while the app says confirmation is needed. Does nothing inside the frame of the self-loading method (the app side)
    if (window !== window.top) {
        return;
    }
    let  needed = false;
    window.addEventListener("message", (event) => {
        const  frame = document.querySelector(".safety-app-frame");
        if (frame === null  ||  event.source !== frame.contentWindow  ||  event.data === null  ||  typeof event.data !== "object"  ||  typeof event.data.safetyLeaveConfirmation !== "boolean") {
            return;
        }
        if (event.data.safetyLeaveConfirmation === needed) {
            return;
        }
        needed = event.data.safetyLeaveConfirmation;

        if (needed) {
            window.addEventListener("beforeunload", safetyLeaveConfirmationAsk);
        } else {
            window.removeEventListener("beforeunload", safetyLeaveConfirmationAsk);
        }
    });
    safetyLeaveConfirmationAddNotice();
}

function  safetyLeaveConfirmationAsk(
    // beforeunload で、ブラウザーに確認を出させる / Makes the browser ask for confirmation in beforeunload
    event,  // beforeunload のイベント / The beforeunload event
)
{
    event.preventDefault();
    event.returnValue = "";  // preventDefault() で確認が出ないブラウザーのため / For browsers that do not ask with preventDefault() alone
}

function  safetyLeaveConfirmationAddNotice() {
    // 説明の画面（.safety-box）の最後に、このアドオンの説明を足す。言語は、それぞれの説明の lang に合わせる
    // Adds the explanation of this add-on at the end of the notice (.safety-box). The language follows the lang of each notice
    for (const  box of document.querySelectorAll(".safety-box")) {
        const  texts = safetyLeaveConfirmationNoticeTexts[box.getAttribute("lang")]  ||  safetyLeaveConfirmationNoticeTexts["en"];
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

const  safetyLeaveConfirmationNoticeTexts = {
    "ja": {
        "heading": "アドオン: 離れるときの確認",
        "items": [
            "このファイルは、離れるときの確認のアドオンを使っています。アプリが確認が要ると知らせている間は、ページを閉じたり、ほかのページへ移ったり、表示の言語を切り替えたりするときに、ブラウザーが確認を出します",
            "iPhone の Safari では、確認は出ません。ブラウザーが、この確認の仕組み（beforeunload）に対応していないためです",
            "外へ値を出す経路は増えません"
        ]
    },
    "en": {
        "heading": "Add-on: leave confirmation",
        "items": [
            "This file uses the leave confirmation add-on. While the app says confirmation is needed, the browser asks for confirmation when you close the page, move to another page, or switch the display language",
            "Safari on iPhone does not ask, because the browser does not support this confirmation mechanism (beforeunload)",
            "No route for sending values outside is added"
        ]
    }
};

safetyLeaveConfirmationMain();  // 上の定数を定義した後で呼ぶ / Called after the constants above are defined
</script>
<!-- """ + RULE + """
     Sandbako 3.0 アドオン: 離れるときの確認（body の塊）ここまで
     Sandbako 3.0 add-on: leave confirmation (body block) ends
     """ + RULE + """ -->"""

#endregion:

main()
