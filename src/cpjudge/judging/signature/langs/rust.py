import re

STYLE = "snake"
FULL_PROGRAM = re.compile(r"\bfn\s+main\s*\(")
TYPES = {"int": "i64", "float": "f64", "str": "String", "bool": "bool", "text": "String",
         "int[]": "Vec<i64>", "float[]": "Vec<f64>", "str[]": "Vec<String>",
         "int[][]": "Vec<Vec<i64>>", "float[][]": "Vec<Vec<f64>>", "str[][]": "Vec<Vec<String>>"}
PARAM = {"scalar": "${name}: ${type}", "list": "${name}: ${type}", "rows": "${name}: ${type}"}
STARTER = "impl Solution {\n    pub fn ${fn}(${params}) -> ${ret} {\n        \n    }\n}\n"

NEXT = "\njudge_i += 1;"
WORDS = "judge_l[judge_i].split_whitespace().map(String::from).collect()"


def _each(ty, push):
    return f"let mut ${{name}}: {ty} = Vec::new();\nfor _ in 0..(${{n}}) as usize {{\n    ${{name}}.push({push});\n    judge_i += 1;\n}}"


READ = {
    "line": "let ${name}: String = judge_l[judge_i].to_string();" + NEXT,
    "scalars": {"int": "let judge_t${k}: Vec<i64> = judge_ints(judge_l[judge_i]);" + NEXT,
                "float": "let judge_t${k}: Vec<f64> = judge_floats(judge_l[judge_i]);" + NEXT,
                "str": "let judge_t${k}: Vec<String> = " + WORDS + ";" + NEXT},
    "each": {"int": "let ${name}: i64 = judge_t${k}[${j}];", "float": "let ${name}: f64 = judge_t${k}[${j}];",
             "str": "let ${name}: String = judge_t${k}[${j}].clone();"},
    "tokens": {"int": "let ${name}: Vec<i64> = judge_ints(judge_l[judge_i]);" + NEXT,
               "float": "let ${name}: Vec<f64> = judge_floats(judge_l[judge_i]);" + NEXT,
               "str": "let ${name}: Vec<String> = " + WORDS + ";" + NEXT},
    "column": {"int": _each("Vec<i64>", "judge_l[judge_i].trim().parse().unwrap()"),
               "float": _each("Vec<f64>", "judge_l[judge_i].trim().parse().unwrap()"),
               "str": _each("Vec<String>", "judge_l[judge_i].to_string()")},
    "rows": {"int": _each("Vec<Vec<i64>>", "judge_ints(judge_l[judge_i])"),
             "float": _each("Vec<Vec<f64>>", "judge_floats(judge_l[judge_i])"),
             "str": _each("Vec<Vec<String>>", WORDS)},
    "text": r'let ${name}: String = judge_l[judge_i..].join("\n");',
}

SPLIT = "let judge_t${k}: Vec<String> = " + WORDS + ";" + NEXT
TOKEN = "judge_t${k}[${j}]"
CONV = {"int": "${s}.parse::<i64>().unwrap()", "float": "${s}.parse::<f64>().unwrap()", "str": "${s}.clone()"}
DECL = "let ${name}: ${type} = ${value};"
TEMP, CELL = "judge_r${k}", "judge_row[${j}]"
COLUMN = "let ${name}: ${type} = ${rows}.iter().map(|judge_row| ${conv}).collect();"
DROP = {"tokens": "let ${name}: ${type} = ${name}[1..].to_vec();",
        "rows": "let ${name}: ${type} = ${name}.into_iter().map(|judge_row| judge_row[1..].to_vec()).collect();"}
COUNT = "judge_out.push_str(&judge_res.len().to_string());\njudge_out.push('\\n');"

FORMAT = {"int": "${v}.to_string()", "float": 'format!("{:.${p}}", ${v})', "str": "${v}.to_string()"}
RESULT, ITEM = "judge_res", "judge_x"
SEP = "if judge_c > 0 {\n        judge_out.push(' ');\n    }\n    "
WRITE = {
    "bool": "judge_out.push_str(if judge_res { ${t} } else { ${f} });\njudge_out.push('\\n');",
    "scalar": "judge_out.push_str(&${x});\njudge_out.push('\\n');",
    "lines": "for judge_x in judge_res.iter() {\n    judge_out.push_str(&${x});\n    judge_out.push('\\n');\n}",
    "space": "for (judge_c, judge_x) in judge_res.iter().enumerate() {\n    " + SEP + "judge_out.push_str(&${x});\n}\njudge_out.push('\\n');",
    "rows": "for judge_r in judge_res.iter() {\n    for (judge_c, judge_x) in judge_r.iter().enumerate() {\n        if judge_c > 0 {\n"
            "            judge_out.push(' ');\n        }\n        judge_out.push_str(&${x});\n    }\n    judge_out.push('\\n');\n}",
}

CALL = "let judge_res = Solution::${fn}(${args});"
LOOP = ("let judge_t: usize = judge_l[judge_i].trim().parse().unwrap();\njudge_i += 1;\n"
        "for _ in 0..judge_t {\n    ${inner}\n}")

HARNESS = r'''
struct Solution;

#[allow(dead_code)]
fn judge_ints(s: &str) -> Vec<i64> {
    s.split_whitespace().map(|x| x.parse().unwrap()).collect()
}

#[allow(dead_code)]
fn judge_floats(s: &str) -> Vec<f64> {
    s.split_whitespace().map(|x| x.parse().unwrap()).collect()
}

#[allow(unused_variables, unused_mut, unused_assignments, non_snake_case)]
fn main() {
    use std::io::{Read, Write};
    let mut judge_data = String::new();
    std::io::stdin().read_to_string(&mut judge_data).unwrap();
    let judge_l: Vec<&str> = judge_data.split('\n').collect();
    let mut judge_i: usize = 0;
    let mut judge_out = String::new();
    ${body}
    std::io::stdout().write_all(judge_out.as_bytes()).unwrap();
}
'''


def combine(user, harness, name):
    return name, user.rstrip() + "\n" + harness
