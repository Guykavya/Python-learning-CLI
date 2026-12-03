# Library 4: Text processing with NLTK

A computer sees text as a long string of characters. People see **words, sentences, topics and feelings**. Between the two lies a set of everyday jobs: cut the text into words, throw away the noise, bring "running" and "runs" to one form, count what is left, and sometimes let a program **decide something** (is this review happy or angry? is this e-mail spam? what is this article about?).

**NLTK**, the *Natural Language Toolkit*, is the classic Python library for these jobs. It was written for teaching, so every step is visible and small: tokenisers, stop-word lists, stemmers, a lemmatiser, frequency counters, collocation finders, a ready-made naive Bayes classifier, and access to large word databases such as WordNet. This chapter is a **tutorial and a reference**: you will use almost every main control of the library, see the real output of each, and build three small projects.

There are **no graded problems** in this module. The chapter is the whole module. Read it with a Python prompt open next to you, type the examples, change them, and break them on purpose.

By the end you can:

- **Tokenise**: cut text into sentences and words, and choose between the tokenisers on purpose.
- **Clean**: lowercase, drop punctuation and **stop words**, and know when dropping a stop word destroys the meaning.
- **Normalise**: choose between **stemming** and **lemmatising**, and use part-of-speech tags to lemmatise correctly.
- **Count**: frequency distributions, n-grams, **collocations** (words that belong together) and TF-IDF (which words characterise *this* text).
- **Classify**: turn text into **bag-of-words** features, train a naive Bayes classifier, and measure it **honestly**: no test data leaking into training, a baseline to beat, a confusion matrix.
- **Reuse**: WordNet (meanings) and VADER (a ready-made sentiment scorer).
- **Avoid** the traps that surprise everyone once.

Along the way you will answer these questions:

- Why is `text.split()` not enough, and what does `word_tokenize` do with `didn't`?
- Why do I get a `LookupError: Resource punkt_tab not found`, and how do I fix it once and for all?
- What is the difference between a stem and a lemma, and why does `WordNetLemmatizer` leave "running" alone?
- Why can removing stop words turn "not good" into "good"?
- Why do the top collocations of a small text look like nonsense, and how do I filter them?
- How can a classifier trained on **random noise** score 80% on its test set? (This one is a real demonstration, and the most important lesson of the chapter.)
- Why is "90% accurate" sometimes worthless?

Prerequisites: core.05 (lists, dictionaries, sets), core.18 (regular expressions and text processing) and core.12 (files and `pathlib`). No machine-learning background is needed; section 7 explains each idea when it appears (the ml and ds tracks go much further).

## How to use this chapter

- **Install once.** In this course the library is in an optional group: `pip install -e ".[lib]"`, or with uv, `uv pip install nltk`. **NLTK also needs a few data packages**, downloaded **once** while you are online (section 1.2). After that everything works **offline**. The first code block checks which ones you have.
- Code blocks marked `python run` share **one session**, in order, like a notebook: a name defined in an early block (like `SAMPLE` or `clean`) is still there in later blocks. If you run an example on its own, copy the first block of section 1 before it.
- Every example makes its own texts, in a **scratch folder** (`LAB`) that is removed when Python ends. The few example corpora are written in this chapter; the classifier examples use a small **synthetic** data set built by seeded code, so that the numbers repeat. Real corpora (movie reviews, books) are a download away, shown as optional "Try it" steps.
- The text under each example is the **real output** of that code. Values that depend on the version of the library or of its data (the number of stop words, WordNet's senses) are labelled.
- Where a block says "Predict the output", decide first, then open the hidden answer.
- Boxes marked "Visualise it" are optional: you can paste them into any AI chat that can draw, to see the idea as a picture. The chapter works without them.
- Section 10 is a **controls table**: every function of the chapter on one page. Section 11 holds **three projects**. Read them last, or jump to them when you need a pattern.

## 1. What text processing is, and getting set up

### 1.1 The pipeline

Almost every text job is the same chain of small steps. Each step is one section of this chapter:

| Step | Question it answers | Section |
|---|---|---|
| **Tokenise** | where do the sentences and words begin and end? | 2 |
| **Clean** | which tokens carry no information (punctuation, "the")? | 3 |
| **Normalise** | are "run", "runs", "running", "ran" the same word? | 4 |
| **Count** | which words, pairs and patterns are frequent or characteristic? | 5 |
| **Featurise** | how do I describe a text as numbers a classifier can use? | 6 |
| **Decide** | which class does the text belong to, and how sure are we? | 7 |

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw a left-to-right pipeline with six boxes. Start with a raw sentence 'The cats were running faster than Dr. Smith's dogs.' in the first box. Show it after each step: sentences/tokens ['The','cats','were','running','faster','than','Dr.','Smith',\"'s\",'dogs','.']; cleaned ['cats','running','faster','Dr.','Smith','dogs']; normalised ['cat','run','fast','Dr.','Smith','dog']; counted {cat:1, run:1, ...}; and finally a feature dictionary {'cat': True, 'run': True} feeding a classifier box that outputs 'label: pets (0.82)'. Colour each box and label it with the step name."

### 1.2 Installing, and the data packages

The **code** of NLTK is installed with `pip`. Many of its tools also need **data**: a sentence-splitting model, lists of stop words, the WordNet dictionary. These are **not** inside the package; you download them once with `nltk.download("name")`, they are stored in a folder (normally `nltk_data` in your home folder), and NLTK finds them there from then on, **offline**. Which functions need which data:

| Data package | Needed by | Size |
|---|---|---|
| *(none)* | `RegexpTokenizer`, `TreebankWordTokenizer`, `WordPunctTokenizer`, `TweetTokenizer`, `PorterStemmer`, `SnowballStemmer`, `FreqDist`, `ngrams`, collocations, `NaiveBayesClassifier`, `edit_distance`, `Text`, `TextCollection` | 0 |
| `punkt_tab` | `sent_tokenize`, **`word_tokenize`** | small |
| `stopwords` | `nltk.corpus.stopwords` | small |
| `wordnet` | `WordNetLemmatizer`, `nltk.corpus.wordnet` | about 10 MB |
| `averaged_perceptron_tagger_eng` | `pos_tag` | small |
| `vader_lexicon` | `SentimentIntensityAnalyzer` | small |

The first block imports what the chapter needs, makes the scratch folder, and **checks the data** (it only checks; it never downloads on its own, because a program that silently goes online is a surprise nobody wants):

```python run
import atexit
import random
import shutil
import string
import subprocess
import sys
import tempfile
import textwrap
import unicodedata
from collections import Counter
from importlib.metadata import version
from pathlib import Path

import nltk
from nltk import FreqDist, bigrams, ngrams, pos_tag, sent_tokenize, word_tokenize

LAB = Path(tempfile.mkdtemp(prefix="nltk_lab_"))             # scratch folder for all examples
atexit.register(shutil.rmtree, LAB, ignore_errors=True)      # removed when Python ends

NEEDED = {                                                   # download name -> where NLTK looks for it
    "punkt_tab": "tokenizers/punkt_tab",
    "stopwords": "corpora/stopwords",
    "wordnet": "corpora/wordnet",
    "averaged_perceptron_tagger_eng": "taggers/averaged_perceptron_tagger_eng",
    "vader_lexicon": "sentiment/vader_lexicon",
}


def have(path):
    """True if NLTK can find a data resource (as a folder or as a .zip file)."""
    for candidate in (path, path + ".zip"):
        try:
            nltk.data.find(candidate)
            return True
        except LookupError:
            continue
    return False


def missing_data():
    return [name for name, path in NEEDED.items() if not have(path)]


def write(name, text, folder=LAB):
    """Write a small text file (dedented, first newline dropped) and return its path."""
    path = Path(folder) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(text).lstrip("\n"), encoding="utf-8")
    return path


print("NLTK", version("nltk"))                               # machine-specific: your version may differ
gone = missing_data()
if gone:
    print("missing data:", gone)
    print("download once, while online:  python -c \"import nltk; [nltk.download(n) for n in", gone, "]\"")
else:
    print("all data packages found")
```

```text
NLTK 3.10.4
all data packages found
```

If it lists missing packages, run the command it prints **once** (you need internet for that one time), then run the block again. The data are plain files; they can also be copied from one computer to another, into a folder named `nltk_data` in your home folder, or into any folder listed in `nltk.data.path`.

### 1.3 When *not* to use NLTK

NLTK is the best way to **learn** text processing, and it is excellent for rule-based cleaning, quick experiments, and its corpora and resources. It is **not** the tool for state-of-the-art accuracy or very large amounts of text. For fast production pipelines look at spaCy (module lib.05 of this track); for modern deep-learning language models, look at the `transformers` library and the ml track of this course; for machine-learning classifiers on text, scikit-learn (ds.03 to ds.04) is more complete than the small classifiers inside NLTK. Rule of thumb: **learn the ideas here, then carry them into the bigger tools**; the ideas (tokens, stop words, lemmas, bag-of-words, train/test) are the same everywhere.

## 2. Tokenising: cutting text into pieces

A **token** is one piece of text that you treat as a unit: usually a word or a punctuation mark. Tokenising is the first step, and everything after depends on it.

### 2.1 Why not just `split()`?

```python run
SAMPLE = "Dr. Smith didn't pay $3.50 for U.S.A. tickets, did he? No!"

print("split()          ", SAMPLE.split())
print("word_tokenize    ", word_tokenize(SAMPLE))
```

```text
split()           ['Dr.', 'Smith', "didn't", 'pay', '$3.50', 'for', 'U.S.A.', 'tickets,', 'did', 'he?', 'No!']
word_tokenize     ['Dr.', 'Smith', 'did', "n't", 'pay', '$', '3.50', 'for', 'U.S.A.', 'tickets', ',', 'did', 'he', '?', 'No', '!']
```

`split()` leaves punctuation glued to the words (`tickets,`, `he?`, `No!`), so `he?` and `he` would be counted as **different words**. `word_tokenize` separates the punctuation, splits the contraction `didn't` into `did` and `n't` (two meaningful pieces: the verb and the negation), keeps `Dr.` and `U.S.A.` whole, and splits `$` from `3.50` but keeps `3.50` together.

### 2.2 Sentences: `sent_tokenize`

Cutting at every full stop fails on `Dr.`, `U.S.A.` and `3.5`. `sent_tokenize` uses a model (Punkt) trained to know abbreviations:

```python run
paragraph = "It costs 3.5 dollars. Mr. Lee said so! Really? Yes... maybe e.g. tomorrow."
print("naive split on '. ':", paragraph.split(". "))
for number, sentence in enumerate(sent_tokenize(paragraph), start=1):
    print(number, sentence)
```

```text
naive split on '. ': ['It costs 3.5 dollars', 'Mr', 'Lee said so! Really? Yes..', 'maybe e.g', 'tomorrow.']
1 It costs 3.5 dollars.
2 Mr. Lee said so!
3 Really?
4 Yes... maybe e.g.
5 tomorrow.
```

It does well with `3.5` and `Mr.`, and it is **not perfect**: it cut after `e.g.` as if the sentence had ended (and the lowercase `tomorrow.` became a sentence of its own). No sentence splitter is perfect; know the limits, and for important data look at the pieces.

### 2.3 The word tokenisers, side by side

NLTK has several word tokenisers, because "what is a word?" depends on the job. `word_tokenize` is the general choice; the others are simpler, faster or specialised:

```python run
from nltk.tokenize import (MWETokenizer, RegexpTokenizer, TreebankWordTokenizer,
                           TweetTokenizer, WordPunctTokenizer)

print("Treebank   ", TreebankWordTokenizer().tokenize(SAMPLE))
print("WordPunct  ", WordPunctTokenizer().tokenize(SAMPLE))
print(r"Regexp \w+ ", RegexpTokenizer(r"\w+").tokenize(SAMPLE))
print("Regexp w/'  ", RegexpTokenizer(r"[A-Za-z]+(?:'[a-z]+)?").tokenize(SAMPLE))
```

```text
Treebank    ['Dr.', 'Smith', 'did', "n't", 'pay', '$', '3.50', 'for', 'U.S.A.', 'tickets', ',', 'did', 'he', '?', 'No', '!']
WordPunct   ['Dr', '.', 'Smith', 'didn', "'", 't', 'pay', '$', '3', '.', '50', 'for', 'U', '.', 'S', '.', 'A', '.', 'tickets', ',', 'did', 'he', '?', 'No', '!']
Regexp \w+  ['Dr', 'Smith', 'didn', 't', 'pay', '3', '50', 'for', 'U', 'S', 'A', 'tickets', 'did', 'he', 'No']
Regexp w/'   ['Dr', 'Smith', "didn't", 'pay', 'for', 'U', 'S', 'A', 'tickets', 'did', 'he', 'No']
```

| Tokeniser | Idea | Needs data? | Use for |
|---|---|---|---|
| `word_tokenize(text)` | sentence split, then the Treebank rules | `punkt_tab` | general English text |
| `TreebankWordTokenizer()` | the Penn Treebank rules (`n't`, punctuation) | no | the same, without sentence splitting |
| `WordPunctTokenizer()` | runs of word characters, runs of punctuation | no | very simple, but breaks `didn't` into `didn`, `'`, `t` |
| `RegexpTokenizer(pattern)` | **you** say what a token looks like | no | custom tokens, quick "words only" |
| `TweetTokenizer()` | hashtags, handles, smileys, repeated letters | no | social media |
| `MWETokenizer(phrases)` | joins multi-word expressions | no | keep "New York" as one token |

`RegexpTokenizer(r"\w+")` throws every punctuation mark away in one step (but splits `didn't` and `3.50`); a pattern like the second one keeps apostrophes inside words. Tokenisers for special text:

```python run
tweet = "@bob LOOOOVE this!!! #python :) http://x.co"
print(TweetTokenizer(preserve_case=False, reduce_len=True, strip_handles=True).tokenize(tweet))

phrases = MWETokenizer([("New", "York"), ("ice", "cream")], separator="_")
print(phrases.tokenize("I love New York ice cream".split()))
```

```text
['looove', 'this', '!', '!', '!', '#python', ':)', 'http://x.co']
['I', 'love', 'New_York', 'ice_cream']
```

`TweetTokenizer` keeps `#python`, the smiley `:)` and the URL as single tokens, shortens `LOOOOVE` to at most three repeated letters and lowercases; `MWETokenizer` glues the listed phrases together **after** an ordinary tokenisation, so that "New York" is **one** token (`New_York`) and not two unrelated words.

### 2.4 Where did the token come from? Spans

Sometimes you must map tokens back to **positions in the original text** (to highlight them, or to cut them out). The Treebank tokeniser can give the start and end of each token:

```python run
text = "Don't stop!"
for start, end in TreebankWordTokenizer().span_tokenize(text):
    print((start, end), repr(text[start:end]))
```

```text
(0, 2) 'Do'
(2, 5) "n't"
(6, 10) 'stop'
(10, 11) '!'
```

> **Predict the output.** How many tokens does `word_tokenize("Don't stop!")` return, and what are they? How many would `"Don't stop!".split()` give? Which of the two would count `stop` and `stop!` as the same word?

<details><summary>Answer</summary>

`word_tokenize` returns **four** tokens: `['Do', "n't", 'stop', '!']` (the contraction is split into the verb and the negation, and the exclamation mark is its own token). `split()` returns **two**: `["Don't", 'stop!']`, and in a split-based count `stop!` is a different word from `stop`. Only the tokeniser makes `stop` in "Stop." and "stop" and "stop!" comparable (after lowercasing, section 3).

</details>

### 2.5 A word of warning on quotes and dashes

Texts copied from web pages and word processors use **curly** quotes and long dashes, which tokenisers treat as separate symbols:

```python run
print(word_tokenize("“Hello,” she said — it’s fine."))
print(word_tokenize("\"Hello,\" she said - it's fine."))
```

```text
['“', 'Hello', ',', '”', 'she', 'said', '—', 'it', '’', 's', 'fine', '.']
['``', 'Hello', ',', "''", 'she', 'said', '-', 'it', "'s", 'fine', '.']
```

In the first line `it’s` (curly apostrophe) is split into **three** pieces, `it`, `’`, `s`, while the plain apostrophe in the second line gives `it` and `'s` as intended. Normalising the text **before** tokenising prevents it (section 3.3).

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw the sentence \"Dr. Smith didn't pay $3.50 for U.S.A. tickets, did he?\" four times as rows of coloured boxes, each box a token. Row 1 'split()': boxes at spaces, with 'tickets,' and 'he?' marked red (punctuation stuck on). Row 2 'word_tokenize': Dr., Smith, did, n't, pay, $, 3.50, for, U.S.A., tickets, ',', did, he, '?' with the contraction pair did + n't joined by a bracket. Row 3 'WordPunctTokenizer': 'didn', \"'\", 't' and '3', '.', '50' marked orange (over-split). Row 4 'RegexpTokenizer(\\\\w+)': no punctuation boxes at all. Add a legend: 'what counts as a word depends on the job'."

## 3. Cleaning: case, punctuation and stop words

Tokens straight from the tokeniser still contain things that carry little information for counting and classifying: capital letters (`The` and `the` are one word), punctuation, numbers, and very common words. **Cleaning** removes or normalises them. There is no single right recipe; each step is a choice that you should be able to defend.

### 3.1 Lowercase and keep real words

```python run
raw = "The Quick brown fox, the LAZY dog; and 42 other animals!"
tokens = word_tokenize(raw)
print("tokens     :", tokens)
print("lowercased :", [t.lower() for t in tokens])
print("only words :", [t.lower() for t in tokens if t.isalpha()])
print("punctuation set:", string.punctuation)
```

```text
tokens     : ['The', 'Quick', 'brown', 'fox', ',', 'the', 'LAZY', 'dog', ';', 'and', '42', 'other', 'animals', '!']
lowercased : ['the', 'quick', 'brown', 'fox', ',', 'the', 'lazy', 'dog', ';', 'and', '42', 'other', 'animals', '!']
only words : ['the', 'quick', 'brown', 'fox', 'the', 'lazy', 'dog', 'and', 'other', 'animals']
punctuation set: !"#$%&'()*+,-./:;<=>?@[\]^_`{|}~
```

`str.isalpha()` is the quickest way to keep real words: it is `False` for punctuation tokens (`,`, `!`) and for numbers (`42`). Lowercasing merges `The` and `the`. (Both are choices: names such as `Apple` the company and `apple` the fruit differ **only** by capital letter, and numbers matter in some tasks.)

### 3.2 Stop words: common words that say little

**Stop words** are the very common function words (`the`, `a`, `of`, `and`, `is`, ...). In counting and topic finding they dominate the most frequent words and say nothing about the topic. NLTK has lists for many languages (34 in the version of the data used here):

```python run
from nltk.corpus import stopwords

english = stopwords.words("english")
print("English stop words:", len(english), "(this version of the data)")
print(english[:12])
print("languages:", stopwords.fileids()[:8], "...")

sentence = "this is a very simple example of the kind of text we clean"
words = sentence.split()
print("before:", words)
print("after :", [w for w in words if w not in set(english)])
```

```text
English stop words: 198 (this version of the data)
['a', 'about', 'above', 'after', 'again', 'against', 'ain', 'all', 'am', 'an', 'and', 'any']
languages: ['albanian', 'arabic', 'azerbaijani', 'basque', 'belarusian', 'bengali', 'catalan', 'chinese'] ...
before: ['this', 'is', 'a', 'very', 'simple', 'example', 'of', 'the', 'kind', 'of', 'text', 'we', 'clean']
after : ['simple', 'example', 'kind', 'text', 'clean']
```

(Convert the list to a **set** before filtering a lot of tokens: `w in list` is a slow scan, `w in set` is instant; core.05.)

**The big danger:** the English list contains `not`, `no`, `nor`, `very`, `against`, ... words that **carry meaning**. If you remove them, opposite sentences become the same:

```python run
stop = set(english)
for review in ("the movie was good", "the movie was not good"):
    tokens = [w for w in word_tokenize(review) if w not in stop]
    print(f"{review!r:30} -> {tokens}")
print("'not' in the list:", "not" in stop, "| 'no':", "no" in stop, "| 'never':", "never" in stop)
```

```text
'the movie was good'           -> ['movie', 'good']
'the movie was not good'       -> ['movie', 'good']
'not' in the list: True | 'no': True | 'never': False
```

After removing stop words, **"the movie was good"** and **"the movie was not good"** are the same list: `['movie', 'good']`. For **topic** jobs this is fine; for **sentiment** jobs it is a disaster. The fix is to **edit the list for your task**:

```python run
KEEP = {"not", "no", "nor", "never", "very", "too", "against"}
my_stop = set(english) - KEEP

for review in ("the movie was good", "the movie was not good"):
    print(f"{review!r:30} ->", [w for w in word_tokenize(review) if w not in my_stop])
```

```text
'the movie was good'           -> ['movie', 'good']
'the movie was not good'       -> ['movie', 'not', 'good']
```

You can also **add** words: a list for a cooking site might add `recipe` and `minutes` (they appear everywhere there, so they distinguish nothing). Always look at what your pipeline **throws away**.

### 3.3 Normalising characters before tokenising

Curly quotes (2.5), accents (`café` and `cafe`) and odd spaces make the same word look different. A small function using the standard library `unicodedata` fixes the usual suspects:

```python run
QUOTES = {"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", " ": " "}


def normalise(text, strip_accents=False):
    """Plain quotes and dashes, one kind of space, and (optionally) no accents."""
    for fancy, plain in QUOTES.items():
        text = text.replace(fancy, plain)
    text = unicodedata.normalize("NFKC", text)                    # for example the ligature 'ﬁ' becomes 'fi'
    if strip_accents:
        decomposed = unicodedata.normalize("NFD", text)           # 'é' becomes 'e' + a combining accent
        text = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(text.split())                                 # collapse any run of spaces and newlines


messy = "“It’s a café,”  she said —\nthe ﬁnal word."
print(word_tokenize(messy))
print(word_tokenize(normalise(messy)))
print(word_tokenize(normalise(messy, strip_accents=True)))
```

```text
['“', 'It', '’', 's', 'a', 'café', ',', '”', 'she', 'said', '—', 'the', 'ﬁnal', 'word', '.']
['``', 'It', "'s", 'a', 'café', ',', "''", 'she', 'said', '-', 'the', 'final', 'word', '.']
['``', 'It', "'s", 'a', 'cafe', ',', "''", 'she', 'said', '-', 'the', 'final', 'word', '.']
```

Stripping accents is **optional**: it helps when the same word is typed with and without accents, and it harms in languages where the accent changes the word. Decide per project.

### 3.4 One cleaning function

All the choices in one place, so training and prediction always clean **the same way** (trap 9.8):

```python run
STOP = set(english) - KEEP


def clean(text, stop_words=STOP):
    """Text -> list of lowercase word tokens without punctuation, numbers and stop words."""
    tokens = word_tokenize(normalise(text))
    tokens = ["not" if t.lower() == "n't" else t for t in tokens]        # keep the negation of "weren't", "didn't", ...
    return [t.lower() for t in tokens if t.isalpha() and t.lower() not in stop_words]


print(clean("The cats weren't happy: 3 dogs barked, and it’s 10 p.m.!"))
print(clean(""), clean("!!! ... 123"))
```

```text
['cats', 'not', 'happy', 'dogs', 'barked']
[] []
```

Three details. `weren't` became `not` (the tokeniser splits it into `were` and `n't`, and `n't` is not alphabetic, so without the one line that renames it **the negation would silently vanish**). An **empty** text gives an empty list, not an error, and so does a text with only symbols: code after `clean` must be ready for empty results.

## 4. Stemming and lemmatising: one word, many forms

English changes words for tense, number and comparison: *run, runs, running, ran*; *car, cars*; *good, better, best*. For counting and searching you often want these to count as **one** word. There are two approaches.

- A **stemmer** chops endings with rules. It is fast and needs no dictionary, and its output is a **stem** that need not be a real word (`studies` becomes `studi`).
- A **lemmatiser** looks the word up in a dictionary (WordNet) and returns the **lemma**, the dictionary form (`studies` becomes `study`, `better` becomes `good`). It is slower and **needs to know the part of speech**.

### 4.1 Stemmers

```python run
from nltk.stem import LancasterStemmer, PorterStemmer, SnowballStemmer

porter, snowball, lancaster = PorterStemmer(), SnowballStemmer("english"), LancasterStemmer()
words = ["running", "runs", "ran", "flies", "studies", "happily", "university", "universe",
         "better", "caring", "cars", "generously", "argument", "arguing"]

print(f"{'word':<12}{'Porter':<10}{'Snowball':<10}{'Lancaster':<10}")
for word in words:
    print(f"{word:<12}{porter.stem(word):<10}{snowball.stem(word):<10}{lancaster.stem(word):<10}")
```

```text
word        Porter    Snowball  Lancaster 
running     run       run       run       
runs        run       run       run       
ran         ran       ran       ran       
flies       fli       fli       fli       
studies     studi     studi     study     
happily     happili   happili   happy     
university  univers   univers   univers   
universe    univers   univers   univers   
better      better    better    bet       
caring      care      care      car       
cars        car       car       car       
generously  gener     generous  gen       
argument    argument  argument  argu      
arguing     argu      argu      argu      
```

What to see in the table:

- All three turn `running` and `runs` into `run`, which is the goal. None of them knows that `ran` is a form of `run`: **rules cannot handle irregular words**.
- The stems are often **not words**: `flies` becomes `fli`, `studies` becomes `studi`, `happily` becomes `happili`. That is fine for counting and matching, and bad for showing to a human.
- **Over-stemming:** `university` and `universe` both become `univers`, although they mean different things. **Lancaster** is the most aggressive: `caring` becomes `car`, `generously` becomes `gen`. **Under-stemming:** `better` stays `better`.
- `Snowball` (also called Porter2) is an improved Porter; it is the usual **default choice**. Snowball also exists for other languages (`SnowballStemmer("french")`).

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw two columns of words, 'STEMMER (chops endings)' and 'LEMMATISER (looks up a dictionary)'. Feed the same eight words into both: running, runs, ran, flies, studies, better, university, universe. Stemmer column: run, run, ran, fli, studi, better, univers, univers, with the last two joined by a red bracket 'over-stemming: two different words merged' and 'fli', 'studi' circled 'not real words'. Lemmatiser column: run, run, run (only if told it is a verb), fly, study, good (only if told it is an adjective), university, universe, with a small 'part of speech?' tag on each arrow. Underneath, a caption: 'fast and rough' versus 'slower and readable'."

### 4.2 The lemmatiser and why it asks for a part of speech

```python run
from nltk.stem import WordNetLemmatizer

lemmatiser = WordNetLemmatizer()
print(f"{'word':<10}{'as noun (n)':<14}{'as verb (v)':<14}{'as adjective (a)':<18}{'as adverb (r)':<14}")
for word in ("running", "better", "studies", "was", "mice", "feet"):
    print(f"{word:<10}{lemmatiser.lemmatize(word, 'n'):<14}{lemmatiser.lemmatize(word, 'v'):<14}"
          f"{lemmatiser.lemmatize(word, 'a'):<18}{lemmatiser.lemmatize(word, 'r'):<14}")

print()
print("default (no pos given):", lemmatiser.lemmatize("running"), "<- treated as a noun, so left alone")
```

```text
word      as noun (n)   as verb (v)   as adjective (a)  as adverb (r) 
running   running       run           running           running       
better    better        better        good              well          
studies   study         study         studies           studies       
was       wa            be            was               was           
mice      mouse         mice          mice              mice          
feet      foot          feet          feet              feet          

default (no pos given): running <- treated as a noun, so left alone
```

The same word has different lemmas depending on its **part of speech**: `running` as a verb is `run`, as a noun it is already a noun; `better` as an adjective is `good`, as an adverb `well`; `was` as a verb is `be`; `mice` and `feet` become `mouse` and `foot` (irregular plurals a stemmer cannot do). A **wrong** part of speech gives a wrong answer, not just no change: `was` taken as a noun becomes the non-word `wa`. **If you give no part of speech, the lemmatiser assumes a noun**, which is why plain `lemmatize("running")` does nothing (trap 9.3).

### 4.3 Getting the part of speech: `pos_tag`

`nltk.pos_tag` labels each token with a **Penn Treebank tag**: `NN` noun, `VB...` verbs, `JJ...` adjectives, `RB...` adverbs. A tiny function translates the first letter of the tag into the letter the lemmatiser wants:

```python run
sentence = "The quick foxes were running better than the dogs"
tagged = pos_tag(word_tokenize(sentence))
print(tagged)

TAG_TO_WORDNET = {"J": "a", "V": "v", "N": "n", "R": "r"}      # adjective, verb, noun, adverb


def lemmas(text):
    """Text -> list of lowercase lemmas, using the part of speech of each word."""
    return [lemmatiser.lemmatize(word.lower(), TAG_TO_WORDNET.get(tag[0], "n"))
            for word, tag in pos_tag(word_tokenize(text))]


print(lemmas(sentence))
print("snowball:", [snowball.stem(w) for w in word_tokenize(sentence.lower())])
```

```text
[('The', 'DT'), ('quick', 'JJ'), ('foxes', 'NNS'), ('were', 'VBD'), ('running', 'VBG'), ('better', 'JJR'), ('than', 'IN'), ('the', 'DT'), ('dogs', 'NNS')]
['the', 'quick', 'fox', 'be', 'run', 'good', 'than', 'the', 'dog']
snowball: ['the', 'quick', 'fox', 'were', 'run', 'better', 'than', 'the', 'dog']
```

The tagger called `better` a comparative adjective (`JJR`), so the lemmatiser turned `foxes` into `fox`, `were` into `be`, `running` into `run`, `better` into `good`, and `dogs` into `dog`. The stemmer line next to it shows the difference in kind: shorter, less readable, but no tagger and no dictionary needed.

### 4.4 Stemming or lemmatising? Measure it

The sizes of a vocabulary show what normalising buys you. Here is the small corpus that sections 4 and 5 use: three short texts on three topics.

```python run
CORPUS = {
    "space": "The rocket launched at dawn and the satellite reached orbit within minutes. Engineers at the "
             "space agency cheered as the satellites began sending pictures of the Earth. The agency plans "
             "another launch next month, and astronauts are training for a mission to the Moon.",
    "cooking": "She chopped the onions and garlic, then added tomatoes to the hot pan. The sauce simmered for "
               "twenty minutes while the pasta was boiling. A pinch of salt and fresh basil made the sauce "
               "taste wonderful, and everyone asked for more pasta.",
    "football": "The striker scored twice in the second half and the crowd cheered loudly. The coach praised "
                "the defence, who had stopped every attack. The team plays again next week, and the striker "
                "hopes to score another goal.",
}

all_tokens = [w for text in CORPUS.values() for w in clean(text)]
print("tokens after cleaning      :", len(all_tokens))
print("distinct words             :", len(set(all_tokens)))
print("distinct stems (Snowball)  :", len({snowball.stem(w) for w in all_tokens}))
print("distinct lemmas (as nouns) :", len({lemmatiser.lemmatize(w) for w in all_tokens}))
print("distinct lemmas (with POS) :", len({l for text in CORPUS.values() for l in lemmas(" ".join(clean(text)))}))
print("changed by the stemmer (first 6):", sorted({w for w in all_tokens if w != snowball.stem(w)})[:6], "...")
```

```text
tokens after cleaning      : 74
distinct words             : 66
distinct stems (Snowball)  : 63
distinct lemmas (as nouns) : 65
distinct lemmas (with POS) : 63
changed by the stemmer (first 6): ['added', 'agency', 'another', 'asked', 'astronauts', 'boiling'] ...
```

Both methods shrink the vocabulary a little (here from 66 distinct words to 63 or 65), so that each remaining word has more evidence behind it. On three short texts the effect is small; on thousands of documents it is large. The stemmer often shrinks the vocabulary most, and sometimes too much. Which one to use:

| Situation | Choice |
|---|---|
| search, "does this document mention the topic?", quick counting | **stemmer**: fast, needs no data |
| output a human reads (keywords, summaries) | **lemmatiser**: real words |
| text classification | **try both and measure** on held-out data (section 7); often the difference is small |
| tiny data sets | lemmatise or stem: fewer, stronger features |

## 5. Counting: frequencies, n-grams, collocations, TF-IDF

### 5.1 `FreqDist`: how often does each word occur?

`FreqDist` is a dictionary of counts with extras (a cousin of `collections.Counter`, which core.17 teaches).

```python run
tokens = [w for text in CORPUS.values() for w in clean(text)]
fdist = FreqDist(tokens)

print("most common :", fdist.most_common(5))
print("count of 'sauce':", fdist["sauce"], "| of an unseen word:", fdist["zebra"])
print("N (all tokens):", fdist.N(), "| B (distinct words):", fdist.B())
print("frequency of 'sauce' as a share:", round(fdist.freq("sauce"), 3))
print("words seen only once (hapaxes):", len(fdist.hapaxes()), "of", fdist.B())
fdist.tabulate(5)
```

```text
most common : [('minutes', 2), ('agency', 2), ('cheered', 2), ('another', 2), ('next', 2)]
count of 'sauce': 2 | of an unseen word: 0
N (all tokens): 74 | B (distinct words): 66
frequency of 'sauce' as a share: 0.027
words seen only once (hapaxes): 58 of 66
minutes  agency cheered another    next 
      2       2       2       2       2 
```

Two things that matter: asking for an **unseen** word gives `0` (no `KeyError`), and in real texts roughly **half of the distinct words occur only once** (the *hapaxes*; in this tiny corpus it is 58 of 66): most of the vocabulary is rare, which is why a classifier built on words needs a lot of text or a good normaliser.

`ConditionalFreqDist` counts **per condition**, for example per topic. It shows which words belong to which topic, which is the whole idea behind the classifier of section 7:

```python run
from nltk import ConditionalFreqDist

by_topic = ConditionalFreqDist((topic, word) for topic, text in CORPUS.items() for word in clean(text))
for topic in by_topic.conditions():
    print(f"{topic:<9}", by_topic[topic].most_common(4))
by_topic.tabulate(conditions=["space", "cooking", "football"], samples=["sauce", "striker", "agency", "pasta"])
```

```text
space     [('agency', 2), ('rocket', 1), ('launched', 1), ('dawn', 1)]
cooking   [('sauce', 2), ('pasta', 2), ('chopped', 1), ('onions', 1)]
football  [('striker', 2), ('scored', 1), ('twice', 1), ('second', 1)]
           sauce striker  agency   pasta 
   space       0       0       2       0 
 cooking       2       0       0       2 
football       0       2       0       0 
```

### 5.2 n-grams: words in sequence

An **n-gram** is `n` consecutive tokens: a **bigram** has 2, a **trigram** 3. They keep a little of the word order that a bag of words throws away ("not good" is a bigram that means something single words do not).

```python run
from nltk.util import everygrams, skipgrams

words = ["the", "cat", "sat", "down"]
print("bigrams   :", list(bigrams(words)))
print("trigrams  :", list(ngrams(words, 3)))
print("padded    :", list(ngrams(words[:2], 2, pad_left=True, pad_right=True, left_pad_symbol="<s>", right_pad_symbol="</s>")))
print("everygrams:", list(everygrams(words[:3], max_len=2)))
print("skipgrams :", list(skipgrams(words, 2, 1)))
```

```text
bigrams   : [('the', 'cat'), ('cat', 'sat'), ('sat', 'down')]
trigrams  : [('the', 'cat', 'sat'), ('cat', 'sat', 'down')]
padded    : [('<s>', 'the'), ('the', 'cat'), ('cat', '</s>')]
everygrams: [('the',), ('the', 'cat'), ('cat',), ('cat', 'sat'), ('sat',)]
skipgrams : [('the', 'cat'), ('the', 'sat'), ('cat', 'sat'), ('cat', 'down'), ('sat', 'down')]
```

`ngrams` and `bigrams` return **generators** (wrap in `list` to see them; they can be used once). Padding with start and end symbols lets a model learn which words begin and end sentences; `skipgrams` allow gaps ("cat down" with one word skipped).

### 5.3 Collocations: words that belong together

A **collocation** is a pair (or triple) of words that occur together **more often than chance**: *machine learning*, *New York*, *strong tea*. The most frequent bigrams are useless for this (they are `of the`, `in the`); you need an **association score** such as **PMI** (pointwise mutual information: how much more often the pair occurs than the words' separate frequencies predict) or the **likelihood ratio**. A text with a lot of repetition makes the point:

```python run
from nltk.collocations import BigramAssocMeasures, BigramCollocationFinder

ML_TEXT = """
Machine learning is the study of programs that improve with experience. A machine learning model learns
from training data and is judged on a test set that it has never seen. The training data must be large
and clean, because a model trained on poor training data learns poor rules. Deep learning uses a neural
network with many layers, and every neural network needs a lot of training data. The test set is kept
apart so that the score on the test set is honest. Machine learning is used for spam filters, for
recommendations and for translation. A neural network can learn features by itself, while older machine
learning methods needed hand-made features. After training, the model is checked on the test set.
"""
ml_tokens = [w for w in word_tokenize(ML_TEXT.lower()) if w.isalpha()]
finder = BigramCollocationFinder.from_words(ml_tokens)

print("raw frequency:", [" ".join(pair) for pair in finder.nbest(BigramAssocMeasures.raw_freq, 5)])
print("PMI, no filter:", [" ".join(pair) for pair in finder.nbest(BigramAssocMeasures.pmi, 5)])

finder.apply_freq_filter(3)                                         # ignore pairs seen fewer than 3 times
print("PMI, freq >= 3:", [" ".join(pair) for pair in finder.nbest(BigramAssocMeasures.pmi, 5)])
print("likelihood    :", [" ".join(pair) for pair in finder.nbest(BigramAssocMeasures.likelihood_ratio, 5)])
```

```text
raw frequency: ['machine learning', 'test set', 'training data', 'neural network', 'the test']
PMI, no filter: ['apart so', 'be large', 'by itself', 'can learn', 'clean because']
PMI, freq >= 3: ['neural network', 'test set', 'machine learning', 'training data', 'the test']
likelihood    : ['test set', 'machine learning', 'training data', 'neural network', 'the test']
```

Read the lines in order. **Raw frequency** already finds the real collocations in this very repetitive text, but it lets a dull pair such as `the test` into the top five; in ordinary text the most frequent pairs are `of the` and `in the`. **PMI without a filter** puts pairs that occurred **once** at the top (any two rare words that happen to touch have a huge PMI): nonsense again, and the classic trap (9.6). With `apply_freq_filter(3)` only pairs seen **at least three times** are scored, and now the real collocations rise: *machine learning*, *training data*, *neural network*, *test set*. The likelihood ratio is less sensitive to rare pairs. A text that is **too small** gives no reliable collocations at all.

(For filtering by word type, for example "no stop words in the pair", use `finder.apply_word_filter(lambda w: w in stop)`.)

### 5.4 `nltk.Text`: look at words in context

`nltk.Text` wraps a token list and gives quick tools for exploring a text. `concordance` shows **every occurrence of a word with its surroundings**:

```python run
from nltk import Text

ml = Text(word_tokenize(ML_TEXT))
ml.concordance("network", width=70, lines=3)
print("count of 'model':", ml.count("model"))
print("vocabulary size :", len(set(ml)))
```

```text
Displaying 3 of 3 matches:
 . Deep learning uses a neural network with many layers , and every n
many layers , and every neural network needs a lot of training data .
and for translation . A neural network can learn features by itself ,
count of 'model': 3
vocabulary size : 71
```

Concordance lines are how linguists check **how a word is really used** before they trust a rule. `ml.similar("model")` lists words used in similar contexts, `ml.common_contexts(["model", "network"])` the contexts two words share; both need a bigger text than this one to say anything useful.

### 5.5 TF-IDF: which words characterise *this* text?

The most frequent words of a text are rarely its most **characteristic** words. **TF-IDF** (term frequency times inverse document frequency) scores a word high when it is **frequent in this document** and **rare across the other documents**. A word that appears in **every** document scores **zero**:

```python run
from nltk.text import TextCollection

docs = {name: word_tokenize(text.lower()) for name, text in CORPUS.items()}
collection = TextCollection(list(docs.values()))

space = docs["space"]
for word in ("the", "and", "satellite", "agency", "sauce"):
    print(f"{word:<10} tf={collection.tf(word, space):.3f}  idf={collection.idf(word):.3f}  tf-idf={collection.tf_idf(word, space):.3f}")
```

```text
the        tf=0.146  idf=0.000  tf-idf=0.000
and        tf=0.042  idf=0.000  tf-idf=0.000
satellite  tf=0.021  idf=1.099  tf-idf=0.023
agency     tf=0.042  idf=1.099  tf-idf=0.046
sauce      tf=0.000  idf=1.099  tf-idf=0.000
```

`the` and `and` appear in all three texts, so their `idf` is `0` and so is their score, however often they occur. `satellite` and `agency` occur only in the space text: positive idf, high score. `sauce` does not occur in the space text, so its tf is `0` and its score `0`. (This is NLTK's definition: `idf = log(documents / documents containing the word)`; other libraries add smoothing, so numbers differ between tools.) Project 11.1 uses TF-IDF to find the topic words of a folder of articles.

### 5.6 Closeness of strings: edit distance

The **edit distance** (Levenshtein distance) is the smallest number of single-character **insertions, deletions and substitutions** that turn one word into another. It powers spelling suggestions and fuzzy matching:

```python run
from nltk.metrics import edit_distance, jaccard_distance

print("kitten -> sitting      :", edit_distance("kitten", "sitting"))
print("receive -> recieve     :", edit_distance("receive", "recieve"), "(swapped letters: two edits)")
print("same, transpositions   :", edit_distance("receive", "recieve", transpositions=True), "(a swap counts as one edit)")
print("color -> colour        :", edit_distance("color", "colour"))
print("Jaccard distance of 'night' and 'nacht' (as letter sets):", round(jaccard_distance(set("night"), set("nacht")), 3))
```

```text
kitten -> sitting      : 3
receive -> recieve     : 2 (swapped letters: two edits)
same, transpositions   : 1 (a swap counts as one edit)
color -> colour        : 1
Jaccard distance of 'night' and 'nacht' (as letter sets): 0.571
```

`jaccard_distance(a, b)` works on **sets**: `1 - |a ∩ b| / |a ∪ b|`, so `0` is identical and `1` shares nothing. Project 11.3 builds a "did you mean" suggester with edit distance.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw a grid (dynamic-programming table) for the edit distance between 'kitten' (down the left) and 'sitting' (across the top), 7 columns by 8 rows, filled with the Levenshtein numbers, with the cheapest path from the top-left to the bottom-right highlighted and each step labelled 'substitute k->s', 'keep i', 'keep t', 'keep t', 'substitute e->i', 'keep n', 'insert g'. Show the final number 3 in the bottom-right corner in a circle."

## 6. From words to features: the bag of words

A classifier cannot read text; it needs **features**: named measurements of the text. The simplest and most widely used featurisation is the **bag of words**: forget the order, forget grammar, keep only **which words occur** (or how often). It sounds too crude to work, and for topics, spam and simple sentiment it works surprisingly well.

### 6.1 Three flavours of a bag of words

```python run
doc = clean("The striker scored twice and the striker cheered")        # ['striker', 'scored', 'twice', 'striker', 'cheered']

counts = Counter(doc)
print("counts  :", dict(counts))
print("presence:", {word: True for word in doc})
print("fixed vocabulary:", {f"contains({word})": word in set(doc) for word in ["striker", "sauce", "twice"]})
```

```text
counts  : {'striker': 2, 'scored': 1, 'twice': 1, 'cheered': 1}
presence: {'striker': True, 'scored': True, 'twice': True, 'cheered': True}
fixed vocabulary: {'contains(striker)': True, 'contains(sauce)': False, 'contains(twice)': True}
```

- **Counts**: how often each word occurs. Useful for long texts.
- **Presence**: `{word: True}`, only that the word occurs. NLTK's classifiers take **dictionaries** of feature names to values, and presence features are the usual start for short texts.
- **A fixed vocabulary**: one feature for each of a chosen list of words, `True` or `False`. Every text has the **same set of features**, which is how most other libraries work.

### 6.2 A small data set to practise on

To show classification with **numbers that repeat**, we generate a small data set of **product reviews** with seeded random code. It is **synthetic**: each review is a few filler words about a product plus one to three sentiment words, with some honest **noise** built in (15% of the sentiment words are from the wrong class, and 20% of the reviews contain a negation such as "not great" that flips the meaning). Real data is messier; the lessons are the same.

```python run
POSITIVE = ["great", "excellent", "love", "wonderful", "amazing", "perfect", "fantastic", "superb"]
NEGATIVE = ["terrible", "awful", "hate", "broken", "disappointing", "useless", "poor", "worst"]
FILLER = ["product", "delivery", "price", "box", "arrived", "quality", "service", "battery", "screen",
          "size", "color", "design", "package", "seller", "order", "item"]


def make_reviews(count, seed, noise=0.15):
    """A list of (text, label) with label 'pos' or 'neg'. The same seed always gives the same reviews."""
    rnd = random.Random(seed)
    reviews = []
    for _ in range(count):
        label = "pos" if rnd.random() < 0.5 else "neg"
        mine, other = (POSITIVE, NEGATIVE) if label == "pos" else (NEGATIVE, POSITIVE)
        words = [rnd.choice(FILLER) for _ in range(rnd.randint(5, 8))]
        for _ in range(rnd.randint(1, 3)):
            words.append(rnd.choice(other if rnd.random() < noise else mine))
        if rnd.random() < 0.2:                                     # a negation: "not <word of the opposite class>"
            words += ["not", rnd.choice(POSITIVE if label == "neg" else NEGATIVE)]
        rnd.shuffle(words)
        reviews.append((" ".join(words), label))
    return reviews


reviews = make_reviews(400, seed=5)
print(Counter(label for _, label in reviews))
for text, label in reviews[:3]:
    print(f"{label}: {text}")
```

```text
Counter({'pos': 207, 'neg': 193})
neg: not broken box delivery poor product order wonderful battery quality design
pos: wonderful size service wonderful service quality quality
neg: color color price product size worst hate price size
```

Look at the first review: it contains `not broken`, `poor` and `wonderful`, and is labelled `neg`. A human would hesitate; the generator's noise and negation rules act independently, and a real data set has the same kind of puzzling cases. A classifier will **never reach 100%** here, and that is the point: a perfect score on such data would be a **warning sign**, not a success.

### 6.3 Features from a vocabulary chosen on the training data

One rule to learn now, because it prevents the biggest mistake of section 7: **everything that is learnt from the data, including which words go into the vocabulary, must be learnt from the training part only.**

```python run
def build_vocabulary(texts, size=40):
    """The `size` most frequent words of these texts."""
    counts = Counter(word for text in texts for word in text.split())
    return [word for word, _ in counts.most_common(size)]


def featurise(text, vocabulary):
    """A dictionary of presence features for the words that are in the vocabulary."""
    present = set(text.split())
    return {f"has({word})": True for word in vocabulary if word in present}


demo_vocabulary = build_vocabulary([text for text, _ in reviews[:300]], size=10)
print("10 most frequent words of the first 300 reviews:", demo_vocabulary)
print(featurise("great box arrived not terrible", demo_vocabulary))
```

```text
10 most frequent words of the first 300 reviews: ['delivery', 'box', 'design', 'service', 'size', 'seller', 'product', 'package', 'item', 'price']
{'has(box)': True}
```

The most frequent words are the **filler** words (`delivery`, `box`, `price`, ...), which say nothing about sentiment, and the features of `great box arrived not terrible` are **only `has(box)`**: every sentiment word was thrown away by the frequency cut-off. A vocabulary of the most frequent words keeps noise and loses clues, so a size that is too small is harmful. In section 7 we simply use **every word of the training texts**.

## 7. Classifying text, and testing it honestly

A **classifier** is a function that takes the features of a text and returns a **label** (`pos` or `neg`, `spam` or `ham`, `sports` or `cooking`). It is built by showing it many examples with the right answers (**training**) and then asking it about **examples it has never seen** to find out how good it really is (**testing**). The second half is where most beginners go wrong, so this section treats it as seriously as the first.

### 7.1 Splitting the data: train and test

The data are split **once**, at random, into two parts: the **training set** (the classifier learns from it) and the **test set** (kept locked away, used only to measure). The random shuffle uses a **seed**, so that anyone gets the same split.

```python run
def words_features(text):
    """Presence features for every word of a text."""
    return {f"has({word})": True for word in set(text.split())}


def split(data, test_share=0.25, seed=1):
    """Shuffle (with a seed) and cut into (train, test)."""
    shuffled = list(data)
    random.Random(seed).shuffle(shuffled)
    cut = round(len(shuffled) * (1 - test_share))
    return shuffled[:cut], shuffled[cut:]


train_reviews, test_reviews = split(reviews)
train = [(words_features(text), label) for text, label in train_reviews]
test = [(words_features(text), label) for text, label in test_reviews]
print("training examples:", len(train), Counter(label for _, label in train))
print("test examples    :", len(test), Counter(label for _, label in test))
```

```text
training examples: 300 Counter({'pos': 157, 'neg': 143})
test examples    : 100 Counter({'neg': 50, 'pos': 50})
```

Both parts have both classes in a similar mix. (With a very unbalanced data set, split each class separately, called **stratified** splitting.)

### 7.2 Training and using a naive Bayes classifier

`NaiveBayesClassifier` is the classic text classifier. The idea in plain words: from the training data it learns, **for each word, how much more often it occurs in one class than in the other**. To classify a new text it **multiplies** these evidence ratios for the words that are present, starting from how common each class is. It is called **naive** because it treats words as independent clues, which they are not (`not` and `good` belong together), and yet it works well in practice.

```python run
from nltk import NaiveBayesClassifier
from nltk.classify import accuracy

classifier = NaiveBayesClassifier.train(train)
print("accuracy on the TRAINING data:", round(accuracy(classifier, train), 3))
print("accuracy on the TEST data    :", round(accuracy(classifier, test), 3))
print("labels:", classifier.labels())
print()
classifier.show_most_informative_features(6)
```

```text
accuracy on the TRAINING data: 0.883
accuracy on the TEST data    : 0.79
labels: ['neg', 'pos']

Most Informative Features
          has(fantastic) = True              pos : neg    =      7.2 : 1.0
            has(useless) = True              neg : pos    =      6.2 : 1.0
               has(poor) = True              neg : pos    =      4.9 : 1.0
              has(worst) = True              neg : pos    =      4.5 : 1.0
               has(hate) = True              neg : pos    =      4.3 : 1.0
             has(superb) = True              pos : neg    =      4.2 : 1.0
```

The training accuracy is higher than the test accuracy, which is normal: **the classifier has seen the training texts**. Only the **test accuracy** tells you how it will do on new texts, and it is the only number you report. The "most informative features" are the words with the largest evidence ratio, for example `useless = True  neg : pos = ... : 1.0` means "if a review contains `useless`, it is that many times more likely to be negative than positive". Reading this list is the best sanity check you have: it should show words that **make sense** (if it shows filler words such as `box`, something is wrong).

Using the trained classifier on a new text, with probabilities:

```python run
for text in ("great quality fantastic delivery", "useless box broken screen", "great but not great at all"):
    probabilities = classifier.prob_classify(words_features(text))
    label = probabilities.max()
    print(f"{text!r:42} -> {label} (p={probabilities.prob(label):.2f})")
```

```text
'great quality fantastic delivery'         -> pos (p=0.96)
'useless box broken screen'                -> neg (p=0.94)
'great but not great at all'               -> pos (p=0.74)
```

The probability is the classifier's own confidence, and a classifier can be **confidently wrong**. For the third text (a sentence that contradicts itself) a human would hesitate, and the classifier says whatever the words add up to.

### 7.3 Judging the result: baseline, confusion matrix, precision and recall

A single number is not a judgement. Four things to look at, always:

1. **The baseline.** How well does the dumbest possible classifier do (always say the most common class)? Your classifier is only interesting if it beats this.
2. **The confusion matrix**: how many texts of each true class were put in each predicted class.
3. **Precision and recall per class.** *Precision*: of the texts we called `neg`, how many really were? *Recall*: of the texts that really were `neg`, how many did we find? The *F1 score* is their harmonic mean.
4. **The mistakes themselves.** Read some.

```python run
from nltk import ConfusionMatrix


def evaluate(classifier, test_set):
    gold = [label for _, label in test_set]
    predicted = [classifier.classify(features) for features, _ in test_set]
    baseline_label, baseline_count = Counter(gold).most_common(1)[0]
    report = {"accuracy": sum(g == p for g, p in zip(gold, predicted)) / len(gold),
              "baseline": baseline_count / len(gold), "per_class": {}}
    for label in sorted(set(gold)):
        true_positive = sum(g == label and p == label for g, p in zip(gold, predicted))
        precision = true_positive / max(1, sum(p == label for p in predicted))
        recall = true_positive / max(1, sum(g == label for g in gold))
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        report["per_class"][label] = (precision, recall, f1)
    return report, ConfusionMatrix(gold, predicted)


report, matrix = evaluate(classifier, test)
print(f"accuracy {report['accuracy']:.3f}  vs baseline (always the commoner class) {report['baseline']:.3f}")
for label, (precision, recall, f1) in report["per_class"].items():
    print(f"  {label}: precision {precision:.2f}  recall {recall:.2f}  F1 {f1:.2f}")
print(matrix)
```

```text
accuracy 0.790  vs baseline (always the commoner class) 0.500
  neg: precision 0.77  recall 0.82  F1 0.80
  pos: precision 0.81  recall 0.76  F1 0.78
    |  n  p |
    |  e  o |
    |  g  s |
----+-------+
neg |<41> 9 |
pos | 12<38>|
----+-------+
(row = reference; col = test)
```

How to read the confusion matrix: **rows are the true class, columns the predicted class**, and the **diagonal** (in `<angle brackets>`) holds the correct answers; every number off the diagonal is a specific kind of mistake (a `neg` review called `pos`, and the other way round). Now read some mistakes:

```python run
wrong = [(text, label, classifier.classify(words_features(text)))
         for text, label in test_reviews if classifier.classify(words_features(text)) != label]
print(len(wrong), "mistakes out of", len(test_reviews), "- the first four:")
for text, true_label, guess in wrong[:4]:
    print(f"  true {true_label}, guessed {guess}: {text}")
```

```text
21 mistakes out of 100 - the first four:
  true pos, guessed neg: package fantastic awful service service item worst arrived design
  true pos, guessed neg: box quality not price box superb poor awful service great design
  true neg, guessed pos: perfect screen package battery color battery delivery package
  true pos, guessed neg: seller superb service quality terrible not quality great product hate battery
```

Reading the errors explains the score: the mistakes are texts with a **negation** (`not` plus a word of the other class) or with a **wrong-class word** from the built-in noise. A bag of words **cannot** see that `not` flips the next word; section 7.6 tries to fix it with bigram features.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw a 2x2 confusion matrix with rows 'true: neg', 'true: pos' and columns 'predicted: neg', 'predicted: pos'. Fill the cells with 41, 9, 12, 38, colour the diagonal green and the off-diagonal red, and label them 'correct negatives', 'false alarms (neg called pos)', 'misses (pos called neg)', 'correct positives'. Beside it, show how precision for pos = 38 / (38 + 9) and recall for pos = 38 / (38 + 12) are read from one column and one row, with the column and the row highlighted."

### 7.4 Test data must never leak into training

**Data leakage** means that information from the test set (**including its labels**) influences the training in any way. Then the test score no longer measures what the classifier does on new data; it is **too good to be true**. The leak is rarely a bold copy of the test set; it is usually a **subtle step done on all the data before the split**: choosing the best words, scaling numbers, fitting a vocabulary, removing "rare" words.

Here is a demonstration that you should run, and then remember. We make a data set that contains **no information at all**: 120 "documents" of 25 random words from a 400-word vocabulary, with **random labels** `a` or `b`. **No classifier can do better than chance (about 50%) on it.** Now we build two pipelines, both with the same classifier and the same split. In the first we **choose the 50 words most associated with the labels using all 120 documents, then split**. In the second we choose the words **from the training documents only**.

```python run
noise_rnd = random.Random(1)
NOISE_WORDS = [f"w{i}" for i in range(400)]
noise_docs = [([noise_rnd.choice(NOISE_WORDS) for _ in range(25)], noise_rnd.choice(["a", "b"])) for _ in range(120)]


def select_words(docs, how_many):
    """The words whose document counts differ most between the two classes."""
    in_a, in_b = Counter(), Counter()
    for words, label in docs:
        (in_a if label == "a" else in_b).update(set(words))
    score = {word: abs(in_a[word] - in_b[word]) for word in set(in_a) | set(in_b)}
    return {word for word, _ in sorted(score.items(), key=lambda item: (-item[1], item[0]))[:how_many]}


def as_featuresets(docs, keep):
    return [({f"has({w})": True for w in set(words) if w in keep}, label) for words, label in docs]


noise_train, noise_test = noise_docs[:80], noise_docs[80:]
print(f"test set: {len(noise_test)} documents; always guessing the commoner class scores "
      f"{Counter(l for _, l in noise_test).most_common(1)[0][1] / len(noise_test):.3f}")
print(f"{'words kept':>10}  {'LEAKY: chosen on all data':>26}  {'HONEST: chosen on train only':>29}")
for how_many in (20, 50):
    leaky_keep = select_words(noise_docs, how_many)                    # sees the test documents and their labels!
    leaky = NaiveBayesClassifier.train(as_featuresets(noise_train, leaky_keep))
    honest_keep = select_words(noise_train, how_many)
    honest = NaiveBayesClassifier.train(as_featuresets(noise_train, honest_keep))
    print(f"{how_many:>10}  {accuracy(leaky, as_featuresets(noise_test, leaky_keep)):>26.3f}  "
          f"{accuracy(honest, as_featuresets(noise_test, honest_keep)):>29.3f}")
```

```text
test set: 40 documents; always guessing the commoner class scores 0.575
words kept   LEAKY: chosen on all data   HONEST: chosen on train only
        20                       0.650                          0.550
        50                       0.800                          0.525
```

The leaky pipeline scores **well above chance on data that contains nothing to learn**; the honest pipeline stays around chance (about 0.52 to 0.55, no better than the 0.575 of always guessing the commoner class), as it must. The leaky one "found" patterns because the word choice **looked at the test labels**: some random words happen to be more frequent in the test documents of class `a`, those words were kept, and then the classifier was rewarded for them on exactly those documents. A scientist who reports the leaky number reports **a discovery that does not exist**.

The rules that follow:

- **Split first.** Then every learned step (vocabulary, word selection, scaling, stop-word lists built from data, the classifier) is built **from the training part only** and then **applied** to the test part.
- **The test set is touched once**, at the very end, to report. If you try ten ideas and keep the one with the best test score, the test score of the winner is **optimistic** (you tuned on it). For tuning, split off a third part, the **validation set**, or use cross-validation (next section).
- **Check for duplicates** across train and test (the same text twice, a quote and its reply).

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams. The chapter works without it.)*
> "Draw two pipelines side by side as flow charts on a pile of 120 documents. LEFT, red banner 'LEAKY': pile -> 'choose the 50 best words (looks at ALL labels)' -> split into train/test -> train -> test, with a red arrow from the test pile back up into the word-choosing box and the result '0.80 on random labels?!'. RIGHT, green banner 'HONEST': pile -> split into train (80) and test (40, locked in a box) -> 'choose the 50 best words (train only)' -> train -> unlock the test box once -> result '0.53, as chance'. Mark with a padlock icon where the test set is locked in the honest pipeline."

### 7.5 One split is a noisy estimate: cross-validation

A test set of 100 reviews gives a score with a lot of luck in it: a different random split gives a different score. **k-fold cross-validation** repeats the experiment `k` times, each time with another part as the test set, so every example is tested exactly once and you also see **how much the score varies**.

```python run
import statistics


def cross_validate(data, make_features, folds=5, seed=1):
    """Accuracy of each fold. `data` is a list of (text, label); features are made per example."""
    shuffled = list(data)
    random.Random(seed).shuffle(shuffled)
    scores = []
    for fold in range(folds):
        test_part = shuffled[fold::folds]                                    # every k-th example
        train_part = [item for i, item in enumerate(shuffled) if i % folds != fold]
        model = NaiveBayesClassifier.train([(make_features(t), l) for t, l in train_part])
        scores.append(accuracy(model, [(make_features(t), l) for t, l in test_part]))
    return scores


scores = cross_validate(reviews, words_features)
print("score of each of 5 folds:", [round(s, 3) for s in scores])
print(f"mean {statistics.mean(scores):.3f}, standard deviation {statistics.stdev(scores):.3f}")

single_splits = [accuracy(NaiveBayesClassifier.train([(words_features(t), l) for t, l in split(reviews, seed=s)[0]]),
                          [(words_features(t), l) for t, l in split(reviews, seed=s)[1]]) for s in range(1, 6)]
print("five different random splits:", [round(s, 3) for s in single_splits])
```

```text
score of each of 5 folds: [0.838, 0.85, 0.8, 0.863, 0.85]
mean 0.840, standard deviation 0.024
five different random splits: [0.79, 0.87, 0.85, 0.87, 0.82]
```

Report the **mean and the spread**, "about 0.84 give or take 0.02", not one lucky number. Differences between two classifiers that are smaller than the spread mean nothing.

### 7.6 Better features: bigrams to catch "not great"

The bag of words cannot see that `not` changes the next word. Add **bigrams** as features, so that `not great` becomes a feature of its own, and **measure** with cross-validation whether it helps:

```python run
def bigram_features(text):
    words = text.split()
    features = {f"has({word})": True for word in set(words)}
    features.update({f"has({a}_{b})": True for a, b in bigrams(words)})
    return features


def not_features(text):
    """Join 'not' with the word after it, into one token 'not_great', and use the words and these tokens."""
    words, merged, skip = text.split(), [], False
    for i, word in enumerate(words):
        if skip:
            skip = False
        elif word == "not" and i + 1 < len(words):
            merged.append("not_" + words[i + 1])
            skip = True
        else:
            merged.append(word)
    return {f"has({w})": True for w in set(merged)}


for name, maker in (("words only", words_features), ("words + bigrams", bigram_features), ("not_ merging", not_features)):
    result = cross_validate(reviews, maker)
    print(f"{name:<16} mean accuracy {statistics.mean(result):.3f}  (spread {statistics.stdev(result):.3f})")
```

```text
words only       mean accuracy 0.840  (spread 0.024)
words + bigrams  mean accuracy 0.792  (spread 0.023)
not_ merging     mean accuracy 0.838  (spread 0.029)
```

Compare the three means **against the spread** of 7.5. Adding all bigrams made the result **worse** (about 0.79 against 0.84): there are many more features, each seen only a few times, so each carries little evidence and the model leans on accidents. Merging `not` with the next word made **no real difference** (0.838 against 0.840, far inside the spread), because only a fifth of these reviews contain a negation and the classifier already handles most of them through the other words. The point of the experiment is the method, not the winner: a feature idea is **a hypothesis**, and cross-validation is how you test it. More features are **not** automatically better.

### 7.7 Where to go next

NLTK's classifiers (`NaiveBayesClassifier`, `DecisionTreeClassifier`, `MaxentClassifier`) are small and good for learning. For serious work, `nltk.classify.SklearnClassifier` wraps any scikit-learn model so that you can keep the dictionary features of this section and use **logistic regression** or **support vector machines**; scikit-learn's own `CountVectorizer` and `TfidfVectorizer` build the features faster (ds.03 and ds.04). The rules of 7.3 to 7.5 (baseline, held-out test, no leakage, spread) apply to every classifier you will ever use.

## 8. Ready-made resources: WordNet and VADER

Not every text task needs training. NLTK includes **knowledge** (WordNet) and **trained tools** (VADER) that you can simply use.

### 8.1 WordNet: a dictionary of meanings

WordNet groups words into **synsets**, sets of synonyms that share one meaning. A word has **one synset per sense**, and synsets are linked: *dog* is a kind of *canine* (`hypernym`), a *car* is called an *automobile*.

```python run
from nltk.corpus import wordnet as wn

senses = wn.synsets("bank")
print("senses of 'bank':", len(senses), "(this version of WordNet)")
for synset in senses[:3]:
    print(f"  {synset.name():<38} {synset.definition()}")

dog, cat = wn.synset("dog.n.01"), wn.synset("cat.n.01")
print("dog is a kind of  :", [s.name() for s in dog.hypernyms()])
print("synonyms of car   :", [lemma.name() for lemma in wn.synset("car.n.01").lemmas()])
print("antonym of good   :", wn.synset("good.a.01").lemmas()[0].antonyms())
print("dog ~ cat similarity:", round(dog.path_similarity(cat), 3), "| dog ~ car:", round(dog.path_similarity(wn.synset("car.n.01")), 3))
```

```text
senses of 'bank': 18 (this version of WordNet)
  bank.n.01                              sloping land (especially the slope beside a body of water)
  depository_financial_institution.n.01  a financial institution that accepts deposits and channels the money into lending activities
  bank.n.03                              a long ridge or pile
dog is a kind of  : ['canine.n.02', 'domestic_animal.n.01']
synonyms of car   : ['car', 'auto', 'automobile', 'machine', 'motorcar']
antonym of good   : [Lemma('bad.a.01.bad')]
dog ~ cat similarity: 0.2 | dog ~ car: 0.077
```

`path_similarity` is a number from 0 to 1 based on the distance between two synsets in the hierarchy: `dog` is close to `cat` (both are animals) and far from `car`. WordNet is how the lemmatiser knows `mice -> mouse`, and a source of synonyms for search ("find texts about *automobiles* when the user typed *car*").

### 8.2 VADER: sentiment without training

**VADER** is a sentiment scorer built from a hand-made dictionary of words with scores, plus rules for **negation** ("not good"), **intensifiers** ("very", capital letters, `!!!`) and smileys. It returns `neg`, `neu`, `pos` shares and a single **compound** score from `-1` (most negative) to `+1` (most positive). A common convention: compound `>= 0.05` positive, `<= -0.05` negative, otherwise neutral.

```python run
from nltk.sentiment import SentimentIntensityAnalyzer

analyser = SentimentIntensityAnalyzer()
for text in ("I love this phone", "I do not love this phone", "This is GREAT!!!", "It is okay",
             "Terrible, awful service :(", "The movie was not good"):
    scores = analyser.polarity_scores(text)
    print(f"{text!r:32} compound {scores['compound']:+.3f}   neg {scores['neg']:.2f} neu {scores['neu']:.2f} pos {scores['pos']:.2f}")
```

```text
'I love this phone'              compound +0.637   neg 0.00 neu 0.32 pos 0.68
'I do not love this phone'       compound -0.522   neg 0.46 neu 0.54 pos 0.00
'This is GREAT!!!'               compound +0.772   neg 0.00 neu 0.26 pos 0.74
'It is okay'                     compound +0.226   neg 0.00 neu 0.51 pos 0.49
'Terrible, awful service :('     compound -0.840   neg 0.90 neu 0.10 pos 0.00
'The movie was not good'         compound -0.341   neg 0.38 neu 0.62 pos 0.00
```

Unlike our bag of words, VADER **understands "not"** (the second line turns negative) and reacts to capitals and exclamation marks. Its limits: it knows only the words in its dictionary (it will not know a new slang word or a product name), it does not understand sarcasm, and it was built for **social-media-style English**. Check it **against your own labelled data**, with the same honesty as any classifier:

```python run
def vader_label(text):
    return "pos" if analyser.polarity_scores(text)["compound"] >= 0 else "neg"


vader_hits = sum(vader_label(text) == label for text, label in test_reviews) / len(test_reviews)
print(f"VADER, no training, on our test reviews : {vader_hits:.3f}")
print(f"naive Bayes trained on 300 reviews       : {report['accuracy']:.3f}")
print(f"baseline (always the commoner class)     : {report['baseline']:.3f}")
```

```text
VADER, no training, on our test reviews : 0.780
naive Bayes trained on 300 reviews       : 0.790
baseline (always the commoner class)     : 0.500
```

VADER, with **no training at all**, comes within a point of the classifier trained on 300 reviews: it already knows words like `terrible` and `great`, and it understands `not`. (Our synthetic reviews are made of exactly such words; on real data, **measure it**, do not assume either way.) The comparison is the lesson: **a ready-made tool is a baseline** to beat before you spend time on training.

### 8.3 Real corpora: a download away

`nltk.corpus` gives access to many ready-made text collections: the *Brown* corpus (a million words of American English by genre), `gutenberg` (classic books), `movie_reviews` (2,000 reviews labelled positive or negative), `reuters` (news by topic), and word lists. They are **data packages**, downloaded like those of section 1.2. This is optional and **not run** here (it needs a download of several megabytes):

```python
import nltk
nltk.download("movie_reviews")                      # once, while online
from nltk.corpus import movie_reviews

documents = [(list(movie_reviews.words(fileid)), category)
             for category in movie_reviews.categories()
             for fileid in movie_reviews.fileids(category)]
print(len(documents), movie_reviews.categories())
```

**Try it.** Apply sections 6 and 7 to these 2,000 reviews: shuffle with a seed, split, build a vocabulary from the **training** reviews only (the 2,000 most frequent words), train naive Bayes, and report the test accuracy, the baseline, the confusion matrix and the cross-validated mean and spread. Then compare with VADER. Write down your numbers; they are **yours**, measured on your machine.

## 9. Common traps

Nine surprises, each with a short demonstration. Most come from the same root: every NLTK step is a **choice** that changes the numbers after it, and the library will not tell you when a choice was wrong for your task.

### 9.1 `LookupError`: the data is not there

```python run
try:
    nltk.data.find("corpora/this_resource_does_not_exist")
except LookupError as error:
    summary = [line.strip() for line in str(error).splitlines() if "not found" in line]
    print(type(error).__name__ + ":", summary[0])
    print("the message goes on to list the folders searched and the exact fix: nltk.download('<name>')")
```

```text
LookupError: Resource 'this_resource_does_not_exist' not found.
the message goes on to list the folders searched and the exact fix: nltk.download('<name>')
```

When `word_tokenize` or `stopwords.words` fails with `LookupError`, **read the message**: it names the missing package (`punkt_tab`, `stopwords`, ...) and the download command. Download it once, with internet, and the error is gone for good. In a program that other people run, **check the data at start** (like `missing_data()` in section 1) and print one clear instruction.

### 9.2 Stop-word removal changes what a sentiment tool sees

```python run
review = "The movie was not good"
print("as written       :", f"{analyser.polarity_scores(review)['compound']:+.3f}")
stripped = " ".join(w for w in word_tokenize(review.lower()) if w not in set(english))
print(f"default stop list : {stripped!r} ->", f"{analyser.polarity_scores(stripped)['compound']:+.3f}")
```

```text
as written       : -0.341
default stop list : 'movie good' -> +0.440
```

The review was negative, and after the stop list it is **positive**. Remove stop words for **topic and counting** tasks; for **sentiment** keep the negations (3.2), or do not remove stop words at all.

### 9.3 The lemmatiser without a part of speech

```python run
print([lemmatiser.lemmatize(word) for word in ("running", "better", "was", "studies")], "<- as nouns: 'was' became 'wa'")
print([lemmatiser.lemmatize(word, "v") for word in ("running", "was", "studies")], "<- as verbs")
```

```text
['running', 'better', 'wa', 'study'] <- as nouns: 'was' became 'wa'
['run', 'be', 'study'] <- as verbs
```

The default is a noun: "running" and "better" are left untouched, and `was` becomes the non-word `wa`. Always pass the part of speech (4.3), or use a stemmer when you cannot.

### 9.4 Stems are not words, and different words can share one

```python run
print("same stem for different words:", snowball.stem("university") == snowball.stem("universe"), f"({snowball.stem('university')!r})")
print("is the stem a dictionary word?  'study':", bool(wn.synsets("study")), "| 'studi':", bool(wn.synsets("studi")))
```

```text
same stem for different words: True ('univers')
is the stem a dictionary word?  'study': True | 'studi': False
```

Never show stems to users, never look stems up in a dictionary, and when two **unrelated** words merge (over-stemming), expect odd search results.

### 9.5 Case and stop words own `most_common`

```python run
raw_tokens = [w for text in CORPUS.values() for w in word_tokenize(text)]
print("raw tokens     :", FreqDist(raw_tokens).most_common(6))
print("after clean()  :", FreqDist(w for text in CORPUS.values() for w in clean(text)).most_common(6))
```

```text
raw tokens     : [('the', 13), ('.', 9), ('and', 7), ('The', 6), (',', 5), ('for', 3)]
after clean()  : [('minutes', 2), ('agency', 2), ('cheered', 2), ('another', 2), ('next', 2), ('sauce', 2)]
```

Without cleaning, the "most frequent words" are `the`, `.`, `and`, `The`, `,`: the capital `The` and the lowercase `the` are counted **separately**, and punctuation counts as words. Clean **before** you count.

### 9.6 Collocations from a tiny text

```python run
tiny_finder = BigramCollocationFinder.from_words(word_tokenize("the cat sat on the mat and the dog ate the bone"))
print(tiny_finder.nbest(BigramAssocMeasures.pmi, 4))
print([round(score, 2) for _, score in tiny_finder.score_ngrams(BigramAssocMeasures.pmi)[:6]])
```

```text
[('cat', 'sat'), ('dog', 'ate'), ('mat', 'and'), ('sat', 'on')]
[3.58, 3.58, 3.58, 3.58, 1.58, 1.58]
```

In a short text almost every pair occurs **once**, so almost every pair gets the **same top score**, and `nbest` just returns an arbitrary few of them. Collocation finding needs a **lot** of text and a **frequency filter** (5.3).

### 9.7 High accuracy on unbalanced data

Suppose 95% of the mails are `ham` (normal) and 5% are `spam`.

```python run
def make_mail(count, seed, spam_share=0.05):
    rnd = random.Random(seed)
    spammy, normal = ["free", "winner", "prize", "click", "offer"], ["meeting", "report", "lunch", "project", "invoice", "call", "team"]
    mails = []
    for _ in range(count):
        label = "spam" if rnd.random() < spam_share else "ham"
        pool = spammy if label == "spam" else normal
        words = [rnd.choice(pool) for _ in range(rnd.randint(2, 3))] + [rnd.choice(normal + spammy) for _ in range(rnd.randint(3, 4))]
        rnd.shuffle(words)
        mails.append((" ".join(words), label))
    return mails


mail = make_mail(1000, seed=7)
mail_train, mail_test = split(mail)
mail_model = NaiveBayesClassifier.train([(words_features(t), l) for t, l in mail_train])
mail_report, mail_matrix = evaluate(mail_model, [(words_features(t), l) for t, l in mail_test])
print(f"always say 'ham' (a useless filter): accuracy {mail_report['baseline']:.3f}, spam found: 0 of {sum(l == 'spam' for _, l in mail_test)}")
print(f"naive Bayes                        : accuracy {mail_report['accuracy']:.3f}")
print("spam precision / recall / F1:", [round(x, 2) for x in mail_report["per_class"]["spam"]])
print(mail_matrix)
```

```text
always say 'ham' (a useless filter): accuracy 0.940, spam found: 0 of 15
naive Bayes                        : accuracy 0.948
spam precision / recall / F1: [1.0, 0.13, 0.24]
     |       s |
     |   h   p |
     |   a   a |
     |   m   m |
-----+---------+
 ham |<235>  . |
spam |  13  <2>|
-----+---------+
(row = reference; col = test)
```

The filter that **never finds any spam** has an accuracy of 0.94, and naive Bayes reaches only a little more (0.948) while finding **2 of the 15 spam mails** (recall 0.13; every mail it flagged was spam, precision 1.0). The accuracy looks fine and the filter is nearly useless, which is why accuracy alone is a bad report for unbalanced data. Always compare with the baseline and look at **recall of the rare class** (how much spam did we find?) and its **precision** (how many mails flagged as spam really were?).

### 9.8 Cleaning differently at training and at prediction time

```python run
for text in ("great item", "GREAT item", "Great item!"):
    probabilities = classifier.prob_classify(words_features(text))
    print(f"{text!r:16} -> pos probability {probabilities.prob('pos'):.2f}")
```

```text
'great item'     -> pos probability 0.76
'GREAT item'     -> pos probability 0.55
'Great item!'    -> pos probability 0.52
```

The classifier learnt the **lowercase** word `great`. `GREAT` and `Great` and `item!` are **different features it has never seen**, so they add no evidence, and the probability drifts back to the prior. The same `clean` function (3.4) must run on the training texts **and** on every new text, with the same stop-word list, the same case and the same tokeniser. Put the cleaning in one function and call it from both places.

### 9.9 English is the default everywhere

```python run
french = "Le chat dort sur le canapé et les enfants jouent dans le jardin"
words_fr = french.lower().split()
print("English stop list removes:", [w for w in words_fr if w in set(english)])
print("French stop list removes :", [w for w in words_fr if w in set(stopwords.words("french"))])
print("English stemmer on 'dormir':", snowball.stem("dormir"), "| French stemmer:", SnowballStemmer("french").stem("dormir"))
```

```text
English stop list removes: []
French stop list removes : ['le', 'sur', 'le', 'et', 'les', 'dans', 'le']
English stemmer on 'dormir': dormir | French stemmer: dorm
```

The English stop list, the English stemmer and `word_tokenize` (English by default; `language="french"` is an option) are **wrong for other languages**, and the damage is quiet: nothing fails, the numbers are just poor. Choose the **language-specific** resources: `stopwords.words("french")`, `SnowballStemmer("french")`, `sent_tokenize(text, language="french")`.

## 10. The controls on one page

Every function of this chapter, grouped by the question you are asking. "Data" names the package of section 1.2 that the call needs.

### 10.1 Tokenise

| Call | Returns | Data | Notes |
|---|---|---|---|
| `sent_tokenize(text, language="english")` | list of sentences | `punkt_tab` | knows many abbreviations, not all (`e.g.`) |
| `word_tokenize(text, language="english")` | list of tokens | `punkt_tab` | splits `didn't` into `did`, `n't`; punctuation separate |
| `TreebankWordTokenizer().tokenize(text)` | list | none | the same rules, no sentence split; `.span_tokenize` gives `(start, end)` |
| `WordPunctTokenizer().tokenize(text)` | list | none | words and punctuation runs; splits `didn't` badly |
| `RegexpTokenizer(pattern).tokenize(text)` | list | none | **you** define a token; `gaps=True` makes the pattern the separator |
| `TweetTokenizer(preserve_case, reduce_len, strip_handles)` | list | none | hashtags, handles, smileys, URLs |
| `MWETokenizer([("New", "York")], separator="_")` | list | none | joins multi-word expressions in an already tokenised list |

### 10.2 Clean

| Call | Does |
|---|---|
| `token.lower()`, `token.isalpha()` | lowercase; keep only words (no punctuation, no numbers) |
| `stopwords.words("english")`, `stopwords.fileids()` | stop-word list (data `stopwords`), languages available |
| `set(stopwords.words(...)) - {"not", "no", ...}` | **your** edited list: keep the negations |
| `unicodedata.normalize("NFKC" / "NFD", text)` | standard library: unify characters, split off accents |
| `string.punctuation` | standard library: the ASCII punctuation characters |

### 10.3 Normalise

| Call | Returns | Data | Notes |
|---|---|---|---|
| `PorterStemmer().stem(w)`, `SnowballStemmer("english").stem(w)` | a stem | none | Snowball is the usual choice; other languages exist |
| `LancasterStemmer().stem(w)` | a stem | none | the most aggressive |
| `WordNetLemmatizer().lemmatize(w, pos)` | a lemma | `wordnet` | `pos` is `"n"` (default), `"v"`, `"a"`, `"r"` |
| `pos_tag(tokens)` | `[(token, tag), ...]` | `averaged_perceptron_tagger_eng` | Penn tags: `NN`, `VBD`, `JJ`, `RB`, ... |

### 10.4 Count and compare

| Call | Returns / does | Notes |
|---|---|---|
| `FreqDist(tokens)` | counter | `.most_common(n)`, `["w"]` (0 if unseen), `.N()`, `.B()`, `.freq("w")`, `.hapaxes()`, `.tabulate(n)` |
| `ConditionalFreqDist(pairs)` | one `FreqDist` per condition | `cfd[cond]`, `.conditions()`, `.tabulate(...)` |
| `ngrams(tokens, n, pad_left=...)`, `bigrams`, `trigrams`, `everygrams`, `skipgrams` | generators | one pass only |
| `BigramCollocationFinder.from_words(tokens)` / `.from_documents(list_of_token_lists)` | finder | `.apply_freq_filter(n)`, `.apply_word_filter(fn)` |
| `finder.nbest(BigramAssocMeasures.pmi / likelihood_ratio / raw_freq, n)`, `.score_ngrams(measure)` | best pairs / scored list | PMI **needs** a frequency filter |
| `Text(tokens)` | text helper | `.concordance(word, width, lines)`, `.count(w)`, `.similar(w)`, `.collocations()` |
| `TextCollection(list_of_token_lists)` | collection | `.tf(w, text)`, `.idf(w)`, `.tf_idf(w, text)` |
| `edit_distance(a, b, transpositions=False)` | whole number | insertions, deletions, substitutions |
| `jaccard_distance(set_a, set_b)` | 0 to 1 | `1 - |a ∩ b| / |a ∪ b|` |

### 10.5 Classify and measure

| Call | Does | Notes |
|---|---|---|
| `NaiveBayesClassifier.train(featuresets)` | trains | `featuresets` is `[({feature: value}, label), ...]` |
| `classifier.classify(features)`, `.prob_classify(features).prob(label)` | label / probability | `.labels()` lists the classes |
| `classifier.show_most_informative_features(n)` | prints the strongest clues | the best sanity check |
| `nltk.classify.accuracy(classifier, test_set)` | share correct | compare with the **baseline** |
| `ConfusionMatrix(gold, predicted)` | table | rows = true class, columns = predicted |
| `nltk.metrics.precision / recall / f_measure(reference_set, test_set)` | per-class scores | defined on **sets** of item ids (the chapter's `evaluate` computes the same from lists) |
| `nltk.classify.SklearnClassifier(model)` | wraps scikit-learn | needs scikit-learn |

### 10.6 Ready-made knowledge and sentiment

| Call | Returns | Data |
|---|---|---|
| `wordnet.synsets(word)`, `wordnet.synset("dog.n.01")` | senses | `wordnet` |
| `synset.definition()`, `.lemmas()`, `.hypernyms()`, `.path_similarity(other)` | meaning, synonyms, "is a kind of", closeness | `wordnet` |
| `lemma.antonyms()` | opposite words | `wordnet` |
| `SentimentIntensityAnalyzer().polarity_scores(text)` | `{'neg', 'neu', 'pos', 'compound'}` | `vader_lexicon` |
| `nltk.download(name)`, `nltk.data.find(path)`, `nltk.data.path` | fetch / locate / list folders | needs internet once |

### 10.7 What you can catch

| What happens | You see |
|---|---|
| data package missing | `LookupError` naming the package and the fix |
| `FreqDist` of an unseen word | `0`, no error |
| lemmatiser given an unknown part of speech | treated as noun, or `KeyError` if you pass a bad letter in some versions: validate it |
| empty text to `clean` | empty list, no error |
| classifier asked about unseen words | ignores them: the probabilities fall back to the class priors |

## 11. Three projects

Each project is built from the controls above. They are written as functions that **return data**, with one place that prints, so you can reuse and test them (core.19).

### 11.1 Project: a topic finder for a folder of articles

**The goal.** A command-line tool `topicfinder` reads every `.txt` article in a folder and prints: the **keywords** of each article (the words that characterise it), the **groups of articles** that are about the same thing, and the **phrases** that occur repeatedly. It must survive an empty file and non-text files, and tell the user plainly if the NLTK data are missing.

**The plan.**

1. `tokens_of(text)`: the cleaning pipeline: tokenise, tag, **lemmatise with part of speech**, drop stop words and short words.
2. `tf_idf_vectors(token_lists)`: one dictionary of `word -> score` per article.
3. `cosine(a, b)` and `group(...)`: articles whose vectors point the same way belong to one topic. Only words that occur in **at least two** articles are allowed to link articles (a word in a single article can link nothing).
4. `BigramCollocationFinder.from_documents` for the phrases.

First a folder of articles: nine short texts on three topics, plus the awkward files every real folder has.

```python run
ARTICLES = LAB / "articles"
TEXTS = {
    "space_1.txt": "The rocket lifted off at dawn and carried a satellite into orbit around the Earth. Engineers at "
                   "the space agency watched the launch and cheered when the satellite reached orbit.",
    "space_2.txt": "Astronauts are training for a mission to the Moon. The space agency says the new rocket will "
                   "carry the crew into orbit, and a second launch will bring supplies to the station.",
    "space_3.txt": "A telescope in orbit sent back pictures of a distant galaxy. Scientists at the agency studied the "
                   "pictures of the stars and planned the next launch of a bigger telescope.",
    "cook_1.txt": "She chopped the onions and garlic, then added the tomatoes to the hot pan. The sauce simmered for "
                  "twenty minutes while the pasta boiled in salted water.",
    "cook_2.txt": "Fresh basil and a pinch of salt made the tomato sauce taste wonderful. Everyone asked for more "
                  "pasta, and she promised to share the recipe for the sauce.",
    "cook_3.txt": "To bake bread you mix flour, water, yeast and salt, then let the dough rise. The oven must be hot, "
                  "and the bread bakes for forty minutes until the crust turns golden.",
    "football_1.txt": "The striker scored twice in the second half and the crowd cheered loudly. The coach praised the "
                      "defence, who stopped every attack of the other team.",
    "football_2.txt": "The team plays again next week, and the striker hopes to score another goal. The coach says "
                      "the players must train hard before the match.",
    "football_3.txt": "A late goal from the captain won the match for the home team. The crowd sang, and the coach "
                      "said that the whole squad had played with great spirit.",
    "empty.txt": "",
    "table.csv": "name,score\nada,3\n",
}
for name, body in TEXTS.items():
    write(name, body, ARTICLES)
print(sorted(p.name for p in ARTICLES.iterdir()))
```

```text
['cook_1.txt', 'cook_2.txt', 'cook_3.txt', 'empty.txt', 'football_1.txt', 'football_2.txt', 'football_3.txt', 'space_1.txt', 'space_2.txt', 'space_3.txt', 'table.csv']
```

The tool, written as a **separate script** and run the way a user would run it:

```python run
TOOL = LAB / "tool"
write("topicfinder.py", r'''
    """topicfinder: keywords, topics and phrases for a folder of .txt articles."""
    import argparse
    import json
    import math
    import sys
    from collections import Counter
    from pathlib import Path

    import nltk

    NEEDED = {"punkt_tab": "tokenizers/punkt_tab", "stopwords": "corpora/stopwords", "wordnet": "corpora/wordnet",
              "averaged_perceptron_tagger_eng": "taggers/averaged_perceptron_tagger_eng"}
    TAG_TO_WORDNET = {"J": "a", "V": "v", "N": "n", "R": "r"}


    def missing_data():
        gone = []
        for name, path in NEEDED.items():
            for candidate in (path, path + ".zip"):
                try:
                    nltk.data.find(candidate)
                    break
                except LookupError:
                    continue
            else:
                gone.append(name)
        return gone


    def tokens_of(text, stop, lemmatiser):
        """Lowercase lemmas (with part of speech) of the real words, without stop words and tiny words."""
        tagged = nltk.pos_tag(nltk.word_tokenize(text))
        result = []
        for word, tag in tagged:
            if not word.isalpha():
                continue
            lemma = lemmatiser.lemmatize(word.lower(), TAG_TO_WORDNET.get(tag[0], "n"))
            if len(lemma) >= 3 and lemma not in stop and word.lower() not in stop:
                result.append(lemma)
        return result


    def tf_idf_vectors(token_lists):
        documents = len(token_lists)
        in_documents = Counter(word for tokens in token_lists for word in set(tokens))
        vectors = []
        for tokens in token_lists:
            counts, total = Counter(tokens), max(1, len(tokens))
            vectors.append({w: (c / total) * math.log(documents / in_documents[w]) for w, c in counts.items()})
        return vectors


    def cosine(a, b):
        dot = sum(a[w] * b[w] for w in a.keys() & b.keys())
        norm = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
        return dot / norm if norm else 0.0


    def group(vectors, threshold):
        """Single-link grouping: two articles with cosine >= threshold end up in the same group."""
        parent = list(range(len(vectors)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for i in range(len(vectors)):
            for j in range(i + 1, len(vectors)):
                if cosine(vectors[i], vectors[j]) >= threshold:
                    parent[find(i)] = find(j)
        groups = {}
        for i in range(len(vectors)):
            groups.setdefault(find(i), []).append(i)
        return sorted(groups.values())


    def analyse(folder, top, threshold):
        from nltk.collocations import BigramAssocMeasures, BigramCollocationFinder
        from nltk.corpus import stopwords
        from nltk.stem import WordNetLemmatizer

        stop, lemmatiser = set(stopwords.words("english")), WordNetLemmatizer()
        names, token_lists, skipped = [], [], []
        for path in sorted(Path(folder).glob("*.txt")):
            tokens = tokens_of(path.read_text(encoding="utf-8", errors="replace"), stop, lemmatiser)
            if tokens:
                names.append(path.name)
                token_lists.append(tokens)
            else:
                skipped.append(path.name)
        vectors = tf_idf_vectors(token_lists)
        keywords = {name: [w for w, _ in sorted(vec.items(), key=lambda kv: (-kv[1], kv[0]))[:top]]
                    for name, vec in zip(names, vectors)}
        groups = []
        in_documents = Counter(word for tokens in token_lists for word in set(tokens))
        linking = [{w: v for w, v in vec.items() if in_documents[w] >= 2} for vec in vectors]   # only shared words can link articles
        for members in group(linking, threshold):
            total = Counter()
            for i in members:
                total.update(vectors[i])
            groups.append({"files": [names[i] for i in members],
                           "words": [w for w, _ in sorted(total.items(), key=lambda kv: (-kv[1], kv[0]))[:top]]})
        finder = BigramCollocationFinder.from_documents(token_lists)
        finder.apply_freq_filter(2)
        phrases = [" ".join(pair) for pair in finder.nbest(BigramAssocMeasures.likelihood_ratio, 5)]
        return {"keywords": keywords, "groups": groups, "phrases": phrases, "skipped": skipped}


    def main(argv=None):
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("folder", help="folder with .txt articles")
        parser.add_argument("--top", type=int, default=4, help="keywords per article (default 4)")
        parser.add_argument("--threshold", type=float, default=0.30, help="similarity needed to share a topic (default 0.30)")
        parser.add_argument("--json", action="store_true", help="print the result as JSON")
        args = parser.parse_args(argv)
        gone = missing_data()
        if gone:
            print("NLTK data missing: " + ", ".join(gone) + "\nDownload once, while online: python -c \"import nltk; "
                  + "; ".join(f"nltk.download('{n}')" for n in gone) + "\"", file=sys.stderr)
            return 3
        if not Path(args.folder).is_dir():
            print(f"not a folder: {args.folder}", file=sys.stderr)
            return 2
        result = analyse(args.folder, args.top, args.threshold)
        if not result["keywords"]:
            print("no usable .txt articles found", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(result))
            return 0
        print("KEYWORDS")
        for name, words in result["keywords"].items():
            print(f"  {name:<16} {', '.join(words)}")
        print("TOPICS (articles about the same thing)")
        for number, one in enumerate(result["groups"], start=1):
            print(f"  topic {number}: {', '.join(one['files'])}\n           words: {', '.join(one['words'])}")
        print("PHRASES that occur more than once:", ", ".join(result["phrases"]) or "none")
        if result["skipped"]:
            print("skipped (no words):", ", ".join(result["skipped"]))
        return 0


    if __name__ == "__main__":
        sys.exit(main())
''', TOOL)


def topicfinder(*args):
    done = subprocess.run([sys.executable, str(TOOL / "topicfinder.py"), *args], cwd=LAB, capture_output=True, encoding="utf-8")
    print((done.stdout + done.stderr).rstrip())
    print(f"[exit code {done.returncode}]")
    return done


topicfinder(str(ARTICLES))
```

```text
KEYWORDS
  cook_1.txt       add, boil, chop, garlic
  cook_2.txt       sauce, ask, basil, everyone
  cook_3.txt       bread, bake, bakes, crust
  football_1.txt   attack, defence, every, half
  football_2.txt   another, hard, hop, player
  football_3.txt   captain, great, home, late
  space_1.txt      satellite, around, dawn, earth
  space_2.txt      astronaut, bring, crew, mission
  space_3.txt      picture, telescope, back, big
TOPICS (articles about the same thing)
  topic 1: cook_1.txt, cook_2.txt, cook_3.txt
           words: sauce, bread, pasta, tomato
  topic 2: football_1.txt, football_2.txt, football_3.txt
           words: coach, team, crowd, goal
  topic 3: space_1.txt, space_2.txt, space_3.txt
           words: orbit, picture, satellite, telescope
PHRASES that occur more than once: space agency, coach say
skipped (no words): empty.txt
[exit code 0]
```

Read the report like a user: the **keywords** are the words that characterise each article and that do not appear in all of them (TF-IDF at work: `the`, `and` and the verbs everyone uses are gone), the **topics** group the articles, and the phrases are word pairs that occur at least twice in the whole folder. Not every keyword is perfect: `every`, `around` and `another` are ordinary words that are missing from the stop list, and `hop` is a **lemmatiser slip** (WordNet reduced `hopes` to `hop`). With only nine short articles there is little data to push such words down; a real project reads the keyword list and extends the stop list. The two files that are not articles: `table.csv` was never looked at (the tool only reads `.txt`), and `empty.txt` had no words and was **reported as skipped** rather than crashing the tool.

Now a check that does not rely on our reading of the output. File names begin with their topic, so we can ask the tool for its result as **JSON** and test whether every group contains only one topic, and whether every topic ended up in **one** group:

```python run
import json

done = subprocess.run([sys.executable, str(TOOL / "topicfinder.py"), str(ARTICLES), "--json"], cwd=LAB, capture_output=True, encoding="utf-8")
result = json.loads(done.stdout)
for group_info in result["groups"]:
    print("group:", sorted({name.split("_")[0] for name in group_info["files"]}), "with", len(group_info["files"]), "files")
print("every group is pure (one topic only):", all(len({n.split("_")[0] for n in g["files"]}) == 1 for g in result["groups"]))
print("every topic is in a single group    :", len(result["groups"]) == 3)

print("--- a threshold that is too low chains two topics together:")
chained = json.loads(subprocess.run([sys.executable, str(TOOL / "topicfinder.py"), str(ARTICLES), "--json", "--threshold", "0.15"],
                                    cwd=LAB, capture_output=True, encoding="utf-8").stdout)
for group_info in chained["groups"]:
    print("  group:", sorted({name.split("_")[0] for name in group_info["files"]}), "with", len(group_info["files"]), "files")

print("--- wrong folder and an empty folder (paths relative to the scratch folder):")
topicfinder("nowhere")
(LAB / "bare").mkdir()
topicfinder("bare")
```

```text
group: ['cook'] with 3 files
group: ['football'] with 3 files
group: ['space'] with 3 files
every group is pure (one topic only): True
every topic is in a single group    : True
--- a threshold that is too low chains two topics together:
  group: ['cook'] with 3 files
  group: ['football', 'space'] with 6 files
--- wrong folder and an empty folder (paths relative to the scratch folder):
not a folder: nowhere
[exit code 2]
no usable .txt articles found
[exit code 2]
```

The tool reports problems with **exit codes** (`0` fine, `2` bad input, `3` data missing) and **one clear line**, so that another program can react. Whether the three topics come out as three clean groups depends on the **threshold**. At the default `0.30` they do. At `0.15` football and space **chain together** into one group, because single-link grouping joins two groups as soon as any one pair of articles is similar enough. A threshold that is too high does the opposite and splits a topic into pieces; try `--threshold 0.5` on your own machine. There is **no threshold that is right for all folders**; you choose it by looking at results, which is why the tool makes it an option.

**Try it.**

1. Add an article `mixed.txt` about "a cook who also plays football". What does the single-link grouping do with it? What does that tell you about this method?
2. What would you change to find **a fixed number** of topics (say 3) instead of using a threshold?

<details><summary>Answer</summary>

1. With words from both topics the article is similar to articles of **both** groups, and single-link grouping joins them: two topics collapse into one (**chaining**). The method assumes that each article has one topic; real articles often have several. A softer method gives each article a **mixture** of topics (topic models such as LDA, in the ds and ml tracks), or you flag articles whose similarities to two groups are both high.
2. Use **k-means** or **hierarchical clustering** with a chosen number of clusters on the TF-IDF vectors (scikit-learn: `KMeans(n_clusters=3)` on a `TfidfVectorizer` matrix, ds.04), or repeatedly raise the threshold until there are exactly 3 groups.

</details>

### 11.2 Project: a sentiment model you can save and reuse

**The goal.** Wrap the classifier of section 7 in a small class with `fit`, `predict`, `accuracy`, `save` and `load`, so that a program can train **once** and reuse the model later. The test of the class is the same as the test of any model: it must beat the baseline on **held-out** data, and a **loaded** model must give exactly the same answers as the original.

**The plan.** The class keeps **all** learnt state in one object (here: the naive Bayes classifier); `save` writes it with `pickle` and `load` reads it back.

```python run
import pickle


class SentimentModel:
    """A text classifier: split text on spaces, presence features, naive Bayes."""

    def __init__(self):
        self.classifier = None

    def fit(self, labelled_texts):
        self.classifier = NaiveBayesClassifier.train([(words_features(t), l) for t, l in labelled_texts])
        return self

    def predict(self, text):
        """(label, confidence) for one text."""
        probabilities = self.classifier.prob_classify(words_features(text))
        label = probabilities.max()
        return label, probabilities.prob(label)

    def accuracy(self, labelled_texts):
        return accuracy(self.classifier, [(words_features(t), l) for t, l in labelled_texts])

    def save(self, path):
        with open(path, "wb") as handle:
            pickle.dump(self.classifier, handle)

    @classmethod
    def load(cls, path):
        model = cls()
        with open(path, "rb") as handle:
            model.classifier = pickle.load(handle)         # only ever load files you made yourself (see below)
        return model


model = SentimentModel().fit(train_reviews)
print(f"accuracy on held-out reviews: {model.accuracy(test_reviews):.3f} (baseline {report['baseline']:.3f})")
label, confidence = model.predict("great quality not terrible")
print(f"predict: {label} (confidence {confidence:.2f})")

file_path = LAB / "sentiment.pickle"
model.save(file_path)
again = SentimentModel.load(file_path)
same = all(model.predict(text) == again.predict(text) for text, _ in test_reviews)
print("a loaded model gives identical answers on all", len(test_reviews), "test reviews:", same)
print("file size:", "small" if file_path.stat().st_size < 100_000 else "large")
```

```text
accuracy on held-out reviews: 0.790 (baseline 0.500)
predict: pos (confidence 0.57)
a loaded model gives identical answers on all 100 test reviews: True
file size: small
```

Three habits in this small class:

- **All the learnt state is in one place**, so saving is one call and the test "loaded model equals original model" is easy to write.
- **The vocabulary is learnt by `fit` from the training texts only** (naive Bayes remembers the words it saw); `predict` can never see test data.
- **`pickle` is not safe for files from other people.** Loading a pickle can **run arbitrary code**. Load only files that you or your own program wrote, never a download. For data you share, store the counts as JSON.

**Try it.** Add a method `explain(text)` that returns the three words of the text that push the decision most. Which NLTK call gives the numbers?

<details><summary>Answer</summary>

`classifier.most_informative_features(n)` returns the strongest `(feature_name, value)` pairs of the **whole model**; to explain a single text, intersect that list (with a large `n`) with the text's own features, keep the first three, and print them. For a per-word contribution use the log ratio of the two class probabilities, `classifier.prob_classify(features)` with and without each word (leave one word out and see how much the probability moves).

</details>

### 11.3 Project: a "did you mean?" spelling suggester

**The goal.** Given a word, return the most likely intended words from a vocabulary: the words at the smallest **edit distance**, and among equals the **more frequent** one. The vocabulary is learnt from the articles of project 11.1.

**The plan.**

1. `vocabulary_from(folder)`: a `FreqDist` of the cleaned words of all `.txt` files.
2. `suggest(word, fdist, k, max_distance)`: compare with **only** the words whose length is within `max_distance`, sort by `(distance, -frequency, word)`.
3. A known word suggests itself.

```python run
def vocabulary_from(folder):
    words = []
    for path in sorted(Path(folder).glob("*.txt")):
        words += [t.lower() for t in word_tokenize(path.read_text(encoding="utf-8")) if t.isalpha()]
    return FreqDist(words)


def suggest(word, fdist, k=3, max_distance=2):
    """Up to k words from the vocabulary, closest first; a known word is its own answer."""
    word = word.lower()
    if word in fdist:
        return [(word, 0)]
    candidates = []
    for known in fdist:
        if abs(len(known) - len(word)) > max_distance:                   # cheap test first: skip hopeless words
            continue
        distance = edit_distance(word, known, transpositions=True)
        if distance <= max_distance:
            candidates.append((distance, -fdist[known], known))
    return [(known, distance) for distance, _, known in sorted(candidates)[:k]]


vocabulary = vocabulary_from(ARTICLES)
print("vocabulary:", vocabulary.B(), "distinct words,", vocabulary.N(), "tokens")
for typo in ("satelite", "recieve", "strikr", "orbbit", "pasta", "xyzzy", "coatch", "sauvce"):
    print(f"{typo:<10} ->", suggest(typo, vocabulary))
```

```text
vocabulary: 144 distinct words, 259 tokens
satelite   -> [('satellite', 1)]
recieve    -> [('recipe', 2)]
strikr     -> [('striker', 1)]
orbbit     -> [('orbit', 1)]
pasta      -> [('pasta', 0)]
xyzzy      -> []
coatch     -> [('coach', 1), ('match', 2)]
sauvce     -> [('sauce', 1)]
```

Look at three behaviours: `satelite` finds `satellite` at distance 1; `coatch` and `sauvce` (an extra letter) are fixed; `pasta` is **known**, so it returns itself; and `xyzzy` is far from everything, so the answer is **empty rather than a bad guess**. The `recieve` row shows the limit of any vocabulary-based tool: `receive` is not in these nine articles, so it cannot be suggested, and the nearest known word within two edits, `recipe`, is a **wrong** suggestion that only looks plausible. A real spell checker needs a **large** word list (for example the words of a big corpus, or `nltk.corpus.words` after `nltk.download("words")`).

The length test is a **speed-up**: edit distance is expensive, and a word that is 5 letters longer cannot be within 2 edits. Counting how many comparisons it saves:

```python run
def comparisons(word, fdist, max_distance=2):
    return sum(1 for known in fdist if abs(len(known) - len(word)) <= max_distance)


print("words in the vocabulary:", vocabulary.B())
for typo in ("satelite", "recieve", "a", "internationalisation"):
    print(f"{typo:<22} edit distances computed: {comparisons(typo, vocabulary):>3} (instead of {vocabulary.B()})")
```

```text
words in the vocabulary: 144
satelite               edit distances computed:  53 (instead of 144)
recieve                edit distances computed:  91 (instead of 144)
a                      edit distances computed:  21 (instead of 144)
internationalisation   edit distances computed:   0 (instead of 144)
```

**Try it.** The ranking uses frequency only to break ties. Why might it be better to also prefer words that start with the **same first letter** as the typo? And what is the cost of that rule?

<details><summary>Answer</summary>

People rarely get the first letter wrong (the first letter is what they see and remember), so a candidate with the same first letter is more likely to be the intended word; adding it to the sort key (or filtering on it) gives better suggestions **and** fewer comparisons. The cost: a typo **in** the first letter (`fotball` is fine, but `gootball`, `tootball`) can then never be corrected. A common compromise is to sort by `(distance, first letter differs, -frequency)` so that such candidates are demoted but not forbidden.

</details>

## Summary

- **Text processing is a pipeline:** tokenise, clean, normalise, count, featurise, decide. Every step is a **choice** that you should be able to defend, and the same choices must be applied to training texts and to new texts.
- **Tokenise** with `word_tokenize` (needs `punkt_tab`), the regexp tokenisers when you want control, `TweetTokenizer` for social media; normalise curly quotes and accents first.
- **Stop words** help topic jobs and **hurt sentiment jobs** (`not`, `no`): edit the list for the task.
- **Stemmers** (Snowball) chop endings quickly and give non-words; the **lemmatiser** returns real words but needs the **part of speech** (`pos_tag`).
- **Count** with `FreqDist`; find real collocations with PMI **plus a frequency filter**; find characteristic words with **TF-IDF**; compare strings with `edit_distance`.
- A **bag of words** turns text into features; naive Bayes learns which words signal which class. Report the **test** accuracy next to the **baseline**, the **confusion matrix**, precision and recall, and the **spread** of cross-validation.
- **No test data in training**, including in the choice of words: the leaky pipeline scored well above chance on random labels.
- **Ready-made tools** (WordNet, VADER) are baselines to beat. Pickled models are only safe to load if you made them.
- NLTK needs **data packages**, downloaded once; check for them at start and print one clear instruction.

## Checklist

Tick each one only when you can do it **without looking**.

- [ ] I can say which NLTK functions need a data download and how to get it (`nltk.download`).
- [ ] I can choose between `split`, `word_tokenize`, `RegexpTokenizer` and `TweetTokenizer` for a given text, and explain what each does with `didn't` and punctuation.
- [ ] I can write a cleaning function (normalise, tokenise, lowercase, keep words, remove stop words) and say why it must be the same in training and prediction.
- [ ] I can explain why removing stop words can turn "not good" into "good", and how to avoid it.
- [ ] I can explain stem versus lemma, and why `lemmatize("running")` does nothing without a part of speech.
- [ ] I can count words with `FreqDist`, make bigrams, and find collocations with a frequency filter.
- [ ] I can say what TF-IDF scores high and what it scores zero.
- [ ] I can turn text into bag-of-words features and train and use a `NaiveBayesClassifier`.
- [ ] I can report a classifier honestly: baseline, test accuracy, confusion matrix, precision and recall, and cross-validated spread.
- [ ] I can explain data leakage with the random-labels experiment, and name three steps that must be learnt from the training part only.
- [ ] I can explain why 95% accuracy can be worthless on unbalanced data.
- [ ] I can use WordNet and VADER, and say where each is weak.

## Further reading

- The NLTK book, *Natural Language Processing with Python* (nltk.org/book): free online, written by the authors of the library; chapters 1 to 3 cover sections 2 to 5 of this chapter, chapter 6 covers classification. The NLTK documentation (nltk.org) lists every function.
- Scikit-learn's text feature extraction guide (`CountVectorizer`, `TfidfVectorizer`) and ds.03 to ds.04: the same ideas with faster, more complete tools.
- The VADER paper by Hutto and Gilbert (2014), for what its dictionary and rules assume.
- ml.* for how modern language models replace hand-made features, and why the **rules of honest testing** (section 7) stay the same.
- core.18 (regular expressions): the engine behind `RegexpTokenizer`; core.12 (`pathlib`): the file handling used in the projects.
- The next module of this track, lib.05, adds another library; each library chapter works alone.
