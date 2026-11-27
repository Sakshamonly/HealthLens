import os
from pathlib import Path
import sys

AIML_ROOT = Path(
    os.environ.get(
        "HEALTHLENS_AIML_PATH",
        str(Path(__file__).resolve().parents[3] / "aiml"),
    )
).resolve()
if str(AIML_ROOT) not in sys.path:
    sys.path.insert(0, str(AIML_ROOT))

from src.pipeline import OCRPage, PipelineResult, run_pipeline
