package ru.yandex.practicum.taskF;

import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

public class TaskF {

    private static int n;
    private static Point[] points;
    private static List<Point> hull;

    static class Point implements Comparable<Point> {
        long x, y;

        Point(long x, long y) {
            this.x = x;
            this.y = y;
        }

        @Override
        public int compareTo(Point o) {
            if (this.x != o.x) {
                return Long.compare(this.x, o.x);
            }
            return Long.compare(this.y, o.y);
        }
    }

    public static void main(String[] args) {
        try {
            readInput();
            solve();
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    private static long cross(Point a, Point b, Point c) {
        return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
    }

    public static void solve() {
        Arrays.sort(points);

        List<Point> unique = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            if (i == 0 || points[i].compareTo(points[i - 1]) != 0) {
                unique.add(points[i]);
            }
        }

        int m = unique.size();
        hull = new ArrayList<>();

        if (m == 1) {
            hull.add(unique.get(0));
            System.out.println(1);
            System.out.println(hull.get(0).x + " " + hull.get(0).y);
            System.out.println("0.0");
            return;
        }

        List<Point> lower = new ArrayList<>();
        for (int i = 0; i < m; i++) {
            while (lower.size() >= 2 && cross(lower.get(lower.size() - 2), lower.get(lower.size() - 1), unique.get(i)) <= 0) {
                lower.remove(lower.size() - 1);
            }
            lower.add(unique.get(i));
        }

        List<Point> upper = new ArrayList<>();
        for (int i = m - 1; i >= 0; i--) {
            while (upper.size() >= 2 && cross(upper.get(upper.size() - 2), upper.get(upper.size() - 1), unique.get(i)) <= 0) {
                upper.remove(upper.size() - 1);
            }
            upper.add(unique.get(i));
        }

        for (int i = 0; i < lower.size() - 1; i++) {
            hull.add(lower.get(i));
        }
        for (int i = 0; i < upper.size() - 1; i++) {
            hull.add(upper.get(i));
        }

        long area2 = 0;
        for (int i = 1; i + 1 < hull.size(); i++) {
            area2 += cross(hull.get(0), hull.get(i), hull.get(i + 1));
        }
        area2 = Math.abs(area2);

        StringBuilder sb = new StringBuilder();
        sb.append(hull.size()).append('\n');
        sb.append(hull.get(0).x).append(' ').append(hull.get(0).y).append('\n');
        for (int i = hull.size() - 1; i >= 1; i--) {
            sb.append(hull.get(i).x).append(' ').append(hull.get(i).y).append('\n');
        }

        sb.append(area2 / 2);
        sb.append(area2 % 2 == 0 ? ".0" : ".5");

        System.out.println(sb);
    }

    public static void readInput() throws IOException {
        FastScanner in = new FastScanner(System.in);
        n = (int) in.nextLong();
        points = new Point[n];
        for (int i = 0; i < n; i++) {
            points[i] = new Point(in.nextLong(), in.nextLong());
        }
    }

    static final class FastScanner {
        private final InputStream in;
        private final byte[] buffer = new byte[1 << 16];
        private int pos, size;

        FastScanner(InputStream in) {
            this.in = in;
        }

        private int read() throws IOException {
            if (pos == size) {
                size = in.read(buffer);
                pos = 0;
                if (size < 0) return -1;
            }
            return buffer[pos++] & 255;
        }

        long nextLong() throws IOException {
            int c;
            do {
                c = read();
                if (c == -1) throw new IOException("Unexpected EOF");
            } while (c <= ' ');

            boolean negative = c == '-';
            if (negative) c = read();

            long value = 0;
            while (c >= '0' && c <= '9') {
                value = value * 10 + c - '0';
                c = read();
            }
            return negative ? -value : value;
        }
    }
}