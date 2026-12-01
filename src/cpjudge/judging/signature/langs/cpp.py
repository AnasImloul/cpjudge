import re

from ....infra.langs.registry import INCLUDE

STYLE = "camel"
FULL_PROGRAM = re.compile(r"\bmain\s*\(")
TYPES = {"int": "ll", "float": "double", "str": "string", "bool": "bool", "text": "string",
         "int[]": "vector<ll>", "float[]": "vector<double>", "str[]": "vector<string>",
         "int[][]": "vector<vector<ll>>", "float[][]": "vector<vector<double>>", "str[][]": "vector<vector<string>>"}
ALIASES = [("ll", "long long"), ("ull", "unsigned long long"), ("ld", "long double"), ("pii", "pair<int, int>"),
           ("pll", "pair<long long, long long>"), ("vi", "vector<int>"), ("vll", "vector<long long>"),
           ("vvi", "vector<vector<int>>"), ("vvll", "vector<vector<long long>>"), ("vb", "vector<bool>"),
           ("vs", "vector<string>")]
MACROS = [("all(x)", "(x).begin(), (x).end()"), ("rall(x)", "(x).rbegin(), (x).rend()"), ("sz(x)", "((int)(x).size())")]
SHORTHANDS = ALIASES + MACROS
SHORTHAND_NOTE = "Every standard header is included, with using namespace std."
PARAM = {"scalar": "${type} ${name}", "list": "${type}& ${name}", "rows": "${type}& ${name}"}
STARTER = "class Solution {\npublic:\n    ${ret} ${fn}(${params}) {\n        \n    }\n};\n"

LOOP = "for (long long judge_c = 0; judge_c < (${n}); ++judge_c) "
READ = {
    "line": "string ${name} = judge_L[judge_i++];",
    "scalars": {"int": "auto judge_t${k} = judge_ll(judge_L[judge_i++]);",
                "float": "auto judge_t${k} = judge_d(judge_L[judge_i++]);",
                "str": "auto judge_t${k} = judge_s(judge_L[judge_i++]);"},
    "each": {"int": "long long ${name} = judge_t${k}[${j}];", "float": "double ${name} = judge_t${k}[${j}];",
             "str": "string ${name} = judge_t${k}[${j}];"},
    "tokens": {"int": "vector<long long> ${name} = judge_ll(judge_L[judge_i++]);",
               "float": "vector<double> ${name} = judge_d(judge_L[judge_i++]);",
               "str": "vector<string> ${name} = judge_s(judge_L[judge_i++]);"},
    "column": {"int": "vector<long long> ${name};\n" + LOOP + "${name}.push_back(strtoll(judge_L[judge_i++].c_str(), nullptr, 10));",
               "float": "vector<double> ${name};\n" + LOOP + "${name}.push_back(strtod(judge_L[judge_i++].c_str(), nullptr));",
               "str": "vector<string> ${name};\n" + LOOP + "${name}.push_back(judge_L[judge_i++]);"},
    "rows": {"int": "vector<vector<long long>> ${name};\n" + LOOP + "${name}.push_back(judge_ll(judge_L[judge_i++]));",
             "float": "vector<vector<double>> ${name};\n" + LOOP + "${name}.push_back(judge_d(judge_L[judge_i++]));",
             "str": "vector<vector<string>> ${name};\n" + LOOP + "${name}.push_back(judge_s(judge_L[judge_i++]));"},
    "text": "string ${name};\nfor (size_t judge_c = judge_i; judge_c < judge_L.size(); ++judge_c) "
            r"{ if (judge_c > judge_i) ${name} += '\n'; ${name} += judge_L[judge_c]; }",
}

SPLIT = "auto judge_t${k} = judge_s(judge_L[judge_i++]);"
TOKEN = "judge_t${k}[${j}]"
CONV = {"int": "stoll(${s})", "float": "stod(${s})", "str": "${s}"}
DECL = "${type} ${name} = ${value};"
TEMP, CELL = "judge_r${k}", "judge_row[${j}]"
COLUMN = "${type} ${name};\nfor (auto& judge_row : ${rows}) ${name}.push_back(${conv});"
DROP = {"tokens": "${name}.erase(${name}.begin());",
        "rows": "for (auto& judge_row : ${name}) judge_row.erase(judge_row.begin());"}
COUNT = r"cout << judge_res.size() << '\n';"

FORMAT = {"int": "${v}", "float": "${v}", "str": "${v}"}
RESULT, ITEM = "judge_res", "judge_x"
OPEN = "ostringstream judge_o;\njudge_o << fixed << setprecision(${p});\n"
WRITE = {
    "bool": r"cout << (judge_res ? ${t} : ${f}) << '\n';",
    "scalar": r"cout << fixed << setprecision(${p}) << ${x} << '\n';",
    "lines": OPEN + r"for (auto& judge_x : judge_res) judge_o << ${x} << '\n';" "\ncout << judge_o.str();",
    "space": OPEN + "for (size_t judge_c = 0; judge_c < judge_res.size(); ++judge_c) "
             r"{ if (judge_c) judge_o << ' '; judge_o << judge_res[judge_c]; }" "\n" r"judge_o << '\n';" "\ncout << judge_o.str();",
    "rows": OPEN + "for (auto& judge_r : judge_res) { for (size_t judge_c = 0; judge_c < judge_r.size(); ++judge_c) "
            r"{ if (judge_c) judge_o << ' '; judge_o << judge_r[judge_c]; } judge_o << '\n'; }" "\ncout << judge_o.str();",
}

CALL = "Solution judge_sol;\nauto judge_res = judge_sol.${fn}(${args});"
LOOP = ("long long judge_t = strtoll(judge_L[judge_i++].c_str(), nullptr, 10);\n"
        "for (long long judge_case = 0; judge_case < judge_t; ++judge_case) {\n    ${inner}\n}")

HARNESS = r'''
static vector<long long> judge_ll(const string& s) {
    vector<long long> v;
    const char* p = s.c_str();
    char* e;
    for (;;) { long long x = strtoll(p, &e, 10); if (e == p) break; v.push_back(x); p = e; }
    return v;
}
static vector<double> judge_d(const string& s) {
    vector<double> v;
    const char* p = s.c_str();
    char* e;
    for (;;) { double x = strtod(p, &e); if (e == p) break; v.push_back(x); p = e; }
    return v;
}
static vector<string> judge_s(const string& s) {
    vector<string> v;
    istringstream in(s);
    for (string w; in >> w;) v.push_back(w);
    return v;
}

signed main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string judge_all((istreambuf_iterator<char>(cin)), istreambuf_iterator<char>());
    vector<string> judge_L;
    for (size_t judge_p = 0;;) {
        size_t judge_e = judge_all.find('\n', judge_p);
        if (judge_e == string::npos) { judge_L.push_back(judge_all.substr(judge_p)); break; }
        judge_L.push_back(judge_all.substr(judge_p, judge_e - judge_p));
        judge_p = judge_e + 1;
    }
    size_t judge_i = 0;
    ${body}
    return 0;
}
'''

PRELUDE = (f'#include "{INCLUDE}/bits/stdc++.h"\nusing namespace std;\n'
           + "".join(f"using {a} = {t};\n" for a, t in ALIASES)
           + "".join(f"#define {m} {body}\n" for m, body in MACROS))


def combine(user, harness, name):
    return name, f'{PRELUDE}#line 1 "{name}"\n{user.rstrip()}\n{harness}'
