# CISC7204 - Class L - Team 04 - Macao Pulse

## Project

**Title:** Recovery at Different Speeds  
**Scope:** Visitor arrivals, hotel room occupancy and nominal retail sales in Macao, 2019Q1-2026Q2  
**Team:** Macao Pulse, Class L - Team 04

**Submission file:** `cisc7204-Class_L-Team_04-FinalProjectArchive.zip`

This archive contains the complete data-science project: the archived DSEC inputs,
the processed 30-quarter panel and category tables, the reproducible notebook,
the analysis code, four editable evidence figures, the local Dash prototype,
the final report and the final presentation.

## Public links

- **Live portfolio:** [https://zhouzhifanmc651611.github.io/cisc7204-macao-pulse-team04-copy/](https://zhouzhifanmc651611.github.io/cisc7204-macao-pulse-team04-copy/)
- **GitHub repository:** [https://github.com/ZhouzhifanMC651611/cisc7204-macao-pulse-team04-copy](https://github.com/ZhouzhifanMC651611/cisc7204-macao-pulse-team04-copy)
- **Team project demonstration video:**
  [https://github.com/ZhouzhifanMC651611/cisc7204-macao-pulse-team04-copy/blob/main/project_media/Team-project-intro-team4.mp4](https://github.com/ZhouzhifanMC651611/cisc7204-macao-pulse-team04-copy/blob/main/project_media/Team-project-intro-team4.mp4)
- **Zhou Zhifan individual story video (14:57, female narration):**
  [https://github.com/ZhouzhifanMC651611/cisc7204-macao-pulse-team04-copy/blob/main/project_media/cisc7204-Class_L-Team_04-MC651611-FinalStory.mp4](https://github.com/ZhouzhifanMC651611/cisc7204-macao-pulse-team04-copy/blob/main/project_media/cisc7204-Class_L-Team_04-MC651611-FinalStory.mp4)

The repository and videos are public. The final demo and its source narration
are also included under `project_media/`.

## Submission contents

| Required item | Included material |
|---|---|
| 1. README | This file, with environment, installation, run and verification instructions. |
| 2. Full data sets | DSEC source workbooks in `data/raw/`, release catalogues, processed CSVs and `data/source_manifest.csv`. |
| 3. Jupyter Notebook | `analysis/Macao_Pulse.ipynb`, which rebuilds the panel and all four figures. |
| 4. Codebook | `documentation/data_dictionary.md`, `documentation/data_quality.md` and the observation tables with source worksheet and cell references. |
| 5. Visuals | Four PNG/PDF figure pairs in `figures/`. |
| 6. Project archive | The complete folder containing all project materials and final deliverables. |
| 7. Public GitHub repository | The public repository URL is listed at the top of this README. |

## Quick start

Use Python 3.12. The recorded working environment is a conda environment named
`viz`.

```bash
conda create -n viz python=3.12
conda activate viz
python -m pip install -r analysis/requirements.txt jupyterlab
python -m ipykernel install --user --name viz --display-name "Python (viz)"
jupyter lab
```

Open `analysis/Macao_Pulse.ipynb`, select the **Python (viz)** kernel and choose
**Run All**. The notebook reads the archived inputs, validates the data and
regenerates the 30-quarter panel and four figures.

Alternatively, rebuild from the command line:

```bash
conda activate viz
python analysis/prepare_panel.py
MPLBACKEND=Agg python analysis/plot_figures.py
```

## Expected verification results

- The panel has 30 consecutive quarters from 2019Q1 to 2026Q2.
- The final row contains 9,730,542 visitor arrivals, 88.6% hotel room
  occupancy and MOP 17,964 million nominal retail sales.
- Against each indicator's 2019 quarterly mean, the 2026Q2 indices are
  98.8 for arrivals, 97.6 for hotel occupancy and 93.1 for retail sales.
- Against 2019Q2, the values are 98.0, 98.1 and 100.4 respectively.
- The four figures reproduce as `figure_1_recovery`,
  `figure_2_visitor_markets`, `figure_3_hotel_classes` and
  `figure_4_retail_categories` in PNG and PDF.

## Data sets and provenance

The data snapshot was archived from the Statistics and Census Service of Macao
on 9 November 2026, Macao time. The archive contains:

- 90 monthly visitor-arrival workbooks.
- 90 monthly hotel workbooks.
- 30 quarterly hotel workbooks.
- 30 quarterly retail workbooks.
- Two DSEC release-catalogue JSON files.
- A source manifest with the URL, release ID, download time, byte count and
  SHA-256 checksum for every source file.

`data/processed/quarterly_panel.csv` is the main analysis table. The additional
category and observation tables retain market, hotel-class and retail-category
values with source worksheet and cell references.

## Visual design review

Each data-story figure is followed in `analysis/Macao_Pulse.ipynb` by a Markdown cell
that explicitly answers Alberto Cairo's five review questions:

1. How the visual follows an effective-design guideline.
2. Whether it is truthful and how that can be checked.
3. Whether it is functional and how that can be checked.
4. Whether it is beautiful and how that can be checked.
5. Whether it is insightful and how that can be checked.

The source, denominator, units and interpretation boundary appear with each
figure.

## Optional Dash prototype

The `dashboard/` folder contains a local Plotly Dash interface over the same
processed CSV files.

```bash
conda activate viz
python -m pip install -r dashboard/requirements.txt
python dashboard/app.py
```

Open [http://127.0.0.1:8050/](http://127.0.0.1:8050/). The dashboard can switch
between the 2019 quarterly-mean benchmark and the matching-quarter benchmark
and can filter selected visitor markets.

## Project structure

```text
cisc7204-Class_L-Team_04-FinalProjectArchive/
|-- README.md
|-- analysis/
|   |-- Macao_Pulse.ipynb
|   |-- prepare_panel.py
|   |-- plot_figures.py
|   |-- download_dsec.py
|   `-- requirements.txt
|-- documentation/
|   |-- data_dictionary.md
|   |-- data_quality.md
|   `-- findings.md
|-- data/
|   |-- raw/
|   |-- processed/
|   `-- source_manifest.csv
|-- figures/
|-- dashboard/
|-- final_deliverables/
|   |-- cisc7204-Class_L-Team_04-FinalReport.pdf
|   `-- cisc7204-Class_L-Team_04-FinalPPT.pptx
`-- project_media/
    |-- Team-project-intro-team4.mp4
    |-- cisc7204-Team04-FinalDemo.mp4
    `-- cisc7204-Class_L-Team_04-MC651611-FinalStory.mp4
```

## Work packages

| Package | Owner | Reviewer | Main output |
|---|---|---|---|
| WP1 Coordination and quality | You Yuqi | Feng Jing | Scope, integration and release checks. |
| WP2 Data engineering | Chen Jingyuan | Zhou Zhifan | Source manifest, processed data and progress tracking. |
| WP3 Visitor demand | He Jiaxin | Feng Jing | Visitor and source-market evidence. |
| WP4 Hotel analysis | Zhou Zhifan | Chen Jingyuan | Hotel-class analysis and rate checks. |
| WP5 Retail analysis | Feng Jing | He Jiaxin | Retail-category evidence and quality review. |
| WP6 Visualization and reporting | Ran Fanshuo | You Yuqi | Notebook, figures, report and presentation. |

## Scope and limitations

The project describes observed recovery patterns. It does not estimate causal
effects. Retail sales are current-price values and include resident spending.
The selected markets, hotel classes and retail categories do not add to their
respective totals. All interpretations should retain the matching baseline,
units and release-vintage caveats documented in the report.
