# Implementation

| Path | Content |
|---|---|
| `SMS_Spam_Robustness.ipynb` | Data preparation, exploratory analysis, model training, perturbation testing, model selection, prototype refinement and export |
| `make_supplementary_data.py` | Generates `data/supplementary_messages.csv` (transactional and conversational messages; separate train and check pools) |
| `data/` | Supplementary message set |
| `outputs/` | Result tables and figures produced by the notebook |
| `Data Analysis` | It contians all the dataset, papers, diagrams and output of google colab notebook|
| `streamlit/` | Prototype web application, training script and tests |

## Running the notebook

1. Open the notebook in Google Colab (T4 GPU runtime recommended for DistilBERT).
2. Place `SMSSpamCollection`, `Dataset_5971.csv` and `supplementary_messages.csv` in `MyDrive/sms_project/data`.
3. Run all cells. Outputs are written to `MyDrive/sms_project/outputs`.

## Streamlit Readme
[Click here: README](./streamlit/README.md)
