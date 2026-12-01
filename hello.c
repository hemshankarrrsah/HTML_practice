#include <stdio.h>
#include <math.h>

int main() {
    double a, b, c, discriminant, root1, root2, realPart, imagPart;

    printf("Enter coefficients a, b and c: ");
    scanf("%lf %lf %lf", &a, &b, &c);

    if (a == 0) {
        printf("Not a quadratic equation (a cannot be 0).\n");
        return 1;
    }

    discriminant = b * b - 4 * a * c;

    // Case 1: Real and different roots
    if (discriminant > 0) {
        root1 = (-b + sqrt(discriminant)) / (2 * a);
        root2 = (-b - sqrt(discriminant)) / (2 * a);
        printf("root1 = %.2lf and root2 = %.2lf\n", root1, root2);
    }
    // Case 2: Real and equal roots
    else if (discriminant == 0) {
        root1 = -b / (2 * a);
        printf("root1 = root2 = %.2lf\n", root1);
    }
    // Case 3: Complex (imaginary) roots
    else {
        realPart = -b / (2 * a);
        imagPart = sqrt(-discriminant) / (2 * a);
        printf("root1 = %.2lf + %.2lfi and root2 = %.2lf - %.2lfi\n", realPart, imagPart, realPart, imagPart);
    }

    return 0;
}
