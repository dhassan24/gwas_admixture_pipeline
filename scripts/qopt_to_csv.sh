#!/bin/bash
# ============================================================
# Convert fastNGSadmix .qopt output into a CSV file
#
# fastNGSadmix outputs ancestry/admixture proportions as a
# whitespace-separated .qopt file. This converts it to comma-
# separated format for easy loading into pandas/Streamlit.
#
# Usage:
#   ./scripts/qopt_to_csv.sh admixture_results.qopt admixture_results.csv
# ============================================================
set -e

QOPT_FILE=${1:-admixture_results.qopt}
CSV_FILE=${2:-admixture_results.csv}

if [ ! -f "$QOPT_FILE" ]; then
    echo "Error: $QOPT_FILE not found. Run fastNGSadmix first."
    exit 1
fi

echo ">>> Converting $QOPT_FILE -> $CSV_FILE"
sed 's/ /,/g' "$QOPT_FILE" > "$CSV_FILE"

echo ">>> Done. Preview:"
cat "$CSV_FILE"
