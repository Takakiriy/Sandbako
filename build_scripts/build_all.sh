#!/bin/bash
#// AI-generated code
#// Sandbako の、作られるファイル（テンプレート、アドオン、サンプルのアプリ、試験用のアプリ）をすべて作り直し、
#// CSP のハッシュ値を入れ、検査スクリプトで調べる。リポジトリのどのフォルダーから実行してもよい
#// Rebuilds all generated files of Sandbako (templates, add-ons, the sample app, and the test apps),
#// fills in the CSP hashes, and checks them with the check script. Can be run from any folder of the repository
#//     bash build_scripts/build_all.sh
#// 使い方の説明は、Sandbako_for_maintainers.html の手順1 にある
#// How to use it is explained in step 1 of Sandbako_for_maintainers.html

#region: GlobalVariables

ReleaseFolder="release_files"  #// リリースに添付するファイルのフォルダー / Folder of the files attached to a release
SampleFolder="samples"  #// サンプルのアプリのフォルダー / Folder of the sample app
TestAppFolder="test/test_apps"  #// 試験用のアプリのフォルダー / Folder of the test apps
PasswordGeneratorAppFolder="build_scripts"  #// パスワード生成アプリの元（Password_generator_app で始まる 3つのファイル）のフォルダー / Folder of the password generator app sources (three files starting with Password_generator_app)
ArticleHashFile="Sandbako_article_SHA-256.txt"  #// 記事に載せた SHA-256（HashListFile の SHA-256）を保存したファイル / File holding the SHA-256 value shown in the article (the SHA-256 of HashListFile)
HashListFile="Sandbako_SHA-256_list.txt"  #// リリースに添付するすべてのファイルの SHA-256 の一覧（ReleaseFolder の中）。記事には、このファイルの SHA-256 を載せる / List of the SHA-256 values of all files attached to a release (in ReleaseFolder). The article shows the SHA-256 of this file

#endregion:

#region: Main

function  Main() {
    local  name=""
    local  edition=""
    local  template="${ReleaseFolder}/Sandbako_safety_template"

    cd  "$( dirname "${BASH_SOURCE[0]}" )/.."  ||  Error  "ERROR: cd"  #// リポジトリのフォルダーへ移る / Move to the repository folder
    RemoveGeneratedFiles

    python3  build_scripts/build_templates.py  "${ReleaseFolder}"  > /dev/null  ||  Error  "ERROR: build_templates.py"
    for edition in  ""  "_English"  "_Japanese"; do
        CheckPage  "${template}${edition}.html"  "${template}${edition}.html"
    done

    python3  build_scripts/build_password.py  "${PasswordGeneratorAppFolder}"  "${ReleaseFolder}"  "${SampleFolder}"  > /dev/null  ||  Error  "ERROR: build_password.py"
    for edition in  ""  "_English"  "_Japanese"; do
        CheckPage  "${SampleFolder}/Password_generator${edition}.html"  "${template}${edition}.html"
    done

    python3  build_scripts/build_plain_password.py  "${SampleFolder}"  ||  Error  "ERROR: build_plain_password.py"  #// Sandbako を付けていないサンプル。Sandbako のページではないので、検査はしない / The sample without Sandbako. It is not a Sandbako page, so it is not checked
    python3  build_scripts/build_leak_test.py  "${ReleaseFolder}"  "${SampleFolder}"  ||  Error  "ERROR: build_leak_test.py"
    CheckPage  "${SampleFolder}/Leak_test_app_Japanese.html"  "${template}_Japanese.html"

    for name in  "save"  "address"  "leave_confirmation"  "title"; do
        python3  "build_scripts/build_addon_${name}.py"  "${ReleaseFolder}"  ||  Error  "ERROR: build_addon_${name}.py"
    done
    for name in  "save"  "address"  "leave"  "title"  "inner_scroll"  "link"; do
        #// 試験用のアプリを作るスクリプトは、テンプレートがあるフォルダーに書き出すので、作った後で移す
        #// The scripts that build the test apps write into the folder with the templates, so the files are moved afterwards
        python3  "build_scripts/build_${name}_test.py"  "${ReleaseFolder}"  ||  Error  "ERROR: build_${name}_test.py"
    done
    mv  "${ReleaseFolder}"/*_test_app.html  "${TestAppFolder}/"  ||  Error  "ERROR: mv test apps"
    CheckPage  "${TestAppFolder}/Save_test_app.html"  "${template}_Japanese.html"  "${ReleaseFolder}/Sandbako_addon_save_Japanese.html"
    CheckPage  "${TestAppFolder}/Address_test_app.html"  "${template}_Japanese.html"  "${ReleaseFolder}/Sandbako_addon_address_Japanese.html"
    CheckPage  "${TestAppFolder}/Leave_confirmation_test_app.html"  "${template}_Japanese.html"  "${ReleaseFolder}/Sandbako_addon_leave_confirmation_Japanese.html"
    CheckPage  "${TestAppFolder}/Title_test_app.html"  "${template}_Japanese.html"  "${ReleaseFolder}/Sandbako_addon_title_Japanese.html"
    CheckPage  "${TestAppFolder}/Inner_scroll_test_app.html"  "${template}_Japanese.html"
    CheckPage  "${TestAppFolder}/Link_test_app.html"  "${template}_Japanese.html"

    cp  "LICENSE.txt"  "${ReleaseFolder}/LICENSE.txt"  ||  Error  "ERROR: cp LICENSE.txt"  #// ライセンスの文を、リリースに添付するファイルにも入れる / Also put the license text among the files attached to a release
    echo  "built and checked"
    WriteHashList
    ShowArticleHashes
}

#endregion:

#region: BuildSteps

function  RemoveGeneratedFiles() {
    #// 作られるファイルだけを消す。同じフォルダーにある、手で直すファイル（safety_check.py など）は残す
    #// Removes only the generated files. Hand-edited files in the same folders (such as safety_check.py) are kept

    mkdir -p  "${ReleaseFolder}"  "${SampleFolder}"  "${TestAppFolder}"  ||  Error  "ERROR: mkdir"
    rm -f  "${ReleaseFolder}"/Sandbako_safety_template*.html  "${ReleaseFolder}"/Sandbako_addon_*.html  \
        "${ReleaseFolder}"/*_test_app.html  "${SampleFolder}"/Password_generator*.html  "${TestAppFolder}"/*.html  ||  Error  "ERROR: rm"
}

function  CheckPage() {
    #// ページに CSP のハッシュ値を入れ、マスターと比べて調べる。NG か警告があれば、その行を表示して止まる
    #// Fills in the CSP hashes of a page and checks it against the masters. Shows the lines and stops if there is an NG or a warning
    local  pagePath="$1"
    local  masterPath="$2"
    local  addonMasterPath="${3-""}"  #// "${3-""}" means that "$3" default is "".
    local  addonOption=( )
    local  result=""
    if [ "${addonMasterPath}" != "" ]; then
        addonOption=( "--addon-master"  "${addonMasterPath}" )
    fi
    python3  "${ReleaseFolder}/safety_check.py"  "${pagePath}"  --update-csp  > /dev/null  ||  true  #// 結果は、次の検査で調べる / The result is checked by the next check

    result="$( python3  "${ReleaseFolder}/safety_check.py"  "${pagePath}"  --master "${masterPath}"  "${addonOption[@]}"  |  grep  -e "^\[NG\]"  -e "^\[警告" )"
    if [ "${result}" != "" ]; then
        Error  "ERROR: ${pagePath}"$'\n'"${result}"
    fi
}

function  WriteHashList() {
    #// リリースに添付するすべてのファイル（一覧自身を除く）の SHA-256 の一覧を、ReleaseFolder の中の HashListFile に書く。
    #// チェックする人は、この一覧が本物かを記事の値で確かめ、ほかのファイルが本物かをこの一覧で確かめる
    #// Writes the SHA-256 list of all files attached to a release (except the list itself) into HashListFile in ReleaseFolder.
    #// People who check confirm that this list is genuine with the value in the article, and that the other files are genuine with this list
    local  hashes=""
    rm -f  "${ReleaseFolder}/${HashListFile}"  ||  Error  "ERROR: rm"
    hashes="$( cd "${ReleaseFolder}"  &&  sha256sum  * )"  ||  Error  "ERROR: sha256sum"

    echo  "${hashes}"  >  "${ReleaseFolder}/${HashListFile}"  ||  Error  "ERROR: ${HashListFile}"
}

function  ShowArticleHashes() {
    #// 記事に載せる値（HashListFile の SHA-256）を表示する。前に公開した値（ArticleHashFile）と違うときは、記事を直すよう知らせる。
    #// リリースに添付するファイルのどれかが変わると、この値も変わる
    #// Shows the value for the article (the SHA-256 of HashListFile). Tells to update the article when it differs from the published value (ArticleHashFile).
    #// This value changes when any file attached to a release changes
    local  hashes=""
    hashes="$( cd "${ReleaseFolder}"  &&  sha256sum  "${HashListFile}" )"  ||  Error  "ERROR: sha256sum"

    echo  "記事に載せる SHA-256 / SHA-256 value for the article:"
    echo  "${hashes}"
    if [ ! -e "${ArticleHashFile}" ]; then
        echo  "まだ公開していません（${ArticleHashFile} がありません） / Not published yet (no ${ArticleHashFile})"
    elif [ "${hashes}" != "$( cat  "${ArticleHashFile}" )" ]; then
        echo  "★ 記事の SHA-256 を直す必要があります。Sandbako_for_maintainers.html の手順で、新しいリリースを出してください"
        echo  "★ The SHA-256 value in the article must be updated. Publish a new release following Sandbako_for_maintainers.html"
    else
        echo  "記事の値と同じです / Same as the value in the article"
    fi
}

#endregion:

#region: ErrorHandling

function  Error() {
    local  errorMessage="${1-""}"  #// "${1-""}" means that "$1" default is "".
    if [ "${errorMessage}" == "" ]; then
        errorMessage="ERROR"
    fi

    echo  "${errorMessage}"  >&2
    exit  1
}

#endregion:

Main  "$@"
