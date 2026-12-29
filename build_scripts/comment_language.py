# AI-generated code
# HTML のページのコメントから、日本語だけ、または英語だけを残す。日本語と英語の両方を書いた元から、日本語版と英語版を作るために使う。
# Keeps only the Japanese or only the English in the comments of an HTML page. Used to make the Japanese and English editions from a source written in both.
#
# コメントの中の行の分け方（機械的に分ける）:
# How lines in comments are divided (mechanically):
#   - 日本語の文字（かな、漢字、全角の記号）がある行は、日本語の行。ただし「日本語 / English」の形の行は、空白で挟んだ / の左が日本語、右が英語
#     A line with Japanese characters (kana, kanji, full-width symbols) is a Japanese line. A line in the form "Japanese / English" has Japanese left of the spaced / and English right of it
#   - 日本語の文字が無く、英語の文（空白 1つで区切られた英単語が続く。または、行が「Word:」で始まる）がある行は、英語の行
#     A line with no Japanese characters and with English prose (English words separated by one space, or a line starting with "Word:") is an English line
#   - それ以外の行（罫線、コードのサンプル）は、どちらの言語にも残す。日本語の文字が無く、; { } のどれかで終わる行は、コードのサンプルとして扱う
#     Other lines (rules, code samples) are kept in both languages. A line with no Japanese characters that ends with ; { or } is treated as a code sample
#   - 英語の行を示す印 COMMON_MARKS のどれかで始まる行は、どちらの言語にも残す
#     A line starting with one of COMMON_MARKS is kept in both languages
import re

JAPANESE = re.compile(r"[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]")
ENGLISH_PROSE = re.compile(r"[A-Za-z]{2,},? [a-z]{3,}|^\W*[A-Z][A-Za-z-]*:( |$)")
CODE_SAMPLE = re.compile(r"[;{}]\)?;?$")
BULLET = re.compile(r"^(\s*)((?:- |┌─ |└─ |\d+\. )?)")
COMMON_MARKS = ("AI-generated code",)

#region: Main

def select(
    # ページのコメントから、language の言語だけを残したページを返す
    # Returns the page with only the language kept in its comments
    page,      # HTML のページ全体 / The whole HTML page
    language,  # "ja" か "en" / "ja" or "en"
):
    output = []
    position = 0
    pattern = re.compile(r"<!--|<script\b[^>]*>|<style\b[^>]*>")
    while True:
        match = pattern.search(page, position)
        if match is None:
            output.append(page[position:])
            break
        output.append(page[position:match.start()])
        if match.group(0) == "<!--":
            end = page.index("-->", match.start()) + 3
            output.append(select_block(page[match.start():end], "<!--", "-->", language))
        elif match.group(0).startswith("<script"):
            end = page.index("</script>", match.end())
            output.append(match.group(0) + select_in_script(page[match.end():end], language))
        else:
            end = page.index("</style>", match.end())
            output.append(match.group(0) + select_in_style(page[match.end():end], language))
        position = end

    return remove_emptied_lines("".join(output))

#endregion:

#region: Parts

# 著作権の表示があるコメントの印。この印があるコメントは、ライセンスの条件なので、どの言語の版にも、そのまま残す
# The mark of a comment with a copyright notice. A comment with this mark is kept as is in every language edition, because the license requires it
LICENSE_MARK = "Copyright (c)"

REMOVED = "\u0000removed\u0000"  # 消したコメントの跡。行に跡だけが残ったら、その行ごと消す / The trace of a removed comment. A line left with only the trace is removed


def remove_emptied_lines(text):
    lines = []
    for line in text.split("\n"):
        if REMOVED in line:
            line = line.replace(REMOVED, "").rstrip()
            if line.strip() == "":
                continue
        lines.append(line)
    return "\n".join(lines)


def select_in_style(css, language):
    return re.sub(r"/\*.*?\*/", lambda match: select_block(match.group(0), "/*", "*/", language), css, flags=re.S)


def select_in_script(code, language):
    # JavaScript のコードの、行のコメント（//）と範囲のコメント（/* */）を選ぶ。文字列と正規表現の中は変えない
    # Selects line comments (//) and block comments (/* */) in JavaScript code. Does not change the inside of strings and regular expressions
    output = []
    position = 0
    for start, end in script_comments(code):
        output.append(code[position:start])
        comment = code[start:end]
        if comment.startswith("/*"):
            output.append(select_block(comment, "/*", "*/", language))
        else:
            kept = select_line(comment[2:], language, True)
            output.append(REMOVED if kept is None else "//" + kept)
        position = end
    output.append(code[position:])
    return lift_continuations("".join(output))


def lift_continuations(code):
    # 行末のコメントが消え、次の行が同じ桁から始まるコメントだけの行なら、そのコメントを行末に上げる
    # When a trailing comment was removed and the next line is only a comment starting at the same column, lifts that comment to the trailing position
    lines = code.split("\n")
    result = []
    index = 0
    while index < len(lines):
        line = lines[index]
        column = line.find(REMOVED)
        if column > 0  and  line[:column].strip() != ""  and  index + 1 < len(lines):
            following = lines[index + 1]
            if following[:column].strip() == ""  and  following[column:column + 2] == "//"  and  line[column + len(REMOVED):].strip() == "":
                result.append(line[:column] + following[column:])
                index += 2
                continue
        result.append(line)
        index += 1
    return "\n".join(result)


def script_comments(code):
    # JavaScript のコードの中のコメントの (開始, 終了) の配列。文字列、テンプレート文字列、正規表現の中の // は数えない
    # A list of (start, end) of comments in JavaScript code. // inside strings, template strings, and regular expressions is not counted
    comments = []
    index = 0
    last_significant = ""
    while index < len(code):
        character = code[index]
        pair = code[index:index + 2]
        if pair == "//":
            end = code.find("\n", index)
            end = len(code) if end < 0 else end
            comments.append((index, end))
            index = end
        elif pair == "/*":
            end = code.index("*/", index) + 2
            comments.append((index, end))
            index = end
        elif character in "\"'`":
            index = skip_quoted(code, index, character)
            last_significant = character
        elif character == "/"  and  starts_regular_expression(code, index, last_significant):
            index = skip_regular_expression(code, index)
            last_significant = "/"
        else:
            if not character.isspace():
                last_significant = character
            index += 1
    return comments


def starts_regular_expression(code, index, last_significant):
    # code[index] の / が、割り算ではなく正規表現の始まりか。直前が演算子や開きカッコ（=> の > を含む）か、return などの語なら、正規表現
    # Whether the / at code[index] starts a regular expression, not a division. It does when preceded by an operator or an opening bracket (including the > of =>), or by a word such as return
    if last_significant == ""  or  last_significant in "(,=:[!&|?{};>+-*%<~^":
        return True
    return re.search(r"\b(?:return|typeof|case|in|of|void|do|else)\s*$", code[:index]) is not None


def skip_quoted(code, index, quote):
    index += 1
    while index < len(code)  and  code[index] != quote:
        index += 2 if code[index] == "\\" else 1
    return index + 1


def skip_regular_expression(code, index):
    index += 1
    in_class = False
    while index < len(code)  and  (code[index] != "/"  or  in_class):
        if code[index] == "\\":
            index += 1
        elif code[index] == "[":
            in_class = True
        elif code[index] == "]":
            in_class = False
        index += 1
    return index + 1

#endregion:

#region: Lines

def kind_of(line):
    # 行の種類。"ja"、"en"、"common"、または ("mixed", 日本語の側, 英語の側)
    # The kind of a line: "ja", "en", "common", or ("mixed", Japanese side, English side)
    text = line.strip()
    if text.startswith(COMMON_MARKS):
        return "common"
    if JAPANESE.search(text) is None:
        if CODE_SAMPLE.search(text) is not None:
            return "common"
        return "en" if ENGLISH_PROSE.search(text) is not None else "common"

    for match in re.finditer(r" / ", line):
        left, right = line[:match.start()], line[match.end():]
        if JAPANESE.search(left) is not None  and  JAPANESE.search(right) is None  and  re.search(r"[A-Za-z]", right) is not None:
            return ("mixed", left, right)
    return "ja"


def select_line(line, language, keep_leading):
    # 1行のコメントの中身から language の側を返す。残すものが無ければ None
    # Returns the language side of a one-line comment body. None if nothing is kept
    kind = kind_of(line)
    if kind == "common"  or  kind == language:
        return line
    if isinstance(kind, tuple):
        if language == "ja":
            return kind[1].rstrip()
        prefix = BULLET.match(kind[1])
        leading = prefix.group(0) if keep_leading else ""
        return leading + kind[2].strip()
    return None


def select_block(comment, opening, closing, language):
    # 範囲のコメント（<!-- --> か /* */）から language の行だけを残す。残す行が無ければ、消した跡を返す
    # Keeps only the language lines of a block comment (<!-- --> or /* */). Returns the removal trace if no line is kept
    if LICENSE_MARK in comment:
        return comment
    lines = comment[len(opening):-len(closing)].split("\n")
    kept = []
    has_language_line = False
    pending_bullet = None
    for number, line in enumerate(lines):
        kind = kind_of(line)
        if kind == "common"  or  kind == language:
            text = line
            has_language_line = has_language_line  or  kind == language
            if pending_bullet is not None  and  kind == "en":
                indent = len(line) - len(line.lstrip())
                if indent == len(pending_bullet):
                    text = pending_bullet + line.lstrip()
                pending_bullet = None
            kept.append((number, text))
        elif isinstance(kind, tuple):
            has_language_line = True
            if language == "ja":
                kept.append((number, kind[1].rstrip()))
            else:
                kept.append((number, BULLET.match(kind[1]).group(0) + kind[2].strip()))
            pending_bullet = None
        elif kind == "ja"  and  language == "en":
            bullet = BULLET.match(line)
            if bullet.group(2) != "":
                pending_bullet = bullet.group(0)

    if not has_language_line:
        if all(kind_of(line) == "common" for line in lines):
            return comment
        return REMOVED

    texts = [text for number, text in kept]
    if kept[0][0] != 0:
        texts[0] = " " + texts[0].lstrip()
    if kept[-1][0] != len(lines) - 1:
        texts[-1] = texts[-1].rstrip() + " "
    elif not texts[-1].endswith(" ")  and  texts[-1].strip() != "":
        texts[-1] = texts[-1] + " "
    return opening + "\n".join(texts) + closing

#endregion:
