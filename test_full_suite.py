import os
import json
import pytest
from text_preprocessor import TextPreprocessor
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
from exceptions import InputFileError, JSONStructureError, ProcessingError

# ==============================================================================
# Fixtures for Temporary Files (CSV and JSON)
# ==============================================================================

@pytest.fixture
def tmp_remove_csv(tmp_path):
    # Using your provided remove words list (or a small sample)
    content = """words
a
about
above
actual
after
again
against
all
alreadi
also
alway
am
amp
an
and
ani
anoth
any
anyth
are
around
as
at
aww
babi
back
be
becaus
because
bed
been
befor
before
being
below
between
birthday
bit
book
both
boy
but
by
call
can
cannot
cant
car
check
com
come
could
day
did
didn
dinner
do
doe
does
doesn
doing
don
done
dont
down
during
each
eat
end
even
ever
everyon
exam
famili
feel
few
final
find
first
follow
for
found
friday
from
further
game
get
girl
give
gone
gonna
got
gotta
guess
guy
had
hair
happen
has
have
haven
having
he
head
hear
her
here
hers
herself
hey
him
himself
his
home
hour
hous
how
http
i
if
im
in
into
is
isn
it
its
itself
job
just
keep
know
last
later
least
leav
let
life
listen
littl
live
look
lot
lunch
made
make
man
mani
may
mayb
me
mean
meet
might
mom
monday
month
more
morn
most
move
movi
much
must
my
myself
need
never
new
night
no
nor
not
noth
now
of
off
on
once
one
onli
only
or
other
ought
our
ours
ourselves
out
over
own
peopl
phone
pic
pictur
play
post
put
quot
rain
read
readi
realli
run
said
same
saw
say
school
see
seem
she
shop
should
show
sinc
sleep
so
some
someon
someth
song
soon
sound
start
stay
still
studi
stuff
such
summer
sunday
sure
take
talk
tell
than
thank
that
the
their
theirs
them
themselves
then
there
these
they
thing
think
this
those
though
thought
through
time
to
today
tomorrow
tonight
too
total
tri
tweet
twitpic
twitter
two
u
under
until
up
updat
use
veri
very
video
wait
wanna
want
was
watch
way
we
weather
week
weekend
went
were
what
when
where
whi
which
while
who
whom
why
will
with
woke
won
work
world
would
www
yay
yeah
year
yes
yesterday
yet
you
your
yours
yourself
yourselves
a
b
c
d
e
f
g
h
i
j
k
l
m
n
o
p
k
r
s
t
u
v
w
x
u
z
mr
miss
mrs
ms
"""
    remove_file = tmp_path / "REMOVEWORDS.csv"
    remove_file.write_text(content, encoding="utf-8")
    return str(remove_file)

@pytest.fixture
def tmp_people_csv(tmp_path):
    # Sample people CSV ("proplr small")
    content = '''Name,Other Names
Over-Attentive Wizard,
Bertram Aubrey,
Audrey Weasley,
"Augusta ""Gran"" Longbottom",Gran
Augustus Pye,
Augustus Rookwood,
Augustus Worme,
Auntie Muriel,
Aunt Marge Dursley,
Aurelius Dumbledore,
Aurora Sinistra,
Avery,
Babajide Akingbade,
Babayaga,
Babbitty Rabbitty,
Bagman Sr.,
Ludo Bagman,
Otto Bagman,
Millicent Bagnold,
Bathilda Bagshot,Batty
Kquewanda Bailey,
Ballyfumble Stranger,"Quin, Quivering Quintus, Quintus-Of-The-Silly-Name"
Harry Potter,"The boy who lived, Undesirable Number One, the Chosen One, Parry Otter, the Chosen Boy, the Mudbloods friend"
Albus Dumbledore,
'''
    people_file = tmp_path / "proplr_small.csv"
    people_file.write_text(content, encoding="utf-8")
    return str(people_file)

@pytest.fixture
def tmp_sentences_csv(tmp_path):
    # Sample sentences CSV ("sentences small")
    content = '''sentence
"Under a tuft of jet- black hair over boy forehead Dumbledore and  McGonagall could see a curiously shaped cut, like a bolt of lightning."
"` Is that where-?` whispered Professor  McGonagall."
"` Yes,` said  Dumbledore.`  Dumbledore'll have that scar forever.` ` Couldn't you do something about scar,  Dumbledore?` ` Even if I could, I wouldn't."
"Scars can come in handy."
"I have one myself above my left knee that is a perfect map of the London Underground."
"Well-- give  Dumbledore here,  Hagrid-- we'd better get this over with.`   Dumbledore took  Harry in  Harry arms and turned toward the   Mr. Dursley and   Mrs. Dursley and    Dudley Dursley' house."
"` Could I-- could I say good- bye to  Harry, sir?` asked  Hagrid."
"Harry bent  Harry great, shaggy head over  Harry and gave head what must have been a very scratchy, whiskery kiss."
"Then, suddenly,  Hagrid let out a howl like a wounded dog."
"` Shhh!` hissed Professor  McGonagall,` you'll wake the  Muggles!` ` S- s- sorry,` sobbed  Hagrid, taking out a large, spotted handkerchief and burying  Hagrid face in handkerchief.` But I c- c-can't stand handkerchief--  Lily an'  James dead-- an' poor little  Harry off ter live with  Muggles-` ` Yes, yes, handkerchief's all very sad, but get a grip on yourself,  Hagrid, or we'll be found,` Professor  McGonagall whispered, patting  Hagrid gingerly on the arm as  Dumbledore stepped over the low garden wall and walked to the front door."
"Dumbledore laid  Harry gently on the doorstep, took a letter out of  Dumbledore cloak, tucked letter inside  Harry's blankets, and then came back to the other two."
"For a full minute the three of two stood and looked at the little bundle;   Hagrid's shoulders shook, Professor  McGonagall blinked furiously, and the twinkling light that usually shone from  Dumbledore's eyes seemed to have gone out."
"` Well,` said  Dumbledore finally,` that's that."
"We've no business staying here."
"We may as well go and join the celebrations."
"` Yeah,` said  Hagrid in a very muffled voice,` I'll be takin'  Sirius  Sirius bike back.G'night, Professor  McGonagall-- Professor  Dumbledore, sir."
"Wiping  Sirius streaming eyes on  Sirius jacket sleeve,  Hagrid swung  Hagrid onto the motorcycle and kicked the engine into life; with a roar engine rose into the air and off into the night."
"` I shall see you soon, I expect, Professor  McGonagall,` said  Dumbledore, nodding to voice."
"Professor  McGonagall blew  McGonagall nose in reply."
"Dumbledore turned and walked back down the street."
"On the corner  Dumbledore stopped and took out the silver Put- Outer."
"Dumbledore clicked Outer once, and twelve balls of light sped back to balls street lamps so that Privet Drive glowed suddenly orange and  Dumbledore could make out a tabby cat slinking around the corner at the other end of the street."
"Dumbledore could just see the bundle of blankets on the step of number four."
"` Good luck,  Harry,`  Dumbledore murmured."
"Dumbledore turned on  Dumbledore heel and with a swish of  Dumbledore cloak,  Dumbledore was gone."
"A breeze ruffled the neat hedges of Privet Drive, which lay silent and tidy under the inky sky, the very last place you would expect astonishing things to happen."
"Harry  Potter rolled over inside  Dumbledore blankets without waking up."
"One small hand closed on the letter beside  Dumbledore and  Dumbledore slept on, not knowing  Dumbledore was special, not knowing  Dumbledore was famous, not knowing  Dumbledore would be woken in a few hours' time by   Mrs. Dursley's scream as   Mrs. Dursley opened the front door to put out the milk bottles, nor that  Dumbledore would spend the next few weeks being prodded and pinched by  Dumbledore cousin   Dudley...  Dumbledore couldn't know that at this very moment, people meeting in secret all over the country were holding up people glasses and saying in hushed voices: "To   Harry  Potter-- the boy who lived!"
"THE VANISHING GLASS  Nearly ten years had passed since the   Mr. Dursley and   Mrs. Dursley and    Dudley Dursley had woken up to find   Mr. Dursley and   Mrs. Dursley and    Dudley Dursley nephew on the front step, but Privet Drive had hardly changed at all."
"The sun rose on the same tidy front gardens and lit up the brass number four on the   Mr. Dursley and   Mrs. Dursley and    Dudley Dursley' front door; number crept into   Mr. Dursley and   Mrs. Dursley and    Dudley Dursley living room, which was almost exactly the same as it had been on the night when   Mr. Dursley had seen that fateful news report about the owls."
"Only the photographs on the mantelpiece really showed how much time had passed."
"Ten years ago, there had been lots of pictures of what looked like a large pink beach ball wearing different- colored bonnets-- but    Dudley Dursley was no longer a baby, and now the photographs showed a large blond boy riding boy first bicycle, on a carousel at the fair, playing a computer game with boy father, being hugged and kissed by boy mother."
"The room held no sign at all that another boy lived in the house, too."
'''
    sentences_file = tmp_path / "sentences_small.csv"
    sentences_file.write_text(content, encoding="utf-8")
    return str(sentences_file)

# ==============================================================================
# TextPreprocessor Tests (CSV and JSON)
# ==============================================================================

def test_text_preprocessor_csv(tmp_remove_csv, tmp_people_csv, tmp_sentences_csv):
    tp = TextPreprocessor(
        sentence_input_path=tmp_sentences_csv,
        people_input_path=tmp_people_csv,
        remove_input_path=tmp_remove_csv,
        question_number=1,
        is_json=False
    )
    result = tp.process()
    assert "Question 1" in result
    qp_data = result["Question 1"]
    assert isinstance(qp_data["Processed Sentences"], dict)
    assert isinstance(qp_data["Processed Names"], dict)
    processed_names = qp_data["Processed Names"]
    # Check that some processed names (like "dumbledore") are present after cleaning.
    assert any("dumbledore" in name for name in processed_names)

def test_text_preprocessor_json(tmp_path):
    # Create temporary JSON files.
    sentences_data = [
        {"sentence": "Hello, world!"},
        {"sentence": "Goodbye, world!"}
    ]
    sentences_file = tmp_path / "sentences.json"
    sentences_file.write_text(json.dumps(sentences_data), encoding="utf-8")
    
    people_data = [
        {"Name": "Alice", "Other Names": "Ally"},
        {"Name": "Bob", "Other Names": ""}
    ]
    people_file = tmp_path / "people.json"
    people_file.write_text(json.dumps(people_data), encoding="utf-8")
    
    remove_words = ["world"]
    remove_file = tmp_path / "remove.json"
    remove_file.write_text(json.dumps(remove_words), encoding="utf-8")
    
    tp = TextPreprocessor(
        sentence_input_path=str(sentences_file),
        people_input_path=str(people_file),
        remove_input_path=str(remove_file),
        question_number=1,
        is_json=True
    )
    result = tp.process()
    assert "Question 1" in result

# ==============================================================================
# Edge Cases for TextPreprocessor (Missing/Empty Files, Invalid Structure, etc.)
# ==============================================================================

def test_missing_sentences_file(tmp_path):
    non_existent = str(tmp_path / "nonexistent.csv")
    remove_path = tmp_path / "remove.csv"
    remove_path.write_text("words\na", encoding="utf-8")
    people_path = tmp_path / "people.csv"
    people_path.write_text("Name\nAlice", encoding="utf-8")
    with pytest.raises(InputFileError):
        TextPreprocessor(non_existent, str(people_path), str(remove_path), question_number=1, is_json=False)

def test_missing_remove_file(tmp_path):
    sentences_path = tmp_path / "sentences.csv"
    sentences_path.write_text("sentence\nHello world", encoding="utf-8")
    people_path = tmp_path / "people.csv"
    people_path.write_text("Name\nAlice", encoding="utf-8")
    non_existent = str(tmp_path / "nonexistent.csv")
    with pytest.raises(InputFileError):
        TextPreprocessor(str(sentences_path), str(people_path), non_existent, question_number=1, is_json=False)

def test_empty_remove_file(tmp_path):
    sentences_path = tmp_path / "sentences.csv"
    sentences_path.write_text("sentence\nHello world", encoding="utf-8")
    people_path = tmp_path / "people.csv"
    people_path.write_text("Name\nAlice", encoding="utf-8")
    remove_path = tmp_path / "remove.csv"
    remove_path.write_text("words\n", encoding="utf-8")
    with pytest.raises(InputFileError):
        TextPreprocessor(str(sentences_path), str(people_path), str(remove_path), question_number=1, is_json=False)

def test_invalid_sentences_json_structure(tmp_path):
    sentences_path = tmp_path / "sentences.json"
    sentences_path.write_text(json.dumps({"wrong": "data"}), encoding="utf-8")
    remove_path = tmp_path / "remove.json"
    remove_path.write_text(json.dumps(["a"]), encoding="utf-8")
    people_path = tmp_path / "people.json"
    people_path.write_text(json.dumps([{"Name": "Alice"}]), encoding="utf-8")
    with pytest.raises(InputFileError):
        TextPreprocessor(str(sentences_path), str(people_path), str(remove_path), question_number=1, is_json=True)

def test_invalid_people_json_structure(tmp_path):
    sentences_path = tmp_path / "sentences.json"
    sentences_path.write_text(json.dumps([{"sentence": "hello"}]), encoding="utf-8")
    remove_path = tmp_path / "remove.json"
    remove_path.write_text(json.dumps(["a"]), encoding="utf-8")
    people_path = tmp_path / "people.json"
    people_path.write_text(json.dumps([{"NotName": "Alice"}]), encoding="utf-8")
    with pytest.raises(InputFileError):
        TextPreprocessor(str(sentences_path), str(people_path), str(remove_path), question_number=1, is_json=True)

def test_clean_text_edge_cases(tmp_path):
    dummy_sentences = "sentence\nHello   !!!    world"
    dummy_people = "Name\nAlice"
    dummy_remove = "words\na"
    dummy_path = tmp_path
    (dummy_path / "dummy.csv").write_text(dummy_sentences, encoding="utf-8")
    (dummy_path / "dummy_people.csv").write_text(dummy_people, encoding="utf-8")
    (dummy_path / "dummy_remove.csv").write_text(dummy_remove, encoding="utf-8")
    tp = TextPreprocessor(
        sentence_input_path=str(dummy_path / "dummy.csv"),
        people_input_path=str(dummy_path / "dummy_people.csv"),
        remove_input_path=str(dummy_path / "dummy_remove.csv"),
        question_number=1,
        is_json=False
    )
    cleaned = tp.clean_text("   Hello,    world!!!   ")
    assert cleaned == "hello world"

def test_process_names_empty_name(tmp_path):
    content = "Name,Other Names\n,NoName\nAlice,"
    people_file = tmp_path / "people.csv"
    people_file.write_text(content, encoding="utf-8")
    sentences_file = tmp_path / "sentences.csv"
    sentences_file.write_text("sentence\nHello world", encoding="utf-8")
    remove_file = tmp_path / "remove.csv"
    remove_file.write_text("words\na", encoding="utf-8")
    tp = TextPreprocessor(
        sentence_input_path=str(sentences_file),
        people_input_path=str(people_file),
        remove_input_path=str(remove_file),
        question_number=1,
        is_json=False
    )
    result = tp.process()
    processed_names = result["Question 1"]["Processed Names"]
    assert "alice" in processed_names
    for name in processed_names:
        assert name.strip() != ""

# ==============================================================================
# Analyzers Tests (Normal and Edge Cases)
# ==============================================================================

def test_ksequence_counter_normal():
    sentences = [
        ["hello", "there"],
        ["hello", "world"]
    ]
    max_k = 2
    kseq_counter = KSequenceCounter(sentences, max_k)
    result = kseq_counter.run_task2()
    assert "Question 2" in result
    # For k=1, check counts for "hello", "there", "world"
    counts_1_seq = dict(result["Question 2"][f"{max_k}-Seq Counts"][0][1])
    assert counts_1_seq.get("hello") == 2
    assert counts_1_seq.get("there") == 1
    assert counts_1_seq.get("world") == 1

def test_ksequence_counter_empty_sentences():
    """
    When no sentences are provided, the k-sequence counter should produce an empty list
    for each k value.
    """
    sentences = []
    max_k = 2
    kseq_counter = KSequenceCounter(sentences, max_k)
    result = kseq_counter.run_task2()
    # Our structure is assumed to be:
    # { "Question 2": { "2-Seq Counts": [ [ "1_seq", <list> ], [ "2_seq", <list> ] ] } }
    seq_counts = result["Question 2"][f"{max_k}-Seq Counts"]
    for k_seq_data in seq_counts:
        # Instead of expecting '-', we expect an empty list.
        assert k_seq_data[1] == [], f"Expected no k-sequences for {k_seq_data[0]}, but got {k_seq_data[1]}"

def test_person_mention_counter_no_mentions():
    sentences = [["hello", "world"]]
    people = {"alice": ["ally"], "bob": []}
    mention_counter = PersonMentionCounter(sentences, people)
    result = mention_counter.count_mentions()
    assert result["Question 3"]["Name Mentions"] == []

def test_ksequence_searcher_duplicate_queries(tmp_path):
    sentences = [["this", "is", "a", "test"]]
    query_data = {"keys": ["test", "test", ["this", "is"]]}
    query_file = tmp_path / "queries.json"
    query_file.write_text(json.dumps(query_data), encoding="utf-8")
    searcher = KSequenceSearcher(sentences, str(query_file))
    result = searcher.search_kseqs()
    matches = result["Question 4"]["K-Seq Matches"]
    keys = [match[0] for match in matches]
    assert keys.count("test") == 1


# ==============================================================================
# Graph Analysis Tests (Normal and Edge Cases)
# ==============================================================================

def test_graph_builder_normal():
    sentences = [
        ["alice", "and", "bob", "met"],
        ["bob", "greets", "alice"]
    ]
    people = {"alice": ["ally"], "bob": []}
    gb = GraphBuilder(sentences, people)
    graph = gb.get_graph(window_size=1)
    assert "alice" in graph
    assert "bob" in graph["alice"]
    assert graph["alice"]["bob"] >= 1

def test_graph_builder_empty_sentences():
    sentences = []
    people = {"alice": ["ally"], "bob": []}
    gb = GraphBuilder(sentences, people)
    graph = gb.get_graph(window_size=1)
    assert graph == {}

def test_graph_builder_window_size_larger_than_sentences():
    sentences = [["alice", "bob"]]
    people = {"alice": ["ally"], "bob": []}
    gb = GraphBuilder(sentences, people)
    graph = gb.get_graph(window_size=2)
    assert graph == {}

def test_direct_connections_finder_normal():
    weighted_graph = {
        "alice": {"bob": 3, "charlie": 1},
        "bob": {"alice": 3, "charlie": 2},
        "charlie": {"alice": 1, "bob": 2}
    }
    finder = DirectConnectionsFinder(weighted_graph, threshold=2)
    result = finder.find_direct_connections()
    matches = result["Question 6"]["Pair Matches"]
    found_pairs = [(" ".join(pair[0]), " ".join(pair[1])) for pair in matches]
    assert ("alice", "bob") in found_pairs
    assert ("bob", "charlie") in found_pairs
    assert ("alice", "charlie") not in found_pairs

def test_indirect_connections_finder_disconnected():
    weighted_graph = {
        "alice": {},
        "bob": {},
        "charlie": {}
    }
    finder = IndirectConnectionsFinder(weighted_graph, threshold=1)
    assert finder.is_connected("alice", "bob") is False

def test_indirect_connections_finder_connected():
    weighted_graph = {
        "alice": {"bob": 2},
        "bob": {"alice": 2, "charlie": 2},
        "charlie": {"bob": 2}
    }
    finder = IndirectConnectionsFinder(weighted_graph, threshold=1)
    assert finder.is_connected("alice", "charlie", max_distance=2) is True
    assert finder.is_connected("alice", "charlie", max_distance=1) is False

def test_fixed_length_path_finder_normal():
    weighted_graph = {
        "A": {"B": 1},
        "B": {"A": 1, "C": 1},
        "C": {"B": 1, "D": 1},
        "D": {"C": 1}
    }
    finder = FixedLengthPathFinder(weighted_graph)
    assert finder.has_path_of_length("A", "C", 2) is True
    assert finder.has_path_of_length("A", "D", 3) is True
    assert finder.has_path_of_length("A", "D", 1) is False

def test_fixed_length_path_finder_k0():
    weighted_graph = {
        "A": {"B": 1},
        "B": {"A": 1}
    }
    finder = FixedLengthPathFinder(weighted_graph)
    assert finder.has_path_of_length("A", "A", 0) is True
    assert finder.has_path_of_length("A", "B", 0) is False

def test_fixed_length_path_finder_disconnected():
    weighted_graph = {
        "A": {"B": 1},
        "B": {"A": 1},
        "C": {}
    }
    finder = FixedLengthPathFinder(weighted_graph)
    assert finder.has_path_of_length("A", "C", 2) is False

# ==============================================================================
# Additional CSV Structure Edge Cases
# ==============================================================================

def test_sentences_csv_missing_column(tmp_path):
    content = "text\nHello world"
    file_path = tmp_path / "bad_sentences.csv"
    file_path.write_text(content, encoding="utf-8")
    remove_path = tmp_path / "remove.csv"
    remove_path.write_text("words\na", encoding="utf-8")
    people_path = tmp_path / "people.csv"
    people_path.write_text("Name\nAlice", encoding="utf-8")
    with pytest.raises(InputFileError):
        TextPreprocessor(str(file_path), str(people_path), str(remove_path), question_number=1, is_json=False)

def test_people_csv_missing_column(tmp_path):
    content = "FullName,Other Names\nAlice,Ally"
    file_path = tmp_path / "bad_people.csv"
    file_path.write_text(content, encoding="utf-8")
    sentences_path = tmp_path / "sentences.csv"
    sentences_path.write_text("sentence\nHello world", encoding="utf-8")
    remove_path = tmp_path / "remove.csv"
    remove_path.write_text("words\na", encoding="utf-8")
    with pytest.raises(InputFileError):
        TextPreprocessor(str(sentences_path), str(file_path), str(remove_path), question_number=1, is_json=False)