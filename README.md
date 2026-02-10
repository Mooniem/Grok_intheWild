# Grok in the Wild: Characterizing the Roles and Uses of Large Language Models on Social Media

This repository includes data collection (LLM clients, topic modeling) and R (analysis files).

## Repository layout

```text
Grok_intheWild/
├─ LICENSE
├─ README.md
├─ Prompts/
│  ├─ Prompt_Role.md
│  ├─ Prompt_Use.md
│  └─ readme.md
└─ src/
	 ├─ LLM_classification/
	 │  ├─ main.py
	 │  ├─ api/
	 │  │  ├─ base_client.py
	 │  │  ├─ gemini_client.py
	 │  │  └─ openai_client.py
	 │  ├─ config/
	 │  │  └─ config_loader.py
	 │  ├─ processing/
	 │  │  ├─ batch_processor.py
	 │  │  ├─ conversation_parser.py
	 │  │  └─ text_processor.py
	 │  ├─ prompts/
	 │  │  └─ prompt_grok_roles.yaml
	 │  └─ storage/
	 │     ├─ batch_storage.py
	 │     └─ migration.py
	 ├─ topic_modeling/
	 │  ├─ main_pipeline.py
	 │  ├─ topic_modeling.py
	 │  ├─ embeddings.py
	 │  └─ requirements.txt
	 └─ analysis/
			├─ 00_setup.R
			├─ 01_overall_grok_usage.R
			├─ 02_type_of_interactions_with_Grok.R
			├─ 03_engagement.R
			├─ 04_grok_use&role_classification.R
			└─ 05_user_profile_analysis.R
```

## Quick start

Prerequisites: Python 3.9+ (or environment matching `src/topic_modeling/requirements.txt`) and R for the analysis scripts.

1. Create a Python virtual environment and install requirements (example for the topic modeling env):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r src/topic_modeling/requirements.txt
```

2. Configure credentials and runtime settings used by clients in `src/LLM_classification/config` (set environment variables or update config loader as appropriate).

## Usage examples

- Run LLM classification pipeline (example):

```bash
python src/LLM_classification/main.py
```

- Run topic modeling pipeline:

```bash
python src/topic_modeling/main_pipeline.py
```

- Run an R analysis script in order based on index in R filenames. Note that for 05_user_profile_analysis.R file, some functions cannot be used with anonymized data. It requires full dataset of user profile.

```bash
Rscript src/analysis/01_overall_grok_usage.R
```

## Modules & responsibilities

- `src/LLM_classification/api` implements pluggable LLM clients; swap or extend clients to target different LLM providers.
- `src/LLM_classification/processing` contains text and conversation parsing, batching, and pre/post processing logic for classification flows.
- `src/topic_modeling` contains embedding extraction, model training and visualization helpers for topic analysis.
- `src/analysis` contains R scripts used to reproduce figures and statistical summaries.
