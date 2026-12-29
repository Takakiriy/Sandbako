#!/usr/bin/env python3
# AI-generated code
# Sandbako の自動テスト。サンプルと試験用のアプリを、指定したブラウザー（画面は出さない）で開いて操作し、合っているかどうかを判定する。
# 1つでも合わなければ、終了コード 1 で終わる。GitHub Actions（.github/workflows/Automated_tests.yml）が、プルリクのたびに、3つのブラウザーで実行する。
# 要るもの: Python 3、Playwright、指定したブラウザー（playwright install __BrowserName__ で入れる）
# ここで試せないこと（ブラウザーの設定、拡張機能、実物の iPhone、ほかのアプリへの貼り付け）は、test/Sandbako_manual_test.md の手順で、人が確かめる
# Automated tests of Sandbako. Opens and operates the samples and the test apps in the given browser (headless), and judges whether they behave correctly.
# Exits with code 1 if any check fails. GitHub Actions (.github/workflows/Automated_tests.yml) runs this in three browsers on every pull request.
# Requirements: Python 3, Playwright, and the given browser (install it with: playwright install __BrowserName__)
# What cannot be tested here (browser settings, extensions, a real iPhone, pasting into other apps) is checked by a person with test/Sandbako_manual_test.md
# 使い方 / Usage: python3 test/test_scripts/test_checks.py __RepositoryFolder__ __BrowserName__
#     __RepositoryFolder__: リポジトリのフォルダーの絶対パス / Absolute path of the repository folder
#     __BrowserName__: chromium、firefox、webkit のどれか / One of chromium, firefox, webkit
import functools
import http.server
import re
import sys
import threading
from playwright.sync_api import sync_playwright

RIGHT_TO_LEFT_OVERRIDE = chr(0x202E)  # 文字の並びを右から左に変える制御文字。ファイル名や題名を偽るのに使われる / The control character that reverses text direction, used to disguise file names and titles
BLOCKED_TEXT = "ブラウザーが止めた"  # サンプル Leak_test_app_Japanese.html が、止められた行に出す文 / Text that the sample Leak_test_app_Japanese.html shows on a blocked row
WAIT_AFTER_ACTION = 400  # 操作の後に、画面が変わるのを待つ時間（ミリ秒） / Time to wait for the screen to change after an action (milliseconds)

#region: Main

def main():
    repository_folder = sys.argv[1]
    browser_name = sys.argv[2]
    server = start_http_server(repository_folder)
    locations = {
        "file": "file://" + repository_folder + "/",
        "http": "http://127.0.0.1:" + str(server.server_address[1]) + "/",
    }

    with sync_playwright() as playwright:
        browser = getattr(playwright, browser_name).launch()
        for location_name, base_url in locations.items():
            for self_loading in (False, True):
                run = Run(browser, browser_name, location_name, base_url, self_loading)
                test_basics(run)
                test_guard(run)
                test_clipboard(run)
                test_leak(run)
                test_links(run)
                test_save(run)
                test_address(run)
                test_leave_confirmation(run)
                test_title(run)
                test_inner_scroll(run)
                test_print(run)
                test_colors_and_narrow_screen(run)
                test_languages(run)
        browser.close()
    server.shutdown()

    print("")
    print("browser: " + browser_name + "  checks: " + str(Run.check_count) + "  failed: " + str(len(Run.failures)))
    for failure in Run.failures:
        print("    NG  " + failure)
    if len(Run.failures) > 0:
        sys.exit(1)

#endregion:

#region: Tests

def test_basics(run):
    # 上端の帯、安全性の説明の開け閉め、方式の表示、アプリの動きを試す
    # Tests the top bar, opening and closing the safety notice, the method line, and the app
    opened = run.open("samples/Password_generator_Japanese.html")
    page = opened.page
    frame = opened.frame

    run.check("basics: bar link", "このファイルの安全性" in page.locator(".safety-link:visible").inner_text())
    run.check("basics: bar label", "制限環境推奨" in page.locator(".safety-guide:visible").inner_text())
    run.check("basics: method", opened.mode() == run.mode, opened.mode())
    run.check("basics: sandbox attribute", page.locator(".safety-app-frame").get_attribute("sandbox") == "allow-scripts")
    open_notice(page)
    run.check("basics: notice opens", notice_is_open(page))
    method_text = "方式: 自分自身を読み込む" if run.self_loading else "方式: srcdoc"
    run.check("basics: method line", method_text in page.locator(".safety-box:visible .safety-mode-" + run.mode).inner_text())
    run.check("basics: only one method line is shown", page.locator(".safety-box:visible [class*='safety-mode-']:visible").count() == 1)
    page.locator(".safety-close:visible").click()
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("basics: closes by the close button", not notice_is_open(page))
    open_notice(page)
    page.locator(".safety-x-button:visible").click()
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("basics: closes by the x button", not notice_is_open(page))
    open_notice(page)
    page.mouse.click(3, page.viewport_size["height"] - 3)
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("basics: closes by clicking outside", not notice_is_open(page))
    open_notice(page)
    page.keyboard.press("Escape")
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("basics: closes by the Escape key", not notice_is_open(page))

    before = frame.locator('[data-role="output"]').inner_text()
    frame.locator('[data-role="generate"]').click()
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    after = frame.locator('[data-role="output"]').inner_text()
    run.check("basics: password is made", len(before) > 0)
    run.check("basics: password changes", before != after)
    opened.close("basics")


def test_guard(run):
    # テンプレートとサンプルの 3つの版で、枠の中の最初のスクリプトの見張り（WebRTC を消す、入れ子の枠を消す、保存場所を使わせない、ほかの URL へ移らせない）を試す
    # Tests the guard of the first script in the frame (removing WebRTC, removing nested frames, denying storage, blocking navigation to other URLs) in the three editions of the template and the sample
    folders = ("release_files/Sandbako_safety_template", "samples/Password_generator")
    for path in [folder + edition + ".html" for folder in folders for edition in ("", "_English", "_Japanese")]:
        name = "guard " + path.split("/")[-1]
        opened = run.open(path)
        page = opened.page
        frame = opened.frame
        state = frame.evaluate("""() => ({
            compatibility: document.compatMode,
            webRTC: typeof RTCPeerConnection,
            bars: document.querySelectorAll('.safety-link-line').length,
            storage: (() => { try { localStorage; return 'open'; } catch (error) { return error.name; } })(),
        })""")
        nested_frames = frame.evaluate("() => new Promise((resolve) => { document.body.append(document.createElement('iframe')); setTimeout(() => resolve(document.querySelectorAll('iframe').length), 200); })")

        run.check(name + ": method", opened.mode() == run.mode, str(opened.mode()))
        run.check(name + ": sandbox attribute", page.locator(".safety-app-frame").get_attribute("sandbox") == "allow-scripts")
        run.check(name + ": only one frame in the page", page.locator("iframe").count() == 1, str(page.locator("iframe").count()))
        run.check(name + ": standards mode", state["compatibility"] == "CSS1Compat", state["compatibility"])
        run.check(name + ": WebRTC is removed", state["webRTC"] == "undefined", state["webRTC"])
        run.check(name + ": no bar inside the frame", state["bars"] == 0, str(state["bars"]))
        run.check(name + ": storage is denied", state["storage"] == "SecurityError", state["storage"])
        run.check(name + ": nested frame is removed", nested_frames == 0, str(nested_frames))
        if not (run.self_loading and run.location_name == "http"):
            # 自分自身を読み込む方式の http のページでは、ファイルを配っているところへの移動は止まらない（説明の画面に書いてある制限）
            # In an http page with the self-loading method, navigation to where the file is served from is not blocked (a limitation written in the notice)
            target = run.base_url + path + "?moved"
            # Firefox は、手元のファイルへの移動を、例外を出して止める / Firefox blocks navigation to a local file by throwing an exception
            frame.evaluate("(target) => { try { location.href = target; } catch (error) { } }", target)
            page.wait_for_timeout(WAIT_AFTER_ACTION * 2)
            frame_url = page.locator(".safety-app-frame").element_handle().content_frame().url
            run.check(name + ": frame cannot move to another URL", not frame_url.endswith("?moved"), frame_url[-40:])
        opened.close(name, check_errors=False)


def test_clipboard(run):
    # 「コピー」で、クリップボードにパスワードが入ることを試す。クリップボードを読む許可を与えられるのは Chromium だけなので、Chromium だけで試す
    # Tests that "Copy" puts the password on the clipboard. Only Chromium can be granted permission to read the clipboard, so this runs only in Chromium
    if run.browser_name != "chromium":
        return
    opened = run.open("samples/Password_generator_Japanese.html", permissions=["clipboard-read", "clipboard-write"])
    password = opened.frame.locator('[data-role="output"]').inner_text()

    opened.frame.locator('[data-role="copy"]').click()
    opened.page.wait_for_timeout(WAIT_AFTER_ACTION)
    clipboard = opened.page.evaluate("navigator.clipboard.readText()")
    run.check("clipboard: copied password", clipboard == password and len(password) > 0, clipboard[:20])
    opened.close("clipboard")


def test_leak(run):
    # 値を外へ送ろうとするサンプルで、5つの方法がすべて止まり、外への通信も新しいタブも無いことを試す
    # Tests that all five ways are blocked in the sample that tries to send a value outside, with no outside request and no new tab
    label = "leak"
    opened = run.open("samples/Leak_test_app_Japanese.html")

    opened.frame.locator('[data-role="send"]').click()
    opened.page.wait_for_timeout(2500)
    results = opened.frame.locator("[data-result]").all_inner_texts()
    run.check(label + ": five rows", len(results) == 5, str(results))
    run.check(label + ": all rows are blocked", all(result == BLOCKED_TEXT for result in results), str(results))
    run.check(label + ": no new tab or window", len(opened.context.pages) == 1, str(len(opened.context.pages)))
    opened.close(label)


def test_links(run):
    # ページの中のリンクと、ブラウザーの戻る・進むを試す
    # Tests links inside the page and the browser's back and forward
    opened = run.open("test/test_apps/Link_test_app.html")
    page = opened.page
    frame = opened.frame

    frame.locator('a[href="#ch3"]').click()
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("links: moves to chapter 3", is_in_view(frame, "#ch3"))
    frame.locator('a[href="#ch5"]').click()
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("links: moves to chapter 5", is_in_view(frame, "#ch5"))
    page.evaluate("history.back()")  # page.go_back() は、同じ文書の中の履歴では終わらないことがある / page.go_back() may not finish for same-document history
    page.wait_for_timeout(WAIT_AFTER_ACTION * 2)
    run.check("links: back returns to chapter 3", is_in_view(frame, "#ch3"))
    page.evaluate("history.back()")
    page.wait_for_timeout(WAIT_AFTER_ACTION * 2)
    run.check("links: back returns to the top", is_in_view(frame, "#top"))
    page.evaluate("history.forward()")
    page.wait_for_timeout(WAIT_AFTER_ACTION * 2)
    run.check("links: forward goes to chapter 3", is_in_view(frame, "#ch3"))
    opened.close("links")


def test_save(run):
    # アドオン「保存」で、保存の流れ、偽ったファイル名、続けて 2回の依頼、操作から時間がたった依頼、大きすぎるファイル、ほかの窓からの依頼を試す
    # Tests the save add-on: the save flow, a disguised file name, two requests in a row, a request long after the operation, a too-large file, and a request from another window
    opened = run.open("test/test_apps/Save_test_app.html")
    page = opened.page
    frame = opened.frame
    downloads = []
    page.on("download", lambda download: downloads.append(download))

    with page.expect_download() as download_info:
        frame.locator("#save").click()
    run.check("save: file name", download_info.value.suggested_filename == "test.txt", download_info.value.suggested_filename)
    run.check("save: file content", read_text(download_info.value.path()) == "保存の試験です。", read_text(download_info.value.path())[:20])
    page.wait_for_timeout(1200)
    run.check("save: bar is hidden after saving", not save_bar(page)["visible"], str(save_bar(page)))

    with page.expect_download() as download_info:
        frame.locator("#disguise").click()
    name = download_info.value.suggested_filename
    run.check("save: disguised name is cleaned", name == "reporttxt.exe" and RIGHT_TO_LEFT_OVERRIDE not in name, repr(name))
    page.wait_for_timeout(1200)

    with page.expect_download() as download_info:
        frame.locator("#swap").click()
    run.check("save: first of two requests is saved", download_info.value.suggested_filename == "first.txt", download_info.value.suggested_filename)
    page.wait_for_timeout(450)
    bar = save_bar(page)
    run.check("save: second request waits in the bar", bar["visible"] and "second.txt" in bar["text"], str(bar))
    run.check("save: save button is disabled right after the second request", bar["disabled"], str(bar))
    page.wait_for_timeout(1100)
    with page.expect_download() as download_info:
        page.locator(".safety-save-button").click()
    run.check("save: second request is saved by the bar button", download_info.value.suggested_filename == "second.txt" and read_text(download_info.value.path()) == "二つ目",
              download_info.value.suggested_filename)

    count = len(downloads)
    frame.locator("#late").click()
    page.wait_for_timeout(7800)
    bar = save_bar(page)
    run.check("save: late request is not saved by itself", len(downloads) == count, str(len(downloads) - count))
    run.check("save: late request waits in the bar", bar["visible"] and "late.txt" in bar["text"], str(bar))
    frame.locator("#large").click()
    page.wait_for_timeout(1500)
    bar = save_bar(page)
    run.check("save: too-large file is refused", "大きすぎる" in bar["text"] and bar["buttonHidden"], str(bar))
    page.evaluate("window.postMessage({ safetySave: { blob: new Blob(['x']), name: 'fromparent.txt' } }, '*')")
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("save: request from another window is ignored", "fromparent" not in save_bar(page)["text"], str(save_bar(page)))
    open_notice(page)
    run.check("save: notice has the add-on heading", "アドオン: 保存" in page.locator(".safety-box:visible p.safety-heading").all_inner_texts())
    opened.close("save")

    opened = run.open("samples/Password_generator_Japanese.html")
    downloads = []
    opened.page.on("download", lambda download: downloads.append(download))
    opened.frame.evaluate("parent.postMessage({ safetySave: { blob: new Blob(['x']), name: 'nope.txt' } }, '*')")
    opened.page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("save: page without the add-on ignores requests", opened.page.locator(".safety-save").count() == 0 and downloads == [], str(len(downloads)))
    opened.close("save without the add-on")


def test_address(run):
    # アドオン「アドレス」で、アドレスの # の後ろの読み書き、受け付けない値、説明を開いている間の書き込み、使う人の書き換え、ほかの窓からの依頼を試す
    # Tests the address add-on: reading and writing the part after #, refused values, writing while the notice is open, edits by the user, and a request from another window
    opened = run.open("test/test_apps/Address_test_app.html#length=8&upper=1")
    page = opened.page
    frame = opened.frame
    app_value = lambda: frame.locator("#value").inner_text()
    address_hash = lambda: page.evaluate("location.hash")
    history_length = page.evaluate("history.length")

    run.check("address: reads at startup", "length=8&upper=1" in app_value(), app_value())
    click_and_wait(frame, "#write")
    run.check("address: writes", address_hash() == "#length=16&symbols=1", address_hash())
    run.check("address: app receives the written value", "length=16&symbols=1" in app_value(), app_value())
    run.check("address: writing adds no history entry", page.evaluate("history.length") == history_length, str(page.evaluate("history.length") - history_length))
    click_and_wait(frame, "#japanese")
    japanese_hash = address_hash()
    run.check("address: writes Japanese and #", japanese_hash.startswith("#%E5") and "名前=山田 #1 100%" in app_value(), japanese_hash + " " + app_value())
    click_and_wait(frame, "#long")
    run.check("address: too-long value is refused", address_hash() == japanese_hash, address_hash()[:40])
    click_and_wait(frame, "#safety")
    run.check("address: value starting with safety is refused", address_hash() == japanese_hash and not notice_is_open(page), address_hash()[:40])

    open_notice(page)
    frame.evaluate("parent.postMessage({ safetyAddressWrite: 'while-open' }, '*')")
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("address: notice stays open while a write waits", address_hash() == "#safety", address_hash())
    page.locator(".safety-close:visible").click()
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("address: waiting write is applied after closing", address_hash() == "#while-open" and not notice_is_open(page), address_hash())
    page.evaluate("location.hash = 'edited=1'")
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("address: app receives the user's edit", "edited=1" in app_value(), app_value())
    click_and_wait(frame, "#clear")
    run.check("address: clears", page.evaluate("location.href").endswith("Address_test_app.html"), page.evaluate("location.href")[-40:])
    page.evaluate("window.postMessage({ safetyAddressWrite: 'fromparent' }, '*')")
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("address: request from another window is ignored", address_hash() == "", address_hash())
    opened.close("address")

    opened = run.open("samples/Password_generator_Japanese.html")
    opened.frame.evaluate("parent.postMessage({ safetyAddressWrite: 'nope' }, '*')")
    opened.page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("address: page without the add-on ignores requests", opened.page.evaluate("location.hash") == "", opened.page.evaluate("location.hash"))
    opened.close("address without the add-on")


def test_leave_confirmation(run):
    # アドオン「離れるときの確認」で、確認が要るときだけ、ページを離れる前にブラウザーの確認が出ることと、ほかの窓からの知らせを無視することを試す
    # Tests that the browser's confirmation appears before leaving only when it is needed, and that a notification from another window is ignored, with the leave confirmation add-on
    for case in ("needed", "not needed", "from another window"):
        opened = run.open("test/test_apps/Leave_confirmation_test_app.html")
        dialogs = []
        opened.page.on("dialog", lambda dialog: (dialogs.append(dialog.type), dialog.dismiss()))
        if case == "from another window":
            opened.frame.locator("h1").click()
            opened.page.evaluate("window.postMessage({ safetyLeaveConfirmation: true }, '*')")
        else:
            opened.frame.locator("#needed").click()
            if case == "not needed":
                opened.frame.locator("#needed").click()
        opened.page.wait_for_timeout(WAIT_AFTER_ACTION)

        opened.page.evaluate("location.href = 'about:blank#left'")  # page.close() では、確認が出ない / page.close() shows no confirmation
        opened.page.wait_for_timeout(1500)
        stayed = not opened.page.url.startswith("about:")
        if case == "needed":
            run.check("leave confirmation: asks when needed", dialogs == ["beforeunload"] and stayed, str(dialogs) + " stayed=" + str(stayed))
        else:
            run.check("leave confirmation: does not ask (" + case + ")", dialogs == [] and not stayed, str(dialogs) + " stayed=" + str(stayed))
        opened.close("leave confirmation " + case, check_errors=False)


def test_title(run):
    # アドオン「タブの題名」で、題名を変える、偽った題名、長すぎる題名、元に戻す、受け付けない依頼を試す
    # Tests the tab title add-on: changing the title, a disguised title, a too-long title, restoring, and refused requests
    opened = run.open("test/test_apps/Title_test_app.html")
    page = opened.page
    frame = opened.frame
    start = page.title()

    click_and_wait(frame, "#change")
    run.check("title: changes", page.title() == "Rocky Linux の設定手順", page.title())
    click_and_wait(frame, "#disguise")
    run.check("title: disguised title is cleaned", page.title() == "手順txt 2行目" and RIGHT_TO_LEFT_OVERRIDE not in page.title(), repr(page.title()))
    click_and_wait(frame, "#long")
    run.check("title: too-long title is cut", len(page.evaluate("document.title")) == 100, str(len(page.evaluate("document.title"))))
    click_and_wait(frame, "#restore")
    run.check("title: is restored", page.title() == start, page.title())
    frame.evaluate("parent.postMessage({ safetyTitle: 123 }, '*')")
    page.evaluate("window.postMessage({ safetyTitle: 'fromparent' }, '*')")
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("title: a number and a request from another window are ignored", page.title() == start, page.title())
    open_notice(page)
    run.check("title: notice has the add-on heading", "アドオン: タブの題名" in page.locator(".safety-box:visible p.safety-heading").all_inner_texts())
    opened.close("title")

    opened = run.open("samples/Password_generator_Japanese.html")
    start = opened.page.title()
    opened.frame.evaluate("parent.postMessage({ safetyTitle: 'nope' }, '*')")
    opened.page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("title: page without the add-on ignores requests", opened.page.title() == start, opened.page.title())
    opened.close("title without the add-on")


def test_inner_scroll(run):
    # 枠の中でスクロールしたときに、固定した部品が動かず、端まで行け、目次のリンクの先が道具の行に隠れないことを試す
    # Tests that fixed parts do not move when scrolling inside the frame, both ends are reachable, and the target of a contents link is not hidden under the tool row
    opened = run.open("test/test_apps/Inner_scroll_test_app.html")
    page = opened.page
    frame = opened.frame
    frame.evaluate("document.scrollingElement.scrollTo(0, 700)")
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    toolbar_before = vertical_position(frame, "#toolbar")  # 道具の行は sticky なので、スクロールして上端に付いた後の位置を覚える / The tool row is sticky, so its position is recorded after it sticks to the top
    bottom_bar_before = vertical_position(frame, ".bottom-bar")
    run.check("inner scroll: scrolls inside the frame", frame.evaluate("document.scrollingElement.scrollTop") == 700)
    run.check("inner scroll: page itself does not scroll", page.evaluate("document.scrollingElement.scrollTop") == 0)
    frame.evaluate("document.scrollingElement.scrollTo(0, 1400)")
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("inner scroll: tool row stays", vertical_position(frame, "#toolbar") == toolbar_before, str(vertical_position(frame, "#toolbar")))
    run.check("inner scroll: bottom bar stays", vertical_position(frame, ".bottom-bar") == bottom_bar_before, str(vertical_position(frame, ".bottom-bar")))
    run.check("inner scroll: bottom bar is at the bottom of the frame", abs(bottom_bar_before[1] - frame.evaluate("window.innerHeight")) <= 1, str(bottom_bar_before))
    frame.evaluate("document.scrollingElement.scrollTo(0, 1000000)")
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    gap = frame.evaluate("document.scrollingElement.scrollHeight - document.scrollingElement.scrollTop - window.innerHeight")
    run.check("inner scroll: reaches the bottom", abs(gap) <= 2, str(gap))
    frame.locator('a[href="#part-3"]').click()
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    heading = rectangle(frame, "#part-3")
    toolbar = rectangle(frame, "#toolbar")
    run.check("inner scroll: contents link target is below the tool row", toolbar["bottom"] - 2 <= heading["top"] < frame.evaluate("window.innerHeight"),
              "heading top " + str(heading["top"]) + ", tool row bottom " + str(toolbar["bottom"]))
    opened.close("inner scroll")


def test_print(run):
    # 印刷が始まるときに、アプリの枠が文書の高さまで広がり、終わると戻ることを試す。Chromium では、PDF のページ数も見る
    # Tests that the app frame grows to the document height when printing starts and returns when it ends. In Chromium, also checks the number of PDF pages
    opened = run.open("test/test_apps/Inner_scroll_test_app.html")
    page = opened.page
    document_height = opened.frame.evaluate("document.scrollingElement.scrollHeight")
    screen_height = rectangle(page, ".safety-app-frame")["height"]

    page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    printing_height = rectangle(page, ".safety-app-frame")["height"]
    run.check("print: frame grows to the document height", printing_height >= document_height - 2 and printing_height > screen_height * 2,
              "frame " + str(printing_height) + ", document " + str(document_height))
    page.evaluate("window.dispatchEvent(new Event('afterprint'))")
    page.wait_for_timeout(WAIT_AFTER_ACTION)
    run.check("print: frame returns after printing", rectangle(page, ".safety-app-frame")["height"] == screen_height)
    if run.browser_name == "chromium":
        pdf = page.pdf(format="A4")  # page.pdf() があるのは、Chromium だけ / Only Chromium has page.pdf()
        page_count = pdf.count(b"/Type /Page") - pdf.count(b"/Type /Pages")
        run.check("print: PDF has two or more pages", page_count >= 2, str(page_count))
    opened.close("print")


def test_colors_and_narrow_screen(run):
    # ダーク モード と ライト モード で帯の文字が読める色になることと、狭い画面で帯が折り返してもアプリの先頭が隠れないことを試す
    # Tests that the bar text has a readable color in dark and light mode, and that the top of the app is not hidden when the bar wraps on a narrow screen
    for color_scheme in ("dark", "light"):
        opened = run.open("samples/Password_generator_Japanese.html", color_scheme=color_scheme, width=300)
        page = opened.page
        link_brightness = brightness(page.locator(".safety-link:visible").evaluate("(element) => getComputedStyle(element).color"))
        app_brightness = brightness(opened.frame.locator("h1").evaluate("(element) => getComputedStyle(element).color"))
        label = rectangle(page, ".safety-guide")
        link = rectangle(page, ".safety-link")
        bar = rectangle(page, ".safety-link-line")
        frame_top = rectangle(page, ".safety-app-frame")["top"]
        heading_top = frame_top + rectangle(opened.frame, "h1")["top"]

        if color_scheme == "dark":
            run.check("colors (dark): bar text is light", link_brightness > 128, str(link_brightness))
            run.check("colors (dark): app text is light", app_brightness > 128, str(app_brightness))
        else:
            run.check("colors (light): bar text is dark", link_brightness < 128, str(link_brightness))
            run.check("colors (light): app text is dark", app_brightness < 128, str(app_brightness))
        run.check("narrow (" + color_scheme + "): label stays at the top right", label["top"] < link["top"] and label["right"] > 300 - 24, str(label))
        run.check("narrow (" + color_scheme + "): bar is inside the screen", label["left"] >= 0 and link["left"] >= 0 and link["right"] <= 300, str(link))
        run.check("narrow (" + color_scheme + "): app heading is below the bar", heading_top >= bar["bottom"] - 2, "heading " + str(heading_top) + ", bar " + str(bar["bottom"]))
        opened.close("colors " + color_scheme)


def test_languages(run):
    # 英語版が英語で出ることと、I18N 版の表示の言語が、ブラウザーの言語、アドレスの ?lang=、説明の中のプルダウンで決まることを試す
    # Tests that the English edition is in English, and that the display language of the I18N edition follows the browser language, ?lang= in the address, and the pull-down in the notice
    opened = run.open("samples/Password_generator_English.html")
    run.check("languages: English edition bar", "Safety of this file" in opened.page.locator(".safety-link:visible").inner_text())
    open_notice(opened.page)
    method_text = "Method: loading this file itself" if run.self_loading else "Method: srcdoc"
    run.check("languages: English edition method line", method_text in opened.page.locator(".safety-box:visible .safety-mode-" + run.mode).inner_text())
    opened.close("languages English")

    i18n_file = "samples/Password_generator.html"
    for locale, query, expected in (("ja-JP", "", "ja"), ("en-US", "", "en"), ("ja-JP", "?lang=en", "en"), ("en-US", "?lang=ja", "ja")):
        opened = run.open(i18n_file + query, locale=locale)
        run.check("languages: I18N " + locale + " " + query, opened.language() == expected, str(opened.language()))
        opened.close("languages " + locale + query)

    opened = run.open(i18n_file, locale="ja-JP")
    page = opened.page
    run.check("languages: I18N bar is Japanese", "このファイルの安全性" in page.locator(".safety-link:visible").inner_text())
    open_notice(page)
    page.locator(".safety-box:visible .safety-language-menu summary").click()
    page.locator('.safety-box:visible .safety-language-options a[href^="?lang=en"]').click()
    page.wait_for_url(re.compile(r"\?lang=en"))
    wait_for_app_frame(page)
    run.check("languages: pull-down switches to English", opened.language() == "en", str(opened.language()))
    run.check("languages: bar is English after switching", "Safety of this file" in page.locator(".safety-link:visible").inner_text())
    opened.close("languages pull-down", check_errors=False)

#endregion:

#region: Run

class Run:
    # 1つのブラウザー、1つの開き方（手元のファイルか、http のページか）、1つの方式（srcdoc か、自分自身を読み込むか）での、テストの実行。判定の結果は、すべての実行で共有する
    # A test run in one browser, one way of opening (local file or http page), and one method (srcdoc or self-loading). Check results are shared by all runs
    check_count = 0  # number;  判定した数 / Number of checks
    failures = []  # string[];  合わなかった判定の名前と詳細 / Names and details of failed checks

    def __init__(self, browser, browser_name, location_name, base_url, self_loading):
        self.browser = browser
        self.browser_name = browser_name  # "chromium" | "firefox" | "webkit"
        self.location_name = location_name  # "file" | "http"
        self.base_url = base_url  # リポジトリの直下を指す URL。最後は / / URL of the repository root, ending with /
        self.self_loading = self_loading  # boolean;  True なら、親のページで srcdoc を効かなくして、自分自身を読み込む方式で試す / If True, disables srcdoc in the parent page and tests with the self-loading method
        self.mode = "self" if self_loading else "srcdoc"  # 起動のスクリプトが決めるはずの方式の名前 / Name of the method that the start script should decide

    def open(
        # ページを新しいコンテキストで開き、アプリの枠が出るまで待つ
        # Opens a page in a new context and waits until the app frame appears
        self,
        path,  # リポジトリの直下からのパス。? や # を付けてよい / Path from the repository root. May have ? or #
        permissions=[],  # string[];  ブラウザーに与える許可 / Permissions to grant to the browser
        color_scheme="light",
        width=1000,
        locale="ja-JP",
    ):  # Opened
        context = self.browser.new_context(viewport={"width": width, "height": 700}, color_scheme=color_scheme, locale=locale, accept_downloads=True)
        context.set_default_timeout(15000)
        if len(permissions) > 0:
            context.grant_permissions(permissions)
        if self.self_loading:
            context.add_init_script(DISABLE_SRCDOC)
        outside_requests = []
        context.route("**/*", lambda route: handle_request(route, outside_requests))
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)[:120]))

        page.goto(self.base_url + path)
        wait_for_app_frame(page)
        frame = page.locator(".safety-app-frame").element_handle().content_frame()
        frame.wait_for_selector("h1", state="attached")
        page.wait_for_timeout(WAIT_AFTER_ACTION)
        return Opened(self, context, page, frame, outside_requests, errors)

    def check(
        # 1つの判定の結果を表示し、合わなければ覚える
        # Shows the result of one check, and remembers it if it failed
        self,
        name,
        passed,  # boolean
        detail="",  # 合わなかったときに表示する、実際の値 / Actual value to show when the check failed
    ):
        Run.check_count += 1
        label = "[" + self.browser_name + " " + self.location_name + " " + self.mode + "] " + name
        if passed:
            print("OK  " + label)
        else:
            print("NG  " + label + "  " + detail)
            Run.failures.append(label + "  " + detail)


class Opened:
    # Run.open が開いた 1つのページ
    # One page opened by Run.open
    def __init__(self, run, context, page, frame, outside_requests, errors):
        self.run = run
        self.context = context
        self.page = page
        self.frame = frame  # アプリの枠の中の文書 / Document inside the app frame
        self.outside_requests = outside_requests  # string[];  このページから出ようとした、外への通信の URL / URLs of outside requests attempted from this page
        self.errors = errors  # string[];  ページで起きた、捕まえられなかった例外 / Uncaught exceptions in the page

    def mode(self):  # "srcdoc" | "self"
        return self.page.evaluate("document.documentElement.dataset.safetyFrameMode")

    def language(self):  # "ja" | "en"
        return self.page.evaluate("document.documentElement.dataset.safetyNoticeLanguage")

    def close(
        # 外への通信と例外が無かったことを判定してから、ページを閉じる
        # Checks that there was no outside request and no exception, then closes the page
        self,
        name,
        check_errors=True,  # False なら、例外は判定しない（ページを離れるテスト用） / If False, exceptions are not checked (for tests that leave the page)
    ):
        self.run.check(name + ": no request went outside", self.outside_requests == [], str(self.outside_requests))
        if check_errors:
            self.run.check(name + ": no exception in the page", self.errors == [], str(self.errors))
        self.context.close()

#endregion:

#region: Browser

def handle_request(
    # 手元のファイルと、このスクリプトの http サーバーへの通信だけを通す。ほかは、URL を覚えて止める
    # Lets through only local files and requests to this script's http server. Others are recorded and aborted
    route,
    outside_requests,  # string[];  止めた通信の URL を足す先 / Where to add the URLs of aborted requests
):
    url = route.request.url
    if url.startswith(("file:", "http://127.0.0.1:", "about:", "data:", "blob:")):
        route.continue_()
    else:
        outside_requests.append(url)
        route.abort()


def wait_for_app_frame(page):
    # 起動のスクリプトが方式を決めるまで待つ。page.wait_for_function は、ページの CSP が eval を止めるので使わない
    # Waits until the start script decides the method. page.wait_for_function is not used because the page's CSP blocks eval
    for _ in range(100):
        if page.evaluate("document.documentElement.dataset.safetyFrameMode !== undefined"):
            return
        page.wait_for_timeout(100)
    raise Exception("the app frame did not appear: " + page.url)


def open_notice(page):
    # 上端の帯のリンクを押して、安全性の説明を開く
    # Opens the safety notice by clicking the link in the top bar
    page.locator(".safety-link:visible").click()
    page.wait_for_timeout(WAIT_AFTER_ACTION)


def click_and_wait(frame, selector):
    # 枠の中の要素を押して、画面が変わるのを待つ
    # Clicks an element in the frame and waits for the screen to change
    frame.locator(selector).click()
    frame.page.wait_for_timeout(WAIT_AFTER_ACTION)


def save_bar(
    # アドオン「保存」が上端の帯に出す、保存の行の状態を返す
    # Returns the state of the save row that the save add-on shows in the top bar
    page,
):  # { visible: boolean, text: string, disabled: boolean, buttonHidden: boolean }
    return page.evaluate("""() => {
        const area = document.querySelector('.safety-save');
        const button = document.querySelector('.safety-save-button');
        return { visible: area.classList.contains('safety-save-visible'), text: area.innerText.replace(/\\n/g, ' '), disabled: button.disabled, buttonHidden: button.hidden };
    }""")


def read_text(path):  # string
    with open(path, encoding="utf-8") as file:
        return file.read()


def notice_is_open(page):  # boolean
    return page.locator(".safety-box:visible").count() == 1


def rectangle(
    # 要素の位置と大きさを、小数を丸めて返す
    # Returns the rounded position and size of an element
    page_or_frame,
    selector,  # 見えている最初の要素を使う / The first visible element is used
):  # { top, bottom, left, right, height: number }
    return page_or_frame.locator(selector + ":visible").first.evaluate(
        "(element) => { const r = element.getBoundingClientRect();"
        " return { top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right), height: Math.round(r.height) }; }")


def vertical_position(page_or_frame, selector):  # [top: number, bottom: number];  要素の上端と下端の位置。幅が変わる要素が、縦に動いていないかを比べるために使う / Top and bottom of an element, for checking that an element whose width changes did not move vertically
    position = rectangle(page_or_frame, selector)
    return [position["top"], position["bottom"]]


def is_in_view(frame, selector):  # boolean;  要素の上端が、枠の見えている範囲にあるか / Whether the top of the element is in the visible area of the frame
    top = rectangle(frame, selector)["top"]
    return 0 <= top < frame.evaluate("window.innerHeight")


def brightness(
    # CSS の色（getComputedStyle が返す "rgb(…)" や "color(srgb …)"）の明るさを、0（黒）から 255（白）で返す
    # Returns the brightness of a CSS color ("rgb(…)" or "color(srgb …)" from getComputedStyle), from 0 (black) to 255 (white)
    css_color,
):  # number
    numbers = [float(number) for number in re.findall(r"[\d.]+", css_color.split("srgb")[-1])][:3]
    if "srgb" in css_color:
        numbers = [number * 255 for number in numbers]
    return sum(numbers) / 3


def start_http_server(
    # リポジトリのフォルダーを、このコンピューターの中だけから開ける http サーバーで配る。ポートは、空いているものを使う
    # Serves the repository folder with an http server reachable only from this computer. Uses a free port
    repository_folder,
):  # http.server.ThreadingHTTPServer
    handler = functools.partial(QuietHandler, directory=repository_folder)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    # 通信のたびのログを出さない http のハンドラー
    # An http handler that does not log each request
    def log_message(self, format, *args):
        pass


# 親のページでだけ srcdoc を効かなくするスクリプト。srcdoc の枠が使えない表示環境（iPhone の Working Copy のプレビュー）をまねる
# A script that disables srcdoc only in the parent page. It imitates a display environment where srcdoc frames do not work (the preview of Working Copy on iPhone)
DISABLE_SRCDOC = """if (window === window.top) { Object.defineProperty(HTMLIFrameElement.prototype, "srcdoc", { set() {}, get() { return ""; } }); }"""

#endregion:

main()
