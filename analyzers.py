import json
from collections import defaultdict
from typing import List, Dict, Tuple
from text_preprocessor import TextPreprocessor


class KSequenceCounter:
    """
    Implements Task 2: Counts K-sequences for given cleaned sentences.
    """
    def __init__(self, sentences: List[List[str]], max_k: int):
        self.sentences = sentences
        self.max_k = max_k

    def run_task2(self) -> Dict:
        kseq_counts = self._count_kseqs()
        return self._build_json(kseq_counts)

    def _count_kseqs(self) -> Dict[int, Dict[str, int]]:
        kseq_counts = {k: defaultdict(int) for k in range(1, self.max_k + 1)}
        for words in self.sentences:
            length = len(words)
            for k in range(1, self.max_k + 1):
                if length < k:
                    continue
                for start_idx in range(length - k + 1):
                    seq_str = " ".join(words[start_idx:start_idx + k])
                    kseq_counts[k][seq_str] += 1
        return kseq_counts

    def _build_json(self, kseq_counts: Dict[int, Dict[str, int]]) -> Dict:
        all_data = []
        for k in range(1, self.max_k + 1):
            items = sorted(kseq_counts[k].items(), key=lambda x: x[0])
            pair_list = [[seq_str, cnt] for seq_str, cnt in items]
            all_data.append([f"{k}_seq", pair_list])
        return {
            f"Question 2": {
                f"{self.max_k}-Seq Counts": all_data
            }
        }


class PersonMentionCounter:
    """
    Implements Task 3: Counts the total occurrences of each person's main name (including partial token matches).
    """
    def __init__(self, sentences: List[List[str]], people_dict: Dict[str, List[str]]) -> None:
        self.sentences = sentences
        self.people_dict = people_dict

    def count_mentions(self) -> Dict:
        mention_counts = defaultdict(int)

        for sentence in self.sentences:
            sentence_str = " ".join(sentence)
            for main_name, nicknames in self.people_dict.items():
                main_name_words = main_name.split()

                mention_counts[main_name] += sentence_str.count(main_name)

                for word in main_name_words:
                    mention_counts[main_name] += sentence.count(word)

                for nickname in nicknames:
                    mention_counts[main_name] += sentence_str.count(nickname)

        filtered_mentions = [entry for entry in sorted(mention_counts.items(), key=lambda x: x[0]) if entry[1] > 0]

        return {
            "Question 3": {
                "Name Mentions": filtered_mentions
            }
        }


class KSequenceSearcher:
    """
    Implements Task 4: Basic Search Engine Functionality.
    """
    def __init__(self, processed_sentences: List[List[str]], kseq_query_path: str):
        self.sentences = processed_sentences
        self.kseq_queries = self._load_kseq_queries(kseq_query_path)
        self.index = self._build_index()

    def _load_kseq_queries(self, query_path: str) -> List[Tuple[str]]:
        try:
            with open(query_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            queries = data["keys"]
            result = []
            for query in queries:
                if isinstance(query, str):
                    result.append(tuple(query.strip().split()))
                elif isinstance(query, list):
                    tokens = [str(token).strip() for token in query if str(token).strip()]
                    result.append(tuple(tokens))
                else:
                    raise Exception("Each query must be either a string or a list of strings.")
            return result
        except Exception as e:
            raise Exception(f"Error loading k-sequence query file: {e}")

    def _build_index(self) -> Dict[Tuple[str], List[Tuple[str]]]:
        index = defaultdict(list)
        for sentence in self.sentences:
            sent_tuple = tuple(sentence)
            n = len(sentence)
            for k in range(1, n + 1):
                for start in range(n - k + 1):
                    kseq = tuple(sentence[start:start + k])
                    index[kseq].append(sent_tuple)
        return index

    def search_kseqs(self) -> Dict:
        result = {"Question 4": {"K-Seq Matches": []}}
        unique_queries = sorted(set(self.kseq_queries))
        for kseq in unique_queries:
            if kseq in self.index:
                unique_matches = sorted(set(self.index[kseq]))
                unique_matches_list = sorted([list(sentence) for sentence in unique_matches])
                result["Question 4"]["K-Seq Matches"].append([" ".join(kseq), unique_matches_list])
        return result


class PersonContextKSeqExtractor:
    """
    Implements Task 5: Extracts context k-sequences for each person from sentences where they are mentioned.
    """
    def __init__(self, sentences: List[List[str]], people_dict: Dict[str, List[str]], max_k: int):
        self.sentences = sentences
        self.people_dict = people_dict
        self.max_k = max_k

    def _find_person_sentences(self, main_name: str, nicknames: List[str]) -> List[List[str]]:
        context_sentences = []
        main_name_parts = main_name.split()
        flat_nicknames = [nickname for sublist in nicknames for nickname in sublist]
        for sentence in self.sentences:
            sentence_str = " ".join(sentence)
            found = False
            if main_name in sentence_str:
                found = True
            else:
                for part in main_name_parts:
                    if part in sentence:
                        found = True
                        break
            if not found:
                for nickname in flat_nicknames:
                    if nickname in sentence_str:
                        found = True
                        break
            if found:
                context_sentences.append(sentence)
        return context_sentences

    def _extract_kseqs_from_sentence(self, sentence: List[str]) -> set[Tuple[str]]:
        kseqs = set()
        length = len(sentence)
        for k in range(1, self.max_k + 1):
            if length < k:
                continue
            for start_idx in range(length - k + 1):
                k_seq = tuple(sentence[start_idx:start_idx + k])
                kseqs.add(k_seq)
        return kseqs

    def extract_contexts(self) -> Dict:
        person_contexts = {}
        for main_name, nicknames in sorted(self.people_dict.items()):
            context_sentences = self._find_person_sentences(main_name, nicknames)
            kseqs = set()
            for sentence in context_sentences:
                sentence_kseqs = self._extract_kseqs_from_sentence(sentence)
                kseqs.update(sentence_kseqs)
            if kseqs:
                person_contexts[main_name] = sorted([list(kseq) for kseq in sorted(kseqs)])
        person_list = [[name, person_contexts[name]] for name in sorted(person_contexts.keys())]
        return {
            "Question 5": {
                "Person Contexts and K-Seqs": person_list
            }
        }