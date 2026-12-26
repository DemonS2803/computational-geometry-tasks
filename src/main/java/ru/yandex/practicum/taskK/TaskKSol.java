import java.io.BufferedInputStream;
import java.io.IOException;
import java.math.BigDecimal;
import java.math.BigInteger;
import java.util.Arrays;
import java.util.Comparator;

public class Main {
    private record Point(long x, long y) {}

    // Удвоенная ориентированная площадь треугольника abc.
    private static long cross(Point a, Point b, Point c) {
        return (b.x - a.x) * (c.y - a.y)
             - (b.y - a.y) * (c.x - a.x);
    }

    private static long dist2(Point a, Point b) {
        long dx = a.x - b.x;
        long dy = a.y - b.y;
        return dx * dx + dy * dy;
    }

    private static Point[] convexHull(Point[] points) {
        Arrays.sort(points, Comparator.comparingLong(Point::x)
                                      .thenComparingLong(Point::y));

        int n = 0;
        for (Point p : points) {
            if (n == 0 || !p.equals(points[n - 1])) {
                points[n++] = p;
            }
        }

        if (n <= 1) {
            return Arrays.copyOf(points, n);
        }

        Point[] hull = new Point[2 * n];
        int size = 0;

        for (int i = 0; i < n; i++) {
            Point p = points[i];
            while (size >= 2 &&
                    cross(hull[size - 2], hull[size - 1], p) <= 0) {
                size--;
            }
            hull[size++] = p;
        }

        int lowerSize = size;
        for (int i = n - 2; i >= 0; i--) {
            Point p = points[i];
            while (size > lowerSize &&
                    cross(hull[size - 2], hull[size - 1], p) <= 0) {
                size--;
            }
            hull[size++] = p;
        }

        // Последняя точка совпадает с первой.
        return Arrays.copyOf(hull, size - 1);
    }

    private static long check(long best, Point a, Point b, Point p) {
        return Math.max(best, Math.max(dist2(a, p), dist2(b, p)));
    }

    private static long diameterSquared(Point[] hull) {
        int m = hull.length;
        if (m <= 1) return 0;
        if (m == 2) return dist2(hull[0], hull[1]);

        long best = 0;
        int j = 1;

        for (int i = 0; i < m; i++) {
            Point a = hull[i];
            Point b = hull[(i + 1) % m];

            int next = (j + 1) % m;
            while (cross(a, b, hull[next]) > cross(a, b, hull[j])) {
                j = next;
                next = (j + 1) % m;
            }

            best = check(best, a, b, hull[j]);

            // При равной площади противоположная сторона — целое ребро.
            long area = cross(a, b, hull[j]);
            if (cross(a, b, hull[next]) == area) {
                best = check(best, a, b, hull[next]);
            }
            int prev = (j + m - 1) % m;
            if (cross(a, b, hull[prev]) == area) {
                best = check(best, a, b, hull[prev]);
            }
        }

        return best;
    }

    public static void main(String[] args) throws IOException {
        FastInput in = new FastInput();
        int n = (int) in.nextLong();

        Point[] points = new Point[n];
        for (int i = 0; i < n; i++) {
            points[i] = new Point(in.nextLong(), in.nextLong());
        }

        long d = diameterSquared(convexHull(points));

        int scale = 15;
        BigInteger scaledRoot = BigInteger.valueOf(d)
                .multiply(BigInteger.TEN.pow(2 * scale))
                .sqrt();

        System.out.println(new BigDecimal(scaledRoot, scale).toPlainString());
    }

    private static final class FastInput {
        private final BufferedInputStream in = new BufferedInputStream(System.in);

        long nextLong() throws IOException {
            int c;
            do {
                c = in.read();
            } while (c != -1 && c <= ' ');

            boolean negative = c == '-';
            if (negative) c = in.read();

            long value = 0;
            while (c >= '0' && c <= '9') {
                value = value * 10 + (c - '0');
                c = in.read();
            }
            return negative ? -value : value;
        }
    }
}
