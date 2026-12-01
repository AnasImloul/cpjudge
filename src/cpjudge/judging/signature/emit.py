"""Turns a Spec into starter code and a stdin harness for any language described by a table.

A language table (see langs/) is plain data: identifier style, type names, and short code templates
with ${placeholders}. All parsing decisions live here, once; tables only supply syntax."""
import json
import re

from .spec import ROWS, SCALARS, camel

PLACEHOLDER = re.compile(r"\$\{(\w+)\}")


def fill(template, **values):
    """Substitute ${key} placeholders; unknown ones (and other `$` uses like Ruby's $stdin) stay."""
    return PLACEHOLDER.sub(lambda m: str(values[m.group(1)]) if m.group(1) in values else m.group(0), template)


def fill_block(template, key, lines):
    """Replace a line holding only ${key} with `lines`, each indented like that line."""
    out = []
    for line in template.split("\n"):
        if line.strip() == "${" + key + "}":
            indent = line[: len(line) - len(line.lstrip())]
            out += [indent + x if x else x for block in lines for x in block.split("\n")]
        else:
            out.append(line)
    return "\n".join(out)


def pick(entry, elem):
    return entry[elem] if isinstance(entry, dict) else entry


def ident(lang, name):
    return camel(name) if lang.STYLE == "camel" else name


def category(t):
    return "scalar" if t in SCALARS or t in ("text", "bool") else "rows" if t in ROWS else "list"


def ret_type(lang, out):
    return getattr(lang, "RET_TYPES", {}).get(out, lang.TYPES[out])


def starter(lang, spec):
    out = spec.output.type
    params = [fill(lang.PARAM[category(t)], type=lang.TYPES[t], name=ident(lang, n)) for n, t in spec.params]
    params += [x for x in [getattr(lang, "RETURN_PARAMS", {}).get(category(out))] if x]
    code = fill(lang.STARTER, fn=ident(lang, spec.function), params=", ".join(params), ret=ret_type(lang, out))
    if hasattr(lang, "DOC_PARAM"):
        doc = [fill(lang.DOC_PARAM, type=lang.TYPES[t], name=ident(lang, n)) for n, t in spec.params]
        code = fill_block(code, "doc", doc + [fill(lang.DOC_RETURN, type=lang.TYPES[out])])
    return code


def count(lang, part):
    return ident(lang, part.lines) if isinstance(part.lines, str) else str(part.lines)


def read(lang, part, k):
    names = [ident(lang, n) for n in part.names]
    r, kind, elem = lang.READ, part.kind, part.elem
    if kind == "mixed":
        return "\n".join([fill(lang.SPLIT, k=k)] + [
            fill(lang.DECL, name=n, type=lang.TYPES[t], value=fill(lang.CONV[t], s=fill(lang.TOKEN, k=k, j=j)))
            for j, (n, t) in enumerate(zip(names, part.types))])
    if kind == "columns":
        rows = fill(lang.TEMP, k=k)
        return "\n".join([fill(r["rows"]["str"], name=rows, n=count(lang, part), k=k)] + [
            fill(lang.COLUMN, name=n, type=lang.TYPES[f"{t}[]"], elem_type=lang.TYPES[t], rows=rows,
                 conv=fill(lang.CONV[t], s=fill(lang.CELL, j=j, rows=rows)))
            for j, (n, t) in enumerate(zip(names, part.types))])
    if kind == "scalars":
        if elem == "str" and len(names) == 1:
            return fill(r["line"], name=names[0])
        head = fill(pick(r["scalars"], elem), k=k, names=", ".join(names))
        each = [fill(pick(r["each"], elem), k=k, j=j, name=n) for j, n in enumerate(names)] if "each" in r else []
        return "\n".join([head] + each)
    if kind == "text":
        return fill(r["text"], name=names[0])
    code = fill(pick(r[kind], elem), name=names[0], n=count(lang, part), k=k)
    if part.counted:
        code += "\n" + fill(lang.DROP[kind], name=names[0], type=lang.TYPES[part.type])
    return code


def value(lang, out, var):
    return fill(pick(lang.FORMAT, out.elem), v=var, p=out.precision)


def write(lang, out):
    w, t = lang.WRITE, out.type
    if t == "bool":
        return fill(w["bool"], t=json.dumps(out.true), f=json.dumps(out.false))
    if t in SCALARS:
        return fill(pick(w["scalar"], out.elem), x=value(lang, out, lang.RESULT), p=out.precision)
    key = "rows" if t in ROWS else "space" if out.sep == "space" else "lines"
    code = fill(pick(w[key], out.elem), x=value(lang, out, lang.ITEM), p=out.precision)
    if out.count:
        c = lang.COUNT
        code = (c.get(t, c["default"]) if isinstance(c, dict) else c) + "\n" + code
    return code


def harness(lang, spec):
    """Reads, the call and the printing form one body, looped once per case when spec.cases."""
    arg = getattr(lang, "ARG", {})
    args = [fill(arg.get(category(t), "${name}"), name=ident(lang, n)) for n, t in spec.params]
    args += [x for x in [getattr(lang, "RETURN_ARGS", {}).get(category(spec.output.type))] if x]
    ret = ret_type(lang, spec.output.type)
    body = [read(lang, p, k) for k, p in enumerate(spec.parts)]
    if hasattr(lang, "KEEP"):
        body += [fill(lang.KEEP, name=ident(lang, n)) for p in spec.parts for n in p.names]
    body += [fill(lang.CALL, fn=ident(lang, spec.function), args=", ".join(args), ret=ret), write(lang, spec.output)]
    if spec.cases:
        body = [fill_block(lang.LOOP, "inner", body)]
    return fill_block(fill(lang.HARNESS, ret=ret), "body", body)
