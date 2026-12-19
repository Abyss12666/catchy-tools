"""Download the pinned test sources as data only; never execute upstream code."""
import ast
import hashlib
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES = json.loads((ROOT / 'sources.json').read_bytes())
DQ = r'"(?:[^"\\]|\\.)*"'
SQ = r"'(?:[^'\\]|\\.)*'"
PATTERNS = {
    'ansi': rf'^\s*\{{{DQ}, ({DQ}), {DQ}, (\d+), \d+\}},',
    'runewidth': rf'^\s*\{{({DQ}|{SQ}), (\d+), \d+(?:, \d+)?\}},',
    'string': rf"^test\(.*?, macro\(({SQ}|{DQ}), (\d+)\)\);",
    'rust': rf'^\s*assert_width!\(({DQ}), (\d+), \d+\);',
}


def extract(key, source):
    if key == 'rich':
        for node in ast.parse(source).body:
            if not isinstance(node, ast.FunctionDef):
                continue
            if node.name == 'test_split_graphemes':
                for triple in node.decorator_list[0].args[1].elts:
                    text, _, length = ast.literal_eval(triple)
                    yield triple.lineno, text, length
            for stmt in node.body:
                if isinstance(stmt, ast.Assert):
                    test = stmt.test
                    if (isinstance(test, ast.Compare) and isinstance(test.left, ast.Call)
                            and ast.unparse(test.left.func) == 'cell_len'
                            and isinstance(test.left.args[0], ast.Constant)
                            and isinstance(test.ops[0], ast.Eq)
                            and isinstance(test.comparators[0], ast.Constant)):
                        yield stmt.lineno, test.left.args[0].value, test.comparators[0].value
        return
    for n, line in enumerate(source.split('\n'), 1):
        if key == 'runewidth' and not (218 <= n < 270 or 332 <= n < 346):
            continue
        if key == 'ansi' and n >= 47:
            continue
        if match := re.match(PATTERNS[key], line):
            literal, expected = match.groups()
            literal = re.sub(r'\\u\{([0-9a-fA-F]+)\}', lambda m: '\\U%08x' % int(m[1], 16), literal)
            text = ast.literal_eval(literal)
            if key == 'string':  # JS pairs adjacent UTF-16 surrogates
                text = text.encode('utf-16-le', 'surrogatepass').decode('utf-16-le', 'surrogatepass')
            yield n, text, int(expected)


def collect(cache=None):
    seen, rows, excluded = {}, [], []
    for key, src in SOURCES.items():
        if cache:
            data = (Path(cache) / (key + '.source')).read_bytes()
        else:
            with urllib.request.urlopen(src['url'], timeout=40) as response:
                data = response.read()
        if hashlib.sha256(data).hexdigest() != src['sha256']:
            raise ValueError('Unexpected source: ' + key)
        for line, text, expected in extract(key, data.decode('utf8')):
            case = f'{key}:{line}'
            if text in seen:
                previous, width = seen[text]
                excluded.append((case, previous, expected, width))
            else:
                seen[text] = case, expected
                rows.append((case, text, expected))
    return rows, excluded
