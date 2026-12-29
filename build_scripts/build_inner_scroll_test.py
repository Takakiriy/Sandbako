#!/usr/bin/env python3
# AI-generated code
# iframe の中でスクロールし、上端の帯がアプリに重なる形を試すページ（Inner_scroll_test_app.html）を、日本語版のテンプレートから作る
# Builds a page (Inner_scroll_test_app.html) for testing scrolling inside the iframe with the top bar over the app, from the Japanese template
import re
import sys

import comment_language

#region: Main

def main():
    folder = sys.argv[1]  # 日本語版のテンプレートがあり、試験のページを書き出すフォルダー / Folder with the Japanese template, where the test page is written
    page = read_text(folder + "/Sandbako_safety_template_Japanese.html")

    page = re.sub(r'(<template id="safety-app">).*?(</template>)', lambda m: m.group(1) + "\n" + APP + "\n" + m.group(2), page, count=1, flags=re.S)
    page = page.replace("<title>__PageTitle__</title>", "<title>iframe の中のスクロールの試験</title>")
    page = comment_language.select(page, "ja")  # 日本語版なので、アプリのコメントも日本語のみにする / A Japanese edition, so the app comments are Japanese only too
    write_text(folder + "/Inner_scroll_test_app.html", page)

#endregion:

#region: Text

def replace_once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError("not found once: " + old[:60])
    return text.replace(old, new)


def read_text(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)

#endregion:

#region: Contents

APP = """<style>
    :root {
        color-scheme: light dark;
    }
    body {
        margin: 0;
        font-family: Arial, "BIZ UDGothic", sans-serif;
        line-height: 1.7;
    }
    .toolbar {
        position: fixed;
        top: 0;
        left: 0;
        box-sizing: border-box;
        max-width: 100%;
        z-index: 2;
        padding: 0.3em 16px;
        background: light-dark(#e8f0ff, #1d2a40);
        border-bottom: 1px solid light-dark(#7a9cd6, #4a6ea8);
        font-size: 0.9em;
    }
    .bottom-bar {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        z-index: 2;
        padding: 0.3em 16px;
        background: light-dark(#e8f0ff, #1d2a40);
        border-top: 1px solid light-dark(#7a9cd6, #4a6ea8);
    }
    .content {
        box-sizing: border-box;
        max-width: 40em;
        margin: 0 auto;
        padding: calc(var(--safety-bar-height, 0px) + 4em) 16px 5em;
    }
    .content h2 {
        position: sticky;
        top: calc(var(--toolbar-bottom, 2.4em));
        margin: 1.5em 0 0.5em;
        padding: 0.1em 0.4em;
        background: light-dark(#fff4e0, #3a2d14);
        scroll-margin-top: calc(var(--toolbar-bottom, 2.4em) - var(--safety-bar-height, 0px));  /* scroll-padding-top（帯の高さ）に足される分 / Added to scroll-padding-top (the bar height) */
    }
    .screen-box {
        box-sizing: border-box;
        height: 100vh;
        margin: 1em 0;
        padding: 0.5em;
        border: 3px dashed light-dark(#c77700, #d9a040);
    }
    .content input {
        box-sizing: border-box;
        width: 100%;
        font: inherit;
    }
</style>
<div class="toolbar" id="toolbar"><button type="button">開く</button> <button type="button">閉じる</button> <span id="numbers"></span></div>
<main class="content">
<h1>iframe の中のスクロールの試験</h1>
<p>案1（アプリの iframe を、上端の帯の下から画面の下端までの高さに固定し、スクロールは iframe の中でする）が、iPhone の Safari で使えるかを試すページです。次を確かめてください。</p>
<ol>
<li>指で速く払ったときに、慣性でスクロールが続くか</li>
<li>スクロールしたときに、青い道具の行と、下端の青い帯が震えずに止まっているか</li>
<li>スクロールしたときに、Safari のアドレス バーが縮むか（縮まない見込み）</li>
<li>「このファイルの安全性」の左の空いている部分に、後ろの本文が透けて見えるか。そこを押すと、本文が押されるか</li>
<li>青い道具の行が、帯の左の空いている幅に収まるときは帯と同じ行に、収まらないときは帯の下に置かれるか（画面を回転させて試す）</li>
<li>本文の一番下と一番上まで行けるか。行き止まりで、上端の「このファイルの安全性」の帯が動かないか</li>
<li>目次のリンクで、その節の見出しが道具の行の下に出るか</li>
<li>一番下の入力欄を押してキーボードを出したときに、入力欄が見えるか</li>
<li>ピンチで拡大・縮小したときの表示</li>
<li>点線の枠（高さ 100vh）が、帯の下の見えている範囲と同じ高さか</li>
<li>Mac・Windows の Chrome では、開いた直後に、クリックせずにスペース キーでスクロールできるか</li>
<li>印刷のプレビューで、文書の最後の入力欄まで印刷されるか</li>
</ol>
<p>目次: <a href="#part-3">第3節</a>、<a href="#part-6">第6節</a>、<a href="#input">入力欄</a></p>
<div class="screen-box">この点線の枠の高さは 100vh です</div>
@@SECTIONS@@
<p><label>入力欄（キーボードを出す試験）<br><input id="input" placeholder="ここを押す"></label></p>
</main>
<div class="bottom-bar">下端の帯（position: fixed で下端）</div>
<script>
(function  innerScrollTestMain() {
    // 道具の行に、iframe の中の画面の高さと、スクロールの位置を出す / Shows the screen height and scroll position inside the iframe in the toolbar
    const  numbers = document.getElementById("numbers");
    const  show = () => {
        const  visual = window.visualViewport;
        const  style = getComputedStyle(document.documentElement);
        numbers.textContent = "帯 " + style.getPropertyValue("--safety-bar-height") + "、空き " + style.getPropertyValue("--safety-bar-free-width") + "、scrollY " + Math.round(window.scrollY);
    };
    const  toolbar = document.getElementById("toolbar");
    const  place = () => {
        // 道具の行が帯の左の空いている幅に収まるなら上端に、収まらないなら帯の下に置く / Top if the toolbar fits in the free width left of the bar, otherwise below the bar
        const  style = getComputedStyle(document.documentElement);
        const  barHeight = parseFloat(style.getPropertyValue("--safety-bar-height")) || 0;
        const  freeWidth = parseFloat(style.getPropertyValue("--safety-bar-free-width")) || 0;
        toolbar.style.maxWidth = "";
        const  fits = toolbar.offsetWidth <= freeWidth;
        toolbar.style.top = (fits ? 0 : barHeight) + "px";
        toolbar.style.maxWidth = fits ? freeWidth + "px" : "100%";

        document.documentElement.style.setProperty("--toolbar-bottom", (toolbar.getBoundingClientRect().bottom) + "px");
        show();
    };
    window.addEventListener("scroll", show, { "passive": true });
    window.addEventListener("resize", place);
    window.addEventListener("safetybarchange", place);
    place();
})();
</script>""".replace("@@SECTIONS@@", "".join('<h2 id="part-' + str(i) + '">第' + str(i) + "節（sticky の見出し）</h2>\n<p>" + "本文の文章です。" * 70 + "</p>\n" for i in range(1, 8)))

#endregion:

main()
