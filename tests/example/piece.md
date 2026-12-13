# The Step Size Limit of Gradient Descent
### A short lesson on one quadratic function

Gradient descent (GD) on a quadratic function converges only if the step size is smaller than two divided by the curvature. The reason is that each step multiplies the distance to the minimum by one fixed factor. The size of this factor must be smaller than one.

## The idea: one factor for each step

This part gives the idea before the proof: on a quadratic function, one step of GD is one multiplication.

[[notation]]

### The method in one line

We look for the minimum of a function $f$, and we know only its slope at the current point. The idea is to go downhill by a step that is proportional to the slope:

$$x_{k+1} = x_k - \eta\, f'(x_k)$$

The simplest case is the quadratic function $f(x) = \tfrac{1}{2} a x^2$ with $a > 0$. Its minimum is at $x = 0$, and its slope is $f'(x) = a x$.

> **Takeaway.** GD asks the user for one number, the step size $\eta$. The next unit shows what this number does.

### One factor for each step

The method has one free number, so we must see its effect. On the quadratic function, each step multiplies the current point by the same factor $\rho$:

$$x_{k+1} = (1 - \eta a)\, x_k = \rho\, x_k, \qquad \rho = 1 - \eta a$$

After $k$ steps the point is $x_k = \rho^k x_0$. With $a = 1$ and $\eta = 0.5$ the factor is $\rho = 0.5$, and each step halves the distance to the minimum.

![Iterates of gradient descent for three step sizes](figures/iterates.svg)

A usual wrong idea is that a longer step is always faster. With $\eta = 2.1$ the factor is $\rho = -1.1$, and each step makes the distance 10 % larger (Figure 1, dashed line).

> **Takeaway.** The step size decides one factor. The size of the factor decides if the method converges. The next part gives the exact limit.

## The limit and where it stops

This part turns the idea into the exact limit, and then shows where the limit stops.

### The exact limit

GD on the quadratic function converges for each start point exactly when the step size is in this range:

$$0 < \eta < \frac{2}{a}$$

The derivation has three steps.

1. The point $x_k = \rho^k x_0$ goes to zero for each $x_0$ exactly when $|\rho| < 1$.
2. The condition $|1 - \eta a| < 1$ means $-1 < 1 - \eta a < 1$.
3. The right inequality gives $\eta > 0$. The left inequality gives $\eta < 2 / a$.

Check the simplest case by hand: with $\eta = 1 / a$ the factor is $\rho = 0$, and one step reaches the minimum.

> **Takeaway.** The limit is two divided by the curvature. Half of the limit is the best step size on the quadratic function.

### Where the limit stops

A function that is not quadratic has a different curvature at each point. Let $L$ be the largest curvature. Then each step with $\eta < 2 / L$ lowers the function value:

$$f(x_{k+1}) \le f(x_k) - \eta \left(1 - \frac{\eta L}{2}\right) f'(x_k)^2$$

This rule gives safety, not speed. It also stops for a function with no largest curvature, such as $f(x) = x^4$: no fixed step size is safe for each start point.

> **Takeaway.** For a general smooth function, replace the curvature by the largest curvature. Without a largest curvature, a fixed step size has no safe value.

---

*Test piece of the textbook-style skill.*
