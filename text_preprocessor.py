# text_preprocessor.py
import os
import pandas as pd
import re
import json
from exceptions import InputFileError, JSONStructureError, ProcessingError

class TextPreprocessor:
    def __init__(self, sentence_input_path, people_input_path, remove_input_path, question_number, is_json=False):
        self.sentence_input_path = sentence_input_path
        self.people_input_path = people_input_path
        self.remove_input_path = remove_input_path
        self.question_number = question_number
        self.is_json = is_json

        # Validate required files exist
        for fpath, desc in [(self.sentence_input_path, "Sentences"),
                            (self.remove_input_path, "Remove words")]:
            if not os.path.exists(fpath):
                raise InputFileError(f"{desc} file does not exist: {fpath}")
        if self.people_input_path and not os.path.exists(self.people_input_path):
            raise InputFileError(f"People file does not exist: {self.people_input_path}")

        try:
            if is_json:
                with open(self.sentence_input_path, "r", encoding="utf-8") as f:
                    self.sentences_data = json.load(f)
                if not isinstance(self.sentences_data, list) or not all(isinstance(item, dict) and "sentence" in item for item in self.sentences_data):
                    raise JSONStructureError("Sentences JSON must be a list of records with a 'sentence' key.")
                    
                if self.people_input_path:
                    with open(self.people_input_path, "r", encoding="utf-8") as f:
                        self.people_data = json.load(f)
                    if not isinstance(self.people_data, list) or not all(isinstance(item, dict) and "Name" in item for item in self.people_data):
                        raise JSONStructureError("People JSON must be a list of records with a 'Name' key.")
                else:
                    self.people_data = []
                    
                with open(self.remove_input_path, "r", encoding="utf-8") as f:
                    self.remove_words = set(json.load(f))
                if not self.remove_words:
                    raise InputFileError("Remove words JSON file is empty.")
            else:
                self.sentences_data = pd.read_csv(self.sentence_input_path).fillna("")
                if "sentence" not in self.sentences_data.columns:
                    raise InputFileError("Sentences CSV file is missing the 'sentence' column.")
                self.sentences_data = self.sentences_data.to_dict(orient="records")
                
                if self.people_input_path:
                    self.people_data = pd.read_csv(self.people_input_path).fillna("")
                    if "Name" not in self.people_data.columns:
                        raise InputFileError("People CSV file is missing the 'Name' column.")
                    self.people_data = self.people_data.to_dict(orient="records")
                else:
                    self.people_data = []
                    
                remove_df = pd.read_csv(self.remove_input_path, header=0)
                if remove_df.empty or remove_df.shape[0] == 0:
                    raise InputFileError("Remove words CSV file is empty.")
                self.remove_words = set(remove_df.iloc[:, 0].str.lower())
        except Exception as e:
            raise InputFileError(f"Error loading input files: {e}")

    def clean_text(self, text):
        """Unified text cleaning: lowercases, removes punctuation, unwanted words, and extra whitespace."""
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        words = text.split()
        words = [word for word in words if word not in self.remove_words]
        return ' '.join(words)


    def process_names(self):
        """Processes the people file into a dictionary mapping cleaned main names to lists of cleaned nicknames."""
        people_dict = {}
        for entry in self.people_data:
            raw_main = str(entry.get("Name", "")).strip()
            if not raw_main:
                continue
            main_name = self.clean_text(raw_main)
            if not main_name.split():
                continue
            nicknames = []
            raw_other = str(entry.get("Other Names", "")).strip()
            if raw_other:
                other_names = [name.strip() for name in raw_other.split(",") if name.strip()]
                for name in other_names:
                    cleaned_nickname = self.clean_text(name)
                    if cleaned_nickname:
                        nicknames.append(cleaned_nickname)
            people_dict[main_name] = nicknames
        return people_dict
    

    def process_sentences(self):
        """Processes sentences into a dictionary (using tuple keys) for quick lookups."""
        sentence_dict = {}
        for entry in self.sentences_data:
            sentence = entry["sentence"].strip()
            cleaned_sentence = self.clean_text(sentence).split()
            if cleaned_sentence:
                sentence_dict[tuple(cleaned_sentence)] = cleaned_sentence
        return sentence_dict
        
    def process(self):
        """Main processing pipeline."""
        processed_names = self.process_names()
        processed_sentences = self.process_sentences()
        return {
            f"Question {self.question_number}": {
                "Processed Sentences": processed_sentences,
                "Processed Names": processed_names
            }
        }

    def output_json(self):
        """Prints the processed data in JSON format.
        
        For Task 1, converts the Processed Sentences dictionary into a list-of-lists.
        """
        result = self.process()

        processed_names_dict = result[f"Question {self.question_number}"]["Processed Names"]
        processed_names_list = []
        for main_name, aliases in processed_names_dict.items():
            main_name_split = main_name.split()
            aliases_split = [alias.split() for alias in aliases]
            processed_names_list.append([main_name_split, aliases_split])
        result[f"Question {self.question_number}"]["Processed Names"] = processed_names_list

        if self.question_number == 1:
            processed_sentences = result[f"Question {self.question_number}"]["Processed Sentences"]
            processed_sentences_list = [list(k) for k in processed_sentences.values()]  # Convert to list of lists
            result[f"Question {self.question_number}"]["Processed Sentences"] = processed_sentences_list
        else:
            processed_sentences = result[f"Question {self.question_number}"]["Processed Sentences"]
            processed_sentences_str_keys = {str(k): v for k, v in processed_sentences.items()}
            result[f"Question {self.question_number}"]["Processed Sentences"] = processed_sentences_str_keys

        print(json.dumps(result, indent=4, ensure_ascii=False))

        # processed_names_dict = json.loads(json.dumps(processed_names_list))



        