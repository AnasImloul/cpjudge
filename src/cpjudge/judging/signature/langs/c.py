import re

STYLE = "camel"
FULL_PROGRAM = re.compile(r"\bmain\s*\(")
TYPES = {"int": "ll", "float": "double", "str": "char*", "bool": "bool", "text": "char*",
         "int[]": "ll*", "float[]": "double*", "str[]": "char**",
         "int[][]": "ll**", "float[][]": "double**", "str[][]": "char***"}
SHORTHANDS = [("ll", "long long"), ("ull", "unsigned long long"), ("ld", "long double")]
SHORTHAND_NOTE = "stdio.h, stdlib.h, string.h, stdbool.h, stdint.h, math.h, limits.h and ctype.h are included."
PARAM = {"scalar": "${type} ${name}", "list": "${type} ${name}, int ${name}Size",
         "rows": "${type} ${name}, int ${name}Size, int* ${name}ColSize"}
ARG = {"list": "${name}, ${name}Size", "rows": "${name}, ${name}Size, ${name}ColSize"}
RETURN_PARAMS = {"list": "int* returnSize", "rows": "int* returnSize, int** returnColumnSizes"}
RETURN_ARGS = {"list": "&judge_rs", "rows": "&judge_rs, &judge_rcs"}
STARTER = "${ret} ${fn}(${params}) {\n    \n}\n"

ALLOC = "int ${name}Size = (int)(${n});\n"
LOOP = "for (int judge_c = 0; judge_c < ${name}Size; ++judge_c) "
READ = {
    "line": "char* ${name} = judge_L[judge_i++];",
    "scalars": {"int": "int judge_n${k}; long long* judge_t${k} = judge_lls(judge_L[judge_i++], &judge_n${k});",
                "float": "int judge_n${k}; double* judge_t${k} = judge_ds(judge_L[judge_i++], &judge_n${k});",
                "str": "int judge_n${k}; char** judge_t${k} = judge_strs(judge_L[judge_i++], &judge_n${k});"},
    "each": {"int": "long long ${name} = judge_t${k}[${j}];", "float": "double ${name} = judge_t${k}[${j}];",
             "str": "char* ${name} = judge_t${k}[${j}];"},
    "tokens": {"int": "int ${name}Size; long long* ${name} = judge_lls(judge_L[judge_i++], &${name}Size);",
               "float": "int ${name}Size; double* ${name} = judge_ds(judge_L[judge_i++], &${name}Size);",
               "str": "int ${name}Size; char** ${name} = judge_strs(judge_L[judge_i++], &${name}Size);"},
    "column": {"int": ALLOC + "long long* ${name} = malloc(sizeof(long long) * (${name}Size + 1));\n"
                       + LOOP + "${name}[judge_c] = strtoll(judge_L[judge_i++], NULL, 10);",
               "float": ALLOC + "double* ${name} = malloc(sizeof(double) * (${name}Size + 1));\n"
                       + LOOP + "${name}[judge_c] = strtod(judge_L[judge_i++], NULL);",
               "str": ALLOC + "char** ${name} = malloc(sizeof(char*) * (${name}Size + 1));\n"
                       + LOOP + "${name}[judge_c] = judge_L[judge_i++];"},
    "rows": {"int": ALLOC + "long long** ${name} = malloc(sizeof(long long*) * (${name}Size + 1));\n"
                     "int* ${name}ColSize = malloc(sizeof(int) * (${name}Size + 1));\n"
                     + LOOP + "${name}[judge_c] = judge_lls(judge_L[judge_i++], &${name}ColSize[judge_c]);",
             "float": ALLOC + "double** ${name} = malloc(sizeof(double*) * (${name}Size + 1));\n"
                     "int* ${name}ColSize = malloc(sizeof(int) * (${name}Size + 1));\n"
                     + LOOP + "${name}[judge_c] = judge_ds(judge_L[judge_i++], &${name}ColSize[judge_c]);",
             "str": ALLOC + "char*** ${name} = malloc(sizeof(char**) * (${name}Size + 1));\n"
                     "int* ${name}ColSize = malloc(sizeof(int) * (${name}Size + 1));\n"
                     + LOOP + "${name}[judge_c] = judge_strs(judge_L[judge_i++], &${name}ColSize[judge_c]);"},
    "text": "char* ${name} = judge_copy + (judge_i < judge_nl ? (size_t)(judge_L[judge_i] - judge_data) : judge_len);",
}

SPLIT = "int judge_n${k}; char** judge_t${k} = judge_strs(judge_L[judge_i++], &judge_n${k});"
TOKEN = "judge_t${k}[${j}]"
CONV = {"int": "strtoll(${s}, NULL, 10)", "float": "strtod(${s}, NULL)", "str": "${s}"}
DECL = "${type} ${name} = ${value};"
TEMP, CELL = "judge_r${k}", "${rows}[judge_c][${j}]"
COLUMN = ("int ${name}Size = ${rows}Size;\n${type} ${name} = malloc(sizeof(${elem_type}) * (${name}Size + 1));\n"
          "for (int judge_c = 0; judge_c < ${name}Size; ++judge_c) ${name}[judge_c] = ${conv};")
DROP = {"tokens": "${name}++;\n${name}Size--;",
        "rows": "for (int judge_c = 0; judge_c < ${name}Size; ++judge_c) { ${name}[judge_c]++; ${name}ColSize[judge_c]--; }"}
COUNT = r'printf("%d\n", judge_rs);'

FORMAT = {"int": "${v}", "float": "${v}", "str": "${v}"}
SPEC = {"int": "%lld", "float": "%.${p}f", "str": "%s"}
RESULT, ITEM = "judge_res", "judge_res[judge_c]"
EACH = "for (int judge_c = 0; judge_c < judge_rs; ++judge_c) "
WRITE = {
    "bool": "puts(judge_res ? ${t} : ${f});",
    "scalar": {e: f'printf("{s}\\n", ${{x}});' for e, s in SPEC.items()},
    "lines": {e: EACH + f'printf("{s}\\n", ${{x}});' for e, s in SPEC.items()},
    "space": {e: EACH + f'printf(judge_c ? " {s}" : "{s}", ${{x}});\nprintf("\\n");' for e, s in SPEC.items()},
    "rows": {e: "for (int judge_r = 0; judge_r < judge_rs; ++judge_r) { for (int judge_c = 0; judge_c < judge_rcs[judge_r]; ++judge_c) "
                f'printf(judge_c ? " {s}" : "{s}", judge_res[judge_r][judge_c]); printf("\\n"); }}' for e, s in SPEC.items()},
}

CALL = "int judge_rs = 0;\nint* judge_rcs = NULL;\n${ret} judge_res = ${fn}(${args});"
LOOP = ("long long judge_t = strtoll(judge_L[judge_i++], NULL, 10);\n"
        "for (long long judge_case = 0; judge_case < judge_t; ++judge_case) {\n    ${inner}\n}")

HARNESS = r'''
static char* judge_read_all(size_t* len) {
    size_t cap = 1 << 16, n = 0, r;
    char* buf = malloc(cap);
    while ((r = fread(buf + n, 1, cap - n, stdin)) > 0) {
        n += r;
        if (n == cap) buf = realloc(buf, cap *= 2);
    }
    buf = realloc(buf, n + 1);
    buf[n] = '\0';
    *len = n;
    return buf;
}
static char** judge_split(char* data, size_t len, int* count) {
    int n = 1, k = 0;
    for (size_t i = 0; i < len; ++i) n += data[i] == '\n';
    char** lines = malloc(sizeof(char*) * n);
    lines[k++] = data;
    for (size_t i = 0; i < len; ++i) if (data[i] == '\n') { data[i] = '\0'; lines[k++] = data + i + 1; }
    *count = n;
    return lines;
}
static long long* judge_lls(char* s, int* n) {
    int cap = 8, k = 0;
    long long* v = malloc(sizeof(long long) * cap);
    for (char* e;; s = e) {
        long long x = strtoll(s, &e, 10);
        if (e == s) break;
        if (k == cap) v = realloc(v, sizeof(long long) * (cap *= 2));
        v[k++] = x;
    }
    *n = k;
    return v;
}
static double* judge_ds(char* s, int* n) {
    int cap = 8, k = 0;
    double* v = malloc(sizeof(double) * cap);
    for (char* e;; s = e) {
        double x = strtod(s, &e);
        if (e == s) break;
        if (k == cap) v = realloc(v, sizeof(double) * (cap *= 2));
        v[k++] = x;
    }
    *n = k;
    return v;
}
static char** judge_strs(char* s, int* n) {
    int cap = 8, k = 0;
    char** v = malloc(sizeof(char*) * cap);
    for (char* t = strtok(s, " \t\r"); t; t = strtok(NULL, " \t\r")) {
        if (k == cap) v = realloc(v, sizeof(char*) * (cap *= 2));
        v[k++] = t;
    }
    *n = k;
    return v;
}

int main(void) {
    size_t judge_len;
    char* judge_data = judge_read_all(&judge_len);
    char* judge_copy = malloc(judge_len + 1);
    memcpy(judge_copy, judge_data, judge_len + 1);
    int judge_nl;
    char** judge_L = judge_split(judge_data, judge_len, &judge_nl);
    int judge_i = 0;
    ${body}
    return 0;
}
'''

PRELUDE = "".join(f"#include <{h}>\n" for h in (
    "ctype.h", "limits.h", "math.h", "stdbool.h", "stdint.h", "stdio.h", "stdlib.h", "string.h")) + \
    "".join(f"typedef {t} {a};\n" for a, t in SHORTHANDS)


def combine(user, harness, name):
    return name, f'{PRELUDE}#line 1 "{name}"\n{user.rstrip()}\n{harness}'
