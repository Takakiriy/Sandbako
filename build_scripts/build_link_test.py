#!/usr/bin/env python3
# AI-generated code
# ページ内のリンクと、戻るボタンを試すためのページ（Link_test_app.html）を、日本語版のテンプレートから作る
# Builds a page for testing in-page links and the back button (Link_test_app.html) from the Japanese template
import re
import sys

#region: Main

def main():
    folder = sys.argv[1]  # 日本語版のテンプレートがあり、試験のページを書き出すフォルダー / Folder with the Japanese template, where the test page is written
    with open(folder + "/Sandbako_safety_template_Japanese.html", encoding="utf-8") as file:
        page = file.read()
    sections = "".join('<h2 id="ch' + str(number) + '">章' + str(number) + "</h2><p>" + "本文の文章です。" * 60 + "</p>" for number in range(1, 6))
    app = ('<style>body { margin: 0; padding-top: var(--safety-bar-height, 0px); font-family: sans-serif; } '
           # リンクの行は、どの章にいても押せるように、上端の帯の下に固定する
           'nav { position: sticky; top: var(--safety-bar-height, 0px); padding: 4px 8px; background: Canvas; border-bottom: 1px solid GrayText; } '
           'h2 { scroll-margin-top: 2.5em; }</style><main><h1 id="top">リンクの試験</h1>' +
           '<nav><a href="#ch3">章3へ</a> <a href="#ch5">章5へ</a> <a href="#">先頭へ</a></nav>'
           '<p>「章3へ」「章5へ」の順に押してから、ブラウザーの戻るボタンを 2回押すと、章3、先頭の順に戻るはずです。リンクを押すたびに、戻る先が 1つ増えます（「先頭へ」も 1つと数えます）。</p>' + sections + '<p>最後の行です <a href="#ch1">章1へ</a></p></main>')

    page = re.sub(r'(<template id="safety-app">).*?(</template>)', lambda match: match.group(1) + "\n" + app + "\n" + match.group(2), page, count=1, flags=re.S)
    with open(folder + "/Link_test_app.html", "w", encoding="utf-8") as file:
        file.write(page)

#endregion:

main()
