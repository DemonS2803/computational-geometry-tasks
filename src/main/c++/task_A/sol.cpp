#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <limits>
#include <string>
#include <vector>

#include <gmpxx.h>
#include "seg_intersection_tests.h"

struct Point {
    double x, y;
};

struct Dyadic {
    std::uint64_t mantissa;
    int exponent;
    bool negative;
};

static Dyadic decode(double value) {
    std::uint64_t bits;
    std::memcpy(&bits, &value, sizeof(bits));

    const unsigned exp = static_cast<unsigned>((bits >> 52) & 0x7FF);
    const std::uint64_t fraction =
        bits & ((std::uint64_t(1) << 52) - 1);

    Dyadic result;
    result.negative = (bits >> 63) != 0;

    if (exp == 0) {
        result.mantissa = fraction;
        result.exponent = -1074;
    } else {
        result.mantissa = fraction | (std::uint64_t(1) << 52);
        result.exponent = static_cast<int>(exp) - 1075;
    }

    return result;
}

static int commonExponent(const Dyadic values[3]) {
    int result = 0;
    bool found = false;

    for (int i = 0; i < 3; ++i) {
        if (values[i].mantissa != 0) {
            if (!found || values[i].exponent < result) {
                result = values[i].exponent;
            }
            found = true;
        }
    }

    return result;
}

static mpz_class scaledInteger(const Dyadic& value, int exponent) {
    mpz_class result;

    if (value.mantissa == 0) {
        return result;
    }

    mpz_import(
        result.get_mpz_t(),
        1,
        1,
        sizeof(value.mantissa),
        0,
        0,
        &value.mantissa
    );

    mpz_mul_2exp(
        result.get_mpz_t(),
        result.get_mpz_t(),
        static_cast<mp_bitcnt_t>(value.exponent - exponent)
    );

    if (value.negative) {
        mpz_neg(result.get_mpz_t(), result.get_mpz_t());
    }

    return result;
}

static int exactOrientation(
    const Point& a,
    const Point& b,
    const Point& c
) {
    const Dyadic xs[3] = {
        decode(a.x), decode(b.x), decode(c.x)
    };
    const Dyadic ys[3] = {
        decode(a.y), decode(b.y), decode(c.y)
    };

    const int ex = commonExponent(xs);
    const int ey = commonExponent(ys);

    const mpz_class ax = scaledInteger(xs[0], ex);
    const mpz_class bx = scaledInteger(xs[1], ex);
    const mpz_class cx = scaledInteger(xs[2], ex);

    const mpz_class ay = scaledInteger(ys[0], ey);
    const mpz_class by = scaledInteger(ys[1], ey);
    const mpz_class cy = scaledInteger(ys[2], ey);

    const mpz_class dx1 = bx - ax;
    const mpz_class dy1 = by - ay;
    const mpz_class dx2 = cx - ax;
    const mpz_class dy2 = cy - ay;

    const mpz_class determinant = dx1 * dy2 - dy1 * dx2;

    return mpz_sgn(determinant.get_mpz_t());
}

static int compare(double a, double b) {
    return (a > b) - (a < b);
}

static int orientation(
    const Point& a,
    const Point& b,
    const Point& c
) {
    if (a.y == b.y) {
        return compare(b.x, a.x) * compare(c.y, a.y);
    }

    if (a.x == b.x) {
        return -compare(b.y, a.y) * compare(c.x, a.x);
    }

    const double dx1 = b.x - a.x;
    const double dy1 = b.y - a.y;
    const double dx2 = c.x - a.x;
    const double dy2 = c.y - a.y;

    const double left = dx1 * dy2;
    const double right = dy1 * dx2;
    const double determinant = left - right;
    const double magnitude = std::abs(left) + std::abs(right);

    constexpr double eps = std::numeric_limits<double>::epsilon();

    constexpr double minMagnitude =
        std::numeric_limits<double>::min() / eps;

    if (std::isfinite(magnitude) && magnitude >= minMagnitude) {
        const double error = (8.0 * eps) * magnitude;

        if (std::abs(determinant) > error) {
            return determinant > 0.0 ? 1 : -1;
        }
    }

    return exactOrientation(a, b, c);
}

static bool boxesIntersect(
    const Point& a,
    const Point& b,
    const Point& c,
    const Point& d
) {
    return
        std::max(std::min(a.x, b.x), std::min(c.x, d.x)) <=
        std::min(std::max(a.x, b.x), std::max(c.x, d.x))
        &&
        std::max(std::min(a.y, b.y), std::min(c.y, d.y)) <=
        std::min(std::max(a.y, b.y), std::max(c.y, d.y));
}

static bool intersects(
    const Point& a,
    const Point& b,
    const Point& c,
    const Point& d
) {
    if (!boxesIntersect(a, b, c, d)) {
        return false;
    }

    const int o1 = orientation(a, b, c);
    const int o2 = orientation(a, b, d);

    if (o1 != 0 && o1 == o2) {
        return false;
    }

    const int o3 = orientation(c, d, a);
    const int o4 = orientation(c, d, b);

    return !(o3 != 0 && o3 == o4);
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int t;
    if (!(std::cin >> t)) {
        return 0;
    }

    const std::vector<double> tests = genTest(t);
    const std::size_t n = tests.size() / 8;

    std::string answer(n, 'N');

    for (std::size_t i = 0; i < n; ++i) {
        const std::size_t p = 8 * i;

        const Point a{tests[p],     tests[p + 1]};
        const Point b{tests[p + 2], tests[p + 3]};
        const Point c{tests[p + 4], tests[p + 5]};
        const Point d{tests[p + 6], tests[p + 7]};

        if (intersects(a, b, c, d)) {
            answer[i] = 'Y';
        }
    }

    std::cout << answer << '\n';
    return 0;
}