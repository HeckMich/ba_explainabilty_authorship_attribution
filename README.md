# Erklärbare Autoren-Klassifizierung mit BERT und DistilBERT

Dieses Repository enthält eine Pipeline zur automatischen Identifikation von Autoren klassischer Romane aus dem **Projekt Gutenberg**. Neben dem Herunterladen der Daten und dem Fine-Tuning moderner Transformer-Modelle liegt der Schwerpunkt auf der Erklärbarkeit der Vorhersagen mittels **SHAP** (SHapley Additive exPlanations) und **LIME** (Local Interpretable Model-agnostic Explanations).

## 📌 Projektübersicht

Die Architektur des Projekts gliedert sich in drei Hauptphasen:
1. **Datengewinnung & Preprocessing**: Automatisierter Download von 100 Büchern (10 Autoren mit je 10 Werken) und anschließendes Splitting in Textabschnitte (Chunks).
2. **Modell-Training**: Fine-Tuning von `bert-base-cased` und `distilbert-base-uncased` auf den Textabschnitten zur Klassifizierung der Autoren.
3. **Erklärbarkeit (XAI)**: Analyse der gelernten Features und Identifikation der prägnantesten Wörter, die zur Entscheidung der Modelle beigetragen haben.

---

## 📂 Dateistruktur & Komponenten

### 1. Datengewinnung (`get_dataset.py`)
Dieses Python-Skript automatisiert das Herunterladen und Aufbereiten der Buchdaten über die Gutenberg-IDs.
* **Konfiguration**: Definiert 10 Autoren (z.B. Charles Dickens, George Eliot, Thomas Hardy, Mark Twain etc.) mit jeweils 10 zugehörigen Werken.
* **Funktionalität**: Lädt die Roh-Texte herunter, bereinigt sie (Metadaten-Bereinigung, Unicode-Normalisierung) und teilt sie in strukturierte Trainings-, Validierungs- und Testdatensätze auf (`gutenberg_train.csv`, `gutenberg_val.csv`, `gutenberg_test.csv`).


### 2. Modell-Training (`bert_model_training.ipynb` & `distilbert_model_training.ipynb`)
Diese Jupyter Notebooks dienen dem Fine-Tuning der Transformer-Modelle in Google Colab.
* **Modell-Auswahl**: 
  * `bert-base-cased` (komplexeres Basismodell)
  * `distilbert-base-uncased-finetuned-sst-2-english` (destilliertes, schnelleres Modell)
* **Workflow**: Importiert die CSV-Datensätze aus Google Drive, tokenisiert die Texte und trainiert die Klassifikatoren über den Hugging Face `Trainer` für bis einstellbare Epochen (z.B. 10 Epochen).
* **Output**: Speichert das trainierte Modell und den Tokenizer ab (`/bert_10_epochs` bzw. `/distillbert_10_epochs`).

### 3. Modellerklärbarkeit (`bert_lime_shap.ipynb` & `distilbert_lime_shap.ipynb`)
Diese Notebooks vergleichen die Interpretationsansätze von SHAP und LIME für die jeweiligen Modelle auf Basis des Test-Datensatzes.
* **Preprocessing (Chunking)**: Zerlegt die langen Romantexte in Abschnitte von 250 Wörtern, um sie an das maximale Input-Limit der Transformer (512 Token) anzupassen.
* **XAI-Analyse**:
  * **SHAP**: Berechnet Shapley-Werte für die Eingabetoken, um den Beitrag einzelner Wörter zur Vorhersagewahrscheinlichkeit zu bestimmen.
  * **LIME**: Erstellt ein lokales Ersatzmodell um eine spezifische Textpassage, um den Einfluss von Wörtern schnell zu approximieren.
* **Datenexport**: Extrahiert die jeweils wichtigsten Wörter ("Top Words") pro Erklärungsmethode und speichert die Ergebnisse zur statistischen Evaluierung als CSV ab.


> 💡 **Hinweis zur Entwicklung:** Die in diesem Projekt enthaltenen Skripte, Notebooks und Pipelines wurden mithilfe der KI-Assistenten **Gemini** und **GitHub Copilot** erstellt und optimiert.

---

## 🛠️ Installation & Anforderungen

Die Pipelines sind für die Ausführung in **Google Colab** oder lokalen Jupyter-Umgebungen optimiert. Folgende Python-Bibliotheken werden benötigt:

```bash
pip install -q transformers datasets shap lime torch evaluate scikit-learn pandas requests
