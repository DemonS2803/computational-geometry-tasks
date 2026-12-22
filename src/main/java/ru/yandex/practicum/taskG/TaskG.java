package ru.yandex.practicum.taskG;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.StringTokenizer;

public class TaskG {

    static class Point {
        long x, y;

        public Point(String x, String y) {
            this.x = Long.parseLong(x);
            this.y = Long.parseLong(y);
        }
    }

    public static void main(String[] args) {
        try {
            solve();
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    // Расстояние от точки до отрезка [a, b]
    private static double distancePointToSegment(Point p, Point a, Point b) {
        long dx = b.x - a.x;
        long dy = b.y - a.y;
        double lenSq = (double) dx * dx + (double) dy * dy;

        if (lenSq == 0) {
            // a и b совпадают — расстояние до точки a
            double ddx = p.x - a.x;
            double ddy = p.y - a.y;
            return Math.sqrt(ddx * ddx + ddy * ddy);
        }

        // Проекция точки p на прямую ab
        double t = ((p.x - a.x) * dx + (p.y - a.y) * dy) / lenSq;
        t = Math.max(0.0, Math.min(1.0, t));

        double px = a.x + t * dx;
        double py = a.y + t * dy;

        double ddx = p.x - px;
        double ddy = p.y - py;
        return Math.sqrt(ddx * ddx + ddy * ddy);
    }

    public static void solve() throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));

        // Читаем первый многоугольник
        int n = Integer.parseInt(br.readLine().trim());
        Point[] poly1 = new Point[n];
        for (int i = 0; i < n; i++) {
            StringTokenizer st = new StringTokenizer(br.readLine());
            poly1[i] = new Point(st.nextToken(), st.nextToken());
        }

        // Читаем второй многоугольник
        int m = Integer.parseInt(br.readLine().trim());
        Point[] poly2 = new Point[m];
        for (int i = 0; i < m; i++) {
            StringTokenizer st = new StringTokenizer(br.readLine());
            poly2[i] = new Point(st.nextToken(), st.nextToken());
        }

        // Минимальное расстояние — минимум расстояний от каждой вершины
        // одного многоугольника до каждого отрезка другого
        double minDist = Double.POSITIVE_INFINITY;

        // От вершин poly1 до отрезков poly2
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < m; j++) {
                int k = (j + 1) % m;
                double d = distancePointToSegment(poly1[i], poly2[j], poly2[k]);
                if (d < minDist) {
                    minDist = d;
                }
            }
        }

        // От вершин poly2 до отрезков poly1
        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                int k = (j + 1) % n;
                double d = distancePointToSegment(poly2[i], poly1[j], poly1[k]);
                if (d < minDist) {
                    minDist = d;
                }
            }
        }

        System.out.println(minDist);
    }
}
