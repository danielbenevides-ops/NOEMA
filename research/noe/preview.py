"""Experimental batch semantics for trusted .noe fixtures; no runtime deployment."""
import ast
import keyword
import operator
import re

LIMIT = 1 << 63
ARITH = {ast.Add: ('add', operator.add), ast.Sub: ('sub', operator.sub),
         ast.Mult: ('mul', operator.mul)}
CMP = {ast.Eq: ('==', operator.eq), ast.GtE: ('>=', operator.ge),
       ast.Gt: ('>', operator.gt), ast.Lt: ('<', operator.lt),
       ast.LtE: ('<=', operator.le), ast.NotEq: ('!=', operator.ne)}


def checked(x):
    if type(x) is not int:
        raise TypeError('i64 required')
    if not -LIMIT <= x < LIMIT:
        raise OverflowError('i64')
    return x


def lower(node, names):
    """Return static type, interpreter function and C++ expression."""
    if isinstance(node, ast.Constant):
        value = checked(node.value)
        return int, lambda v: value, f'{value}LL'
    if isinstance(node, ast.Name) and node.id in names:
        i, typ = names[node.id]
        return typ, lambda v: v[i], f'v{i}'
    if isinstance(node, ast.IfExp):
        cond, yes, no = (lower(x, names) for x in (node.test, node.body, node.orelse))
        if cond[0] is not bool or yes[0] != no[0]:
            raise TypeError('conditional requires bool and matching branches')
        return (yes[0], lambda v: yes[1](v) if cond[1](v) else no[1](v),
                f'({cond[2]} ? {yes[2]} : {no[2]})')
    if isinstance(node, ast.BinOp) and type(node.op) in ARITH:
        a, b = lower(node.left, names), lower(node.right, names)
        op, fn = ARITH[type(node.op)]
        if a[0] != int or b[0] != int:
            raise TypeError('arithmetic requires integers')
        return int, lambda v: checked(fn(a[1](v), b[1](v))), f'{op}({a[2]},{b[2]})'
    if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in CMP:
        a, b = lower(node.left, names), lower(node.comparators[0], names)
        op, fn = CMP[type(node.ops[0])]
        if a[0] != int or b[0] != int:
            raise TypeError('comparison requires integers')
        return bool, lambda v: fn(a[1](v), b[1](v)), f'({a[2]} {op} {b[2]})'
    raise ValueError('unsupported expression or undeclared name')


class Program:
    def __init__(self, source):
        self.names, self.inputs, self.steps = {}, {}, []
        for line in source.splitlines():
            if not line.strip():
                continue
            kind, rest = line.split(None, 1)
            name, expr = map(str.strip, rest.split('=', 1))
            if (not re.fullmatch('[A-Za-z_][A-Za-z_0-9]*', name)
                    or keyword.iskeyword(name) or name in self.names):
                raise ValueError('invalid or duplicate name')
            node = ast.parse(expr, mode='eval').body
            if kind == 'sense' and isinstance(node, ast.Constant):
                self.inputs[name] = checked(node.value)
                index = len(self.inputs) - 1
                step = int, None, f'in[{index}]'
            elif kind == 'derive':
                step = lower(node, self.names)
            else:
                raise ValueError('expected sense literal or derive')
            self.names[name] = len(self.steps), step[0]
            self.steps.append(step)
        if not self.inputs:
            raise ValueError('batch interface requires a sense')

    def run(self, **inputs):
        if inputs.keys() - self.inputs.keys():
            raise ValueError('unknown input')
        values = []
        for name, (_, fn, _) in zip(self.names, self.steps):
            values.append(fn(values) if fn else checked(inputs.get(name, self.inputs[name])))
        return dict(zip(self.names, values))

    def cpp(self, outputs):
        code = ['#include <cstdint>', '#include <iostream>', 'using I = std::int64_t;']
        for op, _ in ARITH.values():
            code.append(f'I {op}(I a,I b) {{ I r; if (__builtin_{op}_overflow(a,b,&r)) throw 1; return r; }}')
        code += ['int main(){', f'I in[{len(self.inputs)}];',
                 'while(std::cin >> in[0]){',
                 'for(unsigned j=1;j<sizeof(in)/sizeof(I);++j) if(!(std::cin>>in[j]))return 2;',
                 'try {']
        for i, (typ, _, expr) in enumerate(self.steps):
            code.append(f'const {"I" if typ is int else "bool"} v{i} = {expr};')
        for name in outputs:
            code.append(f"std::cout << v{self.names[name][0]} << ' ';")
        code += ['} catch(int) { std::cout << "overflow"; }', 'std::cout << std::endl;', '}}']
        return '\n'.join(code)
