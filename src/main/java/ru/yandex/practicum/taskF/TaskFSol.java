import java.io.*;
import java.util.*;

public class Main {
    record Point(long x, long y) {}

    // Векторное произведение (b - a) × (c - a).
    static long cross(Point a, Point b, Point c) {
        return (b.x() - a.x()) * (c.y() - a.y())
             - (b.y() - a.y()) * (c.x() - a.x());
    }

    public static void main(String[] args) throws IOException {
        FastScanner in = new FastScanner();
        int n = (int) in.nextLong();

        Point[] points = new Point[n];
        for (int i = 0; i < n; i++) {
            points[i] = new Point(in.nextLong(), in.nextLong());
        }

        Arrays.sort(points, Comparator.comparingLong(Point::x)
                                      .thenComparingLong(Point::y));

        int m = 0;
        for (Point p : points) {
            if (m == 0 || !p.equals(points[m - 1])) {
                points[m++] = p;
            }
        }

        Point[] hull = new Point[2 * m];
        int k = 0;

        // Нижняя цепь: слева направо.
        for (int i = 0; i < m; i++) {
            Point p = points[i];
            while (k >= 2 && cross(hull[k - 2], hull[k - 1], p) <= 0) {
                k--;
            }
            hull[k++] = p;
        }

        // Верхняя цепь: справа налево.
        int lowerSize = k;
        for (int i = m - 2; i >= 0; i--) {
            Point p = points[i];
            while (k > lowerSize && cross(hull[k - 2], hull[k - 1], p) <= 0) {
                k--;
            }
            hull[k++] = p;
        }

        if (m > 1) {
            k--; // Убираем повтор первой вершины.
        }

        long area2 = 0;
        for (int i = 1; i + 1 < k; i++) {
            // Оболочка построена против часовой стрелки.
            area2 += cross(hull[0], hull[i], hull[i + 1]);
        }

        StringBuilder out = new StringBuilder();
        out.append(k).append('\n');

        // Выводим по часовой стрелке, начиная с той же вершины, как в примере.
        appendPoint(out, hull[0]);
        for (int i = k - 1; i >= 1; i--) {
            appendPoint(out, hull[i]);
        }

        out.append(area2 / 2)
           .append(area2 % 2 == 0 ? ".0" : ".5")
           .append('\n');
        System.out.print(out);
    }

    static void appendPoint(StringBuilder out, Point p) {
        out.append(p.x()).append(' ').append(p.y()).append('\n');
    }

    static final class FastScanner {
        private final InputStream in = System.in;
        private final byte[] buffer = new byte[1 << 16];
        private int pos, size;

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
                if (c == -1) throw new EOFException();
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
