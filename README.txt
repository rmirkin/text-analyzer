# Text Analyzer Project – README

This project analyzes long documents that mention people and their stories. It performs various tasks such as cleaning text, extracting word sequences, counting name mentions, analyzing relationships between characters, and grouping sentences by shared content.

## Input Files
Ensure the following CSV files are present in the working directory:

- `SENTENCES.csv`: Contains sentences to be analyzed. Must have a column named `"sentence"`.
- `NAMES.csv`: Contains names of people. Must have two columns: `"Name"` and `"Other Names"` (comma-separated nicknames).
- `REMOVEWORDS.csv`: Contains common words to be removed during preprocessing. One word per row.

---

## Run Commands Per Task

### Task 1 – Initial Preprocessing
Cleans text and prepares it for further analysis.
```bash
python main.py -t 1 -s SENTENCES.csv -n NAMES.csv -r REMOVEWORDS.csv
```

### Task 2 – Word Sequences (K-seq) Counting
Counts how often 1-to-K word sequences occur in the text.
This task automatically finds and counts all possible sequences of consecutive words in the text, from 1 word (unigrams) up to K words (k-grams).
You do not need to specify the sequences — the program detects them itself based on the input text.

It performs the following steps:
	1.	Cleans and tokenizes all input sentences (lowercase, removes punctuation and stopwords).
	2.	For every sentence, it extracts all possible k-sequences for k = 1 up to --maxk.
	3.	Counts how often each sequence appears across all the text.
	4.	Outputs a JSON object with a separate section for each k, labeled 1_seq, 2_seq, …, k_seq.
```bash
python main.py -t 2 -s sentences_small_1.csv -r REMOVEWORDS.csv --maxk 3
```

### Task 3 – Person Mentions
Counts how many times each person appears in the text (including nicknames).
This task counts how many times each person is mentioned in the text, using both their full names and known nicknames.
You must supply a file with the list of people and their nicknames — the program then searches the cleaned text for any reference to these names.
What gets counted:
	•	Mentions of a person’s full name (e.g., harry potter)
	•	Mentions of any part of the name (e.g., harry or potter — each counts as one)
	•	Mentions of any nickname (e.g., boy who lived, pottah) — only if matched fully
Required Files:
	•	SENTENCES.csv — contains one sentence per row, with column sentence
	•	NAMES.csv — list of people to track:
	•	Name: the full name (e.g., Harry Potter)
	•	Other Names: comma-separated nicknames (e.g., Boy Who Lived,Pottah)
	•	REMOVEWORDS.csv — words to ignore (e.g., “the”, “and”, “was”)
How it works:
	1.	All text is cleaned: punctuation removed, lowercase, and common words removed.
	2.	For each person:
	•	Their name is broken into words (e.g., harry, potter)
	•	Each word is searched for individually and contributes to the count.
	•	Nicknames are matched exactly as written and counted if they appear in full.
	3.	Final counts are reported under the person’s full name.
```bash
python main.py -t 3 -s SENTENCES.csv -n NAMES.csv -r REMOVEWORDS.csv
```

### Task 4 – K-seq Search Engine
Finds which sentences contain each specified k-sequence.
This task acts as a simple search engine over your cleaned text.
You provide a list of exact word sequences (k-seqs), and the program returns all cleaned sentences where each sequence appears — in the exact order and with consecutive words.
Required Inputs:
	•	SENTENCES.csv — A CSV file where each row is considered a separate sentence (in a column named sentence).
	•	REMOVEWORDS.csv — A list of common words to remove during preprocessing (e.g., “the”, “and”).
	•	kseq_query.json — A JSON file with a list of k-sequences (word sequences) to search for. Each k-sequence is a list of words.
What It Does:
	1.	Cleans all sentences: lowercasing, punctuation removal, and removal of stopwords.
	2.	Breaks each sentence into a list of words (tokens).
	3.	Searches for each k-sequence from the query file across all cleaned sentences.
	4.	Returns a list of cleaned sentences where the full sequence appears exactly (all words, same order, side by side).
```bash
python main.py -t 4 -s sentences_small_1.csv -r REMOVEWORDS.csv --qsek_query_path kseq_query_keys_1.json
```

### Task 5 – K-seqs Context by Person
Finds all word sequences that appear in the same sentence as each person.
This task finds the contextual word sequences that appear in the same sentences as each person (based on names and nicknames).
It shows which k-sequences (word sequences of length 1 to K) are used in sentences where a specific person is mentioned — helping to understand what is said around each character.
Required Inputs:
	•	SENTENCES.csv — One sentence per row (in a column named sentence).
	•	NAMES.csv — List of people with:
	•	Name: full name (e.g., Harry Potter)
	•	Other Names: nicknames or alternate references, comma-separated
	•	REMOVEWORDS.csv — List of stopwords to remove
	•	--maxk — The maximum k-sequence length to include (e.g., 3 for 1-grams, 2-grams, and 3-grams)
What It Does:
	1.	Cleans all text (lowercase, punctuation removed, stopwords removed).
	2.	Identifies all sentences in which each person appears — either by:
	•	Full name (split into parts), or
	•	One of their listed nicknames (must match fully)
	3.	For each such sentence:
	•	Extracts all word sequences of length 1 to K
	4.	Aggregates all unique k-sequences for each person, based on sentences where they appear.
```bash
python main.py -t 5 -s sentences_small_1.csv -n people_small_1.csv -r REMOVEWORDS.csv --maxk 3
```

### Task 6 – Direct Connections Between People
Builds a graph of people who appear in the same sentence windows.
This task builds a graph representing direct connections between people, based on how often they appear together within nearby sentences.
It identifies pairs of characters who frequently appear in the same textual context, and connects them if they co-occur in enough sliding windows of sentences.
Required Inputs:
	•	sentences_small_1.csv — Sentences to analyze (one per row).
	•	people_small_1.csv — People list with full names and nicknames:
	•	Name: full name (e.g., Harry Potter)
	•	Other Names: comma-separated nicknames (e.g., Pottah,The Chosen One)
	•	REMOVEWORDS.csv — List of stopwords to exclude (e.g., “the”, “was”, “and”)
Parameters:
	•	--windowsize — Number of consecutive sentences in a sliding window.
	•	--threshold — Minimum number of windows in which two people must appear together to be considered connected.
How It Works:
	1.	The program slides a window of N sentences (defined by --windowsize) across the text.
	2.	For each window:
	•	It detects which people appear, based on names and nicknames.
	•	It counts each unique pair of people who co-occur in the window.
	3.	After processing all windows:
	•	Any pair that appears together in at least --threshold different windows is considered directly connected.
	4.	The output is a list of connected pairs.
```bash
python main.py -t 6 -s sentences_small_1.csv -n people_small_1.csv -r REMOVEWORDS.csv --windowsize 4 --threshold 4
```

### Task 7 – Indirect Connections Between People
Finds if two people are connected through the graph (via mutual connections).
This task checks whether specific pairs of people are connected indirectly in the graph built from sentence co-occurrences — even if they don’t appear directly together.
It’s useful for discovering hidden relationships through mutual connections (like “friend of a friend”).
Required Inputs:
	•	sentences_small_1.csv — One sentence per row.
	•	people_small_1.csv — List of people with names and nicknames.
	•	REMOVEWORDS.csv — Stopwords to remove.
	•	--windowsize — Size of the sliding window of sentences (e.g., 3).
	•	--threshold — Minimum number of windows two people must co-appear in to be considered directly connected.
	•	--pairs — A JSON file specifying which person-pairs to check for connection.
What It Does:
	1.	Builds the same co-occurrence graph as Task 6, based on people appearing together in sliding windows.
	2.	For each pair in the --pairs file:
	•	Checks if there’s any path connecting the two people in the graph (direct or indirect).
	•	Uses graph traversal (e.g., BFS) to search for a connection up to the given --maximal_distance. 
	3.	Returns a list of the pairs, along with true (connected) or false (not connected).
```bash
 ```
 
### Task 8 – Fixed-Length Paths Between People (Extension)
Checks if two people are connected by a path of exact length K in the graph.
This task checks whether two people are connected by a path of exactly length K in the graph built from sentence co-occurrences.

It’s an extension of Task 7, but more specific — rather than checking for any connection, it verifies whether there is a path with exactly K steps (edges) between two characters.
Required Inputs:
	•	sentences_small_1.csv — One sentence per row.
	•	people_small_1.csv — List of people and nicknames.
	•	REMOVEWORDS.csv — List of stopwords to ignore.
	•	--windowsize — Number of consecutive sentences in each sliding window.
	•	--threshold — Minimum number of shared windows to consider two people directly connected.
	•	--fixed_length — The exact number of edges the path between the people must have.
	•	--pairs — JSON file specifying the list of person-pairs to evaluate.
What It Does:
	1.	Builds the same co-occurrence graph as in Tasks 6–7.
	2.	For each pair in the --pairs file:
	•	Searches the graph for a path of exactly K steps connecting the two people.
	•	If such a path exists, the result is true; otherwise, false.
	3.	Does not allow revisiting the same node (no loops).
```bash
python main.py -t 8 -s sentences_small_1.csv -n people_small_1.csv -r REMOVEWORDS.csv --windowsize 3 --threshold 2 --fixed_length 2 --pairs people_connections_1.json
```

### Task 9 – Sentence Grouping by Shared Words (Extension)
Groups sentences that share at least T words into clusters.
This task groups sentences into clusters based on shared words.
Sentences that have at least T distinct words in common are considered connected and grouped together.
It’s useful for detecting thematic similarity or semantic neighborhoods in your text.
Required Inputs:
	•	SENTENCES.csv — A CSV file with one sentence per row (column: sentence).
	•	REMOVEWORDS.csv — A list of common stopwords to exclude.
	•	--threshold — Minimum number of shared words for two sentences to be considered connected.
What It Does:
	1.	Cleans and tokenizes each sentence.
	2.	Treats each sentence as a node in a graph.
	3.	Connects two sentences if they share at least T distinct words.
	4.	Finds connected components in the graph — i.e., groups of sentences where each one is linked (directly or indirectly) to the others.
	5.	Outputs each group as a sorted list of cleaned sentences.
```bash
python main.py -t 9 -s sentences_small_1.csv -r REMOVEWORDS.csv --threshold 2
```

---

## Notes
- Outputs are printed in JSON format.
- All names and text are lowercased and stripped of punctuation and stopwords.
- Ensure the required files exist and follow the specified format.

---

## Flags Reference

| Flag | Description |
|------|-------------|
| `-t`, `--task` | Task number to run (1-9). **Required**. |
| `-s`, `--sentences` | Path to the sentences input file (CSV or JSON). |
| `-n`, `--people` | Path to the people input file (CSV or JSON). |
| `-r`, `--remove` | Path to the file containing words to remove (CSV or JSON). |
| `--maxk` | Maximum K value for K-sequence generation (Tasks 2 & 5). |
| `--json` | Use JSON format instead of CSV for input files. |
| `-p`, `--preprocessed` | Use preprocessed JSON instead of raw input files. |
| `-w`, `--windowsize` | Number of sentences in each window for graph construction (Tasks 6–8). |
| `--threshold` | Minimum number of co-occurrences to form a connection (Tasks 6–9). |
| `--pairs` | Path to JSON file containing pairs of people (Tasks 7 & 8). |
| `--maximal_distance` | Maximum path length for indirect connections (Task 7). |
| `--fixed_length` | Exact path length to check between people (Task 8). |
| `--kseq_query_path` | Path to JSON file containing K-seqs to search for (Task 4). |
 
