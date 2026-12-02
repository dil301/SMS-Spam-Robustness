# SMS spam and scam detector (Streamlit prototype)

This folder holds the web prototype from the MSc project *Robustness of NLP Models for SMS Spam and Scam Detection to Message-Wording Variation* (Dilpreet Singh, B01847999).

You paste a text message into a web page, and the app labels it **Legitimate** or **Unwanted (spam or scam)**. It shows how confident the model is and which words pushed the decision either way. The model is the refined *Char + Word TF-IDF + Logistic Regression* model described in Section 4.8 of the report. Its decision threshold is 0.45.

The trained model is already included, so you can run the app straight away. You do not need to train anything, use a GPU, or have an internet connection once the packages are installed.

---

## 1. What you need

| Requirement | Details |
|---|---|
| Python | **3.12, 3.13 or 3.14** (tested on all three). Python 3.11 or older will not work. |
| Disk space | About 600 MB for the packages |
| Operating system | Windows 10/11, macOS or Linux |

Check your Python version:

- Windows: `py --version` (or `python --version`)
- macOS/Linux: `python3 --version`

If you need Python, download it from <https://www.python.org/downloads/>. On Windows, tick **"Add python.exe to PATH"** during installation.

---

## 2. Set up (one time only)

Open a terminal **inside this `streamlit` folder**:

- Windows: open the folder in File Explorer, click the address bar, type `cmd` and press Enter.
- macOS/Linux: run `cd "path/to/MSc Final/Code/streamlit"`.

Then create a virtual environment and install the packages.

**Windows (Command Prompt)**

```bat
py -3 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

When the virtual environment is active, `(.venv)` appears at the start of the prompt. The installation takes one to three minutes.

---

## 3. Run the app

With the virtual environment active, run:

```
python -m streamlit run app.py
```

You should see this in the terminal:

```
  You can now view your Streamlit app in your browser.
  Local URL: http://localhost:8501
```

The browser opens the page automatically. If it does not, open <http://localhost:8501> yourself. To use the app, either pick a message from **Try an example**, which fills the Message box, or type your own message. Then press **Check message**.

Expected results for the built-in examples:

| Example | Expected label (confidence) |
|---|---|
| Prize scam | Unwanted (99%) |
| Delivery scam | Unwanted (85%) |
| Reworded scam | Unwanted (83%) |
| Bank OTP | Legitimate (90%) |
| OTP scam | Unwanted (91%) |
| Normal message | Legitimate (100%) |

To stop the app, press `Ctrl + C` in the terminal.

Next time, you only need to open a terminal in this folder, activate the environment (`.venv\Scripts\activate` on Windows, `source .venv/bin/activate` on macOS/Linux) and run `python -m streamlit run app.py`.

---

## 4. Run the automated tests

```
python -m pytest -q tests
```

Expected output: `22 passed`. Appendix V of the report lists what each test checks.

---

## 5. Rebuild the model (optional)

The included `models/prototype_model.joblib` is the model used in the report. You can rebuild it from the raw data to check that the result can be reproduced:

```
python train_prototype_model.py
```

The script needs the two public datasets. It looks for them in these places, in this order:

1. `MSc Final/Data analysis/Datasets/` (the submission folder layout)
2. `papers and dataset/` next to the `implementation` folder (the original project layout)

The files it searches for, including in subfolders, are `SMSSpamCollection` and `Dataset_5971.csv`. If they are stored somewhere else, pass the folder:

```
python train_prototype_model.py --data-dir "C:\path\to\datasets"
```

The supplementary messages are read from `../data/supplementary_messages.csv`.

It finishes in under a minute and prints:

```
4438 training messages, validation macro-F1 0.9800 at threshold 0.45
Saved to ...\models\prototype_model.joblib
```

The rebuilt model gives exactly the same probabilities as the one supplied.

---

## 6. Run the experiment notebook (optional)

The full experiment is in `../SMS_Spam_Robustness.ipynb`. It covers data cleaning, the seven models, the fifteen changed test sets, all the result tables and figures, and the prototype refinement. It is designed for Google Colab:

1. Upload the notebook to Google Colab. Choose **Runtime → Change runtime type → T4 GPU**. The GPU is needed only for DistilBERT.
2. Place `SMSSpamCollection`, `Dataset_5971.csv` and `supplementary_messages.csv` in `MyDrive/sms_project/data`, or upload them when the notebook asks.
3. Choose **Runtime → Run all**. Outputs are written to `MyDrive/sms_project/outputs`. Fine-tuning DistilBERT three times takes most of the run time. To skip DistilBERT and finish in a few minutes, set `RUN_DISTILBERT = False` in Section 1.
4. To use a newly trained model in the app, copy `prototype_model.joblib` from the outputs folder into `models/` here.

Appendix IV of the report gives the same steps together with the full folder layout.

---

## 7. Files

| File | Content |
|---|---|
| `app.py` | Web page: message box, example selector, result panel, highlighted words and chart |
| `sms_utils.py` | Text normalisation (links, e-mails, £ amounts, dates, times and phone numbers become placeholders), model loading, prediction and word-level explanation |
| `models/prototype_model.joblib` | Trained refined model with its threshold (0.45) |
| `train_prototype_model.py` | Rebuilds the model from the datasets |
| `tests/test_app.py` | 22 automated tests: unit, behaviour and web-page tests |
| `requirements.txt` | Exact package versions |
| `.streamlit/config.toml` | Page colours. Usage statistics are switched off. |

---

## 8. Troubleshooting

| Problem | Solution |
|---|---|
| `'python' is not recognized` or `'py' is not recognized` (Windows) | Python is not installed or not on PATH. Reinstall it and tick **Add python.exe to PATH**, then open a new terminal. |
| `running scripts is disabled on this system` when activating in PowerShell | Use Command Prompt (`cmd`) instead, or run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once in PowerShell. |
| `No matching distribution found for numpy==2.5.5` (or for pandas) | Your Python is too old. Install Python 3.12 or newer and create the virtual environment again with that version, for example `py -3.12 -m venv .venv`. |
| `ModuleNotFoundError: No module named 'streamlit'` | The virtual environment is not active. Activate it (step 3) and try again. |
| `InconsistentVersionWarning` or an error while loading the model | A different scikit-learn version is installed. Run `python -m pip install -r requirements.txt` inside the virtual environment, or rebuild the model (section 5). |
| `No model found in the models folder` shown on the page | `models/prototype_model.joblib` is missing. Copy it back, or run `python train_prototype_model.py`. |
| `Port 8501 is already in use` | Another app is using the port. Run `python -m streamlit run app.py --server.port 8502` and open <http://localhost:8502>. |
| `SMSSpamCollection not found` when rebuilding | The datasets are not in either default place. Pass `--data-dir` (section 5). |
| Streamlit asks for an e-mail address the first time | Press Enter to skip. |
| The browser does not open | Open <http://localhost:8501> yourself. |
