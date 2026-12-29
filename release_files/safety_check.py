#!/usr/bin/env python3
# AI-generated code
# Sandbako 3.0 のチェック用スクリプト。ファイルの中の文章に左右されずに、毎回同じ結果を出す部分のチェックをする。
# Check script for Sandbako 3.0. It does the part of the check that gives the same result every time, regardless of the text in the file.
# Sandbako の管理者へ: このファイルを直したら、Sandbako_for_maintainers.html の手順で新しいリリースを出し、記事に載せた SHA-256 を直す（記事は、リリースのファイルの SHA-256 の一覧 Sandbako_SHA-256_list.txt の SHA-256 を載せている。このファイルを直すと、その値が変わる）
# To the maintainer of Sandbako: after changing this file, publish a new release following Sandbako_for_maintainers.html and update the SHA-256 value in the article (the article shows the SHA-256 of Sandbako_SHA-256_list.txt, the list of the SHA-256 values of the release files; it changes when this file changes)
#
# 使い方 / Usage:
#   python3 safety_check.py __TargetFile__
#       CSP、ハッシュ値と script 要素の対応、親のページの構造を調べる
#       Checks the CSP, the hashes against the script elements, and the structure of the parent page
#   python3 safety_check.py __TargetFile__ --master __MasterFile__
#       さらに、モジュールをマスター（作者が公開した、同じ版で同じ言語のテンプレート）と比べる
#       Also compares the module with the master (the template of the same version and language published by the author)
#   python3 safety_check.py __TargetFile__ --master __MasterFile__ --addon-master __AddonMasterFile__
#       さらに、アドオンをマスター（同じ言語の版）と比べる。--addon-master は複数指定できる
#       Also compares add-ons with their masters (the edition of the same language). --addon-master can be given more than once
#   python3 safety_check.py __TargetFile__ --update-csp
#       CSP の script-src を、ファイルの中の script 要素のハッシュ値で書き換えてから調べる（作る人が使う）
#       Rewrites script-src of the CSP with the hashes of the script elements in the file, then checks (for authors)
# 終了ステータス: すべて合っていれば 0、どれかが違えば 1
# Exit status: 0 if everything matches, 1 otherwise
# このスクリプトとマスターが本物かは、このスクリプトでは確かめない。OS に付いているコマンドでファイル全体の SHA-256 を計算し、リリースの一覧 Sandbako_SHA-256_list.txt の値と比べる。
# 一覧が本物かは、一覧のファイルの SHA-256 を、記事に載った値と比べて確かめる（Sandbako_check_procedure.md の手順A）
# Whether this script and the master are genuine is not checked by this script. Compute the whole-file SHA-256 with a command that comes with the OS, and compare it with the value in the release list Sandbako_SHA-256_list.txt.
# Whether the list is genuine is confirmed by comparing the SHA-256 of the list file with the value in the article (step A of Sandbako_check_procedure.md)
#
# ライセンス / License:
#   MIT License
#   Copyright (c) 2027 Takakiri
#
#   Permission is hereby granted, free of charge, to any person obtaining a copy
#   of this software and associated documentation files (the "Software"), to deal
#   in the Software without restriction, including without limitation the rights
#   to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
#   copies of the Software, and to permit persons to whom the Software is
#   furnished to do so, subject to the following conditions:
#
#   The above copyright notice and this permission notice shall be included in all
#   copies or substantial portions of the Software.
#
#   THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#   IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#   FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
#   AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
#   LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
#   OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
#   SOFTWARE.

import argparse
import base64
import difflib
import hashlib
import re
import sys

#region: Main

def main():
    arguments = parse_arguments()
    text = read_text(arguments.target)
    if arguments.update_csp:
        text = updated_csp_text(text)
        write_text(arguments.target, text)
        print("[更新 / Updated] CSP の script-src を書き換えました / Rewrote script-src of the CSP")

    results = check_file(text)
    if arguments.master is not None:
        results += compare_with_master(text, read_text(arguments.master))
    results += compare_addons(text, [ read_text(path) for path in arguments.addon_master ])

    for kind, message in results:
        print("[" + kind + "] " + message)
    failed = [kind for kind, message in results if kind == "NG"]

    if failed:
        sys.exit(1)
    sys.exit(0)


def parse_arguments():
    parser = argparse.ArgumentParser(description="Sandbako 3.0 のチェック / Check for Sandbako 3.0")
    parser.add_argument("target", help="調べるファイル / File to check")
    parser.add_argument("--master", help="マスターのテンプレート / Master template")
    parser.add_argument("--update-csp", action="store_true", help="CSP のハッシュ値を書き換える / Rewrite the CSP hashes")
    parser.add_argument("--addon-master", action="append", default=[], help="アドオンのマスター。複数指定できる / Master of an add-on. Can be given more than once")
    return parser.parse_args()

#endregion:

#region: Checks

RESOURCE_HINTS = ( "dns-prefetch", "preconnect" )

def check_file(text):
    # マスターが無くても調べられることを調べる。結果は (種類, 文) の配列。種類は "OK"、"NG"、"警告 / Warning"、"情報 / Info"。警告は終了ステータスを変えない
    # Checks what can be checked without the master. Returns a list of (kind, message). kind is "OK", "NG", a warning, or information. Warnings do not change the exit status
    results = []
    blocks = module_blocks(text)
    if blocks is None:
        return [("NG", "Sandbako 3.0 の head の塊と body の塊が見つかりません / The head and body blocks of Sandbako 3.0 were not found")]

    results.append(("情報 / Info", "モジュール / Module: " + blocks["label"]))
    for name, label, block in addon_blocks(text):
        results.append(("情報 / Info", "アドオン / Add-on: " + label))
    results += check_csp(text, blocks)
    results += check_structure(text, blocks)
    results += check_output_routes(text, blocks)
    results += check_resource_hints(text, blocks)
    results += check_page_colors(blocks)
    return results


def check_csp(text, blocks):
    # CSP が 1つだけ head の塊の中にあり、形がテンプレートと同じで、ハッシュ値が script 要素と 1対1 で一致するかを調べる
    # Checks that there is exactly one CSP inside the head block, that its form matches the template, and that its hashes match the script elements one to one
    results = []
    metas = csp_metas(remove_comments(text))
    if len(metas) != 1:
        return [("NG", "CSP の meta 要素が 1つではありません（" + str(len(metas)) + " 個） / There is not exactly one CSP meta element (" + str(len(metas)) + ")")]
    if len(csp_metas(remove_comments(blocks["head"]))) != 1:
        results.append(("NG", "CSP の meta 要素が head の塊の中にありません / The CSP meta element is not inside the head block"))

    content = metas[0]
    match = re.fullmatch(r"default-src 'none'; script-src ((?:'sha256-[A-Za-z0-9+/=]+' ?)+); style-src 'unsafe-inline'; frame-src 'self'; form-action 'none'; base-uri 'none'", content)
    if match is None:
        results.append(("NG", "CSP の形がテンプレートと違います / The form of the CSP differs from the template: " + content))
        return results
    results.append(("OK", "CSP の形はテンプレートと同じで、違うのはハッシュ値だけです / The CSP has the template form; only the hashes differ"))

    listed = set(match.group(1).split())
    expected = set(script_hashes(text))
    extra = listed - expected
    missing = expected - listed

    if extra:
        results.append(("NG", "CSP に、どの script 要素とも対応しないハッシュ値があります / The CSP has hashes that match no script element: " + " ".join(sorted(extra))))
    if missing:
        results.append(("NG", "CSP に、ハッシュ値が無い script 要素があります（その要素は動きません） / Some script elements have no hash in the CSP (they do not run): " + " ".join(sorted(missing))))
    if not extra and not missing:
        results.append(("OK", "CSP のハッシュ値は、script 要素と 1対1 で一致します（" + str(len(expected)) + " 個） / The CSP hashes match the script elements one to one (" + str(len(expected)) + ")"))
    return results


def check_structure(text, blocks):
    # 親のページに、モジュールと template（id="safety-app"）のほかに何も無いかを調べる
    # Checks that the parent page has nothing but the module and the template (id="safety-app")
    results = []
    outside = text.replace(blocks["head"], "", 1).replace(blocks["body"], "", 1)
    for name, label, block in addon_blocks(text):
        outside = outside.replace(block, "", 1)
    start = outside.find('<template id="safety-app">')
    end = outside.rfind("</template>")
    if start < 0  or  end < start  or  outside.count('<template id="safety-app">') != 1:
        return [("NG", 'template（id="safety-app"）が 1つではありません / There is not exactly one template (id="safety-app")')]

    rest = remove_comments(outside[:start] + outside[end + len("</template>"):])
    html_tag = re.search(r"<html\b[^>]*>", rest)
    if html_tag is None  or  'translate="no"' not in html_tag.group(0)  or  'spellcheck="false"' not in html_tag.group(0):
        results.append(("NG", 'html 要素に translate="no" と spellcheck="false" がありません / The html element lacks translate="no" and spellcheck="false"'))
    else:
        results.append(("OK", 'html 要素に translate="no" と spellcheck="false" があります / The html element has translate="no" and spellcheck="false"'))

    leftover = rest
    for pattern in (r"<!DOCTYPE html>", r"<html\b[^>]*>", r"</html>", r"<head>", r"</head>", r"<body\b[^>]*>", r"</body>",
                    r'<meta charset="utf-8">', r'<meta name="viewport" content="[^"]*">', r"<title>[^<]*</title>"):
        leftover = re.sub(pattern, "", leftover, count=1)
    if leftover.strip() != "":
        results.append(("NG", "親のページに、モジュール（アドオンを含む）と template のほかのものがあります / The parent page has something other than the modules (including add-ons) and the template: " + leftover.strip()[:200]))
    else:
        results.append(("OK", "親のページにあるのは、モジュール（アドオンを含む）と template（id=\"safety-app\"）だけです / The parent page has only the modules (including add-ons) and the template (id=\"safety-app\")"))
    return results


def check_page_colors(blocks):
    # body の塊の「このファイル固有: ページの色」の欄に、:root での --safety- で始まる変数の定義だけがあるかを調べる。
    # ほかの CSS（帯を隠す指定など）や、url() のような外を読み込む書き方は認めない
    # Checks that "File-specific: page colors" in the body block has only definitions of variables starting with --safety- on :root.
    # Other CSS (such as rules hiding the top bar) and forms that load from outside, such as url(), are not allowed
    slot = re.search(r"<!-- ┌─ (?:このファイル固有: ページの色|File-specific: page colors)[^\n]*-->\n(.*?)<!-- " + SLOT_END, blocks["body"], re.S)
    if slot is None:
        return [("NG", "「このファイル固有: ページの色」の欄が見つかりません / The \"File-specific: page colors\" slot was not found")]

    content = remove_comments(slot.group(1)).strip()
    if content == "":
        return [("OK", "ページの色は定義されていません（既定の色） / No page colors are defined (default colors)")]
    declaration = r"--safety-[a-z-]+\s*:\s*[#a-zA-Z0-9 ,.%()-]+;"
    match = re.fullmatch(r"<style>\s*:root\s*\{\s*(?:" + declaration + r"\s*)+\}\s*</style>", content)
    if match is None  or  re.search(r"url\s*\(|image\s*\(|@", content, re.I) is not None:
        return [("NG", "「ページの色」の欄に、:root での --safety- の変数の定義のほかのものがあります / The page colors slot has something other than --safety- variable definitions on :root: " + content[:200])]
    return [("OK", "「ページの色」の欄にあるのは、--safety- の変数の定義だけです / The page colors slot has only --safety- variable definitions")]


# アドオンの名前と、(アプリのチェック項目の行の名前か None, アプリのコードで使う依頼の名前, 行が必須か)。
# 必須でない行は、書かれていれば OK として表示する
# Add-on names and (the app check item line name or None, the request name used in the app code, whether the line is required).
# A line that is not required is shown as OK if written
ADDON_CHECK_LINES = {
    "保存": ("保存", "safetySave", True),
    "アドレス": ("アドレス", "safetyAddress", True),
    "離れるときの確認": ("離れるときの確認", "safetyLeaveConfirmation", False),
    "タブの題名": ("タブの題名", "safetyTitle", True),
}

# アプリのチェック項目の行の名前の、日本語と英語。コメントが日本語だけの版、英語だけの版、両方の版のどれでも読めるように、どちらの名前の行も読む
# The Japanese and English names of the app check item lines. Lines with either name are read, so that editions with comments in Japanese only, English only, or both can be read
CHECK_LINE_NAMES = {
    "クリップボードへのコピー": "Copy to the clipboard",
    "画面の表示": "On-screen display",
    "保存": "Save",
    "アドレス": "Address",
    "離れるときの確認": "Confirmation on leaving",
    "タブの題名": "Tab title",
}
NOT_USED = ("使わない", "Not used")

# アドオンの名前の英語（表示に使う）
# The English names of the add-ons (used in messages)
MODULE_ENGLISH_NAMES = {
    "保存": "save",
    "アドレス": "address",
    "離れるときの確認": "leave confirmation",
    "タブの題名": "tab title",
}

# 「このファイル固有」の印の、日本語と英語（正規表現）
# The Japanese and English "File-specific" marks (regular expressions)
SLOT_START = r"┌─ (?:このファイル固有|File-specific)"
SLOT_END = r"└─ (?:このファイル固有ここまで|End of file-specific)"


def check_output_routes(text, blocks):
    # template の中のアプリのコードにある出力の経路と、head の塊の「このファイル固有: アプリのチェック項目」の欄を照らし合わせる。
    # アプリのコードから経路を探すのは文字列の検索なので、組み立てて隠した書き方は見つからない（目安にとどまる）
    # Compares the output routes in the app code inside the template with the "File-specific: app check items" slot in the head block.
    # Routes are found by searching strings in the app code, so code that hides them by building strings is not found (a guide only)
    results = []
    slot = re.search(r"┌─ (?:このファイル固有: アプリのチェック項目|File-specific: app check items)[^\n]*\n(.*?)\n[ ]*" + SLOT_END, blocks["head"], re.S)
    if slot is None:
        return [("警告 / Warning", "アプリのチェック項目の欄が見つかりません / The app check items slot was not found")]

    app = template_content(text, blocks)
    copy_used = re.search(r"""execCommand\(\s*["']copy["']\s*\)|navigator\.clipboard""", app) is not None
    addon_names = [ name for name, label, block in addon_blocks(text) ]
    for module_name, (line_label, request_name, required) in ADDON_CHECK_LINES.items():
        if module_name in addon_names:
            if line_label is None:
                continue
            value = check_line_value(slot.group(1), line_label)
            if (value == ""  or  "__" in value  or  value in NOT_USED)  and  not required:
                continue
            if value == ""  or  "__" in value  or  value in NOT_USED:
                results.append(("NG", "アドオン「" + module_name + "」があるのに、アプリのチェック項目の「" + line_label + "」が書かれていません / The \"" + MODULE_ENGLISH_NAMES[module_name] + "\" add-on is present, but the \"" + CHECK_LINE_NAMES[line_label] + "\" app check item is not written"))
            else:
                results.append(("OK", "アプリのチェック項目の「" + line_label + "」が書かれています / The \"" + CHECK_LINE_NAMES[line_label] + "\" app check item is written: " + value[:60]))
        elif request_name in app:
            results.append(("警告 / Warning", "アプリのコードに依頼（" + request_name + "）があるのに、アドオン「" + module_name + "」がありません（依頼は無視されます） / The app code has requests (" + request_name + "), but the \"" + MODULE_ENGLISH_NAMES[module_name] + "\" add-on is missing (the requests are ignored)"))
    for label, used in (("クリップボードへのコピー", copy_used), ("画面の表示", True)):
        value = check_line_value(slot.group(1), label)
        if value == ""  or  "__" in value:
            if used:
                results.append(("警告 / Warning", "アプリのチェック項目の「" + label + "」が空です / The \"" + CHECK_LINE_NAMES[label] + "\" app check item is empty"))
        elif value in NOT_USED  and  used  and  label != "画面の表示":
            results.append(("警告 / Warning", "アプリのコードに「" + label + "」の処理があるのに、チェック項目は「使わない」です / The app code has \"" + CHECK_LINE_NAMES[label] + "\" but the check item says not used"))
        else:
            results.append(("OK", "アプリのチェック項目の「" + label + "」が書かれています / The \"" + CHECK_LINE_NAMES[label] + "\" app check item is written: " + value[:60]))
    return results


def check_line_value(slot_text, label):
    # アプリのチェック項目の欄から、label の行の値を返す。日本語の名前の行が無ければ、英語の名前の行を読む。どちらも無ければ空
    # Returns the value of the label line in the app check items slot. Reads the line with the English name if there is none with the Japanese name. Empty if neither
    for name in (label, CHECK_LINE_NAMES[label]):
        line = re.search(r"^[ \t]*" + re.escape(name) + r":[ \t]*(.*)$", slot_text, re.M)
        if line is not None:
            return line.group(1).strip()
    return ""


def compare_addons(text, master_texts):
    # アドオンの塊を、同じ名前のマスターの塊と比べる。アドオンには「このファイル固有」の部分が無いので、そのまま比べる
    # Compares each add-on block with the master block of the same name. Add-ons have no file-specific parts, so they are compared as is
    results = []
    masters = {}
    for master_text in master_texts:
        for name, label, block in addon_blocks(master_text):
            masters[name] = (label, block)
    for name, label, block in addon_blocks(text):
        if name not in masters:
            results.append(("情報 / Info", "アドオン「" + name + "」は、マスターと比べていません（--addon-master で指定する） / The add-on \"" + MODULE_ENGLISH_NAMES.get(name, name) + "\" was not compared with a master (specify it with --addon-master)"))
            continue
        master_label, master_block = masters[name]
        if block == master_block:
            results.append(("OK", "アドオン「" + name + "」は、マスターと同じです / The add-on \"" + MODULE_ENGLISH_NAMES.get(name, name) + "\" is the same as the master"))
            continue

        difference = list(difflib.unified_diff(master_block.split("\n"), block.split("\n"), "master", "target", lineterm="", n=1))
        results.append(("NG", "アドオン「" + name + "」がマスターと違います / The add-on \"" + MODULE_ENGLISH_NAMES.get(name, name) + "\" differs from the master:\n" + "\n".join(difference[:80])))
    return results


def check_resource_hints(text, blocks):
    # template の中のアプリのコードに、DNS への問い合わせを起こす指定（dns-prefetch、preconnect）の文字列があれば警告する。
    # 入力値を入れたホスト名を問い合わせると、値が外へ出る。CSP と sandbox では止まらず、iPhone の Safari では設定でも止められない。
    # 文字列の検索なので、組み立てて隠した書き方は見つからない（目安にとどまる）
    # Warns when the app code inside the template has the strings of hints that cause DNS queries (dns-prefetch, preconnect).
    # Querying a host name that contains an input value sends the value outside. CSP and sandbox do not stop it, and Safari on iPhone has no setting to stop it.
    # This is a string search, so code that hides them by building strings is not found (a guide only)
    results = []
    app = template_content(text, blocks)
    for hint in RESOURCE_HINTS:
        if hint in app.lower():
            results.append(("警告 / Warning", "アプリのコードに " + hint + " があります。入力値を入れたホスト名を DNS に問い合わせると、値が外へ出ます / The app code has " + hint + ". A DNS query for a host name that contains an input value sends the value outside"))
    if results == []:
        results.append(("OK", "アプリのコードに dns-prefetch と preconnect の文字列はありません（組み立てて隠した書き方は見つからない） / The app code has no dns-prefetch or preconnect strings (code that hides them by building strings is not found)"))
    return results


def template_content(text, blocks):
    # 親のページの template（id="safety-app"）の中身。見つからなければ空
    # The content of the template (id="safety-app") in the parent page. Empty if not found
    outside = text.replace(blocks["head"], "", 1).replace(blocks["body"], "", 1)
    start = outside.find('<template id="safety-app">')
    end = outside.rfind("</template>")
    if start < 0  or  end < start:
        return ""

    return outside[start + len('<template id="safety-app">'):end]


def compare_with_master(text, master_text):
    # モジュールを、「このファイル固有」の印の間を除いて、マスターと比べる
    # Compares the module with the master, excluding the lines between the "File-specific" marks
    blocks = module_blocks(text)
    master_blocks = module_blocks(master_text)
    if blocks is None  or  master_blocks is None:
        return [("NG", "モジュールが見つからないため、マスターと比べられません / Cannot compare with the master because a module was not found")]
    if blocks["label"] != master_blocks["label"]:
        return [("NG", "モジュールの版がマスターと違います / The module version differs from the master: " + blocks["label"] + " / " + master_blocks["label"])]

    lines = normalized_module(blocks).split("\n")
    master_lines = normalized_module(master_blocks).split("\n")
    if lines == master_lines:
        return [("OK", "モジュールは、「このファイル固有」の印の間を除いてマスターと同じです / The module is the same as the master, except between the \"File-specific\" marks")]

    difference = list(difflib.unified_diff(master_lines, lines, "master", "target", lineterm="", n=1))
    return [("NG", "モジュールがマスターと違います / The module differs from the master:\n" + "\n".join(difference[:80]))]

#endregion:

#region: CSP

def updated_csp_text(text):
    # CSP の script-src を、ファイルの中の script 要素のハッシュ値で書き換えた文字列を返す
    # Returns the text with script-src of the CSP rewritten to the hashes of the script elements in the file
    hashes = " ".join(script_hashes(text))
    return re.sub(r"(<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src )[^;]*(;)",
                  lambda match: match.group(1) + hashes + match.group(2), text, count=1)


def script_hashes(text):
    # CSP に載せるべきハッシュ値の配列。実行される script 要素（template の中を含む）と、モジュールが後で動かす見張りのスクリプト（id="safety-guard"）・
    # srcdoc を試すスクリプト（id="safety-probe"）の中身から作る
    # The hashes that the CSP must list, made from executed script elements (including those in the template) and the scripts the module runs later:
    # the guard script (id="safety-guard") and the srcdoc test script (id="safety-probe")
    hashes = []
    for attributes, content in script_elements(text):
        executed = re.search(r"\btype\s*=", attributes) is None  or  re.search(r'\btype="(text/javascript|module)"', attributes) is not None
        run_by_module = re.search(r'id="safety-(guard|probe)"', attributes) is not None  and  'type="text/plain"' in attributes

        if executed  or  run_by_module:
            hashes.append(csp_hash(content))
    return hashes


def csp_hash(content):
    return "'sha256-" + base64.b64encode(hashlib.sha256(content.encode("utf-8")).digest()).decode("ascii") + "'"


def csp_metas(text):
    return re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)">', text)

#endregion:

#region: HtmlText

def module_blocks(text):
    # head の塊と body の塊の文字列と、モジュールの名前と版。見つからなければ None
    # The texts of the head block and the body block, and the module name and version. None if not found
    # 印は、日本語だけの版と両方の版では日本語の行で、英語だけの版では英語の行で探す
    # The marks are found by the Japanese line in the Japanese-only and bilingual editions, and by the English line in the English-only edition
    blocks = {}
    for part in ("head", "body"):
        match = re.search(r"<!-- ━+\n\s*(Sandbako (?:(?!アドオン)[^\n（])*)（" + part + r" の塊）ここから\n.*?（" + part + r" の塊）ここまで\n(?:[^\n━]*\n)?\s*━+ -->", text, re.S)
        if match is None:
            match = re.search(r"<!-- ━+\n\s*(Sandbako (?:(?!add-on)[^\n(])*?) \(" + part + r" block\) begins\n.*?\(" + part + r" block\) ends\n\s*━+ -->", text, re.S)
        if match is None:
            return None
        blocks[part] = match.group(0)
        blocks["label"] = match.group(1)
    return blocks


def addon_blocks(text):
    # アドオンの塊の配列。要素は (名前, 名前と版, 塊の文字列)。名前は、どの言語の版でも日本語の名前（"保存" など）
    # 印は、日本語だけの版と両方の版では日本語の行で、英語だけの版では英語の行で探す
    # The list of add-on blocks. Each element is (name, name and version, block text). The name is the Japanese name in every edition
    # The marks are found by the Japanese line in the Japanese-only and bilingual editions, and by the English line in the English-only edition
    blocks = []
    japanese_names = { english: japanese for japanese, english in MODULE_ENGLISH_NAMES.items() }
    pattern = (r"<!-- ━+\n\s*(Sandbako [^\n（]*アドオン: ([^\n（]+))（body の塊）ここから\n.*?（body の塊）ここまで\n(?:[^\n━]*\n)?\s*━+ -->" +
               r"|<!-- ━+\n\s*(Sandbako [^\n(]*add-on: ([^\n(]+?)) \(body block\) begins\n.*?\(body block\) ends\n\s*━+ -->")
    for match in re.finditer(pattern, text, re.S):
        if match.group(1) is not None:
            blocks.append((match.group(2).strip(), match.group(1), match.group(0)))
        else:
            name = match.group(4).strip()
            blocks.append((japanese_names.get(name, name), match.group(3), match.group(0)))
    return blocks


def normalized_module(blocks):
    # 「このファイル固有」の印（┌─ と └─）の行の間を除いた、head の塊と body の塊
    # The head block and the body block without the lines between the "File-specific" marks (┌─ and └─)
    lines = []
    inside = False
    for line in (blocks["head"] + "\n" + blocks["body"]).split("\n"):
        if re.search(SLOT_END, line) is not None:
            inside = False
        if not inside:
            lines.append(line)
        if re.search(SLOT_START, line) is not None:
            inside = True
    return "\n".join(lines)


def script_elements(text):
    # コメントの外の script 要素の (属性, 中身) の配列
    # A list of (attributes, content) of script elements outside comments
    elements = []
    for match in re.finditer(r"<!--.*?-->|<script\b([^>]*)>(.*?)</script>", text, re.S):
        if not match.group(0).startswith("<!--"):
            elements.append((match.group(1), match.group(2)))
    return elements


def remove_comments(text):
    # script 要素の外の HTML のコメントを消す
    # Removes HTML comments outside script elements
    return re.sub(r"<!--.*?-->|(<script\b[^>]*>.*?</script>)", lambda match: match.group(1) or "", text, flags=re.S)


def read_text(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)

#endregion:

main()
