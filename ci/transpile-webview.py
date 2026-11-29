#!/usr/bin/env python3
from pathlib import Path
import os
import re
import subprocess
import sys

root = Path(os.environ["PROJECT_ROOT"])
html_path = root / "app/src/main/assets/index.html"
source = html_path.read_text(encoding="utf-8")

# Do not rewrite script terminators. HTML ends a script at the first literal </script>.
# Any </script> inside a JavaScript string/template must already be escaped as <\\/script>.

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

# Babel-transpile third-party libraries too: their UMD builds may still contain
# block-scoped declarations that Android 6's Chrome 44 WebView cannot parse.
babel_library_program = r"""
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
for output_name in ("crypto-js.js", "fflate.js"):
    library_path = assets_dir / output_name
    library_source = library_path.read_text(encoding="utf-8")
    if output_name == "fflate.js":
        # The legacy Android WebView smoke test requires an explicit window global.
        # Force the UMD browser branch to attach to window rather than relying on
        # self/global-object detection in older file:// WebView contexts.
        # Do not let a WebView-provided CommonJS/AMD shim divert the UMD
        # wrapper away from the browser global. The legacy app explicitly
        # consumes window.fflate, so force that export unconditionally.
        umd_prefix = "!function(f){typeof module!='undefined'&&typeof exports=='object'?module.exports=f():typeof define!='undefined'&&define.amd?define(f):(typeof self!='undefined'?self:this).fflate=f()}(function(){"
        forced_prefix = "!function(f){window.fflate=f()}(function(){"
        if umd_prefix not in library_source:
            raise SystemExit("fflate UMD wrapper anchor not found")
        library_source = library_source.replace(umd_prefix, forced_prefix, 1)
    result = subprocess.run(
        ["node", "-e", babel_library_program],
        input=library_source,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=os.environ.copy(),
    )
    if result.returncode:
        sys.stderr.write(result.stderr)
        raise SystemExit("Could not transpile legacy library: " + output_name)
    if output_name == "fflate.js":
        # fflate's UMD bundle exposes inflateSync for raw DEFLATE streams;
        # the DOCX importer uses the explicit inflateRawSync name.
        # Add a compatibility alias after the UMD factory assigns window.fflate.
        result.stdout += "\\n;window.fflate.inflateRawSync=window.fflate.inflateSync;\\n"
    library_path.write_text(result.stdout, encoding="utf-8")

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

# Extract each real HTML script block at its first literal closing tag.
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
