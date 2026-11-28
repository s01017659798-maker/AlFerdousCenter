#!/usr/bin/env python3
from pathlib import Path
import os
import re
import subprocess
import sys

root = Path(os.environ["PROJECT_ROOT"])
html_path = root / "app/src/main/assets/index.html"
source = html_path.read_text(encoding="utf-8")

def escape_script_closers(document):
    """Escape literal closing-script text inside JavaScript strings, templates, and comments."""
    opening = re.compile(r"<script\b[^>]*>", re.I)
    output = []
    cursor = 0
    slash = chr(92)
    tick = chr(96)
    while True:
        match = opening.search(document, cursor)
        if not match:
            output.append(document[cursor:])
            break
        output.append(document[cursor:match.end()])
        i = match.end()
        contexts = [{"kind": "code"}]
        while i < len(document):
            top = contexts[-1]
            kind = top["kind"]
            if kind in ("single", "double", "template", "line_comment", "block_comment"):
                if kind in ("line_comment", "block_comment") and document[i:i+8].lower() == "</script":
                    break
                if kind in ("single", "double", "template") and document[i:i+8].lower() == "</script":
                    output.append("<" + slash + "/script")
                    i += 8
                    continue
                if kind in ("single", "double", "template"):
                    if top.get("escaped"):
                        output.append(document[i])
                        top["escaped"] = False
                        i += 1
                        continue
                    if document[i] == slash:
                        output.append(document[i])
                        top["escaped"] = True
                        i += 1
                        continue
                    if kind == "template" and document.startswith("$" + "{", i):
                        output.append("$" + "{")
                        contexts.append({"kind": "code_expr", "depth": 1})
                        i += 2
                        continue
                    if (kind == "single" and document[i] == "'") or (kind == "double" and document[i] == '"') or (kind == "template" and document[i] == tick):
                        output.append(document[i])
                        contexts.pop()
                        i += 1
                        continue
                    output.append(document[i])
                    i += 1
                    continue
                if kind == "line_comment":
                    if document[i] in (chr(10), chr(13)):
                        output.append(document[i])
                        contexts.pop()
                        i += 1
                        continue
                    output.append(document[i])
                    i += 1
                    continue
                if kind == "block_comment":
                    if document.startswith("*/", i):
                        output.append("*/")
                        contexts.pop()
                        i += 2
                        continue
                    output.append(document[i])
                    i += 1
                    continue
            else:
                if document[i:i+8].lower() == "</script":
                    break
                if document.startswith("//", i) or document.startswith("<!--", i):
                    token = "//" if document.startswith("//", i) else "<!--"
                    output.append(token)
                    contexts.append({"kind": "line_comment"})
                    i += len(token)
                    continue
                if document.startswith("/*", i):
                    output.append("/*")
                    contexts.append({"kind": "block_comment"})
                    i += 2
                    continue
                if document[i] == "'":
                    output.append(document[i])
                    contexts.append({"kind": "single"})
                    i += 1
                    continue
                if document[i] == '"':
                    output.append(document[i])
                    contexts.append({"kind": "double"})
                    i += 1
                    continue
                if document[i] == tick:
                    output.append(document[i])
                    contexts.append({"kind": "template"})
                    i += 1
                    continue
                if kind == "code_expr":
                    if document[i] == "{":
                        top["depth"] += 1
                    elif document[i] == "}":
                        top["depth"] -= 1
                        if top["depth"] == 0:
                            contexts.pop()
                output.append(document[i])
                i += 1
        if i >= len(document):
            output.append(document[i:])
            break
        close = re.match(r"</script\s*>", document[i:], re.I)
        if not close:
            raise SystemExit("Could not locate a real closing script tag after escaping embedded HTML.")
        output.append(document[i:i+close.end()])
        cursor = i + close.end()
    return "".join(output)

source = escape_script_closers(source)

# Copy ES5 browser libraries needed by the old Android 6 WebView.
node_modules = Path(os.environ["NODE_PATH"])
assets_dir = html_path.parent
library_files = {
    "core-js-polyfills.js": node_modules / "core-js-bundle" / "minified.js",
    "crypto-js.js": node_modules / "crypto-js" / "crypto-js.js",
    "fflate.js": node_modules / "fflate" / "umd" / "index.js",
}
for output_name, source_path in library_files.items():
    if not source_path.is_file():
        raise SystemExit("Required legacy WebView library missing: " + str(source_path))
    (assets_dir / output_name).write_bytes(source_path.read_bytes())

dom_polyfills = """<script>
(function(){
  if (typeof Blob !== 'undefined' && !Blob.prototype.arrayBuffer) {
    Blob.prototype.arrayBuffer = function() {
      var blob=this;
      return new Promise(function(resolve,reject){
        var reader=new FileReader();
        reader.onload=function(){resolve(reader.result);};
        reader.onerror=function(){reject(reader.error||new Error('تعذرت قراءة الملف'));};
        reader.readAsArrayBuffer(blob);
      });
    };
  }
  if (typeof TextEncoder === 'undefined') {
    window.TextEncoder=function(){};
    window.TextEncoder.prototype.encode=function(value){
      var encoded=unescape(encodeURIComponent(String(value))),out=new Uint8Array(encoded.length);
      for(var i=0;i<encoded.length;i++)out[i]=encoded.charCodeAt(i);
      return out;
    };
  }
  if (typeof TextDecoder === 'undefined') {
    window.TextDecoder=function(){};
    window.TextDecoder.prototype.decode=function(input){
      if(!input)return '';
      var bytes=input instanceof Uint8Array?input:new Uint8Array(input.buffer||input);
      var parts=[],chunk=8192;
      for(var i=0;i<bytes.length;i+=chunk)parts.push(String.fromCharCode.apply(null,bytes.subarray(i,Math.min(i+chunk,bytes.length))));
      try{return decodeURIComponent(escape(parts.join('')));}catch(e){return parts.join('');}
    };
  }
  var iterator=typeof Symbol==='function'?Symbol.iterator:null;
  if(iterator&&typeof NodeList!=='undefined'&&!NodeList.prototype[iterator])NodeList.prototype[iterator]=Array.prototype[iterator];
  if(iterator&&typeof HTMLCollection!=='undefined'&&!HTMLCollection.prototype[iterator])HTMLCollection.prototype[iterator]=Array.prototype[iterator];
  if(typeof NodeList!=='undefined'&&!NodeList.prototype.forEach)NodeList.prototype.forEach=Array.prototype.forEach;
  if(typeof HTMLCollection!=='undefined'&&!HTMLCollection.prototype.forEach)HTMLCollection.prototype.forEach=Array.prototype.forEach;
})();
</script>
"""
tags = """<script src="core-js-polyfills.js"></script>
<script src="crypto-js.js"></script>
<script src="fflate.js"></script>
""" + dom_polyfills
if 'src="core-js-polyfills.js"' in source:
    source = re.sub(r'<script src="core-js-polyfills.js"></script>\s*<script>.*?</script>\s*', '', source, count=1, flags=re.I|re.S)
first_script = re.search(r"<script\b", source, re.I)
if not first_script:
    raise SystemExit("Could not find a script marker for legacy WebView libraries.")
source = source[:first_script.start()] + tags + source[first_script.start():]

babel_program = r"""
const fs = require('fs');
const babel = require('@babel/core');
const presetEnv = require('@babel/preset-env');
const input = fs.readFileSync(0, 'utf8');
const result = babel.transformSync(input, {
  babelrc: false,
  configFile: false,
  sourceType: 'script',
  presets: [[presetEnv, {
    targets: { chrome: '44' },
    modules: false,
    bugfixes: true
  }]]
});
process.stdout.write(result.code);
"""

pattern = re.compile(r"(<script\b(?P<attrs>[^>]*)>)(?P<body>.*?)(</script\s*>)", re.I | re.S)
matches = list(pattern.finditer(source))
if not matches:
    raise SystemExit("No inline script blocks found in the Android WebView page.")

replacements = []
transformed_count = 0
env = os.environ.copy()
if not env.get("NODE_PATH"):
    raise SystemExit("NODE_PATH is required to load the installed Babel packages.")

for match in matches:
    attrs = match.group("attrs") or ""
    body = match.group("body")
    if re.search(r"\bsrc\s*=", attrs, re.I):
        continue
    script_type = re.search(r"""\btype\s*=\s*["']([^"']+)["']""", attrs, re.I)
    if script_type and script_type.group(1).lower() not in ("text/javascript", "application/javascript", "module"):
        continue
    if not body.strip():
        continue

    result = subprocess.run(
        ["node", "-e", babel_program],
        input=body,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
    )
    if result.returncode:
        sys.stderr.write(result.stderr)
        raise SystemExit(f"Could not transpile inline script block at line {source.count(chr(10), 0, match.start()) + 1}.")

    replacements.append((match.start("body"), match.end("body"), result.stdout))
    transformed_count += 1

for start, end, output in reversed(replacements):
    source = source[:start] + output + source[end:]

if transformed_count == 0:
    raise SystemExit("No executable inline JavaScript was transpiled.")

# Parse every transformed block again with Babel before writing the source.
for match in pattern.finditer(source):
    attrs = match.group("attrs") or ""
    if re.search(r"\bsrc\s*=", attrs, re.I):
        continue
    script_type = re.search(r"""\btype\s*=\s*["']([^"']+)["']""", attrs, re.I)
    if script_type and script_type.group(1).lower() not in ("text/javascript", "application/javascript", "module"):
        continue
    body = match.group("body")
    if not body.strip():
        continue
    result = subprocess.run(
        ["node", "-e", babel_program],
        input=body,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
    )
    if result.returncode:
        sys.stderr.write(result.stderr)
        raise SystemExit("Transpiled inline JavaScript failed the Babel parse check.")

html_path.write_text(source, encoding="utf-8")
print(f"Transpiled {transformed_count} inline JavaScript blocks for Android 6 WebView (Chrome 44).")
