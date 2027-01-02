#testing pywebview for ui stuff, this one seems promising, its HTML based which should be cool

import webview
from pathlib import Path
import json
import os
import sys
import urllib.request
import webbrowser
import shutil
import ssl
import certifi

from PythonClass.ApiClass import Api


VERSION = "v0.1.5"
REPO = "redgamer12886/Budgeting-App-for-Roommates"





# makes sure that the app can access the internet and download the latest version of the app, even if the user has a self signed certificate
context = ssl.create_default_context(cafile=certifi.where())
urllib.request.install_opener(urllib.request.build_opener(urllib.request.HTTPSHandler(context=context)))









def resourcePath(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

def checkUpdate(window):
    if not getattr(sys, "frozen", False):
        return  # never replace python.exe when running from VS Code

    exe = sys.executable
    new, old = exe + ".new", exe + ".old"
    try:
        if os.path.exists(old):
            os.remove(old)  # leftover from the last update

        url = f"https://api.github.com/repos/{REPO}/releases/latest"
        with urllib.request.urlopen(url, timeout=5) as r:
            latest = json.load(r)
        if latest["tag_name"] == VERSION:
            return
        if not window.create_confirmation_dialog("Update available", "Please install, unless i told you not to"):
            return

        asset = next(a for a in latest["assets"] if a["name"].endswith(".exe"))
        urllib.request.urlretrieve(asset["browser_download_url"], new)
        if os.path.getsize(new) != asset["size"]:
            raise OSError("Incomplete download")

        os.rename(exe, old)  # Windows lets you rename a running exe
        try:
            os.rename(new, exe)
        except OSError:
            os.rename(old, exe)  # put the original back
            raise

        window.create_confirmation_dialog("Updated", "The app will now close. Open it again to finish.")
        window.destroy()
    except Exception as e:
        print("update failed:", e)




#title of the page
title = "is title"


#htmlFile = Path(__file__).parent / "htmlStuff" / "index.html"



cache =os.path.join(os.environ["APPDATA"], "pywebview", "EBWebView", "Default", "Cache") # So much googling to find this..... 
shutil.rmtree(cache, ignore_errors=True)  # Clear the cache to avoid loading old content


#second param is an html page or url
windowObject = webview.create_window(title, resourcePath("htmlStuff/index.html"), js_api=Api())




webview.start(checkUpdate, windowObject, private_mode=False)


