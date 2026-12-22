#!/usr/bin/env python3
"""
Генератор тестов для задач F, G, H, I.

Каждая задача:
  F — выпуклая оболочка (integer coords), вывод: кол-во вершин, вершины, площадь
  G — минимальное расстояние между двумя выпуклыми многоугольниками
  H — пересечение отрезков (сигареты)
  I — триангуляция многоугольника (ear clipping)

Генерирует inputN.txt и expectedN.txt в tests/<task>/ для каждой задачи.
Использует эталонные алгоритмы для вычисления expected.
"""

import argparse
import math
import os
import random
import sys
from typing import List, Tuple, Optional, Set


# =====================================================================
# УТИЛИТЫ
# =====================================================================

def cross2d(ax, ay, bx, by, cx, cy):
    """Кросс-произведение (b-a) x (c-a)."""
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def dot2d(ax, ay, bx, by):
    return ax * bx + ay * by


def dist_sq(ax, ay, bx, by):
    dx = ax - bx
    dy = ay - by
    return dx * dx + dy * dy


def dist(ax, ay, bx, by):
    return math.sqrt(dist_sq(ax, ay, bx, by))


# =====================================================================
# ЗАДАЧА F: выпуклая оболочка + площадь (integer coords)
# =====================================================================

def convex_hull_monotone_chain(pts: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    """Andrew's monotone chain. Возвращает вершины CCW, без коллинеарных на рёбрах."""
    pts = sorted(set(pts))
    if len(pts) <= 1:
        return pts

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross2d(
            lower[-2][0], lower[-2][1],
            lower[-1][0], lower[-1][1],
            p[0], p[1]
        ) <= 0:
            lower.pop()
        lower.append(p)

    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross2d(
            upper[-2][0], upper[-2][1],
            upper[-1][0], upper[-1][1],
            p[0], p[1]
        ) <= 0:
            upper.pop()
        upper.append(p)

    # Убираем концевые дубликаты
    return lower[:-1] + upper[:-1]


def polygon_area(pts: List[Tuple[int, int]]) -> int:
    """Двукратная площадь (формула гаусса). Возвращает целое число 2*Area."""
    n = len(pts)
    if n < 3:
        return 0
    s = 0
    for i in range(n):
        j = (i + 1) % n
        s += pts[i][0] * pts[j][1] - pts[i][1] * pts[j][0]
    return abs(s)


def fmt_area(num2: int) -> str:
    """Форматирование площади: если num2 чётное — целое, иначе — дробь."""
    if num2 % 2 == 0:
        return str(num2 // 2)
    return f"{num2}/2"


def solve_f(pts: List[Tuple[int, int]]) -> str:
    hull = convex_hull_monotone_chain(pts)
    num2 = polygon_area(hull)
    lines = [str(len(hull))]
    for p in hull:
        lines.append(f"{p[0]} {p[1]}")
    lines.append(fmt_area(num2))
    return "\n".join(lines) + "\n"


def gen_task_f_tests(out_dir: str, rng: random.Random):
    os.makedirs(out_dir, exist_ok=True)

    cases = []

    # --- Базовые случаи ---
    # 1. Простой треугольник
    cases.append(("triangle", [(0, 0), (4, 0), (2, 3)]))

    # 2. Квадрат
    cases.append(("square", [(0, 0), (4, 0), (4, 4), (0, 4)]))

    # 3. Прямоугольник
    cases.append(("rectangle", [(0, 0), (10, 0), (10, 3), (0, 3)]))

    # 4. Пять точек — все на оболочке (звезда)
    cases.append(("pentagon_all_hull", [(0, 2), (2, 0), (4, 2), (2, 4), (1, 1)]))

    # 5. Точки внутри и снаружи
    cases.append(("mixed_in_out", [
        (0, 0), (10, 0), (10, 10), (0, 10),  # hull
        (2, 2), (5, 5), (8, 2), (3, 7)  # inside
    ]))

    # 6. Все точки коллинеарны — вырожденная оболочка (отрезок)
    cases.append(("all_collinear", [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4)]))

    # 7. Все точки совпадают
    cases.append(("all_same", [(5, 5), (5, 5), (5, 5), (5, 5)]))

    # 8. Две разные точки
    cases.append(("two_points", [(0, 0), (3, 4)]))

    # 9. Три коллинеарные точки
    cases.append(("three_collinear", [(0, 0), (5, 5), (10, 10)]))

    # 10. Одинаковые дубликаты + уникальные
    cases.append(("duplicates", [(0, 0), (0, 0), (4, 0), (4, 0), (4, 4), (0, 4)]))

    # 11. Точки на рёбрах (не должны попасть в hull, если не нужны)
    cases.append(("edge_points", [
        (0, 0), (10, 0), (10, 10), (0, 10),  # hull
        (5, 0), (10, 5), (5, 10), (0, 5)  # на рёбрах
    ]))

    # 12. Один единственный unique point
    cases.append(("single_point", [(7, 7), (7, 7), (7, 7)]))

    # 13. Большая площадь
    cases.append(("big_area", [(0, 0), (1000000000, 0), (1000000000, 1000000000), (0, 1000000000)]))

    # 14. Отрицательные координаты
    cases.append(("negative", [(-5, -5), (5, -5), (5, 5), (-5, 5)]))

    # 15. Смешанные положительные/отрицательные
    cases.append(("mixed_sign", [(-3, -2), (4, -1), (2, 5), (-1, 3), (0, 0), (1, 1)]))

    # 16. Все точки на окружности (случайный порядок)
    angles = [0, 72, 144, 216, 288]
    circle_pts = [(int(10 * math.cos(math.radians(a))), int(10 * math.sin(math.radians(a)))) for a in angles]
    rng.shuffle(circle_pts)
    cases.append(("circle_pts", circle_pts))

    # 17. Трапеция
    cases.append(("trapezoid", [(0, 0), (10, 0), (7, 5), (3, 5)]))

    # 18. Parallelogram
    cases.append(("parallelogram", [(0, 0), (4, 0), (6, 3), (2, 3)]))

    # 19. Узкий длинный треугольник
    cases.append(("narrow_triangle", [(0, 0), (1000000000, 1), (500000000, 0)]))

    # 20. Точки на одной вертикальной прямой
    cases.append(("vertical_collinear", [(3, 0), (3, 5), (3, 10), (3, 15)]))

    # 21. Точки на одной горизонтальной прямой
    cases.append(("horizontal_collinear", [(0, 7), (5, 7), (10, 7), (15, 7)]))

    # 22. Две параллельные линии точек
    cases.append(("two_lines", [
        (0, 0), (5, 0), (10, 0),
        (0, 5), (5, 5), (10, 5),
        (3, 2), (7, 2)
    ]))

    # 23. Очень маленькие координаты
    cases.append(("tiny_coords", [(-1, -1), (0, 0), (1, 1)]))

    # 24. Одна точка внутри, много на оболочке
    cases.append(("one_inside", [
        (0, 0), (10, 0), (20, 0), (20, 10), (20, 20),
        (10, 20), (0, 20), (0, 10),
        (10, 10)
    ]))

    # 25. L-образная форма
    cases.append(("L_shape", [
        (0, 0), (3, 0), (3, 1), (1, 1), (1, 3), (0, 3)
    ]))

    # --- Случайные тесты ---
    for seed_id in range(26, 36):
        r = random.Random(seed_id)
        n = r.randint(3, 50)
        pts = [(r.randint(-1000, 1000), r.randint(-1000, 1000)) for _ in range(n)]
        cases.append((f"random_{seed_id}", pts))

    idx = 1
    for name, pts in cases:
        exp = solve_f(pts)
        inp = f"{len(pts)}\n"
        for p in pts:
            inp += f"{p[0]} {p[1]}\n"
        with open(os.path.join(out_dir, f"input{idx}.txt"), "w") as f:
            f.write(inp)
        with open(os.path.join(out_dir, f"expected{idx}.txt"), "w") as f:
            f.write(exp)
        idx += 1

    print(f"Task F: {idx - 1} test pairs generated in {out_dir}")


# =====================================================================
# ЗАДАЧА G: минимальное расстояние между двумя выпуклыми многоугольниками
# =====================================================================

def min_distance_point_to_segment(px, py, ax, ay, bx, by):
    """Минимальное расстояние от точки P до отрезка AB."""
    dx = bx - ax
    dy = by - ay
    len_sq = dx * dx + dy * dy
    if len_sq == 0:
        return dist(px, py, ax, ay)
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / len_sq))
    proj_x = ax + t * dx
    proj_y = ay + t * dy
    return dist(px, py, proj_x, proj_y)


def min_distance_segments(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2):
    """Минимальное расстояние между двумя отрезками."""
    # Проверяем все комбинации: точка-отрезок
    return min(
        min_distance_point_to_segment(ax1, ay1, bx1, by1, bx2, by2),
        min_distance_point_to_segment(ax2, ay2, bx1, by1, bx2, by2),
        min_distance_point_to_segment(bx1, by1, ax1, ay1, ax2, ay2),
        min_distance_point_to_segment(bx2, by2, ax1, ay1, ax2, ay2),
    )


def min_dist_two_polygons(poly1: List[Tuple[int, int]], poly2: List[Tuple[int, int]]) -> float:
    """Наименьшее расстояние между двумя выпуклыми многоугольниками."""
    n = len(poly1)
    m = len(poly2)
    if n == 0 or m == 0:
        return float('inf')

    min_d = float('inf')

    # Расстояние от каждой вершины одного до каждого отрезка другого
    for i in range(n):
        ax, ay = poly1[i]
        bx, by = poly2[(i + 1) % m] if m > 0 else (poly2[0])
        # Проверяем все отрезки poly2
        for j in range(m):
            bx2, by2 = poly2[(j + 1) % m]
            d = min_distance_point_to_segment(ax, ay, poly2[j][0], poly2[j][1], bx2, by2)
            min_d = min(min_d, d)

    for i in range(m):
        ax, ay = poly2[i]
        for j in range(n):
            bx, by = poly1[(j + 1) % n]
            d = min_distance_point_to_segment(ax, ay, poly1[j][0], poly1[j][1], bx, by)
            min_d = min(min_d, d)

    # Расстояние между всеми парами вершин
    for p1 in poly1:
        for p2 in poly2:
            d = dist(p1[0], p1[1], p2[0], p2[1])
            min_d = min(min_d, d)

    return min_d


def solve_g(poly1: List[Tuple[int, int]], poly2: List[Tuple[int, int]]) -> str:
    d = min_dist_two_polygons(poly1, poly2)
    return f"{d:.15f}"


def gen_task_g_tests(out_dir: str, rng: random.Random):
    os.makedirs(out_dir, exist_ok=True)

    cases = []

    # 1. Два квадрата на расстоянии 1
    cases.append(("two_squares_d1",
                 [(0, 0), (1, 0), (1, 1), (0, 1)],
                 [(5, 0), (6, 0), (6, 1), (5, 1)]))

    # 2. Два треугольника
    cases.append(("two_triangles",
                 [(0, 0), (10, 0), (5, 10)],
                 [(20, 0), (30, 0), (25, 10)]))

    # 3. Параллельные отрезки-многоугольники (два прямоугольника рядом)
    cases.append(("parallel_rects",
                 [(0, 0), (2, 0), (2, 4), (0, 4)],
                 [(5, 0), (7, 0), (7, 4), (5, 4)]))

    # 4. Касание — расстояние 0 (touching)
    cases.append(("touching",
                 [(0, 0), (1, 0), (1, 1), (0, 1)],
                 [(1, 0), (2, 0), (2, 1), (1, 1)]))

    # 5. Два треугольника с вершинами близко
    cases.append(("close_triangles",
                 [(0, 0), (3, 0), (2, 3)],
                 [(4, 0), (6, 0), (5, 2)]))

    # 6. Один треугольник, одна точка (n=1)
    cases.append(("triangle_and_point",
                 [(0, 0), (10, 0), (5, 10)],
                 [(20, 0)]))

    # 7. Две точки (n=1, m=1)
    cases.append(("two_points",
                 [(0, 0)],
                 [(3, 4)]))

    # 8. Большие координаты
    cases.append(("big_coords",
                 [(0, 0), (100000000, 0), (100000000, 100000000), (0, 100000000)],
                 [(200000000, 0), (300000000, 0), (300000000, 100000000), (200000000, 100000000)]))

    # 9. Диагональное расположение
    cases.append(("diagonal",
                 [(0, 0), (1, 0), (1, 1), (0, 1)],
                 [(3, 3), (4, 3), (4, 4), (3, 4)]))

    # 10. Один квадрат, один треугольник
    cases.append(("square_triangle",
                 [(0, 0), (2, 0), (2, 2), (0, 2)],
                 [(5, 1), (7, 1), (6, 3)]))

    # 11. Длинный узкий многоугольник
    cases.append(("long_narrow",
                 [(0, 0), (100, 0), (100, 1), (0, 1)],
                 [(102, 0), (200, 0), (200, 1), (102, 1)]))

    # 12. Многоугольники на одной горизонтали
    cases.append(("same_y",
                 [(0, 5), (2, 5), (2, 7), (0, 7)],
                 [(5, 5), (7, 5), (7, 7), (5, 7)]))

    # 13. Один треугольник, одна точка далеко
    cases.append(("triangle_far_point",
                 [(0, 0), (1, 0), (0, 1)],
                 [(100, 100)]))

    # 14. Два пятиугольника
    n1 = 5
    pent1 = [(10 * math.cos(2 * math.pi * i / n1), 10 * math.sin(2 * math.pi * i / n1)) for i in range(n1)]
    pent1 = [(int(p[0] * 10), int(p[1] * 10)) for p in pent1]
    pent2_shifted = [(int(p[0] + 50), int(p[1] + 50)) for p in pent1]
    cases.append(("two_pentagons", pent1, pent2_shifted))

    # 15. Два треугольника с расстоянием по вертикали
    cases.append(("vertical_sep",
                 [(0, 0), (5, 0), (3, 4)],
                 [(0, 10), (5, 10), (3, 14)]))

    # 16. Один многоугольник — 6 вершин (гексагон)
    n6 = 6
    hex1 = [(20 * math.cos(2 * math.pi * i / n6), 20 * math.sin(2 * math.pi * i / n6)) for i in range(n6)]
    hex1 = [(int(p[0]), int(p[1])) for p in hex1]
    hex2_shifted = [(int(p[0] + 60), int(p[1] + 60)) for p in hex1]
    cases.append(("hexagons", hex1, hex2_shifted))

    # 17. Точки с общими координатами (касание в вершине)
    cases.append(("touch_vertex",
                 [(0, 0), (1, 0), (1, 1), (0, 1)],
                 [(1, 1), (2, 1), (2, 2), (1, 2)]))

    # 18. Один треугольник, один квадрат — близкие рёбра
    cases.append(("close_edge",
                 [(0, 0), (4, 0), (2, 3)],
                 [(5, 0), (9, 0), (9, 3), (5, 3)]))

    # 19. Один четырёхугольник, другой треугольник — разные ориентации
    cases.append(("different_orient",
                 [(0, 0), (3, 0), (3, 3), (0, 3)],
                 [(10, 5), (15, 5), (12, 10)]))

    # 20. Два многоугольника с одинаковой Y-координатой нижней грани
    cases.append(("same_bottom",
                 [(0, 0), (2, 0), (2, 2), (0, 2)],
                 [(4, 0), (6, 0), (6, 2), (4, 2)]))

    # 21. Один маленький и один большой (вложенные — расстояние 0)
    cases.append(("tiny_big",
                 [(0, 0), (1, 0), (1, 1), (0, 1)],
                 [(0, 0), (100, 0), (100, 100), (0, 100)]))

    # 22. Два вырожденных — две точки каждый (отрезки)
    cases.append(("two_segments",
                 [(0, 0), (1, 0)],
                 [(3, 0), (4, 0)]))

    # 23. Два многоугольника — перпендикулярные
    cases.append(("perpendicular",
                 [(0, 0), (2, 0), (2, 1), (0, 1)],
                 [(3, 0), (3, 3), (4, 3), (4, 0)]))

    # 24. Один четырёхугольник, другой — пятиугольник
    quad = [(0, 0), (4, 0), (4, 4), (0, 4)]
    pent = [(8, 2), (10, 0), (12, 2), (10, 4), (8, 4)]
    cases.append(("quad_pent", quad, pent))

    # 25. Случайные выпуклые многоугольники
    for seed_id in range(26, 36):
        r = random.Random(seed_id)
        n1 = r.randint(3, 20)
        n2 = r.randint(3, 20)
        center1 = (r.randint(-50, 50), r.randint(-50, 50))
        center2 = (r.randint(60, 100), r.randint(-50, 50))
        poly1 = []
        poly2 = []
        for i in range(n1):
            angle = 2 * math.pi * i / n1
            poly1.append((
                int(center1[0] + 10 * math.cos(angle)),
                int(center1[1] + 10 * math.sin(angle))
            ))
        for i in range(n2):
            angle = 2 * math.pi * i / n2
            poly2.append((
                int(center2[0] + 10 * math.cos(angle)),
                int(center2[1] + 10 * math.sin(angle))
            ))
        cases.append((f"random_{seed_id}", poly1, poly2))

    idx = 1
    for name, p1, p2 in cases:
        # Convert float coords to int where needed
        p1_int = [(int(round(p[0])), int(round(p[1]))) for p in p1]
        p2_int = [(int(round(p[0])), int(round(p[1]))) for p in p2]

        inp = f"{len(p1_int)}\n"
        for p in p1_int:
            inp += f"{p[0]} {p[1]}\n"
        inp += f"{len(p2_int)}\n"
        for p in p2_int:
            inp += f"{p[0]} {p[1]}\n"

        exp = solve_g(p1_int, p2_int)

        with open(os.path.join(out_dir, f"input{idx}.txt"), "w") as f:
            f.write(inp)
        with open(os.path.join(out_dir, f"expected{idx}.txt"), "w") as f:
            f.write(exp + "\n")
        idx += 1

    print(f"Task G: {idx - 1} test pairs generated in {out_dir}")


# =====================================================================
# ЗАДАЧА H: пересечение отрезков (сигареты)
# =====================================================================

def segments_intersect(x1, y1, x2, y2, x3, y3, x4, y4):
    """Проверка пересечения отрезков (x1,y1)-(x2,y2) и (x3,y3)-(x4,y4)."""
    d1 = cross2d(x3, y3, x4, y4, x1, y1)
    d2 = cross2d(x3, y3, x4, y4, x2, y2)
    d3 = cross2d(x1, y1, x2, y2, x3, y3)
    d4 = cross2d(x1, y1, x2, y2, x4, y4)

    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and \
       ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return True

    # Проверка общих точек
    if d1 == 0 and on_segment(x3, y3, x4, y4, x1, y1):
        return True
    if d2 == 0 and on_segment(x3, y3, x4, y4, x2, y2):
        return True
    if d3 == 0 and on_segment(x1, y1, x2, y2, x3, y3):
        return True
    if d4 == 0 and on_segment(x1, y1, x2, y2, x4, y4):
        return True

    return False


def on_segment(ax, ay, bx, by, px, py):
    return (min(ax, bx) <= px <= max(ax, bx) and
            min(ay, by) <= py <= max(ay, by) and
            cross2d(ax, ay, bx, by, px, py) == 0)


def solve_h(segments: List[Tuple[int, int, int, int, int]]) -> str:
    """
    segments: list of (x1, y1, x2, y2, id) where id is 1-based index
    Returns "NO" or "YES\nid1 id2"
    """
    n = len(segments)
    for i in range(n):
        for j in range(i + 1, n):
            s1 = segments[i]
            s2 = segments[j]
            if segments_intersect(s1[0], s1[1], s1[2], s1[3],
                                  s2[0], s2[1], s2[2], s2[3]):
                return f"YES\n{s1[4]} {s2[4]}"
    return "NO"


def gen_task_h_tests(out_dir: str, rng: random.Random):
    os.makedirs(out_dir, exist_ok=True)

    cases = []

    # 1. Два пересекающихся отрезка (крест)
    cases.append(("intersect_cross", [(0, 0, 2, 2, 1), (0, 2, 2, 0, 2)]))

    # 2. Два непересекающихся
    cases.append(("no_intersect_separate", [(0, 0, 1, 0, 1), (3, 0, 4, 0, 2)]))

    # 3. Два параллельных непересекающихся
    cases.append(("parallel_no_intersect", [(0, 0, 2, 0, 1), (0, 1, 2, 1, 2)]))

    # 4. Два параллельных наложенных
    cases.append(("parallel_overlapping", [(0, 0, 2, 0, 1), (1, 0, 3, 0, 2)]))

    # 5. Касание в конце
    cases.append(("touch_end", [(0, 0, 2, 0, 1), (2, 0, 4, 0, 2)]))

    # 6. Касание в середине
    cases.append(("touch_mid", [(0, 0, 2, 0, 1), (1, -1, 1, 1, 2)]))

    # 7. Общий конец (пересекаются в вершине)
    cases.append(("shared_endpoint", [(0, 0, 2, 2, 1), (2, 2, 4, 0, 2)]))

    # 8. Вертикальный и горизонтальный
    cases.append(("vert_horiz", [(1, 0, 1, 2, 1), (0, 1, 2, 1, 2)]))

    # 9. Два вертикальных непересекающихся
    cases.append(("two_vert_separate", [(0, 0, 0, 2, 1), (2, 3, 2, 5, 2)]))

    # 10. Два вертикальных пересекающихся (перекрытие)
    cases.append(("two_vert_overlap", [(0, 0, 0, 4, 1), (0, 2, 0, 6, 2)]))

    # 11. Два вертикальных совпадающих
    cases.append(("two_vert_same", [(0, 0, 0, 4, 1), (0, 0, 0, 4, 2)]))

    # 12. Один вырожденный (точка) не на другом
    cases.append(("degenerate_no_intersect", [(1, 1, 1, 1, 1), (0, 0, 2, 2, 2)]))

    # 13. Один вырожденный на другом
    cases.append(("degenerate_on", [(1, 1, 1, 1, 1), (0, 0, 2, 2, 2)]))

    # 14. Оба вырожденные — разные точки
    cases.append(("both_degenerate_diff", [(1, 1, 1, 1, 1), (2, 2, 2, 2, 2)]))

    # 15. Оба вырожденные — одна точка
    cases.append(("both_degenerate_same", [(1, 1, 1, 1, 1), (1, 1, 1, 1, 2)]))

    # 16. Три отрезка, первые два не пересекаются, но третий пересекает оба
    cases.append(("three_intersect", [(0, 0, 1, 0, 1), (2, 0, 3, 0, 2), (2, -1, 2, 1, 3)]))

    # 17. Пересекаются 2 и 3
    cases.append(("no_then_yes", [(0, 0, 1, 0, 1), (2, 0, 3, 0, 2), (1, -1, 1, 1, 3)]))

    # 18. Диагональные пересекающиеся
    cases.append(("diagonal_intersect", [(0, 0, 4, 4, 1), (0, 4, 4, 0, 2)]))

    # 19. Один длинный, один короткий
    cases.append(("long_short", [(0, 0, 100, 0, 1), (50, -1, 50, 1, 2)]))

    # 20. Все не пересекаются
    cases.append(("all_no_intersect", [
        (0, 0, 1, 0, 1), (3, 0, 4, 0, 2), (6, 0, 7, 0, 3),
        (9, 0, 10, 0, 4), (12, 0, 13, 0, 5)
    ]))

    # 21. Координаты с отрицательными значениями
    cases.append(("negative_coords", [(-5, -5, 5, 5, 1), (-5, 5, 5, -5, 2)]))

    # 22. Отрезок касается другого в середине
    cases.append(("touch_in_middle", [(0, 0, 4, 0, 1), (2, 0, 2, 3, 2)]))

    # 23. Один отрезок полностью внутри другого (collinear)
    cases.append(("collinear_contained", [(0, 0, 10, 0, 1), (3, 0, 7, 0, 2)]))

    # 24. Один отрезок collinear но не перекрывается
    cases.append(("collinear_no_overlap", [(0, 0, 2, 0, 1), (3, 0, 5, 0, 2)]))

    # 25. Один отрезок collinear, частично перекрывается
    cases.append(("collinear_partial", [(0, 0, 5, 0, 1), (3, 0, 8, 0, 2)]))

    # 26. Случайные отрезки (могут пересекаться)
    for seed_id in range(26, 36):
        r = random.Random(seed_id)
        n_segs = r.randint(2, 10)
        segs = []
        for i in range(n_segs):
            x1, y1 = r.randint(-100, 100), r.randint(-100, 100)
            x2 = x1 + r.randint(-50, 50)
            y2 = y1 + r.randint(-50, 50)
            segs.append((x1, y1, x2, y2, i + 1))
        cases.append((f"random_{seed_id}", segs))

    idx = 1
    for name, segs in cases:
        inp = f"{len(segs)}\n"
        for s in segs:
            inp += f"{s[0]} {s[1]} {s[2]} {s[3]}\n"
        exp = solve_h(segs)

        with open(os.path.join(out_dir, f"input{idx}.txt"), "w") as f:
            f.write(inp)
        with open(os.path.join(out_dir, f"expected{idx}.txt"), "w") as f:
            f.write(exp + "\n")
        idx += 1

    print(f"Task H: {idx - 1} test pairs generated in {out_dir}")


# =====================================================================
# ЗАДАЧА I: триангуляция многоугольника (ear clipping)
# =====================================================================

def polygon_area_signed(pts):
    """Signed area * 2."""
    n = len(pts)
    s = 0
    for i in range(n):
        j = (i + 1) % n
        s += pts[i][0] * pts[j][1] - pts[i][1] * pts[j][0]
    return s


def is_ear(points, idx):
    """Проверяет, является ли vertex[idx] 'ухом' (ear) многоугольника."""
    n = len(points)
    if n <= 3:
        return True

    prev_v = points[(idx - 1) % n]
    curr_v = points[idx]
    next_v = points[(idx + 1) % n]

    # Проверяем что угол выпуклый
    c = cross2d(prev_v[0], prev_v[1], curr_v[0], curr_v[1], next_v[0], next_v[1])
    if c <= 0:
        return False

    # Проверяем что внутри нет других вершин
    for i in range(n):
        if i == (idx - 1) % n or i == idx or i == (idx + 1) % n:
            continue
        if point_in_triangle(points[i], prev_v, curr_v, next_v):
            return False

    return True


def point_in_triangle(p, a, b, c, cw=False):
    """Проверяет что точка p внутри или на границе треугольника a,b,c.
    Для CCW (cw=False): проверяем >= 0 (левая сторона всех рёбер).
    Для CW (cw=True): проверяем <= 0 (правая сторона всех рёбер).
    """
    if cw:
        return (cross2d(a[0], a[1], b[0], b[1], p[0], p[1]) <= 0 and
                cross2d(b[0], b[1], c[0], c[1], p[0], p[1]) <= 0 and
                cross2d(c[0], c[1], a[0], a[1], p[0], p[1]) <= 0)
    else:
        return (cross2d(a[0], a[1], b[0], b[1], p[0], p[1]) >= 0 and
                cross2d(b[0], b[1], c[0], c[1], p[0], p[1]) >= 0 and
                cross2d(c[0], c[1], a[0], a[1], p[0], p[1]) >= 0)


def seg_intersect_2d(ax, ay, bx, by, cx, cy, dx, dy):
    """Проверка пересечения отрезков (включая концы и коллинеарность)."""
    d1 = cross2d(cx, cy, dx, dy, ax, ay)
    d2 = cross2d(cx, cy, dx, dy, bx, by)
    d3 = cross2d(ax, ay, bx, by, cx, cy)
    d4 = cross2d(ax, ay, bx, by, dx, dy)

    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and \
       ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return True

    if d1 == 0 and on_segment_2d(cx, cy, dx, dy, ax, ay): return True
    if d2 == 0 and on_segment_2d(cx, cy, dx, dy, bx, by): return True
    if d3 == 0 and on_segment_2d(ax, ay, bx, by, cx, cy): return True
    if d4 == 0 and on_segment_2d(ax, ay, bx, by, dx, dy): return True

    return False


def on_segment_2d(ax, ay, bx, by, px, py):
    return (min(ax, bx) <= px <= max(ax, bx) and
            min(ay, by) <= py <= max(ay, by))


def is_valid_diagonal(pts, alive, prev_v, next_v, a, b):
    """Проверка: диагональ (a, b) не пересекает никакие рёбра многоугольника."""
    for v in alive:
        c = v
        d = next_v[v]

        # Пропускаем рёбра, общие с диагональю
        if c == a or c == b or d == a or d == b:
            continue
        # Пропускаем смежные рёбра
        if (d == prev_v[a] and c == a) or (c == prev_v[a] and d == a):
            continue
        if (d == prev_v[b] and c == b) or (c == prev_v[b] and d == b):
            continue

        if seg_intersect_2d(pts[a][0], pts[a][1], pts[b][0], pts[b][1],
                           pts[c][0], pts[c][1], pts[d][0], pts[d][1]):
            return False
    return True


def solve_i(points: List[Tuple[int, int]]) -> str:
    """
    Robust ear clipping triangulation.
    Возвращает N-3 диагонали как строку "p q\n..."
    
    Фиксы:
    - >=0 проверка для point_in_triangle (для CCW), <=0 для CW
    - Разрешаем коллинеарные вершины (c < 0 вместо c <= 0 для выпуклости)
    - Валидация диагонали: проверяем что (prev, next) не пересекает рёбра
    - Фолбэк: если нет ушей — ищем любую валидную диагональ
    """
    n = len(points)
    if n < 3:
        return ""

    # Определяем направление обхода
    area2 = polygon_area_signed(points)
    cw = area2 < 0

    # Связанный список вершин
    verts = list(range(n))
    prev_v = {}
    next_v = {}
    for i in range(n):
        next_v[verts[i]] = verts[(i + 1) % n]
        prev_v[verts[i]] = verts[(i - 1) % n]

    alive = set(verts)
    diagonals = []

    remaining = n
    start = verts[0]
    while remaining > 3:
        # Найти ухо
        ear_found = False
        cur = start
        for _ in range(remaining):
            if cur not in alive:
                cur = next_v.get(cur, cur)
                continue
            prev_i = prev_v[cur]
            nxt = next_v[cur]

            # Проверяем выпуклость
            c = cross2d(
                points[prev_i][0], points[prev_i][1],
                points[cur][0], points[cur][1],
                points[nxt][0], points[nxt][1]
            )

            # Для CCW: c < 0 = вогнутый (c >= 0 = выпуклый или коллинеарный)
            # Для CW: c > 0 = вогнутый (c <= 0 = выпуклый или коллинеарный)
            if (not cw and c < 0) or (cw and c > 0):
                cur = next_v[cur]
                continue

            # Проверяем что внутри треугольника (prev, cur, next) нет других вершин
            is_ear_flag = True
            for other in alive:
                if other == prev_i or other == cur or other == nxt:
                    continue
                if point_in_triangle(points[other], points[prev_i], points[cur], points[nxt], cw=cw):
                    is_ear_flag = False
                    break

            if not is_ear_flag:
                cur = next_v[cur]
                continue

            # Дополнительно: проверяем что диагональ (prev, next) не пересекает рёбра
            if not is_valid_diagonal(points, alive, prev_v, next_v, prev_i, nxt):
                cur = next_v[cur]
                continue

            # Это ухо — добавляем диагональ
            diagonals.append(f"{prev_i} {nxt}")
            # Сохраняем след. вершину ДО удаления
            next_alive = next_v[cur]
            alive.remove(cur)
            next_v[prev_i] = nxt
            prev_v[nxt] = prev_i
            remaining -= 1
            # Начинаем со следующей вершины
            start = next_alive
            ear_found = True
            break

        if not ear_found:
            # Фолбэк: ищем любую валидную диагональ для расщепления
            diag_found = False
            for v1 in sorted(alive):
                for v2 in sorted(alive):
                    if v1 >= v2:
                        continue
                    if next_v[v1] == v2 or prev_v[v1] == v2:
                        continue
                    if is_valid_diagonal(points, alive, prev_v, next_v, v1, v2):
                        diagonals.append(f"{v1} {v2}")
                        diag_found = True

                        # Удаляем вершины между v1 и v2 (короткая дуга)
                        to_remove = []
                        cur2 = next_v[v1]
                        while cur2 != v2:
                            to_remove.append(cur2)
                            cur2 = next_v[cur2]
                        for rm in to_remove:
                            alive.discard(rm)
                            remaining -= 1
                        next_v[v1] = v2
                        prev_v[v2] = v1
                        break
                if diag_found:
                    break

            if not diag_found:
                break

    return "\n".join(diagonals)


def gen_task_i_tests(out_dir: str, rng: random.Random):
    os.makedirs(out_dir, exist_ok=True)

    cases = []

    # 1. Треугольник (n=3)
    cases.append(("triangle", [(0, 0), (1, 0), (1, 1)]))

    # 2. Квадрат (n=4)
    cases.append(("square", [(0, 0), (1, 0), (1, 1), (0, 1)]))

    # 3. Пятиугольник (n=5)
    cases.append(("pentagon", [(0, 0), (2, 0), (3, 2), (1, 3), (-1, 1)]))

    # 4. Шестиугольник (n=6)
    cases.append(("hexagon", [(0, 0), (3, 0), (4, 2), (3, 4), (0, 4), (-1, 2)]))

    # 5. Выпуклый 10-угольник
    n10 = 10
    decagon = [(10 * math.cos(2 * math.pi * i / n10), 10 * math.sin(2 * math.pi * i / n10)) for i in range(n10)]
    decagon = [(int(p[0]), int(p[1])) for p in decagon]
    cases.append(("decagon", decagon))

    # 6. С-образный (невыпуклый)
    cases.append(("C_shape", [(0, 0), (5, 0), (5, 1), (2, 1), (2, 3), (5, 3), (5, 4), (0, 4)]))

    # 7. L-образный
    cases.append(("L_shape", [(0, 0), (3, 0), (3, 1), (1, 1), (1, 3), (0, 3)]))

    # 8. Звезда (5-конечная)
    star_pts = []
    for i in range(10):
        angle = 2 * math.pi * i / 10 - math.pi / 2
        r = 10 if i % 2 == 0 else 4
        star_pts.append((int(r * math.cos(angle)), int(r * math.sin(angle))))
    cases.append(("star5", star_pts))

    # 9. Коллинеарный угол
    cases.append(("collinear_angle", [(0, 0), (2, 0), (4, 0), (4, 4), (0, 4)]))

    # 10. Прямоугольник с выемкой
    cases.append(("rect_notch", [(0, 0), (4, 0), (4, 4), (2, 2), (0, 4)]))

    # 11. Выпуклый 20-угольник
    n20 = 20
    poly20 = [(20 * math.cos(2 * math.pi * i / n20), 20 * math.sin(2 * math.pi * i / n20)) for i in range(n20)]
    poly20 = [(int(p[0]), int(p[1])) for p in poly20]
    cases.append(("icosagon", poly20))

    # 12. Узкий вытянутый
    cases.append(("narrow", [(0, 0), (20, 0), (20, 1), (15, 1), (15, 2), (5, 2), (5, 1), (0, 1)]))

    # 13. Один вогнутый угол
    cases.append(("one_reflex", [(0, 0), (5, 0), (5, 5), (2, 3), (0, 5)]))

    # 14. Несколько вогнутых
    cases.append(("many_reflex", [(0, 0), (6, 0), (6, 6), (3, 3), (0, 6), (0, 3)]))

    # 15. Крестообразный
    cases.append(("cross", [(2, 0), (4, 0), (4, 2), (6, 2), (6, 4), (4, 4), (4, 6), (2, 6), (2, 4), (0, 4), (0, 2), (2, 2)]))

    # 16. С ушком
    cases.append(("triangle_ear", [(0, 0), (3, 0), (3, 3), (1, 1), (0, 3)]))

    # 17. N-образный
    cases.append(("N_shape", [(0, 0), (1, 0), (1, 2), (2, 2), (2, 0), (3, 0), (3, 3), (0, 3)]))

    # 18. Выпуклый 50-угольник
    n50 = 50
    poly50 = [(50 * math.cos(2 * math.pi * i / n50), 50 * math.sin(2 * math.pi * i / n50)) for i in range(n50)]
    poly50 = [(int(p[0]), int(p[1])) for p in poly50]
    cases.append(("convex50", poly50))

    # 19. Случайный невыпуклый
    rng2 = random.Random(99)
    n15 = 15
    angles15 = sorted([rng2.uniform(0, 2 * math.pi) for _ in range(n15)])
    center15 = (10, 10)
    random_poly = []
    for a in angles15:
        rr = rng2.uniform(5, 15)
        random_poly.append((int(center15[0] + rr * math.cos(a)), int(center15[1] + rr * math.sin(a))))
    cases.append(("random_nonconvex", random_poly))

    # 20. Прямоугольный (все углы 90/270)
    cases.append(("rect_poly", [(0, 0), (4, 0), (4, 2), (2, 2), (2, 4), (0, 4)]))

    # 21-30. Случайные выпуклые
    for seed_id in range(21, 31):
        r = random.Random(seed_id)
        n_rand = r.randint(4, 30)
        center = (r.randint(-20, 20), r.randint(-20, 20))
        poly = []
        for i in range(n_rand):
            angle = 2 * math.pi * i / n_rand
            poly.append((
                int(center[0] + r.randint(5, 20) * math.cos(angle)),
                int(center[1] + r.randint(5, 20) * math.sin(angle))
            ))
        cases.append((f"convex_random_{seed_id}", poly))

    idx = 1
    for name, pts in cases:
        exp = solve_i(pts)
        inp = f"{len(pts)}\n"
        for p in pts:
            inp += f"{p[0]} {p[1]}\n"
        with open(os.path.join(out_dir, f"input{idx}.txt"), "w") as f:
            f.write(inp)
        with open(os.path.join(out_dir, f"expected{idx}.txt"), "w") as f:
            if exp:
                f.write(exp + "\n")
            else:
                f.write("")
        idx += 1

    print(f"Task I: {idx - 1} test pairs generated in {out_dir}")


# =====================================================================
# MAIN
# =====================================================================

def main():
    import argparse
    ap = argparse.ArgumentParser(description="Generate tests for tasks F, G, H, I")
    ap.add_argument("--tasks", nargs="+", default=["F", "G", "H", "I"],
                    help="Tasks to generate (default: F G H I)")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rng = random.Random(args.seed)

    for task in args.tasks:
        out_dir = os.path.join("tests", f"task_{task}")
        gen_func = {
            "F": gen_task_f_tests,
            "G": gen_task_g_tests,
            "H": gen_task_h_tests,
            "I": gen_task_i_tests,
        }[task]
        gen_func(out_dir, rng)


if __name__ == "__main__":
    sys.exit(main())
