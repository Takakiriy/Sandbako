#!/usr/bin/env python3
# AI-generated code
# Sandbako 3.0 のアドオン「保存」のマスターの I18N 版・英語版・日本語版を作る
# Builds the I18N, English, and Japanese editions of the master of the Sandbako 3.0 add-on "save"
import sys

import comment_language

#region: Main

def main():
    output_folder = sys.argv[1]  # 書き出すフォルダー / Output folder

    for edition, suffix in (("i18n", ""), ("en", "_English"), ("ja", "_Japanese")):
        file_name = "Sandbako_addon_save" + suffix + ".html"
        page = MASTER_FILE.replace("@@BLOCK@@", BLOCK).replace("Sandbako_addon_save.html", file_name)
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
<!-- Sandbako 3.0 のアドオン「保存」のマスター。この下の塊（「ここから」から「ここまで」まで）を、使うページの body の最後、
     安全性モジュール（コアモジュール）の body の塊の後にそのまま貼る。塊の中には「このファイル固有」の部分は無いので、書き換えない。
     アドオンには、I18N 版、英語版（_English）、日本語版（_Japanese）がある。違いはコメントの言語だけ。テンプレートと同じ言語の版を使う。
     貼った後は、python3 safety_check.py __File__ --update-csp で CSP のハッシュ値を入れ、
     python3 safety_check.py __File__ --master __CoreMaster__ --addon-master Sandbako_addon_save.html で確かめる。
     The master of the Sandbako 3.0 add-on "save". Paste the block below (from "begins" to "ends") as is at the end of body of the page that uses it,
     after the body block of the safety module (the core module). The block has no file-specific parts, so do not rewrite it.
     The add-on has an I18N edition, an English edition (_English), and a Japanese edition (_Japanese). Only the comment language differs. Use the edition of the same language as the template.
     After pasting, fill in the CSP hashes with python3 safety_check.py __File__ --update-csp,
     and check with python3 safety_check.py __File__ --master __CoreMaster__ --addon-master Sandbako_addon_save.html -->
@@BLOCK@@
"""

BLOCK = """<!-- """ + RULE + """
     Sandbako 3.0 アドオン: 保存（body の塊）ここから
     Sandbako 3.0 add-on: save (body block) begins
     【開ける穴】コアモジュールはダウンロードを止める。このアドオンは、アプリが渡したファイルを、親のページが端末に保存する。
     使う人がページを操作した（アプリのボタンを押したなど）直後の依頼なら、すぐに保存する。そうでない依頼は、上端の帯に出し、使う人が帯の「保存」を押したときだけ保存する。保存されるファイルの中身はアプリが決めるので、アプリのチェック項目に「保存:」の行を書き、何を保存するか、何を混ぜないかを示す。
     [Hole opened] The core module blocks downloads. With this add-on, the parent page saves a file passed by the app to the device.
     A request right after the user operates the page (such as pressing a button in the app) is saved at once. Other requests are shown in the top bar and saved only when the user presses "Save" there. The app decides the content of the saved file, so write a "Save:" line in the app check items,
     stating what is saved and what must not be mixed in.
     【仕組みで防ぐこと】 / [What the mechanism prevents]
     - アプリの iframe 以外からの依頼は受け付けない / Requests from anything other than the app iframe are not accepted
     - 使う人が操作していないのに保存することはしない（navigator.userActivation.isActive で確かめる。対応していないブラウザーでは、いつも帯の「保存」を待つ）
       Nothing is saved without a user operation (checked with navigator.userActivation.isActive. Browsers without it always wait for "Save" in the top bar)
     - すぐに保存した後の 1秒間に届いた依頼は、帯の「保存」を待つ（1回の操作で、一度に多くのファイルを保存させるのを防ぐ）
       Requests arriving within 1 second after an immediate save wait for "Save" in the top bar (prevents saving many files at once from one operation)
     - ファイル名から、目に見えない制御文字・書式文字（U+202E など）を取り除き、/ \\ : * ? " < > | を _ に置き換え、100文字までにする（拡張子の偽装を防ぐ）
       Invisible control and format characters (such as U+202E) are removed from the file name, / \\ : * ? " < > | are replaced with _, and it is cut to 100 characters (prevents disguised extensions)
     - 256 MB を超えるファイルは受け付けない / Files larger than 256 MB are not accepted
     - 帯の「保存」で保存するのは、最後に受け取った 1つだけ。受け取ったら表示を差し替え、「保存」を 1秒押せなくする（押す直前のすり替えを防ぐ）
       "Save" in the top bar saves only the last received file. On receiving one, the display is replaced and "Save" is disabled for 1 second (prevents a swap just before pressing)
     - 保存するファイルの種類（MIME タイプ）は、アプリが付けた種類を捨てて application/octet-stream にする（ブラウザーがファイルをその場で開かず、保存するようにする）
       The file type (MIME type) set by the app is discarded and replaced with application/octet-stream (so the browser saves the file instead of opening it in place)
     【仕組みで防げないこと】 / [What the mechanism cannot prevent]
     - 使う人が何のために操作したかは分からない。悪いアプリは、保存と関係のないボタンが押されたときにも保存できる。保存したことは、ブラウザーのダウンロードの表示で分かる
       The purpose of the operation is unknown. A bad app can also save when a button unrelated to saving is pressed. The browser's download display shows that a file was saved
     - 保存したファイルを使う人が開くと、Sandbako の外で動く（.html や .svg ならブラウザーで、スクリプトも含めて動く）。拡張子は 100文字に切るときも残すので、
       アプリのチェック項目の「保存:」の行に、保存するファイルの拡張子を書く
       When the user opens a saved file, it runs outside Sandbako (an .html or .svg file runs in the browser, scripts included). The extension is kept even when cutting to 100 characters,
       so write the extension of saved files in the "Save:" line of the app check items
     【アプリから使う方法】 / [How the app uses it]
     parent.postMessage({ "safetySave": { "blob": __Blob__, "name": __FileName__ } }, "*");
     - ボタンなどのクリックを受けた処理の中で頼むと、すぐに保存される。クリックから時間がたつと（Chrome では約 5秒）、帯の「保存」を待つ形になるので、
       時間のかかる処理（暗号化など）は先に済ませておき、保存のボタンのクリックで頼む
       A request made while handling a click on a button etc. is saved at once. When time has passed since the click (about 5 seconds in Chrome), it waits for "Save" in the top bar,
       so finish long processing (such as encryption) first, and make the request on the click of a save button
     - 帯の「保存」を待つときは、帯に、ファイル名とサイズと「保存」のボタンが出る。置く場所は帯の左端（「このファイルの安全性」の左。狭い画面では下の行）で、「制限環境推奨」は右上の端に残る
       When waiting for "Save" in the top bar, the file name, size, and a "Save" button appear there. They are placed at the left end of the bar (left of "Safety of this file"; the lower row on narrow screens),
       and "Restricted setup recommended" stays at the top right corner
     - アプリのチェック項目（head の塊の「このファイル固有: アプリのチェック項目」）に書く行の例。「保存:」（英語では「Save:」）の行が無いと safety_check.py が NG にする
       Example lines for the app check items ("File-specific: app check items" in the head block). safety_check.py reports NG if the "Save:" line is missing
         保存: 暗号化した結果の Base64 だけ（拡張子 .txt）。平文と鍵は混ぜない
           Save: Only the Base64 of the encrypted result (extension .txt). Plaintext and keys are not mixed in
     - 自分自身を読み込む方式でも同じように使える / Works the same in the self-loading method
     class・id は safety-save で、関数は safetySave で始める / Classes and ids start with safety-save, and functions start with safetySave
     """ + RULE + """ -->
<!-- Copyright (c) 2027 Takakiri
     MIT License. The full license text is in the head block of the Sandbako core module in the same file. -->
<style>
    /* 帯の中の保存の欄。ファイルを受け取るまでは隠す / The save area in the top bar. Hidden until a file is received */
    .safety-save {
        display: none;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.2em 0.6em;
        padding: 0 0.5em;
        border-radius: 4px;
        color: var(--safety-resolved-text);
        background: var(--safety-resolved-page-background);
    }
    .safety-save.safety-save-visible {
        display: inline-flex;
    }
    .safety-save-name {
        overflow-wrap: anywhere;
        font-weight: bold;
    }
    .safety-save-button {
        padding: 0.15em 0.9em;
        border: 1px solid var(--safety-resolved-border);
        border-radius: 4px;
        background: var(--safety-resolved-button-background, var(--safety-resolved-box-background));
        color: var(--safety-resolved-text);
        font: inherit;
        cursor: pointer;
    }
    .safety-save-button:disabled {
        opacity: 0.5;
        cursor: default;
    }
</style>
<script>
function  safetySaveMain() {
    // 親のページで、アプリからの保存の依頼を受け付ける。使う人が操作した直後ならすぐに保存し、そうでなければ帯の「保存」を押したときに保存する。自分自身を読み込む方式の枠の中（アプリの側）では何もしない
    // In the parent page, accepts save requests from the app. Saves at once right after a user operation, otherwise when "Save" in the top bar is pressed. Does nothing inside the frame of the self-loading method (the app side)
    if (window !== window.top) {
        return;
    }
    const  language = document.documentElement.dataset.safetyNoticeLanguage  ||  document.documentElement.lang;
    const  bar = safetySaveCreateBar(language);
    let  pending = null;
    let  enableTimer = 0;
    let  lastImmediateSave = -Infinity;
    window.addEventListener("message", (event) => {
        const  frame = document.querySelector(".safety-app-frame");
        if (frame === null  ||  event.source !== frame.contentWindow) {
            return;
        }
        const  request = safetySaveParseRequest(event.data);
        if (request === null) {
            return;
        }
        clearTimeout(enableTimer);
        if (request.blob.size > safetySaveMaximumBytes) {
            pending = null;
            safetySaveShowTooLarge(bar, language, request.blob.size);
            return;
        }

        pending = { "blob": request.blob, "name": safetySaveSanitizeFileName(request.name) };
        if (safetySaveIsUserOperating()  &&  performance.now() - lastImmediateSave > 1000) {
            lastImmediateSave = performance.now();
            safetySaveDownload(pending);
            pending = null;
            bar.area.classList.remove("safety-save-visible");
            return;
        }
        safetySaveShowPending(bar, language, pending);
        bar.button.disabled = true;
        enableTimer = setTimeout(() => { bar.button.disabled = false; }, 1000);
    });
    bar.button.addEventListener("click", () => {
        if (pending === null) {
            return;
        }

        safetySaveDownload(pending);
        pending = null;
        bar.area.classList.remove("safety-save-visible");
    });
    safetySaveAddNotice();
}

function  safetySaveIsUserOperating() {
    // 使う人が、たった今ページを操作した（クリックやキー入力をした）か。アプリの iframe の中での操作も、ブラウザーが親のページの操作として数える
    // Whether the user has just operated the page (click or key input). The browser also counts operations inside the app iframe as operations on the parent page
    return  navigator.userActivation !== undefined  &&  navigator.userActivation.isActive;
}

function  safetySaveCreateBar(
    // 上端の帯（.safety-link-line）に、保存の欄（ファイル名、サイズ、「保存」のボタン）を足す
    // Adds the save area (file name, size, and "Save" button) to the top bar (.safety-link-line)
    language,  // 表示の言語の記号 / The display language code
)  // { area, label, name, size, button }
{
    const  area = document.createElement("span");
    area.className = "safety-save";
    const  label = document.createElement("span");
    const  name = document.createElement("span");
    name.className = "safety-save-name";
    const  size = document.createElement("span");
    const  button = document.createElement("button");
    button.type = "button";
    button.className = "safety-save-button";
    button.textContent = (language === "ja") ? "保存" : "Save";
    area.append(label, name, size, button);

    document.querySelector(".safety-link-line").prepend(area);  // 帯の最初に置く。帯は wrap-reverse なので、最後の「制限環境推奨」が右上の端に残る
                                                                // Placed first in the bar. The bar uses wrap-reverse, so the last item "Restricted setup recommended" stays at the top right corner
    return  { "area": area, "label": label, "name": name, "size": size, "button": button };
}

function  safetySaveParseRequest(
    // postMessage で届いたデータから、保存の依頼（Blob とファイル名）を取り出す。形が違えば null
    // Takes the save request (Blob and file name) from data received by postMessage. null if the shape differs
    data,  // event.data
)  // { blob, name } か null / { blob, name } or null
{
    if (data === null  ||  typeof data !== "object") {
        return  null;
    }
    const  request = data.safetySave;
    if (request === null  ||  typeof request !== "object") {
        return  null;
    }
    if (! (request.blob instanceof Blob)  ||  typeof request.name !== "string") {
        return  null;
    }
    return  { "blob": request.blob, "name": request.name };
}

function  safetySaveSanitizeFileName(
    // 保存するファイル名から、表示と拡張子を偽る文字と、パスやファイル システムで使えない文字を取り除き、100文字までにする。空になったら download
    // Removes characters that disguise the display or extension, and characters not allowed in paths or file systems, and cuts to 100 characters. "download" if empty
    rawName,  // アプリが渡したファイル名 / The file name passed by the app
)  // 保存に使うファイル名 / The file name used for saving
{
    let  name = rawName.normalize("NFC");
    name = name.replace(/[\\u0000-\\u001F\\u007F-\\u009F\\u00AD\\u061C\\u180E\\u200B-\\u200F\\u202A-\\u202E\\u2060-\\u2069\\uFEFF]/g, "");
    name = name.replace(/[\\/\\\\:*?"<>|]/g, "_");
    name = name.replace(/^[.\\s]+/, "").replace(/[.\\s]+$/, "");
    if (name.length > 100) {
        const  dot = name.lastIndexOf(".");
        let  extension = "";
        if (dot > 0  &&  name.length - dot <= 11) {
            extension = name.slice(dot);
        }
        name = name.slice(0, 100 - extension.length) + extension;
    }
    if (name === "") {
        name = "download";
    }
    return  name;
}

function  safetySaveShowPending(
    // 帯に、保存するファイルの名前とサイズを出す / Shows the name and size of the file to save in the top bar
    bar,       // safetySaveCreateBar の戻り値 / The return value of safetySaveCreateBar
    language,  // 表示の言語の記号 / The display language code
    pending,   // { blob, name }
)
{
    bar.label.textContent = (language === "ja") ? "保存するファイル:" : "File to save:";
    bar.name.textContent = pending.name;
    bar.size.textContent = "(" + safetySaveFormatBytes(pending.blob.size) + ")";
    bar.button.hidden = false;

    bar.area.classList.add("safety-save-visible");
}

function  safetySaveShowTooLarge(
    // 帯に、ファイルが大きすぎて受け付けなかったことを出す / Shows in the top bar that the file was too large and not accepted
    bar,       // safetySaveCreateBar の戻り値 / The return value of safetySaveCreateBar
    language,  // 表示の言語の記号 / The display language code
    bytes,     // 受け取ったファイルの大きさ / The size of the received file
)
{
    bar.label.textContent = (language === "ja") ? "大きすぎるため保存できません:" : "Too large to save:";
    bar.name.textContent = "";
    bar.size.textContent = safetySaveFormatBytes(bytes);
    bar.button.hidden = true;

    bar.area.classList.add("safety-save-visible");
}

function  safetySaveDownload(
    // 受け取った Blob を、a 要素の download で保存する / Saves the received Blob with the download attribute of an a element
    pending,  // { blob, name }
)
{
    const  url = URL.createObjectURL(new Blob([ pending.blob ], { "type": "application/octet-stream" }));
    const  link = document.createElement("a");
    link.href = url;
    link.download = pending.name;
    link.hidden = true;
    document.body.append(link);

    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
}

function  safetySaveAddNotice() {
    // 説明の画面（.safety-box）の最後に、このアドオンの説明を足す。言語は、それぞれの説明の lang に合わせる
    // Adds the explanation of this add-on at the end of the notice (.safety-box). The language follows the lang of each notice
    for (const  box of document.querySelectorAll(".safety-box")) {
        const  texts = safetySaveNoticeTexts[box.getAttribute("lang")]  ||  safetySaveNoticeTexts["en"];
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

function  safetySaveFormatBytes(
    // バイト数を、読みやすい単位の文字列にする / Turns a byte count into a readable string with units
    bytes,  // バイト数 / Byte count
)  // 例: "12.3 KB" / e.g. "12.3 KB"
{
    const  units = [ "B", "KB", "MB", "GB" ];
    let  value = bytes;
    let  index = 0;
    while (value >= 1024  &&  index < units.length - 1) {
        value /= 1024;
        index += 1;
    }
    return  ((index === 0) ? String(value) : value.toFixed(1)) + " " + units[index];
}

const  safetySaveMaximumBytes = 256 * 1024 * 1024;  // 受け付けるファイルの大きさの上限 / The largest file size accepted
const  safetySaveNoticeTexts = {
    "ja": {
        "heading": "アドオン: 保存",
        "items": [
            "このファイルは、保存のアドオンを使っています。アプリのボタンを押すなどの操作をした直後に、アプリが渡したファイルを端末に保存します（「ダウンロード」を止める保証の例外です）。保存したことは、ブラウザーのダウンロードの表示で分かります",
            "操作から時間がたったときや、続けて保存しようとしたときは、すぐには保存せず、上端の帯にファイル名とサイズを出します。帯の「保存」を押したときだけ保存します",
            "ファイルの中身に何が入るかは、アプリのコードで決まります",
            "本物の保存の欄は、上端の帯の「このファイルの安全性」の左（狭い画面では下）にだけ出ます。アプリの画面の中にある似た表示は、アプリが描いたものです",
            "保存したファイルを開くと、Sandbako の外で動きます。ファイル名の拡張子が、アプリの説明（.txt など）のとおりかを確かめてから開いてください。.html や .svg のファイルは、開くとスクリプトが動くことがあります",
            "平文や秘密の値を保存するときは、保存先が iCloud などで同期されていないことを確かめてください。同期されていると、ネットワークにつないだときに送られます。iPhone では、設定 > アプリ > Safari > ダウンロード で「このiPhone内」を選びます"
        ]
    },
    "en": {
        "heading": "Add-on: save",
        "items": [
            "This file uses the save add-on. Right after an operation such as pressing a button in the app, the file passed by the app is saved to the device (an exception to the guarantee that blocks downloads). The browser's download display shows that a file was saved",
            "When time has passed since the operation, or when the app tries to save repeatedly, the file is not saved at once; the top bar shows the file name and size, and it is saved only when you press \\"Save\\" there",
            "What goes into the file is decided by the app code",
            "The real save area appears only to the left of \\"Safety of this file\\" in the top bar (below it on narrow screens). Similar displays inside the app screen are drawn by the app",
            "A saved file runs outside Sandbako when you open it. Before opening it, check that the file name extension matches what the app describes (such as .txt). .html and .svg files may run scripts when opened",
            "When saving plaintext or secret values, make sure the save location is not synced to iCloud or similar. If it is synced, the file is sent when the device goes online. On iPhone, choose \\"On My iPhone\\" in Settings > Apps > Safari > Downloads"
        ]
    }
};

safetySaveMain();  // 上の定数を定義した後で呼ぶ / Called after the constants above are defined
</script>
<!-- """ + RULE + """
     Sandbako 3.0 アドオン: 保存（body の塊）ここまで
     Sandbako 3.0 add-on: save (body block) ends
     """ + RULE + """ -->"""

#endregion:

main()
