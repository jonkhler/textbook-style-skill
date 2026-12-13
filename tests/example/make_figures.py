# /// script
# requires-python = ">=3.9"
# dependencies = ["matplotlib"]
# ///
"""Figure of the test piece: the points x_k = rho^k x_0 for three step sizes, with a = 1 and x_0 = 1."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "skills" / "textbook-style" / "scripts"))
import figure_style as fs  # noqa: E402

plt = fs.apply()
k = list(range(9))
fig, ax = plt.subplots(figsize=(7.2, 3.3))
ax.axhline(0, **fs.REFERENCE, label="minimum")
ax.plot(k, [(1 - 0.5) ** i for i in k], **fs.METHOD, **fs.MARK_METHOD, label=r"$\eta = 0.5$, $\rho = 0.5$")
ax.plot(k, [(1 - 1.5) ** i for i in k], **fs.METHOD_ALT, **fs.MARK_METHOD_ALT, label=r"$\eta = 1.5$, $\rho = -0.5$")
ax.plot(k, [(1 - 2.1) ** i for i in k], **fs.BASELINE, **fs.MARK_BASELINE, label=r"$\eta = 2.1$, $\rho = -1.1$")
ax.set_xlabel("Step $k$")
ax.set_ylabel("Point $x_k$")
ax.legend(loc="upper center", ncol=2, fontsize=9.5)
ax.set_ylim(-2.4, 3.4)
fs.panel_title(ax, "Only a factor smaller than one in size converges")
fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.16)
print(fs.save(fig, HERE / "figures" / "iterates.svg"))
