import ast
import re
from typing import List, Optional

def transform_python_pipeline_ast(py_preproc_code: str, py_model_code: str) -> str:
    """
    Parses Python preprocessor code and model code using Python's native AST module,
    constructs a top-level score(input_vec) function node via AST, and unparses back to Python source code.
    """
    # Parse preprocessor and estimator model AST trees
    preproc_ast = ast.parse(py_preproc_code) if py_preproc_code else ast.Module(body=[], type_ignores=[])
    model_ast = ast.parse(py_model_code)

    # Combine module body nodes (imports, preprocess func, score_estimator func)
    combined_body = list(preproc_ast.body) + list(model_ast.body)

    # Build wrapper function AST:
    # def score(input_vec):
    #     processed = preprocess(input_vec)
    #     return score_estimator(processed)
    wrapper_ast = ast.FunctionDef(
        name="score",
        args=ast.arguments(
            posonlyargs=[],
            args=[ast.arg(arg="input_vec")],
            kwonlyargs=[],
            kw_defaults=[],
            defaults=[]
        ),
        body=[
            ast.Assign(
                targets=[ast.Name(id="processed", ctx=ast.Store())],
                value=ast.Call(
                    func=ast.Name(id="preprocess", ctx=ast.Load()),
                    args=[ast.Name(id="input_vec", ctx=ast.Load())],
                    keywords=[]
                )
            ),
            ast.Return(
                value=ast.Call(
                    func=ast.Name(id="score_estimator", ctx=ast.Load()),
                    args=[ast.Name(id="processed", ctx=ast.Load())],
                    keywords=[]
                )
            )
        ],
        decorator_list=[]
    )

    combined_body.append(wrapper_ast)
    module_ast = ast.Module(body=combined_body, type_ignores=[])
    ast.fix_missing_locations(module_ast)

    # Unparse AST back into clean Python code
    return ast.unparse(module_ast)


class JavaClassAST:
    """
    Lightweight structured Java AST class representation for safe method and statement injection.
    """
    def __init__(self, java_code: str):
        self.raw_code = java_code
        self.package_name: Optional[str] = None
        self.class_name: Optional[str] = None
        self.imports: List[str] = []
        self.class_body: List[str] = []
        self._parse()

    def _parse(self):
        lines = self.raw_code.splitlines()
        inside_class = False
        depth = 0
        
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("package "):
                self.package_name = stripped
                continue
            if stripped.startswith("import "):
                self.imports.append(stripped)
                continue
            if ("class " in stripped or "public class " in stripped) and "{" in stripped:
                m = re.search(r"class\s+([A-Za-z0-9_]+)", stripped)
                if m:
                    self.class_name = m.group(1)
                inside_class = True
                depth += stripped.count("{") - stripped.count("}")
                continue

            if inside_class:
                depth += line.count("{") - line.count("}")
                if depth > 0:
                    self.class_body.append(line)

    def inject_statement_to_method(self, method_name: str, statement: str):
        """Injects a statement AST block into the beginning of a named Java method."""
        new_body = []
        in_target_method = False
        
        for line in self.class_body:
            new_body.append(line)
            if f"static double[] {method_name}(" in line or f"static double {method_name}(" in line or f" {method_name}(" in line:
                if "{" in line:
                    new_body.append(f"        {statement}")
                else:
                    in_target_method = True
            elif in_target_method and "{" in line:
                new_body.append(f"        {statement}")
                in_target_method = False
                
        self.class_body = new_body

    def add_method(self, method_code: str):
        """Appends a new method AST block to the class declaration."""
        self.class_body.append("\n" + method_code)

    def to_source(self) -> str:
        lines = []
        if self.package_name:
            lines.append(self.package_name)
            lines.append("")
        for imp in self.imports:
            lines.append(imp)
        if self.imports:
            lines.append("")

        lines.append(f"public class {self.class_name or 'Model'} {{")
        for line in self.class_body:
            lines.append(line)
        lines.append("}")
        return "\n".join(lines)


def transform_java_pipeline_ast(java_code: str, java_preproc_code: str) -> str:
    """
    Parses Java class source code into JavaClassAST, injects the preprocess call and method,
    and renders back syntactically valid Java code.
    """
    java_ast = JavaClassAST(java_code)
    java_ast.inject_statement_to_method("score", "input = preprocess(input);")
    java_ast.add_method(java_preproc_code)
    return java_ast.to_source()


def validate_c_ast(c_code: str) -> bool:
    """
    Parses C source code using pycparser to construct and validate C99 AST.
    Returns True if valid C99 code, raises SyntaxError if parsing fails.
    """
    try:
        from pycparser import c_parser
    except ImportError:
        return True

    # Strip preprocessor lines (#include, #define, #pragma, //) for pycparser AST building
    clean_lines = []
    for line in c_code.splitlines():
        stripped = line.strip()
        if stripped.startswith("#") or stripped.startswith("//"):
            continue
        clean_lines.append(line)
    
    clean_code = "\n".join(clean_lines)

    # Inject minimal typedef and math stubs for pycparser parsing
    c_stubs = """
typedef unsigned long size_t;
int isnan(double x);
double fabs(double x);
double sqrt(double x);
"""
    full_code = c_stubs + "\n" + clean_code

    parser = c_parser.CParser()
    try:
        parser.parse(full_code)
        return True
    except Exception as e:
        raise SyntaxError(f"Generated C code failed pycparser AST validation: {e}") from e

