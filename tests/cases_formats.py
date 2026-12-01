"""io.toml specs for the inline-count, mixed-type and variable-arity formats."""

CASES = {
    "mixed_counted_columns_count": {
        "io": 'function = "f3"\n[[input]]\nnames = ["name", "k"]\ntypes = ["str", "int"]\n[[input]]\nname = "a"\ntype = "int[]"\ncounted = true\n[[input]]\nname = "q"\ntype = "int"\nparam = false\n[[input]]\nnames = ["ops", "vals"]\ntypes = ["str", "int"]\nlines = "q"\n[output]\ntype = "int[]"\ncount = true\nsep = "space"\n',
        "input": 'bob 3\n4 10 20 30 40\n3\n+ 5\n- 2\n? 7\n',
        "expected": '8\n6 10 20 30 40 5 -2 0\n',
        "code": {
            'python': "class Solution:\n    def f3(self, name, k, a, ops, vals):\n        return [len(name) + k] + a + [v if o == '+' else -v if o == '-' else 0 for o, v in zip(ops, vals)]\n",
            'cpp': 'class Solution { public: vector<ll> f3(string name, ll k, vector<ll>& a, vector<string>& ops, vector<ll>& vals) { vector<ll> r = {sz(name) + k}; for (auto x : a) r.push_back(x); for (int i = 0; i < sz(ops); i++) r.push_back(ops[i] == "+" ? vals[i] : ops[i] == "-" ? -vals[i] : 0); return r; } };\n',
            'c': "ll* f3(char* name, ll k, ll* a, int aSize, char** ops, int opsSize, ll* vals, int valsSize, int* returnSize) { ll* r = malloc(sizeof(ll) * (aSize + opsSize + 2)); int n = 0; r[n++] = (ll)strlen(name) + k; for (int i = 0; i < aSize; i++) r[n++] = a[i]; for (int i = 0; i < opsSize; i++) r[n++] = ops[i][0] == '+' ? vals[i] : ops[i][0] == '-' ? -vals[i] : 0; *returnSize = n; return r; }\n",
            'java': 'class Solution { public long[] f3(String name, long k, long[] a, String[] ops, long[] vals) { long[] r = new long[1 + a.length + ops.length]; int n = 0; r[n++] = name.length() + k; for (long x : a) r[n++] = x; for (int i = 0; i < ops.length; i++) r[n++] = ops[i].equals("+") ? vals[i] : ops[i].equals("-") ? -vals[i] : 0; return r; } }\n',
            'go': 'package main\n\nfunc f3(name string, k int, a []int, ops []string, vals []int) []int { r := []int{len(name) + k}; r = append(r, a...); for i, o := range ops { v := 0; if o == "+" { v = vals[i] } else if o == "-" { v = -vals[i] }; r = append(r, v) }; return r }\n',
            'rust': 'impl Solution { pub fn f3(name: String, k: i64, a: Vec<i64>, ops: Vec<String>, vals: Vec<i64>) -> Vec<i64> { let mut r = vec![name.len() as i64 + k]; r.extend(a); for (o, v) in ops.iter().zip(vals) { r.push(if o == "+" { v } else if o == "-" { -v } else { 0 }); } r } }\n',
            'js': "var f3 = function(name, k, a, ops, vals) { return [name.length + k, ...a, ...ops.map((o, i) => (o === '+' ? vals[i] : o === '-' ? -vals[i] : 0))]; };\n",
            'ts': "function f3(name: string, k: number, a: number[], ops: string[], vals: number[]): number[] { return [name.length + k, ...a, ...ops.map((o, i) => (o === '+' ? vals[i] : o === '-' ? -vals[i] : 0))]; }\n",
            'ruby': "def f3(name, k, a, ops, vals)\n  [name.length + k] + a + ops.zip(vals).map { |o, v| o == '+' ? v : (o == '-' ? -v : 0) }\nend\n",
        },
    },
    "counted_rows_str_rows": {
        "io": 'function = "f4"\n[[input]]\nnames = ["n", "q"]\ntype = "int"\nparam = false\n[[input]]\nname = "adj"\ntype = "int[][]"\nlines = "n"\ncounted = true\n[[input]]\nname = "queries"\ntype = "str[][]"\nlines = "q"\n[output]\ntype = "str[][]"\n',
        "input": '2 3\n2 5 6\n0\nadd 1 2\ndel 3\nprint\n',
        "expected": '2 11\n2 1 add\n3 del\nprint\n',
        "code": {
            'python': 'class Solution:\n    def f4(self, adj, queries):\n        return [[str(len(adj)), str(sum(map(sum, adj)))]] + [q[::-1] for q in queries]\n',
            'cpp': 'class Solution { public: vector<vector<string>> f4(vector<vector<ll>>& adj, vector<vector<string>>& queries) { ll s = 0; for (auto& r : adj) for (auto x : r) s += x; vector<vector<string>> out = {{to_string(sz(adj)), to_string(s)}}; for (auto q : queries) { reverse(all(q)); out.push_back(q); } return out; } };\n',
            'c': 'char*** f4(ll** adj, int adjSize, int* adjColSize, char*** queries, int queriesSize, int* queriesColSize, int* returnSize, int** returnColumnSizes) { ll s = 0; for (int i = 0; i < adjSize; i++) for (int j = 0; j < adjColSize[i]; j++) s += adj[i][j]; char*** out = malloc(sizeof(char**) * (queriesSize + 1)); int* cols = malloc(sizeof(int) * (queriesSize + 1)); out[0] = malloc(2 * sizeof(char*)); out[0][0] = malloc(24); out[0][1] = malloc(24); sprintf(out[0][0], "%d", adjSize); sprintf(out[0][1], "%lld", s); cols[0] = 2; for (int i = 0; i < queriesSize; i++) { int c = queriesColSize[i]; out[i + 1] = malloc(sizeof(char*) * (c + 1)); for (int j = 0; j < c; j++) out[i + 1][j] = queries[i][c - 1 - j]; cols[i + 1] = c; } *returnSize = queriesSize + 1; *returnColumnSizes = cols; return out; }\n',
            'java': 'class Solution { public String[][] f4(long[][] adj, String[][] queries) { long s = 0; for (long[] r : adj) for (long x : r) s += x; String[][] out = new String[queries.length + 1][]; out[0] = new String[]{String.valueOf(adj.length), String.valueOf(s)}; for (int i = 0; i < queries.length; i++) { String[] q = queries[i]; String[] r = new String[q.length]; for (int j = 0; j < q.length; j++) r[j] = q[q.length - 1 - j]; out[i + 1] = r; } return out; } }\n',
            'go': 'package main\n\nimport "strconv"\n\nfunc f4(adj [][]int, queries [][]string) [][]string { s := 0; for _, r := range adj { for _, x := range r { s += x } }; out := [][]string{{strconv.Itoa(len(adj)), strconv.Itoa(s)}}; for _, q := range queries { r := make([]string, len(q)); for j := range q { r[j] = q[len(q)-1-j] }; out = append(out, r) }; return out }\n',
            'rust': 'impl Solution { pub fn f4(adj: Vec<Vec<i64>>, queries: Vec<Vec<String>>) -> Vec<Vec<String>> { let s: i64 = adj.iter().flatten().sum(); let mut out = vec![vec![adj.len().to_string(), s.to_string()]]; for q in queries { out.push(q.into_iter().rev().collect()); } out } }\n',
            'js': 'var f4 = function(adj, queries) { const s = adj.flat().reduce((a, b) => a + b, 0); return [[String(adj.length), String(s)], ...queries.map((q) => [...q].reverse())]; };\n',
            'ts': 'function f4(adj: number[][], queries: string[][]): string[][] { const s = adj.flat().reduce((a, b) => a + b, 0); return [[String(adj.length), String(s)], ...queries.map((q) => [...q].reverse())]; }\n',
            'ruby': 'def f4(adj, queries)\n  [[adj.length.to_s, adj.flatten.sum.to_s]] + queries.map(&:reverse)\nend\n',
        },
    },
}
