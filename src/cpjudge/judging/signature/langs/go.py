import re

STYLE = "camel"
FULL_PROGRAM = re.compile(r"func\s+main\s*\(")
TYPES = {"int": "int", "float": "float64", "str": "string", "bool": "bool", "text": "string",
         "int[]": "[]int", "float[]": "[]float64", "str[]": "[]string",
         "int[][]": "[][]int", "float[][]": "[][]float64", "str[][]": "[][]string"}
PARAM = {"scalar": "${name} ${type}", "list": "${name} ${type}", "rows": "${name} ${type}"}
STARTER = "package main\n\nfunc ${fn}(${params}) ${ret} {\n\t\n}\n"


def _each(make, body):
    return f"${{name}} := make({make}, ${{n}})\nfor judgeC := range ${{name}} {{\n\t{body}\n\tjudgeI++\n}}"


READ = {
    "line": "${name} := judgeL[judgeI]\njudgeI++",
    "scalars": {"int": "judgeT${k} := judgeInts(judgeL[judgeI])\njudgeI++",
                "float": "judgeT${k} := judgeFloats(judgeL[judgeI])\njudgeI++",
                "str": "judgeT${k} := jstrings.Fields(judgeL[judgeI])\njudgeI++"},
    "each": "${name} := judgeT${k}[${j}]",
    "tokens": {"int": "${name} := judgeInts(judgeL[judgeI])\njudgeI++",
               "float": "${name} := judgeFloats(judgeL[judgeI])\njudgeI++",
               "str": "${name} := jstrings.Fields(judgeL[judgeI])\njudgeI++"},
    "column": {"int": _each("[]int", "${name}[judgeC], _ = jstrconv.Atoi(jstrings.TrimSpace(judgeL[judgeI]))"),
               "float": _each("[]float64", "${name}[judgeC], _ = jstrconv.ParseFloat(jstrings.TrimSpace(judgeL[judgeI]), 64)"),
               "str": _each("[]string", "${name}[judgeC] = judgeL[judgeI]")},
    "rows": {"int": _each("[][]int", "${name}[judgeC] = judgeInts(judgeL[judgeI])"),
             "float": _each("[][]float64", "${name}[judgeC] = judgeFloats(judgeL[judgeI])"),
             "str": _each("[][]string", "${name}[judgeC] = jstrings.Fields(judgeL[judgeI])")},
    "text": r'${name} := jstrings.Join(judgeL[judgeI:], "\n")',
}
SPLIT = "judgeT${k} := jstrings.Fields(judgeL[judgeI])\njudgeI++"
TOKEN = "judgeT${k}[${j}]"
CONV = {"int": "judgeAtoi(${s})", "float": "judgeAtof(${s})", "str": "${s}"}
DECL = "${name} := ${value}"
TEMP, CELL = "judgeR${k}", "judgeRow[${j}]"
COLUMN = "${name} := make(${type}, len(${rows}))\nfor judgeC, judgeRow := range ${rows} {\n\t${name}[judgeC] = ${conv}\n}"
DROP = {"tokens": "${name} = ${name}[1:]", "rows": "for judgeC := range ${name} {\n\t${name}[judgeC] = ${name}[judgeC][1:]\n}"}
COUNT = "judgeW.WriteString(jstrconv.Itoa(len(judgeRes)))\njudgeW.WriteByte('\\n')"
KEEP = "_ = ${name}"

FORMAT = {"int": "jstrconv.Itoa(${v})", "float": "jstrconv.FormatFloat(${v}, 'f', ${p}, 64)", "str": "${v}"}
RESULT, ITEM = "judgeRes", "judgeX"
SEP = "if judgeC > 0 {\n\t\tjudgeW.WriteByte(' ')\n\t}\n\t"
WRITE = {
    "bool": "if judgeRes {\n\tjudgeW.WriteString(${t})\n} else {\n\tjudgeW.WriteString(${f})\n}\njudgeW.WriteByte('\\n')",
    "scalar": "judgeW.WriteString(${x})\njudgeW.WriteByte('\\n')",
    "lines": "for _, judgeX := range judgeRes {\n\tjudgeW.WriteString(${x})\n\tjudgeW.WriteByte('\\n')\n}",
    "space": "for judgeC, judgeX := range judgeRes {\n\t" + SEP + "judgeW.WriteString(${x})\n}\njudgeW.WriteByte('\\n')",
    "rows": "for _, judgeR := range judgeRes {\n\tfor judgeC, judgeX := range judgeR {\n\t\tif judgeC > 0 {\n\t\t\tjudgeW.WriteByte(' ')\n"
            "\t\t}\n\t\tjudgeW.WriteString(${x})\n\t}\n\tjudgeW.WriteByte('\\n')\n}",
}

CALL = "judgeRes := ${fn}(${args})"
LOOP = ("judgeT, _ := jstrconv.Atoi(jstrings.TrimSpace(judgeL[judgeI]))\njudgeI++\n"
        "for judgeCase := 0; judgeCase < judgeT; judgeCase++ {\n\t${inner}\n}")

HARNESS = r'''
func judgeInts(s string) []int {
	f := jstrings.Fields(s)
	r := make([]int, len(f))
	for i, x := range f {
		r[i], _ = jstrconv.Atoi(x)
	}
	return r
}

func judgeFloats(s string) []float64 {
	f := jstrings.Fields(s)
	r := make([]float64, len(f))
	for i, x := range f {
		r[i], _ = jstrconv.ParseFloat(x, 64)
	}
	return r
}

func judgeAtoi(s string) int {
	v, _ := jstrconv.Atoi(jstrings.TrimSpace(s))
	return v
}

func judgeAtof(s string) float64 {
	v, _ := jstrconv.ParseFloat(jstrings.TrimSpace(s), 64)
	return v
}

func main() {
	judgeRaw, _ := jio.ReadAll(jos.Stdin)
	judgeL := jstrings.Split(string(judgeRaw), "\n")
	judgeI := 0
	judgeW := jbufio.NewWriterSize(jos.Stdout, 1<<16)
	defer judgeW.Flush()
	${body}
	_ = judgeI
}

var _ = jstrconv.Itoa
var _ = jstrings.Split
var _ = jbufio.NewWriter
var _ = jio.ReadAll
var _ = jos.Stdin
'''

HEADER = ('package main\n\nimport (\n\tjbufio "bufio"\n\tjio "io"\n\tjos "os"\n\tjstrconv "strconv"\n'
          '\tjstrings "strings"\n)\n\n')


def combine(user, harness, name):
    # Our package clause and aliased imports go first; //line keeps errors on the user's line numbers.
    user = re.sub(r"^[ \t]*package[ \t]+main[ \t]*$", "", user, count=1, flags=re.M)
    return name, f"{HEADER}//line {name}:1\n{user.rstrip()}\n{harness}"
