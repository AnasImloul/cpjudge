import re

STYLE = "camel"
FULL_PROGRAM = re.compile(r"readFileSync\s*\(\s*(?:0|[\"']/dev/stdin)|process\.stdin")
TYPES = {"int": "number", "float": "number", "str": "string", "bool": "boolean", "text": "string",
         "int[]": "number[]", "float[]": "number[]", "str[]": "string[]",
         "int[][]": "number[][]", "float[][]": "number[][]", "str[][]": "string[][]"}
ENTRY = r"\b(?:function\s+${fn}\b|(?:var|let|const)\s+${fn}\s*=)"
PARAM = {"scalar": "${name}", "list": "${name}", "rows": "${name}"}
STARTER = "/**\n${doc}\n */\nvar ${fn} = function(${params}) {\n    \n};\n"
DOC_PARAM = " * @param {${type}} ${name}"
DOC_RETURN = " * @return {${type}}"

SLICE = "judgeL.slice(judgeI, judgeI + ${n})"
READ = {
    "line": "const ${name} = judgeL[judgeI++];",
    "scalars": {"int": "const [${names}] = judgeNums(judgeL[judgeI++]);",
                "float": "const [${names}] = judgeNums(judgeL[judgeI++]);",
                "str": "const [${names}] = judgeStrs(judgeL[judgeI++]);"},
    "tokens": {"int": "const ${name} = judgeNums(judgeL[judgeI++]);",
               "float": "const ${name} = judgeNums(judgeL[judgeI++]);",
               "str": "const ${name} = judgeStrs(judgeL[judgeI++]);"},
    "column": {"int": f"const ${{name}} = {SLICE}.map(Number);\njudgeI += ${{n}};",
               "float": f"const ${{name}} = {SLICE}.map(Number);\njudgeI += ${{n}};",
               "str": f"const ${{name}} = {SLICE};\njudgeI += ${{n}};"},
    "rows": {"int": f"const ${{name}} = {SLICE}.map((s) => judgeNums(s));\njudgeI += ${{n}};",
             "float": f"const ${{name}} = {SLICE}.map((s) => judgeNums(s));\njudgeI += ${{n}};",
             "str": f"const ${{name}} = {SLICE}.map((s) => judgeStrs(s));\njudgeI += ${{n}};"},
    "text": r'const ${name} = judgeL.slice(judgeI).join("\n");',
}

SPLIT = "const judgeT${k} = judgeStrs(judgeL[judgeI++]);"
TOKEN = "judgeT${k}[${j}]"
CONV = {"int": "Number(${s})", "float": "Number(${s})", "str": "${s}"}
DECL = "const ${name} = ${value};"
TEMP, CELL = "judgeR${k}", "judgeRow[${j}]"
COLUMN = "const ${name} = ${rows}.map((judgeRow) => ${conv});"
DROP = {"tokens": "${name}.shift();", "rows": "${name}.forEach((judgeRow) => judgeRow.shift());"}
COUNT = "judgeOut.push(String(judgeRes.length));"

FORMAT = {"int": "String(${v})", "float": "${v}.toFixed(${p})", "str": "${v}"}
RESULT, ITEM = "judgeRes", "judgeX"
WRITE = {
    "bool": "judgeOut.push(judgeRes ? ${t} : ${f});",
    "scalar": "judgeOut.push(${x});",
    "lines": "for (const judgeX of judgeRes) judgeOut.push(${x});",
    "space": 'judgeOut.push(judgeRes.map((judgeX) => ${x}).join(" "));',
    "rows": 'for (const judgeR of judgeRes) judgeOut.push(judgeR.map((judgeX) => ${x}).join(" "));',
}

CALL = "const judgeRes = ${fn}(${args});"
LOOP = "const judgeT = Number(judgeL[judgeI++]);\nfor (let judgeCase = 0; judgeCase < judgeT; judgeCase++) {\n  ${inner}\n}"

BODY = r'''  let judgeI = 0;
  const judgeStrs = (s) => (s.trim() ? s.trim().split(/\s+/) : []);
  const judgeNums = (s) => judgeStrs(s).map(Number);
  const judgeOut = [];
  ${body}
  const judgeText = judgeOut.length ? judgeOut.join("\n") + "\n" : "";'''

HARNESS = r'''
;(() => {
  const judgeL = require("fs").readFileSync(0, "utf8").split("\n");
''' + BODY + r'''
  process.stdout.write(judgeText);
})();
'''


def combine(user, harness, name):
    return name, user.rstrip() + "\n" + harness
