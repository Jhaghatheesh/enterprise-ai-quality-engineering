
from pathlib import Path


# Locate the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Locate the HR policy document
POLICY_FILE = PROJECT_ROOT / "knowledge-base" / "hr_leave_policy.md"


def load_policy_document():
    """
    Read and return the HR policy document.
    """

    if not POLICY_FILE.exists():
        raise FileNotFoundError(
            f"HR policy document not found: {POLICY_FILE}"
        )

    with open(POLICY_FILE, "r", encoding="utf-8") as file:
        document_text = file.read()

    if not document_text.strip():
        raise ValueError("HR policy document is empty")

    return document_text
