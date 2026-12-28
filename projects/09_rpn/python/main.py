"""Python version of VeyroPages 09 — RPN calculator."""


def eval_rpn(expr):
    tokens = expr.split(" ")
    stack = []

    for tok in tokens:
        if tok in ("+", "-", "*", "/"):
            if len(stack) < 2:
                return ("err", "stack underflow")
            b = stack.pop()
            a = stack.pop()
            if tok == "+":
                stack.append(a + b)
            elif tok == "-":
                stack.append(a - b)
            elif tok == "*":
                stack.append(a * b)
            else:
                if b == 0:
                    return ("err", "division by zero")
                stack.append(int(a / b))
        else:
            try:
                stack.append(int(tok))
            except ValueError:
                return ("err", "bad number: " + tok)

    if len(stack) != 1:
        return ("err", "bad expression")
    return ("ok", stack[0])


def show(r):
    kind, value = r
    if kind == "ok":
        return "ok " + str(value)
    return "err " + value


exprs = [
    "3 4 +",
    "5 1 2 + 4 * + 3 -",
    "2 3 4 * +",
    "7 2 /",
    "1 0 /",
    "2 +",
    "x 1 +",
    "6 7",
]

for e in exprs:
    print(e + " = " + show(eval_rpn(e)))
