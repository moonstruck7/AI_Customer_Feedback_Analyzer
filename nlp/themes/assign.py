"""Theme assignment via cosine similarity."""


def assign_theme(
    embedding: list[float], centroids: dict[str, list[float]]
) -> tuple[str, float]:
    """Assign a feedback item to the closest theme centroid by cosine similarity."""
    raise NotImplementedError("Cosine-similarity assignment not implemented yet.")
