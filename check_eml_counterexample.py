import argparse
import importlib.util
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
COMPILER_PATH = ROOT / "EML_toolkit" / "EmL_compiler" / "eml_compiler_v4.py"
UNARY_NUMPY_PATH = ROOT / "EML_toolkit" / "EmL_compiler" / "Test_numpy" / "make_eml_numpy.py"
BINARY_NUMPY_PATH = ROOT / "EML_toolkit" / "EmL_compiler" / "Test_numpy" / "make_eml_binary_numpy.py"
DEFAULT_EXPRS = ["Sinh[x]", "Tanh[x]", "ArcTan[x]", "ArcCos[x]"]
DEFAULT_XS = [-1.0, -0.5]
DEFAULT_YS = [1.0]


def load_module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    if spec.loader is None:
        raise RuntimeError(f"Failed to load module from {path}")
    spec.loader.exec_module(module)
    return module


COMPILER = load_module(COMPILER_PATH)
UNARY_NUMPY = load_module(UNARY_NUMPY_PATH)
BINARY_NUMPY = load_module(BINARY_NUMPY_PATH)


def eml(x, y):
    with np.errstate(all="ignore"):
        x = np.complex128(x)
        y = np.complex128(y)
        return complex(np.exp(x) - np.log(y))


def eml_string_to_python(src):
    return src.replace("[", "(").replace("]", ")")


def eval_compiled_eml(src, **vars_):
    env = {"EML": eml}
    env.update({name: complex(value) for name, value in vars_.items()})
    return eval(eml_string_to_python(src), {"__builtins__": {}}, env)


def ref_half(x):
    return x / 2.0


def ref_minus(x):
    return -x


def ref_inv(x):
    return 1.0 / x


def ref_sqr(x):
    return x * x


def ref_logistic_sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def ref_identity(x):
    return x


def ref_plus(x, y):
    return x + y


def ref_times(x, y):
    return x * y


def ref_subtract(x, y):
    return x - y


def ref_divide(x, y):
    return x / y


def ref_power(x, y):
    return np.power(x, y)


def ref_logxy(x, y):
    return np.log(y) / np.log(x)


def ref_avg(x, y):
    return (x + y) / 2.0


def ref_hypot_xy(x, y):
    return np.hypot(x, y)


def is_int_like(x):
    return math.isclose(x, round(x), abs_tol=1e-12)


def ref_env():
    return {
        "math": math,
        "np": np,
        "ref_half": ref_half,
        "ref_minus": ref_minus,
        "ref_inv": ref_inv,
        "ref_sqr": ref_sqr,
        "ref_logistic_sigmoid": ref_logistic_sigmoid,
        "ref_identity": ref_identity,
        "ref_plus": ref_plus,
        "ref_times": ref_times,
        "ref_subtract": ref_subtract,
        "ref_divide": ref_divide,
        "ref_power": ref_power,
        "ref_logxy": ref_logxy,
        "ref_avg": ref_avg,
        "ref_hypot_xy": ref_hypot_xy,
        "is_int_like": is_int_like,
    }


def is_binary_expr(expr_src):
    return "[x,y]" in expr_src.replace(" ", "").lower()


def eval_reference(expr_src, **vars_):
    env = ref_env()
    with np.errstate(all="ignore"):
        if is_binary_expr(expr_src):
            ref_name, ref_label, domain = BINARY_NUMPY.infer_ref(expr_src)
            scope = dict(env)
            scope.update({"x": float(vars_["x"]), "y": float(vars_["y"])})
            if not eval(domain, {"__builtins__": {}}, scope):
                return None, ref_label, False
            ref_fn = eval(ref_name, {"__builtins__": {}}, env)
            value = ref_fn(float(vars_["x"]), float(vars_["y"]))
            return complex(np.complex128(value)), ref_label, True

        ref_label = UNARY_NUMPY.infer_ref(expr_src)
        ref_fn = eval(ref_label, {"__builtins__": {}}, env)
        value = ref_fn(float(vars_["x"]))
        return complex(np.complex128(value)), ref_label, True


def format_complex(z):
    return repr(complex(z))


def run_case(expr_src, x_values, y_values):
    compiled = COMPILER.eml_compile_from_string(expr_src)
    print(f"expr = {expr_src}")
    print(f"compiled = {compiled}")
    if is_binary_expr(expr_src):
        for x in x_values:
            for y in y_values:
                ref, ref_label, ok = eval_reference(expr_src, x=x, y=y)
                print(f"x = {x}, y = {y}")
                print(f"  reference = {ref_label}")
                if not ok:
                    print("  skipped = out of compiler test domain")
                    continue
                got = eval_compiled_eml(compiled, x=x, y=y)
                diff = got - ref
                print(f"  eml = {format_complex(got)}")
                print(f"  ref = {format_complex(ref)}")
                print(f"  diff = {format_complex(diff)}")
    else:
        for x in x_values:
            got = eval_compiled_eml(compiled, x=x)
            ref, ref_label, _ = eval_reference(expr_src, x=x)
            diff = got - ref
            print(f"x = {x}")
            print(f"  reference = {ref_label}")
            print(f"  eml = {format_complex(got)}")
            print(f"  ref = {format_complex(ref)}")
            print(f"  diff = {format_complex(diff)}")
    print()


def parse_args():
    parser = argparse.ArgumentParser(
        description="Interpret eml_compiler_v4 output with the same principal-branch EML runtime."
    )
    parser.add_argument(
        "--expr",
        action="append",
        dest="exprs",
        help="Wolfram-style source expression to compile and evaluate. May be passed multiple times.",
    )
    parser.add_argument(
        "--x",
        action="append",
        type=float,
        dest="x_values",
        help="Real x sample to test. May be passed multiple times.",
    )
    parser.add_argument(
        "--y",
        action="append",
        type=float,
        dest="y_values",
        help="Real y sample to test for binary expressions. May be passed multiple times.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    exprs = args.exprs or DEFAULT_EXPRS
    x_values = args.x_values or DEFAULT_XS
    y_values = args.y_values or DEFAULT_YS
    for expr_src in exprs:
        run_case(expr_src, x_values, y_values)


if __name__ == "__main__":
    main()
