from pathlib import Path
import shutil


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

QDRANT_PATH = PROJECT_ROOT / "data" / "qdrant"


print("\n==============================")
print("QDRANT RESET")
print("==============================")

print(
    f"\nQdrant path:\n{QDRANT_PATH}"
)


# ============================================================
# DELETE
# ============================================================

if QDRANT_PATH.exists():

    print("\nDeleting old Qdrant database...")

    shutil.rmtree(
        QDRANT_PATH
    )

    print(
        "Old Qdrant database deleted successfully."
    )

else:

    print(
        "\nQdrant directory does not exist."
    )


# ============================================================
# RECREATE EMPTY DIRECTORY
# ============================================================

QDRANT_PATH.mkdir(
    parents=True,
    exist_ok=True
)


print(
    "\nCreated clean Qdrant directory."
)


print(
    "\n=============================="
)

print(
    "QDRANT RESET COMPLETE"
)

print(
    "==============================\n"
)