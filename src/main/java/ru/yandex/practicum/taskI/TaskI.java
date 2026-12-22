package ru.yandex.practicum.taskI;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.StringTokenizer;

public class TaskI {

    static int n;
    static long area2;
    static Point[] points;
    static int[] prev;
    static int[] next;
    static boolean[] alive;

    static class Point {
        long x, y;

        Point(long x, long y) {
            this.x = x;
            this.y = y;
        }
    }

    static long cross(Point a, Point b, Point c) {
        return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
    }

    // Проверка: точка p внутри или на границе треугольника abc
    // Для CCW многоугольника: проверяем >= 0 (левая сторона всех рёбер)
    // Для CW многоугольника: проверяем <= 0 (правая сторона всех рёбер)
    static boolean pointInsideTriangle(Point p, Point a, Point b, Point c) {
        if (area2 > 0) {
            return cross(a, b, p) >= 0
                    && cross(b, c, p) >= 0
                    && cross(c, a, p) >= 0;
        } else {
            return cross(a, b, p) <= 0
                    && cross(b, c, p) <= 0
                    && cross(c, a, p) <= 0;
        }
    }

    // Проверка: пересекаются ли отрезки (ax,ay)-(bx,by) и (cx,cy)-(dx,dy)
    static boolean segIntersect(long ax, long ay, long bx, long by,
                                 long cx, long cy, long dx, long dy) {
        long d1 = cross(new Point(cx, cy), new Point(dx, dy), new Point(ax, ay));
        long d2 = cross(new Point(cx, cy), new Point(dx, dy), new Point(bx, by));
        long d3 = cross(new Point(ax, ay), new Point(bx, by), new Point(cx, cy));
        long d4 = cross(new Point(ax, ay), new Point(bx, by), new Point(dx, dy));

        // Proper intersection
        if (((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) &&
            ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0))) {
            return true;
        }

        // Collinear / endpoint cases
        if (d1 == 0 && onSeg(cx, cy, dx, dy, ax, ay)) return true;
        if (d2 == 0 && onSeg(cx, cy, dx, dy, bx, by)) return true;
        if (d3 == 0 && onSeg(ax, ay, bx, by, cx, cy)) return true;
        if (d4 == 0 && onSeg(ax, ay, bx, by, dx, dy)) return true;

        return false;
    }

    static boolean onSeg(long ax, long ay, long bx, long by, long px, long py) {
        return Math.min(ax, bx) <= px && px <= Math.max(ax, bx) &&
               Math.min(ay, by) <= py && py <= Math.max(ay, by);
    }

    // Проверка: валидна ли диагональ (a, b) — не пересекает никакие рёбра и не проходит через вершины
    static boolean isValidDiagonal(int a, int b) {
        // 1. Проверка: диагональ не проходит через другие alive вершины
        for (int u = 0; u < n; u++) {
            if (!alive[u] || u == a || u == b) continue;
            long cr = cross(points[a], points[b], points[u]);
            if (cr == 0) {
                if (Math.min(points[a].x, points[b].x) <= points[u].x &&
                    points[u].x <= Math.max(points[a].x, points[b].x) &&
                    Math.min(points[a].y, points[b].y) <= points[u].y &&
                    points[u].y <= Math.max(points[a].y, points[b].y)) {
                    return false;
                }
            }
        }

        // 2. Проверка: диагональ не пересекает никакие ОРИГИНАЛЬНЫЕ рёбра
        // (кроме четырёх рёбер, прилегающих к концам диагонали)
        for (int i = 0; i < n; i++) {
            int c = i;
            int d = (i + 1) % n;

            // Пропускаем рёбра, общие с диагональю
            if (c == a || c == b || d == a || d == b) continue;
            // Пропускаем оригинальные рёбра, прилегающие к концам диагонали
            if ((c == (a + n - 1) % n && d == a) || (c == a && d == (a + 1) % n)) continue;
            if ((c == (b + n - 1) % n && d == b) || (c == b && d == (b + 1) % n)) continue;

            if (segIntersect(points[a].x, points[a].y, points[b].x, points[b].y,
                             points[c].x, points[c].y, points[d].x, points[d].y)) {
                return false;
            }
        }
        return true;
    }

    // Проверка: вершина v — ухо многоугольника
    static boolean isEar(int v) {
        int a = prev[v];
        int b = next[v];

        // Проверяем выпуклость угла при v
        // Для CCW (area2 > 0): выпуклый/коллинеарный = cross >= 0 (concave = < 0)
        // Для CW (area2 < 0): выпуклый/коллинеарный = cross <= 0 (concave = > 0)
        long cr = cross(points[a], points[v], points[b]);
        if (area2 > 0) {
            if (cr < 0) return false; // вогнутый
        } else {
            if (cr > 0) return false; // вогнутый
        }

        // Проверяем, что внутри треугольника (a, v, b) нет других alive вершин
        // Используем >= 0 (включая границу), чтобы поймать вершины на ребрах
        for (int u = 0; u < n; u++) {
            if (!alive[u] || u == a || u == v || u == b) continue;
            if (pointInsideTriangle(points[u], points[a], points[v], points[b])) {
                return false; // внутри есть вершина — не ухо
            }
        }

        // Дополнительно: проверяем что диагональ (a, b) не пересекает рёбра
        if (!isValidDiagonal(a, b)) {
            return false;
        }

        return true;
    }

    public static void main(String[] args) {
        readInput();
        solve();
    }

    public static void solve() {
        alive = new boolean[n];
        prev = new int[n];
        next = new int[n];

        // Вычисляем ориентированную площадь
        long area2local = 0;
        for (int i = 0; i < n; i++) {
            int j = (i + 1) % n;
            area2local += points[i].x * points[j].y - points[i].y * points[j].x;
        }
        TaskI.area2 = area2local;

        // Инициализируем связный список
        for (int i = 0; i < n; i++) {
            alive[i] = true;
            if (area2 > 0) {
                prev[i] = (i + n - 1) % n; // CCW
                next[i] = (i + 1) % n;
            } else {
                prev[i] = (i + 1) % n;    // CW
                next[i] = (i + n - 1) % n;
            }
        }

        int remaining = n;
        int start = 0; // Начинаем с вершины 0 (как в Python reference)

        // Пока не останется треугольник
        while (remaining > 3) {
            // Ищем первое ухо, начиная со start и проходя по связному списку
            int ear = -1;
            int cur = start;
            for (int step = 0; step < remaining; step++) {
                if (!alive[cur]) {
                    cur = next[cur];
                    continue;
                }
                if (isEar(cur)) {
                    ear = cur;
                    break;
                }
                cur = next[cur];
            }

            if (ear == -1) {
                // Не нашли ухо — ищем любую валидную диагональ для расщепления
                boolean diagFound = false;
                for (int v1 = 0; v1 < n && !diagFound; v1++) {
                    if (!alive[v1]) continue;
                    for (int v2 = v1 + 1; v2 < n && !diagFound; v2++) {
                        if (!alive[v2]) continue;
                        // Проверяем что v1 и v2 не соседние
                        if (next[v1] == v2 || prev[v1] == v2) continue;

                        // Проверяем что диагональ (v1, v2) валидна
                        if (isValidDiagonal(v1, v2)) {
                            System.out.println(v1 + " " + v2);
                            diagFound = true;

                            // Удаляем вершины между v1 и v2 (короткая дуга)
                            int tmp = next[v1];
                            while (tmp != v2) {
                                alive[tmp] = false;
                                tmp = next[tmp];
                                remaining--;
                            }
                            next[v1] = v2;
                            prev[v2] = v1;
                        }
                    }
                }
                if (!diagFound) {
                    break; // Защита от бесконечного цикла
                }
                continue;
            }

            // Удаляем ухо ear
            int a = prev[ear];
            int b = next[ear];

            // Выводим диагональ (или ребро, если remaining == 4)
            System.out.println(a + " " + b);

            // Сохраняем следующую вершину ДО удаления
            int nextAlive = next[ear];

            // Удаляем ear из связного списка
            alive[ear] = false;
            next[a] = b;
            prev[b] = a;
            remaining--;

            // Начинаем со следующей вершины после удалённой (как в Python)
            start = nextAlive;
        }
    }

    static void readInput() {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        try {
            String line = br.readLine();
            if (line == null) return;
            n = Integer.parseInt(line.trim());

            points = new Point[n];
            for (int i = 0; i < n; i++) {
                StringTokenizer st = new StringTokenizer(br.readLine());
                long x = Long.parseLong(st.nextToken());
                long y = Long.parseLong(st.nextToken());
                points[i] = new Point(x, y);
            }
        } catch (IOException e) {
            throw new RuntimeException(e);
        }
    }
}
