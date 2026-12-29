// AI-generated code
// Sandbako の試験用の拡張機能の、ページに入れるスクリプト。ブラウザーの設定で、拡張機能がページを読めなくなっているかを確かめるために使う。
// ページ（枠の中の文書を含む）を読めたときに、その文書の左下に赤い札を出す。読んだ内容は、札に出すだけで、どこにも送らない。
// 使い方は、Sandbako のリポジトリの test/Sandbako_manual_test.md にある
// The script that the Sandbako test extension puts into pages. It is used to check whether the browser settings keep extensions from reading a page.
// When it could read a page (including documents in frames), it shows a red label at the bottom left of that document. What it read is only shown on the label and is not sent anywhere.
// How to use it is in test/Sandbako_manual_test.md in the Sandbako repository

(function  showReadingLabel() {
    const  isTopPage = (window === window.top);
    const  inputs = document.querySelectorAll("input, textarea");
    const  heading = (document.title  ||  document.body?.innerText  ||  "").trim().slice(0, 20);
    const  label = document.createElement("div");

    label.textContent = "拡張機能が読めました / The extension could read this: "
        + (isTopPage ? "ページ / page" : "枠の中 / inside a frame")
        + "「" + heading + "」 入力欄 / input fields: " + inputs.length;
    label.style.cssText = "position: fixed; left: 0; bottom: " + (isTopPage ? "0" : "2em") + "; z-index: 2147483647; "
        + "padding: 4px 8px; background: #c00000; color: #ffffff; font: 14px sans-serif; max-width: 100%;";
    label.dataset.sandbakoPageReadingTest = isTopPage ? "page" : "frame";
    document.documentElement.append(label);
})();
