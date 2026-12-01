import re

from .js import (BODY, CALL, CELL, COLUMN, CONV, COUNT, DECL, DROP, ENTRY, FORMAT, ITEM, LOOP, READ,  # noqa: F401
                 RESULT, SPLIT, STYLE, TEMP, TOKEN, TYPES, WRITE, combine)

FULL_PROGRAM = re.compile(r"Deno\.stdin|readFileSync")
PARAM = {"scalar": "${name}: ${type}", "list": "${name}: ${type}", "rows": "${name}: ${type}"}
STARTER = "function ${fn}(${params}): ${ret} {\n    \n};\n"

HARNESS = r'''
{
  const judgeL = new TextDecoder().decode(await new Response(Deno.stdin.readable).arrayBuffer()).split("\n");
''' + BODY.replace("(s) =>", "(s: string) =>").replace("const judgeOut = [];", "const judgeOut: string[] = [];") + r'''
  const judgeBytes = new TextEncoder().encode(judgeText);
  for (let judgeP = 0; judgeP < judgeBytes.length;) judgeP += await Deno.stdout.write(judgeBytes.subarray(judgeP));
}
'''
