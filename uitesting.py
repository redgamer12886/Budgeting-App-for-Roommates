#testing pywebview for ui stuff, this one seems promising, its HTML based which should be cool

import webview
from pathlib import Path



from PythonClass.ApiClass import Api



#title of the page
title = "is title"

htmlFile = Path(__file__).parent / "htmlStuff" / "index.html"

#second param is an html page or url
windowObject = webview.create_window(title, str(htmlFile), js_api=Api())

webview.start(debug=False)


