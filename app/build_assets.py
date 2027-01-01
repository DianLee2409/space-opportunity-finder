"""Export the installed Plotly JavaScript for offline browser rendering.

R4-US1 / R3-US2; DFD 4.0: the browser receives Plotly only from app/static.
"""

from pathlib import Path

from plotly.offline import get_plotlyjs


OUTPUT = Path(__file__).resolve().parent / "static" / "js" / "plotly.min.js"


def export_plotly_asset() -> Path:
    """Write the installed Plotly bundle to the application's local static tree."""
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(get_plotlyjs(), encoding="utf-8")
    return OUTPUT


if __name__ == "__main__":
    print("Exported Plotly asset to {}".format(export_plotly_asset()))
