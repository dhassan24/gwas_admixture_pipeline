# GWAS + Ancestry Admixture Pipeline

A reproducible pipeline for:

1. **Variant QC and GWAS-style association analysis** from a VCF file, using PLINK 1.9 (HapMap1 dataset).
2. **Ancestry admixture estimation** using fastNGSadmix, converted to CSV.
3. **Interactive visualization** of admixture results with Streamlit + Plotly.

> **Note on scope:** This repo currently covers the PLINK/GWAS and admixture pipeline only. The SQLite databases (`23andme.db`, `genomes.db`) referenced in earlier exploration are *not* part of this pipeline yet and are not documented here.

---

## Repo structure

```
.
├── environment.yml          # Conda environment (PLINK, Streamlit, Plotly, etc.)
├── scripts/
│   ├── vcf_plink.sh         # Step 1: VCF -> QC -> LD pruning -> IBD -> association
│   ├── qopt_to_csv.sh       # Step 2: Convert fastNGSadmix .qopt output to .csv
│   ├── admix_db.py          # Step 3: Streamlit bar chart dashboard for admixture results
│   ├── test_ancest.py       # Optional: Streamlit choropleth map prototype (hardcoded example data)
│   └── app.py               # Scaffolding/test file from initial Streamlit setup (not part of pipeline)
├── data/                    # Place input VCF and reference panel files here (see below)
└── README.md
```

---

## Prerequisites

- A Linux or macOS machine (or WSL on Windows) with `conda`/`miniconda` installed
- [fastNGSadmix](https://github.com/e-jorsboe/fastNGSadmix), built separately (not installed via conda — see Step 2 below)
- Your own input VCF file and a fastNGSadmix reference panel (frequency + N files)

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

### 2. Create the conda environment

This installs PLINK 1.9, Python, and the Streamlit/Plotly stack:

```bash
conda env create -f environment.yml
conda activate gwas-ancestry
```

Verify PLINK is installed:

```bash
plink --version
```

> The scripts in this repo call the binary as `plink1.9`. If your conda install only provides `plink`, either edit the `PLINK=` line at the top of `scripts/vcf_plink.sh`, or create an alias/symlink:
> ```bash
> ln -s "$(which plink)" "$(dirname "$(which plink)")/plink1.9"
> ```

### 3. Install fastNGSadmix

fastNGSadmix isn't on conda — build it from source:

```bash
git clone https://github.com/e-jorsboe/fastNGSadmix.git
cd fastNGSadmix
make
cd ..
```

This produces the `fastNGSadmix/fastNGSadmix` binary used in Step 2 below.

---

## Running the pipeline

### Step 1 — VCF QC, LD pruning, IBD, and association analysis

Place your input VCF in the repo root (or update the `INPUT_VCF` variable in the script) and run:

```bash
chmod +x scripts/vcf_plink.sh
./scripts/vcf_plink.sh
```

This runs, in order:

| Step | What it does | Key outputs |
|------|---------------|-------------|
| 1 | Converts VCF → binary PLINK format (`.bed/.bim/.fam`) | `hapmap1.*` |
| 2 | Calculates allele frequencies | `hapmap1_plink_results.frq` |
| 3 | QC filtering (MAF, missingness, HWE) + LD pruning | `.prune.in` / `.prune.out` |
| 4 | Heterozygosity check (contamination/inbreeding screen) | `.het` |
| 5 | IBD/relatedness check (cryptic relatedness) | `.genome` |
| 6 | LD (r²) calculation for chromosome 22 | `.ld` |
| 7 | Extracts pruned SNPs into a new dataset | `hapmap1_plink_1000_pruned.*` |
| 8 | Converts pruned dataset back to PED/MAP | `hapmap1_plink_1000_pruned.ped/.map` |
| 9 | Case/control association (chi-squared test) | `as1.assoc` |

QC thresholds used (edit directly in `vcf_plink.sh` if you need different cutoffs):
- `--maf 0.01` — drop variants with minor allele frequency below 1%
- `--geno 0.02` — drop variants with >2% missing genotypes
- `--mind 0.02` — drop samples with >2% missing genotypes
- `--hwe 1e-6` — drop variants failing Hardy-Weinberg equilibrium test
- `--indep-pairwise 50 5 0.2` — LD pruning (window 50, step 5, r² threshold 0.2)

### Step 2 — Ancestry admixture estimation (fastNGSadmix)

Run fastNGSadmix against your reference panel:

```bash
./fastNGSadmix/fastNGSadmix \
    -plink hapmap1 \
    -fname data/refPanel.freq \
    -Nname data/refPanel.Nname \
    -whichPops all \
    -out admixture_results
```

This produces `admixture_results.qopt` (whitespace-separated ancestry proportions) and a `.log` file.

Convert the `.qopt` output to CSV:

```bash
chmod +x scripts/qopt_to_csv.sh
./scripts/qopt_to_csv.sh admixture_results.qopt admixture_results.csv
```

Example output (`admixture_results.csv`):

```
French,Han,Chukchi,Karitiana,Papuan,Sindhi,Yoruba,
0.4679,0.1369,0.0000,0.0317,0.0728,0.1286,0.1621,
```

### Step 3 — Visualize results in Streamlit

Make sure `admixture_results.csv` is in the same directory you run Streamlit from (or update `DATA_PATH` inside `scripts/admix_db.py`).

```bash
streamlit run scripts/admix_db.py
```

By default this serves on a local port (e.g. `8501`, or another port if it's in use — Streamlit will tell you which one in the terminal output, e.g. `8503`).

There's also an alternate prototype visualization, `test_ancest.py`, which renders a world choropleth map instead of a bar chart (currently uses hardcoded example data — swap in `admixture_results.csv` to make it dynamic):

```bash
streamlit run scripts/test_ancest.py
```

---

## Viewing the Streamlit dashboard remotely (SSH port forwarding)

If you're running these scripts on a remote server (e.g. a lab machine) and want to view the dashboard in your local browser, forward the Streamlit port over SSH.

After running `streamlit run scripts/admix_db.py` on the remote machine, note the **port number** it prints, for example:

```
Local URL: http://localhost:8503
```

Then, on your **local** machine, open a new terminal and run:

### macOS / Linux

```bash
ssh -L 8503:localhost:8503 <your-username>@<remote-host>
```

Replace `8503` with whatever port Streamlit actually gave you, and `<your-username>@<remote-host>` with your real login (e.g. `hassan@geneshark.kgi.edu`).

Leave that SSH session open, then open your browser to:

```
http://localhost:8503
```

### Windows

**Option A — PowerShell / Windows Terminal (OpenSSH, Windows 10+):**

Windows 10/11 ships with an OpenSSH client, so the same command works in PowerShell or Command Prompt:

```powershell
ssh -L 8503:localhost:8503 <your-username>@<remote-host>
```

Then browse to `http://localhost:8503`.

**Option B — PuTTY:**

1. Open PuTTY and enter the remote host under **Session**.
2. In the left tree, go to **Connection → SSH → Tunnels**.
3. Set **Source port** to `8503` and **Destination** to `localhost:8503`.
4. Select **Local**, click **Add**, then click **Open** and log in as usual.
5. Browse to `http://localhost:8503`.

> Keep the SSH connection (terminal or PuTTY window) open for as long as you want to use the dashboard — closing it ends the tunnel.

---

## Known limitations / TODO

- `app.py` is leftover Streamlit scaffolding from initial setup (random data) — not part of the analysis pipeline, kept for reference only.
- `test_ancest.py` currently uses hardcoded example ancestry/country data rather than reading `admixture_results.csv` directly; wiring that up is a natural next step.
- SQL database integration (`23andme.db`, `genomes.db`) is not yet documented/included in this repo.
- Reference panel files (`data/refPanel.freq`, `data/refPanel.Nname`) are not included — supply your own.
