TEMPLATES = {
    "python": """import sys


def main():
    data = sys.stdin.read()
    # TODO: parse `data`, solve, print the answer


main()
""",
    "cpp": """#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    // TODO: read input with cin, solve, print with cout ('\\n', not endl)
    return 0;
}
""",
    "c": """#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    /* TODO: read input with scanf/fread, solve, print with printf */
    return 0;
}
""",
    "go": """package main

import (
	"bufio"
	"fmt"
	"io"
	"os"
)

func main() {
	reader := bufio.NewReader(os.Stdin)
	writer := bufio.NewWriter(os.Stdout)
	defer writer.Flush()

	data, _ := io.ReadAll(reader)
	_ = data
	// TODO: parse data, solve, fmt.Fprintln(writer, ...)
	_ = fmt.Fprintln
}
""",
    "rust": """use std::io::{self, BufWriter, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = BufWriter::new(stdout.lock());
    // TODO: parse input, solve, writeln!(out, ...)
    let _ = &input;
    out.flush().unwrap();
}
""",
    "java": """import java.io.*;
import java.util.*;

class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        PrintWriter out = new PrintWriter(new BufferedWriter(new OutputStreamWriter(System.out)));
        // TODO: read with in.readLine(), solve, out.println(...)
        out.flush();
    }
}
""",
    "js": """const data = require("fs").readFileSync(0, "utf8");
// TODO: parse data, solve, collect output lines and print once:
const out = [];
process.stdout.write(out.join("\\n") + (out.length ? "\\n" : ""));
""",
    "ts": """const data: string = new TextDecoder().decode(
  await new Response(Deno.stdin.readable).arrayBuffer(),
);
// TODO: parse data, solve, collect output lines and print once:
const out: string[] = [];
await Deno.stdout.write(new TextEncoder().encode(out.join("\\n") + (out.length ? "\\n" : "")));
""",
    "ruby": """data = $stdin.read
# TODO: parse data, solve, puts the answer
""",
}
