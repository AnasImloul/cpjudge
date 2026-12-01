import re

STYLE = "snake"
FULL_PROGRAM = re.compile(r"\$stdin|\bSTDIN\b|\bgets\b|\bARGF\b|\breadlines\b")
TYPES = {"int": "Integer", "float": "Float", "str": "String", "bool": "Boolean", "text": "String",
         "int[]": "Integer[]", "float[]": "Float[]", "str[]": "String[]",
         "int[][]": "Integer[][]", "float[][]": "Float[][]", "str[][]": "String[][]"}
ENTRY = r"^\s*def\s+${fn}\b"
PARAM = {"scalar": "${name}", "list": "${name}", "rows": "${name}"}
STARTER = "${doc}\ndef ${fn}(${params})\n  \nend\n"
DOC_PARAM = "# @param {${type}} ${name}"
DOC_RETURN = "# @return {${type}}"

NEXT = "\njudge_i += 1"
READ = {
    "line": "${name} = judge_l[judge_i]" + NEXT,
    "scalars": {"int": "${names}, = judge_l[judge_i].split.map(&:to_i)" + NEXT,
                "float": "${names}, = judge_l[judge_i].split.map(&:to_f)" + NEXT,
                "str": "${names}, = judge_l[judge_i].split" + NEXT},
    "tokens": {"int": "${name} = judge_l[judge_i].split.map(&:to_i)" + NEXT,
               "float": "${name} = judge_l[judge_i].split.map(&:to_f)" + NEXT,
               "str": "${name} = judge_l[judge_i].split" + NEXT},
    "column": {"int": "${name} = judge_l[judge_i, ${n}].map(&:to_i)\njudge_i += ${n}",
               "float": "${name} = judge_l[judge_i, ${n}].map(&:to_f)\njudge_i += ${n}",
               "str": "${name} = judge_l[judge_i, ${n}]\njudge_i += ${n}"},
    "rows": {"int": "${name} = judge_l[judge_i, ${n}].map { |judge_s| judge_s.split.map(&:to_i) }\njudge_i += ${n}",
             "float": "${name} = judge_l[judge_i, ${n}].map { |judge_s| judge_s.split.map(&:to_f) }\njudge_i += ${n}",
             "str": "${name} = judge_l[judge_i, ${n}].map(&:split)\njudge_i += ${n}"},
    "text": r'${name} = (judge_l[judge_i..] || []).join("\n")',
}

SPLIT = "judge_t${k} = judge_l[judge_i].split\njudge_i += 1"
TOKEN = "judge_t${k}[${j}]"
CONV = {"int": "${s}.to_i", "float": "${s}.to_f", "str": "${s}"}
DECL = "${name} = ${value}"
TEMP, CELL = "judge_r${k}", "judge_row[${j}]"
COLUMN = "${name} = ${rows}.map { |judge_row| ${conv} }"
DROP = {"tokens": "${name}.shift", "rows": "${name}.each(&:shift)"}
COUNT = "judge_out << judge_res.length.to_s"

FORMAT = {"int": "${v}.to_s", "float": "format('%.${p}f', ${v})", "str": "${v}"}
RESULT, ITEM = "judge_res", "judge_x"
WRITE = {
    "bool": "judge_out << (judge_res ? ${t} : ${f})",
    "scalar": "judge_out << ${x}",
    "lines": "judge_res.each { |judge_x| judge_out << ${x} }",
    "space": "judge_out << judge_res.map { |judge_x| ${x} }.join(' ')",
    "rows": "judge_res.each { |judge_r| judge_out << judge_r.map { |judge_x| ${x} }.join(' ') }",
}

CALL = "judge_res = ${fn}(${args})"
LOOP = "judge_t = judge_l[judge_i].to_i\njudge_i += 1\njudge_t.times do\n  ${inner}\nend"

HARNESS = r'''
judge_l = $stdin.read.split("\n", -1)
judge_i = 0
judge_out = []
${body}
$stdout.write(judge_out.empty? ? "" : judge_out.join("\n") + "\n")
'''


def combine(user, harness, name):
    return name, user.rstrip() + "\n" + harness
