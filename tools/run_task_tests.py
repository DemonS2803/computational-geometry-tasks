#!/usr/bin/env python3
"""
Тестовый раннер для задач F, G, H, I.

Компилирует Java-решения и запускает каждый тест, сравнивая stdout
с expected-файлом.

Использование:
    python3 tools/run_task_tests.py F G H I    # все задачи
    python3 tools/run_task_tests.py F           # только задача F
"""

import os
import re
import sys
import subprocess
import time
from pathlib import Path


PROJECT_ROOT = Path(__file__).parent.parent
SRC_DIR = PROJECT_ROOT / "src" / "main" / "java"
TESTS_DIR = PROJECT_ROOT / "tests"
BUILD_DIR = PROJECT_ROOT / "build"
TARGET_DIR = PROJECT_ROOT / "target"


def compile_java():
    """Компилируем все Java-источники через javac."""
    build_dir = SRC_DIR / "compiled"
    build_dir.mkdir(exist_ok=True)

    java_files = []
    for root, dirs, files in os.walk(SRC_DIR):
        for f in files:
            if f.endswith(".java"):
                full = Path(root) / f
                if "TestMain" not in str(full):
                    java_files.append(str(full))

    if not java_files:
        print("ERROR: No Java source files found")
        return False

    cmd = ["javac", "-d", str(build_dir)] + java_files
    print(f"Compiling {len(java_files)} Java file(s)...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Compilation FAILED:")
        print(result.stderr)
        return False

    print("Compilation OK")
    return True


def get_java_main(task: str):
    """Возвращает имя класса и package для задачи."""
    mapping = {
        "F": ("ru.yandex.practicum.taskF.TaskF", "ru/yandex/practicum/taskF/TaskF.class"),
        "G": ("ru.yandex.practicum.taskG.TaskG", "ru/yandex/practicum/taskG/TaskG.class"),
        "H": ("ru.yandex.practicum.taskH.TaskH", "ru/yandex/practicum/taskH/TaskH.class"),
        "I": ("ru.yandex.practicum.taskI.TaskI", "ru/yandex/practicum/taskI/TaskI.class"),
    }
    if task not in mapping:
        print(f"Unknown task: {task}")
        return None
    return mapping[task]


def parse_task_f_output(output: str):
    """
    Parse TaskF output: first line = hull count, then hull vertices, last line = area.
    Returns (hull_count, sorted_vertices, area_str, area_value)
    """
    lines = [l.strip() for l in output.strip().split("\n") if l.strip()]
    if not lines:
        return None

    hull_count = int(lines[0])
    # Hull vertices: lines[1] to lines[-2] (last line is area)
    vertices = []
    for i in range(1, len(lines) - 1):
        parts = lines[i].split()
        if len(parts) >= 2:
            vertices.append((int(parts[0]), int(parts[1])))

    # Area: last line
    area_str = lines[-1]
    try:
        if "/" in area_str:
            num, denom = area_str.split("/")
            area_val = int(num) / int(denom)
        else:
            area_val = float(area_str)
    except ValueError:
        area_val = None

    return (hull_count, vertices, area_str, area_val)


def normalize_area(val: float) -> str:
    """Normalize area value: if integer, return as int string, else as float."""
    if val == int(val):
        return str(int(val))
    return f"{val}"


def compare_task_f(actual: str, expected: str) -> tuple:
    """
    Compare TaskF output semantically:
    - Hull vertices as sorted multiset
    - Area value (normalized)
    Returns (passed, reason)
    """
    a = parse_task_f_output(actual)
    e = parse_task_f_output(expected)

    if a is None:
        return (False, f"Cannot parse actual output")
    if e is None:
        return (False, f"Cannot parse expected output")

    a_count, a_verts, a_area_str, a_val = a
    e_count, e_verts, e_area_str, e_val = e

    if a_count != e_count:
        return (False, f"vertex count: got {a_count}, expected {e_count}")

    # Sort vertices for multiset comparison
    a_sorted = sorted(a_verts)
    e_sorted = sorted(e_verts)
    if a_sorted != e_sorted:
        diff = []
        max_len = max(len(a_sorted), len(e_sorted))
        for i in range(max_len):
            av = str(a_sorted[i]) if i < len(a_sorted) else "<missing>"
            ev = str(e_sorted[i]) if i < len(e_sorted) else "<missing>"
            if av != ev:
                diff.append(f"  vertex {i}: got={av} expected={ev}")
        return (False, "\n".join(diff[:10]))

    # Compare area
    if a_val is None or e_val is None:
        return (False, f"area parse failed: got='{a_area_str}' expected='{e_area_str}'")

    # Normalize: convert both to a common format
    a_norm = normalize_area(a_val)
    e_norm = normalize_area(e_val)

    if a_norm != e_norm:
        # Try float comparison for floating point areas
        try:
            if abs(a_val - e_val) < 1e-9:
                return (True, "")
        except:
            pass
        return (False, f"area: got={a_norm} expected={e_norm}")

    return (True, "")


def run_test(task: str, test_num: int, java_main: str, build_dir: Path) -> tuple:
    """
    Запускает тест.
    Returns (passed: bool, duration_ms: int, diff_info: str)
    """
    test_dir = TESTS_DIR / f"task_{task}"
    input_file = test_dir / f"input{test_num}.txt"
    expected_file = test_dir / f"expected{test_num}.txt"

    if not input_file.exists():
        return (False, 0, f"input file missing: {input_file}")

    if not expected_file.exists():
        return (False, 0, f"expected file missing: {expected_file}")

    # Запускаем через stdin
    start = time.time()
    try:
        result = subprocess.run(
            ["java", "-cp", str(build_dir), java_main],
            stdin=open(input_file, "r"),
            capture_output=True,
            text=True,
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        return (False, int((time.time() - start) * 1000), "TIMEOUT (30s)")
    except Exception as e:
        return (False, int((time.time() - start) * 1000), str(e))

    duration_ms = int((time.time() - start) * 1000)
    actual = result.stdout.strip()

    with open(expected_file, "r") as f:
        expected = f.read().strip()

    if result.returncode != 0:
        return (False, duration_ms, f"exit code {result.returncode}, stderr: {result.stderr[:200]}")

    # Task-specific comparison
    if task == "F":
        ok, reason = compare_task_f(actual, expected)
        if ok:
            return (True, duration_ms, "")
        return (False, duration_ms, reason)

    if task == "G":
        # Для задачи G сравниваем с допусками (расстояние)
        actual_lines = [l.rstrip() for l in actual.split("\n") if l.strip()]
        expected_lines = [l.rstrip() for l in expected.split("\n") if l.strip()]

        if len(actual_lines) != len(expected_lines):
            return (False, duration_ms, f"line count mismatch: got {len(actual_lines)}, expected {len(expected_lines)}")

        if len(actual_lines) == 1 and len(expected_lines) == 1:
            try:
                a = float(actual_lines[0])
                e = float(expected_lines[0])
                if e == 0:
                    ok = abs(a - e) < 1e-6
                else:
                    ok = abs(a - e) / max(abs(e), 1e-12) < 1e-9
                if not ok:
                    return (False, duration_ms, f"value: got {a}, expected {e}")
                return (True, duration_ms, "")
            except ValueError:
                return (False, duration_ms, f"cannot parse float: got='{actual_lines[0]}' expected='{expected_lines[0]}'")
        return (False, duration_ms, f"G: unexpected line count {len(actual_lines)}")

    if task == "H":
        # Для H — точное сравнение (YES/NO + pair or NO)
        if actual == expected:
            return (True, duration_ms, "")
        return (False, duration_ms, f"H: got='{actual}' expected='{expected}'")

    if task == "I":
        # Для I — сравниваем как множества диагоналей (порядок строк не важен)
        actual_lines = sorted([l.strip() for l in actual.split("\n") if l.strip()])
        expected_lines = sorted([l.strip() for l in expected.split("\n") if l.strip()])
        if actual_lines == expected_lines:
            return (True, duration_ms, "")
        # Detailed diff
        diff = []
        max_len = max(len(actual_lines), len(expected_lines))
        for i in range(max_len):
            a = actual_lines[i] if i < len(actual_lines) else "<missing>"
            e = expected_lines[i] if i < len(expected_lines) else "<missing>"
            if a != e:
                diff.append(f"  line {i+1}: got='{a}' expected='{e}'")
        return (False, duration_ms, "\n".join(diff[:10]))

    # Default: exact line comparison
    actual_lines = [l.rstrip() for l in actual.split("\n") if l.strip()]
    expected_lines = [l.rstrip() for l in expected.split("\n") if l.strip()]
    if actual_lines != expected_lines:
        diff = []
        max_len = max(len(actual_lines), len(expected_lines))
        for i in range(max_len):
            a = actual_lines[i] if i < len(actual_lines) else "<missing>"
            e = expected_lines[i] if i < len(expected_lines) else "<missing>"
            if a != e:
                diff.append(f"  line {i+1}: got='{a}' expected='{e}'")
        return (False, duration_ms, "\n".join(diff[:10]))

    return (True, duration_ms, "")


def run_all_tasks(tasks: list):
    """Запускает все тесты для указанных задач."""
    build_dir = SRC_DIR / "compiled"

    if not build_dir.exists():
        if not compile_java():
            return 1

    total = 0
    passed = 0
    failed = 0
    errors = []

    for task in tasks:
        info = get_java_main(task)
        if info is None:
            continue

        java_main, _ = info
        test_dir = TESTS_DIR / f"task_{task}"

        if not test_dir.exists():
            print(f"WARNING: Test directory {test_dir} does not exist")
            continue

        # Собираем номера тестов
        test_nums = []
        for f in sorted(test_dir.iterdir()):
            if f.name.startswith("input") and f.name.endswith(".txt"):
                num_str = f.name[5:-4]  # "input3.txt" -> "3"
                try:
                    test_nums.append(int(num_str))
                except ValueError:
                    continue

        if not test_nums:
            print(f"Task {task}: no test files found in {test_dir}")
            continue

        print(f"\n{'=' * 60}")
        print(f"Task {task}: {len(test_nums)} tests")
        print(f"{'=' * 60}")

        for t_num in test_nums:
            total += 1
            ok, dur, info = run_test(task, t_num, java_main, build_dir)

            if ok:
                passed += 1
                status = "PASS"
            else:
                failed += 1
                status = "FAIL"
                errors.append((task, t_num, info))

            # Ограничиваем вывод длинной информации
            info_short = ""
            if info:
                first_line = info.split("\n")[0]
                if len(first_line) > 60:
                    first_line = first_line[:57] + "..."
                info_short = f" [{first_line}]"

            print(f"  {status:4s} test {t_num:3d}  ({dur:>5d}ms){info_short}")

    print(f"\n{'=' * 60}")
    print(f"TOTAL: {total} tests, {passed} passed, {failed} failed")
    print(f"{'=' * 60}")

    if errors:
        print("\nFAILED TESTS:")
        for task, t_num, info in errors:
            print(f"  Task {task} test {t_num}: {info}")

    return 0 if failed == 0 else 1


def main():
    tasks = sys.argv[1:] if len(sys.argv) > 1 else ["F", "G", "H", "I"]

    print("Computational Geometry Tests (F, G, H, I)")
    print(f"Project root: {PROJECT_ROOT}")

    # Компилируем
    if not compile_java():
        return 1

    # Запускаем тесты
    return run_all_tasks(tasks)


if __name__ == "__main__":
    sys.exit(main())
