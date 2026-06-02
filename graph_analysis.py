# graph_analysis.py
from collections import defaultdict, deque
from typing import List, Dict, Tuple
import time

class GraphBuilder:
    """
    Builds a weighted, undirected graph from preprocessed sentences and people data.
    """
    def __init__(self, sentences: List[List[str]], people_dict: Dict[str, List[str]]):
        self.sentences = sentences
        self.people_dict = {person: set([person]) | set(people_dict[person]) for person in people_dict}
        self.reverse_people_dict = defaultdict(set)
        self._build_reverse_lookup()

    def _build_reverse_lookup(self):
        for person, aliases in self.people_dict.items():
            self.reverse_people_dict[person].add(person)
            for part in person.split():
                self.reverse_people_dict[part].add(person)
            for alias in aliases:
                self.reverse_people_dict[alias].add(person)
                for part in alias.split():
                    self.reverse_people_dict[part].add(person)

    def build_weighted_graph(self, window_size: int) -> Dict[str, Dict[str, int]]:
        graph = defaultdict(lambda: defaultdict(int))
        n = len(self.sentences)
        for i in range(n - window_size + 1):
            window = []
            for sentence in self.sentences[i:i + window_size]:
                window.extend(sentence)
            people_in_window = set()
            for word in window:
                if word in self.reverse_people_dict:
                    people_in_window.update(self.reverse_people_dict[word])
            people_list = list(people_in_window)
            for idx in range(len(people_list)):
                for jdx in range(idx + 1, len(people_list)):
                    p1 = people_list[idx]
                    p2 = people_list[jdx]
                    graph[p1][p2] += 1
                    graph[p2][p1] += 1
        return graph
        
    def get_graph(self, window_size: int) -> Dict[str, Dict[str, int]]:
        return self.build_weighted_graph(window_size)

class DirectConnectionsFinder:
    """
    Implements Task 6:
    Filters the weighted graph to produce a list of directly connected pairs.
    Two people are considered directly connected if their edge weight is at least the given threshold.
    """
    def __init__(self, weighted_graph: dict, threshold: int):
        self.graph = weighted_graph
        self.threshold = threshold

    def find_direct_connections(self) -> dict:
        connections = []
        processed_pairs = set()
        for person, neighbors in self.graph.items():
            for neighbor, weight in neighbors.items():
                # Ensure the pair is ordered (lexicographically)
                pair = tuple(sorted([person, neighbor]))
                if pair in processed_pairs:
                    continue
                processed_pairs.add(pair)
                if weight >= self.threshold:
                    # Instead of adding the pair as strings, convert each to a list of tokens.
                    connections.append([pair[0].split(), pair[1].split()])
        connections.sort(key=lambda pair: (pair[0], pair[1]))
        return {"Question 6": {"Pair Matches": connections}}

class IndirectConnectionsFinder:
    """
    Implements Task 7:
    Checks if pairs of people are indirectly connected via any path in the graph using BFS.
    """
    def __init__(self, weighted_graph: Dict[str, Dict[str, int]], threshold: int):
        self.graph = self._filter_graph(weighted_graph)

    def _filter_graph(self, weighted_graph: Dict[str, Dict[str, int]]) -> Dict[str, List[str]]:
        filtered = defaultdict(list)
        for person, neighbors in weighted_graph.items():
            for neighbor, weight in neighbors.items():
                if weight >= 1:
                    filtered[person].append(neighbor)
        return filtered

    def is_connected(self, source: str, target: str, max_distance: int = None) -> bool:
        if source not in self.graph or target not in self.graph:
            return False
        queue = deque([(source, 0)])
        visited = {source}
        while queue:
            current, dist = queue.popleft()
            if current == target:
                return True
            if max_distance is not None and dist >= max_distance:
                continue
            for neighbor in self.graph[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, dist + 1))
        return False

    def check_pairs(self, pairs: List[Tuple[str, str]], max_distance: int = None) -> Dict:
        results = []
        sorted_pairs = sorted([tuple(sorted(pair)) for pair in pairs])
        for name1, name2 in sorted_pairs:
            connected = self.is_connected(name1, name2, max_distance)
            results.append([name1, name2, connected])
        return {"Question 7": {"Pair Matches": results}}
        
def finalize_graph(weighted_graph: Dict[str, Dict[str, int]]) -> Dict[str, Dict[str, int]]:
    final = {}
    for person, neighbors in weighted_graph.items():
        final[person] = dict(neighbors)
    return final

class FixedLengthPathFinder:
    """
    Implements Task 8:
    Checks for a simple path of exactly K edges between two nodes in an unweighted graph.
    """
    def __init__(self, weighted_graph):
        self.graph = {}
        for node, neighbors in weighted_graph.items():
            self.graph[node] = list(neighbors.keys())

    def has_path_of_length(self, source, target, K):
        if K == 0:
            return source == target

        def dfs(current, depth, visited):
            if depth == K:
                return current == target
            for neighbor in self.graph.get(current, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    if dfs(neighbor, depth + 1, visited):
                        return True
                    visited.remove(neighbor)
            return False

        return dfs(source, 0, {source})

    def check_pairs(self, pairs, fixed_length):
        results = []
        sorted_pairs = sorted([tuple(sorted(pair)) for pair in pairs])
        for name1, name2 in sorted_pairs:
            found = self.has_path_of_length(name1, name2, fixed_length)
            results.append([name1, name2, found])
        return {"Question 8": {"Pair Matches": results}}