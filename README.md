# amr-surveillance-data-kit
[![tests](https://github.com/Dagona01/amr-surveillance-data-kit/actions/workflows/tests.yml/badge.svg)](https://github.com/Dagona01/amr-surveillance-data-kit/actions/workflows/tests.yml)

An open data dictionary, CSV templates and a validator for small antimicrobial resistance (AMR) surveillance and research projects, written for settings where a full surveillance system is not yet in place (for example a single hospital, a university laboratory or a community study).

The aim is simple: collect isolate and susceptibility-testing data in a consistent, documented format from the first day, so that data from different sites and studies can be checked, shared and analysed together.

## Contents

- `data_dictionary.csv` every field, its type, whether it is required, allowed values and a plain-language description
- `templates/isolates_example.csv` and `templates/ast_results_example.csv` synthetic example rows to copy
- `validator/validate.py` checks files against the dictionary and reports row-level problems
- `tests/` unit tests

## Use

```bash
python validator/validate.py --dictionary data_dictionary.csv \
  --isolates templates/isolates_example.csv --ast templates/ast_results_example.csv
```

The validator checks required fields, controlled vocabularies, ISO dates (and rejects future dates), numeric ranges, duplicate isolate identifiers, isolates referenced in the results table but missing from the isolates table, and that the right measurement (zone diameter or MIC) is present for the test method. It uses only the Python standard library.

```bash
python -m unittest discover -s tests
```

## Design choices

- **No personal identifiers.** Use study codes only. Do not enter names, phone numbers or hospital numbers; the `notes` field is free text, so review it before sharing.
- **Record the standard and its edition.** Interpretation (S, I, R) depends on the CLSI or EUCAST breakpoint edition, so `standard` and `standard_version` are required.
- **Keep raw measurements.** Zone diameters and MICs are stored next to interpretations so results can be re-interpreted when breakpoints change.

## Limits and relationship to other tools

This is a lightweight starting kit, not a surveillance platform. Established free tools such as WHONET exist for laboratory data management and analysis; map and export between formats as needed, and check field definitions against the tool you use. The allowed-value lists are a minimal starting set and should be extended for your setting by opening an issue or pull request.

## Development note

Developed with AI assistance (Claude) and reviewed by the author. Suggestions from microbiologists, epidemiologists and data managers are very welcome.

## Licence

Code: MIT (`LICENSE`). Data dictionary and templates: CC BY 4.0 (`LICENSE-DATA.md`).
