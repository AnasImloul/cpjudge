import re

STYLE = "camel"
FULL_PROGRAM = re.compile(r"static\s+void\s+main\s*\(")
TYPES = {"int": "long", "float": "double", "str": "String", "bool": "boolean", "text": "String",
         "int[]": "long[]", "float[]": "double[]", "str[]": "String[]",
         "int[][]": "long[][]", "float[][]": "double[][]", "str[][]": "String[][]"}
RET_TYPES = {"str[]": "java.util.List<String>"}
PARAM = {"scalar": "${type} ${name}", "list": "${type} ${name}", "rows": "${type} ${name}"}
STARTER = "import java.util.*;\n\nclass Solution {\n    public ${ret} ${fn}(${params}) {\n        \n    }\n}\n"

LOOP = "for (int judgeC = 0; judgeC < ${name}.length; judgeC++) "
READ = {
    "line": "String ${name} = judgeL[judgeI++];",
    "scalars": {"int": "long[] judgeT${k} = judgeLongs(judgeL[judgeI++]);",
                "float": "double[] judgeT${k} = judgeDoubles(judgeL[judgeI++]);",
                "str": "String[] judgeT${k} = judgeStrs(judgeL[judgeI++]);"},
    "each": {"int": "long ${name} = judgeT${k}[${j}];", "float": "double ${name} = judgeT${k}[${j}];",
             "str": "String ${name} = judgeT${k}[${j}];"},
    "tokens": {"int": "long[] ${name} = judgeLongs(judgeL[judgeI++]);",
               "float": "double[] ${name} = judgeDoubles(judgeL[judgeI++]);",
               "str": "String[] ${name} = judgeStrs(judgeL[judgeI++]);"},
    "column": {"int": "long[] ${name} = new long[(int) (${n})];\n" + LOOP + "${name}[judgeC] = Long.parseLong(judgeL[judgeI++].trim());",
               "float": "double[] ${name} = new double[(int) (${n})];\n" + LOOP + "${name}[judgeC] = Double.parseDouble(judgeL[judgeI++].trim());",
               "str": "String[] ${name} = new String[(int) (${n})];\n" + LOOP + "${name}[judgeC] = judgeL[judgeI++];"},
    "rows": {"int": "long[][] ${name} = new long[(int) (${n})][];\n" + LOOP + "${name}[judgeC] = judgeLongs(judgeL[judgeI++]);",
             "float": "double[][] ${name} = new double[(int) (${n})][];\n" + LOOP + "${name}[judgeC] = judgeDoubles(judgeL[judgeI++]);",
             "str": "String[][] ${name} = new String[(int) (${n})][];\n" + LOOP + "${name}[judgeC] = judgeStrs(judgeL[judgeI++]);"},
    "text": r'String ${name} = String.join("\n", java.util.Arrays.copyOfRange(judgeL, judgeI, judgeL.length));',
}

SPLIT = "String[] judgeT${k} = judgeStrs(judgeL[judgeI++]);"
TOKEN = "judgeT${k}[${j}]"
CONV = {"int": "Long.parseLong(${s})", "float": "Double.parseDouble(${s})", "str": "${s}"}
DECL = "${type} ${name} = ${value};"
TEMP, CELL = "judgeR${k}", "${rows}[judgeC][${j}]"
COLUMN = ("${type} ${name} = new ${elem_type}[${rows}.length];\n"
          "for (int judgeC = 0; judgeC < ${rows}.length; judgeC++) ${name}[judgeC] = ${conv};")
DROP = {"tokens": "${name} = java.util.Arrays.copyOfRange(${name}, 1, ${name}.length);",
        "rows": "for (int judgeC = 0; judgeC < ${name}.length; judgeC++) "
                "${name}[judgeC] = java.util.Arrays.copyOfRange(${name}[judgeC], 1, ${name}[judgeC].length);"}
COUNT = {"str[]": r"judgeOut.append(judgeRes.size()).append('\n');", "default": r"judgeOut.append(judgeRes.length).append('\n');"}

FORMAT = {"int": "${v}", "float": 'String.format(java.util.Locale.ROOT, "%.${p}f", ${v})', "str": "${v}"}
RESULT, ITEM = "judgeRes", "judgeX"
JTYPE = {"int": "long", "float": "double", "str": "String"}
WRITE = {
    "bool": r"judgeOut.append(judgeRes ? ${t} : ${f}).append('\n');",
    "scalar": r"judgeOut.append(${x}).append('\n');",
    "lines": {e: f"for ({t} judgeX : judgeRes) " r"judgeOut.append(${x}).append('\n');" for e, t in JTYPE.items()},
    "space": {e: f"boolean judgeFirst = true;\nfor ({t} judgeX : judgeRes) "
                 "{ if (!judgeFirst) judgeOut.append(' '); judgeFirst = false; judgeOut.append(${x}); }\n"
                 r"judgeOut.append('\n');" for e, t in JTYPE.items()},
    "rows": {e: f"for ({t}[] judgeR : judgeRes) {{ boolean judgeFirst = true; for ({t} judgeX : judgeR) "
                "{ if (!judgeFirst) judgeOut.append(' '); judgeFirst = false; judgeOut.append(${x}); } "
                r"judgeOut.append('\n'); }" for e, t in JTYPE.items()},
}

CALL = "${ret} judgeRes = new Solution().${fn}(${args});"
LOOP = ("long judgeT = Long.parseLong(judgeL[judgeI++].trim());\n"
        "for (long judgeCase = 0; judgeCase < judgeT; judgeCase++) {\n    ${inner}\n}")

HARNESS = r'''
public class Main {
    public static void main(String[] judgeArgs) throws java.io.IOException {
        String[] judgeL = new String(System.in.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8).split("\n", -1);
        int judgeI = 0;
        StringBuilder judgeOut = new StringBuilder();
        ${body}
        System.out.print(judgeOut);
        System.out.flush();
    }

    static long[] judgeLongs(String s) {
        String[] t = judgeStrs(s);
        long[] r = new long[t.length];
        for (int i = 0; i < t.length; i++) r[i] = Long.parseLong(t[i]);
        return r;
    }

    static double[] judgeDoubles(String s) {
        String[] t = judgeStrs(s);
        double[] r = new double[t.length];
        for (int i = 0; i < t.length; i++) r[i] = Double.parseDouble(t[i]);
        return r;
    }

    static String[] judgeStrs(String s) {
        s = s.trim();
        return s.isEmpty() ? new String[0] : s.split("\\s+");
    }
}
'''


def combine(user, harness, name):
    # The file must be Main.java; a `public class Solution` would then fail to compile.
    user = re.sub(r"public(\s+(?:final\s+)?class\s+Solution\b)", lambda m: " " * 6 + m.group(1), user)
    return "Main.java", user.rstrip() + "\n" + harness
