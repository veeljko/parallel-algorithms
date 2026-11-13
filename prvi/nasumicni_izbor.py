"""Jedan NumPy generator koji dele sve slucajne odluke u programu."""

import numpy as np

# Isto seme daje ponovljive rezultate; None daje novo seme pri pokretanju.
seme: int | None = 42
rng = np.random.default_rng(seme)
