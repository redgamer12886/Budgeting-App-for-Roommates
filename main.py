#testing pywebview for ui stuff, this one seems promising, its HTML based which should be cool

import webview
from pathlib import Path
import json
import os
import sys
import urllib.request
import webbrowser



from PythonClass.ApiClass import Api


VERSION = "v0.1.0"
REPO = "redgamer12886/Budgeting-App-for-Roommates"


def resourcePath(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

def checkUpdate(window):
    try:
        url = f"https://api.github.com/repos/{REPO}/releases/latest"

        #opens the url, and loads it. checks the version name
        with urllib.request.urlopen(url, timeout=5) as r:
            latest = json.load(r)
        if latest["tag_name"] != VERSION:
            #if the version name isnt this version, propmpt to update
            if window.create_confirmation_dialog("Update available", "Download the new version?? please do that unless i told you not to"):
                webbrowser.open(latest["html_url"])

    except Exception:
        pass




#title of the page
title = "is title"


#htmlFile = Path(__file__).parent / "htmlStuff" / "index.html"


#second param is an html page or url
windowObject = webview.create_window(title, resourcePath("htmlStuff/index.html"), js_api=Api())

webview.start(checkUpdate, windowObject)


