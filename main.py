# main.py
import os
import sys
import argparse
import json
from text_preprocessor import TextPreprocessor
from exceptions import ParameterError
from analyzers import (
    KSequenceCounter,
    PersonMentionCounter,
    KSequenceSearcher,
    PersonContextKSeqExtractor
)
from graph_analysis import (
    GraphBuilder,
    DirectConnectionsFinder,
    IndirectConnectionsFinder,
    finalize_graph,
    FixedLengthPathFinder
)
from typing import List, Dict, Tuple

def validate_parameters(args):
    # If preprocessed is provided, bypass checking for certain arguments
    if not args.preprocessed:
        if args.maxk is not None and args.maxk <= 0:
            raise ParameterError("--maxk must be a positive integer.")
        if args.windowsize is not None and args.windowsize <= 0:
            raise ParameterError("--windowsize must be a positive integer.")
        if args.threshold is not None and args.threshold <= 0:
            raise ParameterError("--threshold must be a positive integer.")
        if args.fixed_length is not None and args.fixed_length < 0:
            raise ParameterError("--fixed_length must be non-negative.")
        if args.maximal_distance is not None and args.maximal_distance < 0:
            raise ParameterError("--maximal_distance must be non-negative.")
        # Check for required input files
        for file_arg, desc in [(args.sentences, "Sentences"), (args.remove, "Remove words")]:
            if file_arg and not os.path.exists(file_arg):
                raise ParameterError(f"{desc} file does not exist: {file_arg}")
        if args.people and not os.path.exists(args.people):
            raise ParameterError(f"People file does not exist: {args.people}")
        if args.kseq_query_path and not os.path.exists(args.kseq_query_path):
            raise ParameterError(f"K-Seq query file does not exist: {args.kseq_query_path}")
        if args.pairs and not os.path.exists(args.pairs):
            raise ParameterError(f"Pairs file does not exist: {args.pairs}")
    
        # Skip checking for --people if preprocessed data is used in Tasks 3, 5, or 6
        if args.task in [3, 5, 6] and args.preprocessed:
            pass  # Don't check for people file if using preprocessed data
        elif args.task in [3, 5, 6] and not args.people:
            raise ParameterError(f"Task {args.task} requires --people unless using --preprocessed")

def run_task1(sentences_file, people_file, remove_words_file, is_json):
    try:
        # Use preprocessed file if provided, else process from raw files
        preprocessor = (
            TextPreprocessor(preprocessed=args.preprocessed) 
            if args.preprocessed 
            else TextPreprocessor(sentences_file, people_file, remove_words_file, question_number=1, is_json=is_json)
        )
        
        # If using preprocessed file, load the data; otherwise process raw data
        if args.preprocessed:
            with open(args.preprocessed, "r", encoding="utf-8") as f:
                processed_data = json.load(f)
        else:
            # Process the data and then print the result directly
            preprocessor.output_json()  # This will handle the output formatting as we defined earlier
            return  # Exit after printing so no further actions are taken

        # If the preprocessed file is used, print the output directly
        print(json.dumps(processed_data, indent=4, ensure_ascii=False))

    
    except Exception as e:
        print(f"Error in Task 1: {e}")
        sys.exit(1)
    
    except Exception as e:
        print(f"Error in Task 1: {e}")
        sys.exit(1)


def run_task2(sentences_file, remove_words_file, max_k, is_json):
    try:
        if args.preprocessed:
            # Load preprocessed data
            with open(args.preprocessed, "r", encoding="utf-8") as f:
                processed_data = json.load(f)
            
            # Extract the first (and only) key in the JSON file
            question_key = next(iter(processed_data))  # Gets the first key, e.g., "Question 4"
            question_data = processed_data[question_key]  # Access the nested data
            
            # Extract processed sentences
            processed_sentences = question_data.get("Processed Sentences", [])
        else:
            # Process raw data using TextPreprocessor
            preprocessor = TextPreprocessor(sentences_file, None, remove_words_file, question_number=2, is_json=is_json)
            processed_data = preprocessor.process()
            processed_sentences = processed_data["Question 2"]["Processed Sentences"]

        # Run the K-sequence counter
        kseq_counter = KSequenceCounter(processed_sentences, max_k)
        result = kseq_counter.run_task2()

        # Print the result
        print(json.dumps(result, indent=4, ensure_ascii=False))
        with open("task2_output.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4, ensure_ascii=False)
        print("Task 2 output saved to task2_output.json")
    
    except Exception as e:
        print(f"Error in Task 2: {e}")
        sys.exit(1)


def run_task3(sentences_file, people_file, remove_words_file, is_json):
    try:
        if args.preprocessed:
            # Load preprocessed data
            with open(args.preprocessed, "r", encoding="utf-8") as f:
                processed_data = json.load(f)
            
            # Extract the first (and only) key in the JSON file
            question_key = next(iter(processed_data))  # Gets the first key, e.g., "Question 4"
            question_data = processed_data[question_key]  # Access the nested data
            
            # Extract processed sentences and names
            processed_sentences = question_data.get("Processed Sentences", [])
            processed_names_list = question_data.get("Processed Names", [])
            
            # Convert processed_names_list to a dictionary (only for preprocessed data)
            processed_names_dict = {}
            for entry in processed_names_list:
                main_name = " ".join(entry[0])  # Join the list of main name tokens into a single string
                nicknames = entry[1]  # List of nickname lists
                processed_names_dict[main_name] = [nickname[0] for nickname in nicknames]  # Flatten the nickname lists
        else:
            # Process raw data using TextPreprocessor
            preprocessor = TextPreprocessor(sentences_file, people_file, remove_words_file, question_number=3, is_json=is_json)
            processed_data = preprocessor.process()
            processed_sentences = processed_data["Question 3"]["Processed Sentences"]
            processed_names_dict = processed_data["Question 3"]["Processed Names"]  # Already a dictionary
        
        # Run the mention counter
        mention_counter = PersonMentionCounter(processed_sentences, processed_names_dict)
        result = mention_counter.count_mentions()
        
        # Print the result
        print(json.dumps(result, indent=4, ensure_ascii=False))
        with open("task3_output.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4, ensure_ascii=False)
            print("Task 3 output saved to task3_output.json")
    except Exception as e:
        print(f"Error in Task 3: {e}")
        sys.exit(1)


def run_task4(sentences_file, remove_words_file, kseq_query_path, is_json):
    try:
        if args.preprocessed:
            # Load preprocessed data
            with open(args.preprocessed, "r", encoding="utf-8") as f:
                processed_data = json.load(f)
            
            # Extract the first (and only) key in the JSON file
            question_key = next(iter(processed_data))  # Gets the first key, e.g., "Question 4"
            question_data = processed_data[question_key]  # Access the nested data
            
            # Extract processed sentences
            processed_sentences = question_data.get("Processed Sentences", [])
        else:
            # Process raw data using TextPreprocessor
            preprocessor = TextPreprocessor(sentences_file, None, remove_words_file, question_number=4, is_json=is_json)
            processed_data = preprocessor.process()
            processed_sentences = processed_data["Question 4"]["Processed Sentences"]

        # Run the K-sequence searcher
        searcher = KSequenceSearcher(processed_sentences, kseq_query_path)
        result = searcher.search_kseqs()

        # Print the result
        print(json.dumps(result, indent=4, ensure_ascii=False))
        with open("task4_output.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4, ensure_ascii=False)
            print("Task 4 output saved to task4_output.json")
    
    except Exception as e:
        print(f"Error in Task 4: {e}")
        sys.exit(1)

def run_task5(sentences_file: str, people_file: str, remove_words_file: str, max_k: int, is_json: bool) -> None:
    try:
        if args.preprocessed:
            with open(args.preprocessed, "r", encoding="utf-8") as f:
                processed_data = json.load(f)
            
            # If Question 5 isn't found, use whatever question is available
            if "Question 5" not in processed_data:
                # Get the first question key available
                available_question = next(iter(processed_data))
                question_data = processed_data[available_question]
            else:
                question_data = processed_data["Question 5"]
            
            processed_sentences = question_data.get("Processed Sentences", [])
            processed_names_data = question_data.get("Processed Names", [])
            
            # Handle sentences correctly based on their structure
            if isinstance(processed_sentences, dict):
                processed_sentences = list(processed_sentences.values())
            
            # Convert processed_names_data to the right format regardless of input format
            processed_names = {}
            if isinstance(processed_names_data, list):
                for entry in processed_names_data:
                    if isinstance(entry, list) and len(entry) == 2:
                        name = entry[0]
                        nicknames = entry[1]
                        if isinstance(name, list):
                            name = " ".join(name)
                        else:
                            name = str(name)  # Ensure name is a string
                        
                        processed_names[name] = []
                        if isinstance(nicknames, list):
                            for nick in nicknames:
                                if isinstance(nick, list) and nick:
                                    processed_names[name].append(nick[0])
                                else:
                                    processed_names[name].append(nick)
                        else:
                            processed_names[name].append(nicknames)
            elif isinstance(processed_names_data, dict):
                processed_names = processed_names_data
        else:
            preprocessor = TextPreprocessor(sentences_file, people_file, remove_words_file, question_number=5, is_json=is_json)
            processed_data = preprocessor.process()
            processed_sentences = list(processed_data["Question 5"]["Processed Sentences"].values())
            processed_names = {
                main_name: [nick if isinstance(nick, list) else [nick] for nick in nicknames]
                for main_name, nicknames in processed_data["Question 5"]["Processed Names"].items()
            }

        context_extractor = PersonContextKSeqExtractor(processed_sentences, processed_names, max_k)
        result = context_extractor.extract_contexts()

        print(json.dumps(result, indent=4, ensure_ascii=False))
        with open("task5_output.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4, ensure_ascii=False)
            print("Task 5 output saved to task5_output.json")

    except Exception as e:
        print(f"Error in Task 5: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)


def run_task6(sentences_file, people_file, remove_words_file, window_size, threshold, is_json):
    try:
        # Use preprocessed file if provided, else process from raw files
        if args.preprocessed:
            # Load the preprocessed data first
            with open(args.preprocessed, "r", encoding="utf-8") as f:
                processed_data = json.load(f)

            # Access "Question 6" directly
            question_data = processed_data.get("Question 6", {})
            
            # Extract processed sentences (list of lists) and names
            processed_sentences = question_data.get("Processed Sentences", [])
            processed_names_list = question_data.get("Processed Names", [])
            
            # Convert the processed names into a dictionary of main name and nicknames
            processed_names_dict = {}
            for entry in processed_names_list:
                main_name = " ".join(entry[0])  # Join the main name parts into one string
                nicknames = entry[1]  # List of nicknames
                processed_names_dict[main_name] = [nickname[0] for nickname in nicknames]  # Flatten nicknames list

        else:
            # Process the raw data using the TextPreprocessor
            preprocessor = TextPreprocessor(sentences_file, people_file, remove_words_file, question_number=6, is_json=is_json)
            processed_data = preprocessor.process()

            # Extract processed sentences and names from raw processed data
            processed_sentences = list(processed_data["Question 6"]["Processed Sentences"].values())
            processed_names_list = processed_data["Question 6"]["Processed Names"]
            processed_names_dict = json.loads(json.dumps(processed_names_list))

        # Check if processed_sentences is actually a list, not a dictionary
        if isinstance(processed_sentences, dict):
            processed_sentences = list(processed_sentences.values())  # Ensure it is a list

        # Build graph and find direct connections
        graph_builder = GraphBuilder(processed_sentences, processed_names_dict)
        weighted_graph = graph_builder.get_graph(window_size)
        weighted_graph = finalize_graph(weighted_graph)
        direct_conn_finder = DirectConnectionsFinder(weighted_graph, threshold)
        result = direct_conn_finder.find_direct_connections()

        # Print result
        print(json.dumps(result, indent=4, ensure_ascii=False))
        with open("task6_output.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4, ensure_ascii=False)
            print("Task 6 output saved to task6_output.json")

    except Exception as e:
        print(f"Error in Task 6: {e}")
        sys.exit(1)   

def run_task7(sentences_file, people_file, remove_words_file, window_size, threshold, pairs_file, maximal_distance, is_json):
    try:
        # Use preprocessed file if provided, else process raw files
        preprocessor = (
            TextPreprocessor(preprocessed=args.preprocessed)
            if args.preprocessed
            else TextPreprocessor(sentences_file, people_file, remove_words_file, question_number=7, is_json=is_json)
        )
        
        # If using preprocessed file, load the data; otherwise process raw data
        if args.preprocessed:
            with open(args.preprocessed, "r", encoding="utf-8") as f:
                processed_data = json.load(f)
        else:
            processed_data = preprocessor.process()

        processed_sentences = list(processed_data["Question 7"]["Processed Sentences"].values())
        processed_names_list = processed_data["Question 7"]["Processed Names"]
        processed_names_dict = json.loads(json.dumps(processed_names_list))

        # Build graph and find indirect connections
        graph_builder = GraphBuilder(processed_sentences, processed_names_dict)
        weighted_graph = graph_builder.get_graph(window_size)
        weighted_graph = finalize_graph(weighted_graph)
        indirect_conn_finder = IndirectConnectionsFinder(weighted_graph, threshold)

        # Read pairs and check connections
        with open(pairs_file, "r", encoding="utf-8") as f:
            pairs_data = json.load(f)
        pairs = [tuple(pair) for pair in pairs_data["keys"]]
        result = indirect_conn_finder.check_pairs(pairs, maximal_distance)

        # Print result
        print(json.dumps(result, indent=4, ensure_ascii=False))
        with open("task7_output.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4, ensure_ascii=False)
            print("Task 7 output saved to task7_output.json")

    except Exception as e:
        print(f"Error in Task 7: {e}")
        sys.exit(1)

def run_task8(sentences_file, people_file, remove_words_file, window_size, threshold, pairs_file, fixed_length, is_json):
    try:
        # Use preprocessed file if provided, else process raw files
        preprocessor = (
            TextPreprocessor(preprocessed=args.preprocessed)
            if args.preprocessed
            else TextPreprocessor(sentences_file, people_file, remove_words_file, question_number=8, is_json=is_json)
        )
        
        # If using preprocessed file, load the data; otherwise process raw data
        if args.preprocessed:
            with open(args.preprocessed, "r", encoding="utf-8") as f:
                processed_data = json.load(f)
        else:
            processed_data = preprocessor.process()

        processed_sentences = list(processed_data["Question 8"]["Processed Sentences"].values())
        processed_names_list = processed_data["Question 8"]["Processed Names"]
        processed_names_dict = json.loads(json.dumps(processed_names_list))

        # Build graph and find fixed-length paths
        graph_builder = GraphBuilder(processed_sentences, processed_names_dict)
        weighted_graph = graph_builder.get_graph(window_size)
        weighted_graph = finalize_graph(weighted_graph)
        fixed_path_finder = FixedLengthPathFinder(weighted_graph)

        # Read pairs and check paths
        with open(pairs_file, "r", encoding="utf-8") as f:
            pairs_data = json.load(f)
        pairs = [tuple(pair) for pair in pairs_data["keys"]]
        result = fixed_path_finder.check_pairs(pairs, fixed_length)

        # Print result
        print(json.dumps(result, indent=4, ensure_ascii=False))
        with open("task8_output.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4, ensure_ascii=False)
            print("Task 8 output saved to task8_output.json")

    except Exception as e:
        print(f"Error in Task 8: {e}")
        sys.exit(1)

def run_task9(sentences_file, remove_words_file, threshold, is_json):
    try:
        # Use preprocessed file if provided, else process raw files
        preprocessor = (
            TextPreprocessor(preprocessed=args.preprocessed)
            if args.preprocessed
            else TextPreprocessor(sentences_file, None, remove_words_file, question_number=9, is_json=is_json)
        )
        
        # If using preprocessed file, load the data; otherwise process raw data
        if args.preprocessed:
            with open(args.preprocessed, "r", encoding="utf-8") as f:
                processed_data = json.load(f)
        else:
            processed_data = preprocessor.process()

        sentences_tokens = list(processed_data["Question 9"]["Processed Sentences"].values())
        n = len(sentences_tokens)
        sentence_word_sets = [set(token.lower() for token in tokens) for tokens in sentences_tokens]

        # Build graph based on sentence word intersection
        graph = {i: [] for i in range(n)}
        for i in range(n):
            for j in range(i + 1, n):
                if len(sentence_word_sets[i].intersection(sentence_word_sets[j])) >= threshold:
                    graph[i].append(j)
                    graph[j].append(i)

        # Find connected components
        visited = set()
        components = []

        def dfs(node, comp):
            visited.add(node)
            comp.append(node)
            for neighbor in graph[node]:
                if neighbor not in visited:
                    dfs(neighbor, comp)

        for i in range(n):
            if i not in visited:
                comp = []
                dfs(i, comp)
                components.append(comp)

        # Sort and group the sentences
        groups = []
        for comp in components:
            group_sentences = [sentences_tokens[i] for i in comp]
            group_sentences.sort(key=lambda tokens: " ".join(tokens))
            groups.append(group_sentences)
        groups.sort(key=lambda group: (len(group), [" ".join(tokens) for tokens in group]))

        # Prepare and print the results
        groups_output = []
        for idx, group in enumerate(groups, start=1):
            groups_output.append([f"Group {idx}", group])

        result = {"Question 9": {"group Matches": groups_output}}
        print(json.dumps(result, indent=4, ensure_ascii=False))
        with open("task9_output.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4, ensure_ascii=False)
            print("Task 9 output saved to task9_output.json")

    except Exception as e:
        print(f"Error in Task 9: {e}")
        sys.exit(1)

if __name__ == "__main__":
    try:
        parser = argparse.ArgumentParser(description="Text Analysis Tool")
        parser.add_argument("-t", "--task", type=int, required=True, choices=[1, 2, 3, 4, 5, 6, 7, 8, 9], help="Task number")
        parser.add_argument("-s", "--sentences", type=str, help="Path to sentences file (CSV or JSON)")
        parser.add_argument("-n", "--people", type=str, help="Path to people file (required for Tasks 1, 3, 5, 6, 7, 8)")
        parser.add_argument("-r", "--remove", type=str, help="Path to remove words file (CSV or JSON)")
        parser.add_argument("--maxk", type=int, help="Max K-Seq length (for Tasks 2 & 5)")
        parser.add_argument("--json", action="store_true", help="Use JSON input format instead of CSV")
        parser.add_argument("-p", "--preprocessed", type=str, help="Use preprocessed JSON file instead of raw input")
        parser.add_argument("-w", "--windowsize", type=int, help="Window size for Tasks 6, 7, and 8")
        parser.add_argument("--threshold", type=int, help="Threshold for connection (used in Tasks 6, 7, 8, and 9)")
        parser.add_argument("--pairs", type=str, help="Path to people connections JSON file for Tasks 7 and 8")
        parser.add_argument("--maximal_distance", type=int, help="Maximum distance for indirect connections in Task 7")
        parser.add_argument("--kseq_query_path", "--qsek_query_path", "--qseq_query_path", type=str, help="Path to K-Seq query JSON file for Task 4")
        parser.add_argument("--fixed_length", type=int, help="Fixed path length to check in Task 8")
        
        args = parser.parse_args()

        validate_parameters(args)

        if args.task == 1:
            if not args.people:
                parser.error("Task 1 requires --people")
            run_task1(args.sentences, args.people, args.remove, args.json)
        elif args.task == 2:
            if not args.maxk:
                parser.error("Task 2 requires --maxk")
            run_task2(args.sentences, args.remove, args.maxk, args.json)
        elif args.task == 3:
            if not args.people and not args.preprocessed:
                parser.error("Task 3 requires --people unless using --preprocessed")
            run_task3(args.sentences, args.people, args.remove, args.json)
        elif args.task == 4:
            if not args.kseq_query_path:
                parser.error("Task 4 requires --kseq_query_path")
            run_task4(args.sentences, args.remove, args.kseq_query_path, args.json)
        elif args.task == 5:
            if not args.people and not args.preprocessed:
                parser.error("Task 5 requires --people unless using --preprocessed")
            if not args.maxk:
                parser.error("Task 5 requires --maxk")
            run_task5(args.sentences, args.people, args.remove, args.maxk, args.json)
        elif args.task == 6:
            if not args.people and not args.preprocessed:
                parser.error("Task 6 requires --people unless using --preprocessed")
            if not args.windowsize:
                parser.error("Task 6 requires --windowsize")
            if not args.threshold:
                parser.error("Task 6 requires --threshold")
            run_task6(args.sentences, args.people, args.remove, args.windowsize, args.threshold, args.json)
        elif args.task == 7:
            if not args.people or not args.windowsize or not args.threshold or not args.pairs or args.maximal_distance is None:
                parser.error("Task 7 requires --people, --windowsize, --threshold, --pairs, and --maximal_distance")
            run_task7(args.sentences, args.people, args.remove, args.windowsize, args.threshold, args.pairs, args.maximal_distance, args.json)
        elif args.task == 8:
            if not args.people or not args.windowsize or not args.threshold or not args.pairs or args.fixed_length is None:
                parser.error("Task 8 requires --people, --windowsize, --threshold, --pairs, and --fixed_length")
            run_task8(args.sentences, args.people, args.remove, args.windowsize, args.threshold, args.pairs, args.fixed_length, args.json)
        elif args.task == 9:
            if not args.sentences or not args.remove or not args.threshold:
                parser.error("Task 9 requires --sentences, --remove, and --threshold")
            run_task9(args.sentences, args.remove, args.threshold, args.json)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)