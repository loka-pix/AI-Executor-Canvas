import subprocess
import tempfile
import os
import sys
import shutil
from typing import Optional


TIMEOUT = 15  # seconds


def _run(cmd: list[str], stdin_input: Optional[str] = None, env: Optional[dict] = None) -> dict:
    try:
        result = subprocess.run(
            cmd,
            input=stdin_input,
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
            env={**os.environ, **(env or {})},
        )
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": result.returncode,
            "success": result.returncode == 0,
        }
    except subprocess.TimeoutExpired:
        return {"stdout": "", "stderr": f"Execution timed out after {TIMEOUT}s.", "exit_code": -1, "success": False}
    except FileNotFoundError as e:
        return {"stdout": "", "stderr": f"Runtime not found: {e}", "exit_code": -1, "success": False}
    except Exception as e:
        return {"stdout": "", "stderr": str(e), "exit_code": -1, "success": False}


def execute_python(code: str) -> dict:
    return _run([sys.executable, "-c", code])


def execute_javascript(code: str) -> dict:
    node = shutil.which("node") or shutil.which("nodejs")
    if not node:
        return {"stdout": "", "stderr": "Node.js not found. Install with: pkg install nodejs", "exit_code": -1, "success": False}
    return _run([node, "-e", code])


def execute_typescript(code: str) -> dict:
    npx = shutil.which("npx")
    if not npx:
        return {"stdout": "", "stderr": "npx not found. Install with: pkg install nodejs", "exit_code": -1, "success": False}
    with tempfile.NamedTemporaryFile(suffix=".ts", mode="w", delete=False) as f:
        f.write(code)
        path = f.name
    try:
        result = _run([npx, "tsx", path])
        return result
    finally:
        os.unlink(path)


def execute_lua(code: str) -> dict:
    lua = shutil.which("lua") or shutil.which("lua5.4") or shutil.which("lua5.3")
    if not lua:
        return {"stdout": "", "stderr": "Lua not found. Install with: pkg install lua54", "exit_code": -1, "success": False}
    return _run([lua, "-e", code])


def execute_c(code: str) -> dict:
    gcc = shutil.which("gcc")
    if not gcc:
        return {"stdout": "", "stderr": "gcc not found. Install with: pkg install clang", "exit_code": -1, "success": False}
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "prog.c")
        binary = os.path.join(tmp, "prog")
        with open(src, "w") as f:
            f.write(code)
        compile_result = _run([gcc, src, "-o", binary, "-lm"])
        if not compile_result["success"]:
            compile_result["stderr"] = "[Compile Error]\n" + compile_result["stderr"]
            return compile_result
        return _run([binary])


def execute_cpp(code: str) -> dict:
    gpp = shutil.which("g++")
    if not gpp:
        return {"stdout": "", "stderr": "g++ not found. Install with: pkg install clang", "exit_code": -1, "success": False}
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "prog.cpp")
        binary = os.path.join(tmp, "prog")
        with open(src, "w") as f:
            f.write(code)
        compile_result = _run([gpp, "-std=c++17", src, "-o", binary, "-lm"])
        if not compile_result["success"]:
            compile_result["stderr"] = "[Compile Error]\n" + compile_result["stderr"]
            return compile_result
        return _run([binary])


LANGUAGE_MAP = {
    "python": execute_python,
    "py": execute_python,
    "javascript": execute_javascript,
    "js": execute_javascript,
    "typescript": execute_typescript,
    "ts": execute_typescript,
    "lua": execute_lua,
    "c": execute_c,
    "cpp": execute_cpp,
    "c++": execute_cpp,
}


def execute_code(language: str, code: str) -> dict:
    lang = language.lower().strip()
    fn = LANGUAGE_MAP.get(lang)
    if fn is None:
        supported = ", ".join(sorted(set(LANGUAGE_MAP.keys())))
        return {
            "stdout": "",
            "stderr": f"Unsupported language: '{language}'. Supported: {supported}",
            "exit_code": -1,
            "success": False,
        }
    return fn(code)


def test_code(language: str, code: str, expected_output: str) -> dict:
    result = execute_code(language, code)
    actual = result["stdout"].strip()
    expected = expected_output.strip()
    passed = actual == expected
    result["test_passed"] = passed
    result["expected"] = expected
    result["actual"] = actual
    result["message"] = "PASS" if passed else f"FAIL\n  Expected: {repr(expected)}\n  Got:      {repr(actual)}"
    return result
