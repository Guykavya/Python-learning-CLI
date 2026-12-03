# Library 1: Graphs with networkx

In the data structures track (dsa.12) you learned what a graph is and wrote breadth-first search, depth-first search, cycle detection and topological sort **by hand**. That was the right way to learn them: you now know what is going on inside.

In real work you rarely write them again. Someone has already written them, tested them on millions of graphs and put them in a library. For graphs in Python that library is **networkx**. This chapter is a **tutorial and a reference**: you will use almost every main control of the library, see the real output of each, and build three small projects with it.

There are **no graded problems** in this module. The chapter is the whole module. Read it with a Python prompt or a file open next to you, type the examples, change them, and break them on purpose.

By the end you can:

- **Build** a graph from lists, dictionaries, text and tables, and put weights and labels on nodes and edges.
- **Ask** a graph questions: who is connected to whom, what is the shortest route, which pieces are separate, is there a cycle, what is the right order.
- **Choose** the networkx function instead of writing the algorithm, and know what it returns (a list? a generator? a dictionary?).
- **Read and write** graphs as files, and look at a graph as text, without drawing a plot.
- **Avoid** the traps that surprise everyone once.

Along the way you will answer these questions:

- What is the difference between `Graph`, `DiGraph`, `MultiGraph` and `MultiDiGraph`, and which one do I need?
- Why does `G.add_edge("a", "b")` create the nodes for me, and when is that a bug?
- How do I get the shortest path **by distance** and not just by number of steps?
- What does networkx raise when there is no path, and when a node does not exist?
- How do I find the pieces of a graph, the cycles, a valid order of tasks, the most important node?
- Why can a graph change **while** I loop over it, and what error do I get?
- When should I stay with a plain dictionary and not use networkx at all?

Prerequisites: core.05 (dictionaries and sets), core.09 (functions and iterators) and dsa.12 (graph ideas: nodes, edges, BFS, DFS, cycles, topological sort). You do not need to remember how BFS works; this chapter explains what each function does in a sentence and links back to dsa.12 where the idea is taught.

## How to use this chapter

- **Install once.** In this course the library is in an optional group: `pip install -e ".[lib]"`, or with uv, `uv pip install networkx`. Check it with the first example in section 1.
- Code blocks marked `python run` share **one session**, in order, like a notebook: a name defined in an early block (like `CITY`) is still there in later blocks. If you run an example on its own, copy the earlier blocks first.
- The text under each example is the **real output** of that code. Values that depend on the machine or on the library version are labelled.
- Where a block says "Predict the output", decide first, then open the hidden answer.
- Boxes marked "Visualise it" are optional: you can paste them into any AI chat that can draw, to see the idea as a picture. The chapter works without them.
- Section 11 is a **controls table**: every function of the chapter on one page. Section 12 holds **three projects**. Read them last, or jump to them when you need a pattern.

## 1. What networkx is, and what you get from it

### 1.1 A graph in two lines

A **graph** is a set of **nodes** (also called vertices) and a set of **edges** that join pairs of nodes. Roads between towns, links between web pages, friendships, "task A must be done before task B": all graphs. If the idea is new to you, read dsa.12 section 1 first; it takes ten minutes.

With networkx you build one like this:

```python run
import networkx as nx

G = nx.Graph()                      # an empty undirected graph
G.add_edge("Home", "Park")          # adds both nodes and the edge
G.add_edge("Home", "Market")
G.add_edge("Park", "School")

print("networkx", nx.__version__)    # machine-specific: your version may differ
print("nodes:", list(G.nodes))
print("edges:", list(G.edges))
print("Home has", G.degree("Home"), "neighbours:", list(G.neighbors("Home")))
```

```text
networkx 3.7
nodes: ['Home', 'Park', 'Market', 'School']
edges: [('Home', 'Park'), ('Home', 'Market'), ('Park', 'School')]
Home has 2 neighbours: ['Park', 'Market']
```

Three things to notice already:

1. **You never declared the nodes.** `add_edge` created `"Home"`, `"Park"`, `"Market"` and `"School"` the first time it saw them. That is convenient, and it is also how a typo (`"Hmoe"`) becomes a new, lonely node. Section 10 comes back to this.
2. **Nodes can be anything hashable**: strings, numbers, tuples. Not lists (a list cannot be a dictionary key, and networkx uses dictionaries inside).
3. **The edge `("Home", "Park")` is stored once.** In an undirected graph there is no "from" and "to".

### 1.2 What is inside: dictionaries of dictionaries

You do not need to know this to use the library, and it explains almost every behaviour you will meet. A networkx graph keeps, for each node, a **dictionary of its neighbours**, and for each neighbour a **dictionary of the edge's attributes**. Look at it directly:

```python run
print(dict(G.adj["Home"]))           # neighbours of Home, with their edge attribute dictionaries
print(G.number_of_nodes(), "nodes,", G.number_of_edges(), "edges")
print("Park" in G, "Zoo" in G)       # membership tests the nodes
print(len(G))                         # len() is the number of nodes
```

```text
{'Park': {}, 'Market': {}}
4 nodes, 3 edges
True False
4
```

The empty braces `{}` after each neighbour are the edge's **attribute dictionary**. They are empty because we gave no weight or label. Section 2 puts something in them.

This is the same adjacency-list idea from dsa.12 section 2, with a dictionary for every edge so that an edge can carry data. Because it is built from dictionaries, **looking up a node, a neighbour or an edge is fast** (constant time on average), and **adding or removing** one is fast too.

### 1.3 Four kinds of graph

networkx has four graph classes. You pick the one that matches the real thing you are modelling.

| Class | Edges have a direction? | Several edges between the same two nodes? | Use it for |
|---|---|---|---|
| `nx.Graph` | no | no | roads, friendships, networks of cables |
| `nx.DiGraph` | yes (`u -> v` is not `v -> u`) | no | web links, "A must come before B", one-way streets |
| `nx.MultiGraph` | no | yes | two different roads between the same towns |
| `nx.MultiDiGraph` | yes | yes | flights: many routes from A to B, each its own edge |

**Start with `Graph` or `DiGraph`.** Reach for the multi versions only when you truly need two edges between the same pair; they cost more and change how you read edges (section 2.6). The next block shows the difference between directed and undirected in one picture of data:

```python run
U = nx.Graph([("a", "b")])
D = nx.DiGraph([("a", "b")])

print("undirected: a-b?", U.has_edge("a", "b"), " b-a?", U.has_edge("b", "a"))
print("directed:   a->b?", D.has_edge("a", "b"), " b->a?", D.has_edge("b", "a"))
print("directed successors of a:", list(D.successors("a")), " predecessors of b:", list(D.predecessors("b")))
print("is_directed:", U.is_directed(), D.is_directed())
```

```text
undirected: a-b? True  b-a? True
directed:   a->b? True  b->a? False
directed successors of a: ['b']  predecessors of b: ['a']
is_directed: False True
```

In a `DiGraph`, `neighbors(n)` means the same as `successors(n)` (the nodes you can reach in one step **out** of `n`). `predecessors(n)` gives the nodes that point **into** `n`.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw four small panels side by side. Panel 1 'Graph': two circles a and b joined by a plain line. Panel 2 'DiGraph': a and b with one arrow from a to b. Panel 3 'MultiGraph': a and b joined by two curved lines labelled 'road 1' and 'road 2'. Panel 4 'MultiDiGraph': a and b with two arrows a to b and one arrow b to a, each labelled with a number. Under each panel write the question it answers: 'are they connected?', 'can I go from a to b?', 'how many roads?', 'how many flights, each way?'"

### 1.4 When *not* to use networkx

networkx is written in pure Python for **clarity and breadth**, not speed. It is perfect for graphs up to some hundreds of thousands of edges, for exploring, for homework and for tools like the ones in this chapter. For graphs with tens of millions of edges you would look at a compiled library; for a tiny problem (a 6-cell grid maze) a ten-line BFS with a deque, as in dsa.12, is clearer and has no dependency. Rule of thumb: **if the graph is a few thousand nodes and you need more than one algorithm, use networkx.**

## 2. Building graphs

### 2.1 One node, one edge, many at once

```python run
H = nx.Graph()
H.add_node("A")                              # one node
H.add_nodes_from(["B", "C", "D"])           # many nodes
H.add_edge("A", "B")                         # one edge
H.add_edges_from([("B", "C"), ("C", "D")])  # many edges
print(list(H.nodes), list(H.edges))

# remove: both forms exist, for nodes and for edges
H.remove_edge("C", "D")
H.remove_node("A")                           # also removes every edge touching A
print(list(H.nodes), list(H.edges))
```

```text
['A', 'B', 'C', 'D'] [('A', 'B'), ('B', 'C'), ('C', 'D')]
['B', 'C', 'D'] [('B', 'C')]
```

Removing a node removes its edges too. Removing a node or an edge that is **not there** raises `NetworkXError` for `remove_node` and `remove_edge`; there are `remove_nodes_from` and `remove_edges_from`, which silently skip missing ones.

### 2.2 Weights, labels and other attributes

An edge can carry any data in keyword arguments. The name `weight` is special: the shortest-path functions of section 5 look for it. We will build one **city map** now and use it for most of the chapter. The numbers are road lengths in kilometres:

```python run
CITY = nx.Graph()
CITY.add_weighted_edges_from([
    ("Home", "Park", 4), ("Home", "Market", 2), ("Park", "School", 5),
    ("Market", "School", 8), ("Market", "Station", 10), ("School", "Station", 2),
    ("School", "Library", 6), ("Station", "Library", 3), ("Library", "Hospital", 4),
])
CITY.add_edge("Farm", "Mill", weight=7)       # a separate piece, not connected to the town

print(CITY["Home"]["Park"])                   # the attribute dictionary of one edge
print(CITY["Home"]["Park"]["weight"])         # one attribute
print(CITY.get_edge_data("Home", "Hospital")) # no such edge: None (not an error)
print(CITY.number_of_nodes(), "nodes,", CITY.number_of_edges(), "edges")
```

```text
{'weight': 4}
4
None
9 nodes, 10 edges
```

`CITY["Home"]["Park"]` is the dictionary-of-dictionaries from section 1.2: first the node, then the neighbour. Use `get_edge_data` when the edge may not exist.

**Node attributes** and **graph attributes** work the same way:

```python run
CITY.add_node("Hospital", kind="emergency")
CITY.nodes["Home"]["kind"] = "house"            # set it on an existing node
CITY.nodes["Market"].update(kind="shop", open=True)
CITY.graph["name"] = "Small town"              # data about the whole graph

print(CITY.nodes["Market"])
print(CITY.nodes(data="kind"))                  # (node, value) pairs; None where unset
print(CITY.graph)
```

```text
{'kind': 'shop', 'open': True}
[('Home', 'house'), ('Park', None), ('Market', 'shop'), ('School', None), ('Station', None), ('Library', None), ('Hospital', 'emergency'), ('Farm', None), ('Mill', None)]
{'name': 'Small town'}
```

### 2.3 From data you already have

You rarely type edges one by one. networkx converts from the common shapes of data, and back:

```python run
# 1. a list of pairs
G1 = nx.Graph([(1, 2), (2, 3), (3, 1)])

# 2. a dictionary of lists: node -> neighbours (the adjacency list of dsa.12)
G2 = nx.Graph({"a": ["b", "c"], "b": ["c"], "c": []})

# 3. a text edge list: one "u v weight" line per edge
text = """Home Park 4
Home Market 2
Park School 5"""
G3 = nx.parse_edgelist(text.splitlines(), nodetype=str, data=(("weight", int),))

# 4. a table: rows with columns for the two ends and the weight
import pandas as pd

table = pd.DataFrame({"src": ["x", "y"], "dst": ["y", "z"], "km": [3, 9]})
G4 = nx.from_pandas_edgelist(table, "src", "dst", edge_attr="km")

for g in (G1, G2, G3, G4):
    print(sorted(g.nodes), sorted(g.edges(data=True)))
```

```text
[1, 2, 3] [(1, 2, {}), (1, 3, {}), (2, 3, {})]
['a', 'b', 'c'] [('a', 'b', {}), ('a', 'c', {}), ('b', 'c', {})]
['Home', 'Market', 'Park', 'School'] [('Home', 'Market', {'weight': 2}), ('Home', 'Park', {'weight': 4}), ('Park', 'School', {'weight': 5})]
['x', 'y', 'z'] [('x', 'y', {'km': 3}), ('y', 'z', {'km': 9})]
```

And back out again: `nx.to_dict_of_lists(G)`, `nx.to_pandas_edgelist(G)`, `nx.to_numpy_array(G)` (an adjacency matrix, section 3.3). Notice in `G3` the argument `nodetype=str` and `data=(("weight", int),)`: **text has no types**, so you tell the parser what each column means. Without `data=`, networkx expects the rest of each line to be a Python dictionary such as `{'weight': 4}`, and a bare `4` raises `TypeError: Failed to convert edge data (['4']) to dictionary.` Without `nodetype`, the nodes stay as text (`'1'`, not `1`).

> **Try it.** Build the graph `T` with the edges `(1, 2)`, `(2, 3)`, `(3, 1)` from a list. Then run `T.add_edge(3, 1)` again. How many edges does `T` have, and why?

<details><summary>Answer</summary>

Still **3**. In a `Graph` an edge is identified by its two end nodes, so adding `(3, 1)` again does not make a second edge; it only **updates** the attributes of the existing one (here, nothing). The same happens with `(1, 3)`: in an undirected graph the order does not matter. If you want two separate edges between the same pair you need a `MultiGraph` (section 2.6).

</details>

### 2.4 Directed graphs and "reverse"

A `DiGraph` is built the same way, but the pairs are ordered. A useful trio when you meet one:

```python run
TASKS = nx.DiGraph([("buy", "cook"), ("cook", "serve"), ("lay table", "serve")])

print("out of cook:", list(TASKS.successors("cook")), "  into serve:", list(TASKS.predecessors("serve")))
print("out_degree:", dict(TASKS.out_degree), " in_degree:", dict(TASKS.in_degree))
print("reversed edges:", list(TASKS.reverse().edges))
print("as undirected:", sorted(TASKS.to_undirected().edges))
```

```text
out of cook: ['serve']   into serve: ['cook', 'lay table']
out_degree: {'buy': 1, 'cook': 1, 'serve': 0, 'lay table': 1}  in_degree: {'buy': 0, 'cook': 1, 'serve': 2, 'lay table': 0}
reversed edges: [('cook', 'buy'), ('serve', 'cook'), ('serve', 'lay table')]
as undirected: [('buy', 'cook'), ('cook', 'serve'), ('serve', 'lay table')]
```

`reverse()` flips every arrow (useful for "who depends on me?" instead of "whom do I depend on?"). `to_undirected()` forgets the directions.

### 2.5 Copies, subgraphs and views

Many "inspection" calls give you a **live view** of the graph and not a copy. That is fast, but it means the thing changes when the graph changes. Compare:

```python run
view = CITY.subgraph(["Home", "Park", "Market", "School"])   # a VIEW of four nodes
copy = CITY.subgraph(["Home", "Park", "Market", "School"]).copy()   # an independent graph

print(sorted(view.edges))
CITY.add_edge("Park", "Market", weight=3)        # change the original
print("view sees it:", view.has_edge("Park", "Market"))
print("copy sees it:", copy.has_edge("Park", "Market"))
CITY.remove_edge("Park", "Market")                # undo, so later examples match
```

```text
[('Home', 'Market'), ('Home', 'Park'), ('School', 'Market'), ('School', 'Park')]
view sees it: True
copy sees it: False
```

The same idea applies to `G.nodes`, `G.edges`, `G.adj` and `G.degree`: they are **views**. Wrap them in `list(...)` or `dict(...)` when you want a snapshot. `G.copy()` makes a real copy (the attribute dictionaries are copied one level deep), and `nx.relabel_nodes(G, {"Home": "H"})` returns a copy with renamed nodes.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw the city map as circles joined by lines with the road lengths on the lines: Home-Park 4, Home-Market 2, Park-School 5, Market-School 8, Market-Station 10, School-Station 2, School-Library 6, Station-Library 3, Library-Hospital 4, plus a separate pair Farm-Mill 7 in the corner. Then draw a dotted frame around Home, Park, Market and School and label it 'subgraph view: the frame is a window onto the same graph, not a copy'."

### 2.6 When there are two roads: `MultiGraph`

A `MultiGraph` gives every edge a **key** so that two edges between the same nodes stay apart:

```python run
M = nx.MultiGraph()
k1 = M.add_edge("Home", "Market", weight=2)       # returns the key of the new edge
k2 = M.add_edge("Home", "Market", weight=5)       # a second road, not an update
print("keys:", k1, k2, " edges:", M.number_of_edges("Home", "Market"))
print(list(M.edges(keys=True, data="weight")))
print(M["Home"]["Market"])                         # one more level: key -> attributes
```

```text
keys: 0 1  edges: 2
[('Home', 'Market', 0, 2), ('Home', 'Market', 1, 5)]
{0: {'weight': 2}, 1: {'weight': 5}}
```

Everything in the rest of the chapter works with a `MultiGraph` too, but edge data is one level deeper (`M[u][v][key]`), and shortest-path functions choose the lightest of the parallel edges. If you only need "two roads between the same towns", ask first whether you can keep the shorter one in a plain `Graph`.

## 3. Looking at a graph

### 3.1 Nodes, edges, neighbours, degree

```python run
print("nodes:", list(CITY.nodes))
print("a few edges with weights:", list(CITY.edges(data="weight"))[:4])
print("neighbours of School:", sorted(CITY.neighbors("School")))
print("degree of every node:", dict(CITY.degree))
print("weighted degree (sum of road lengths):", dict(CITY.degree(weight="weight"))["School"])
print("edges touching Library:", sorted(CITY.edges("Library")))
```

```text
nodes: ['Home', 'Park', 'Market', 'School', 'Station', 'Library', 'Hospital', 'Farm', 'Mill']
a few edges with weights: [('Home', 'Park', 4), ('Home', 'Market', 2), ('Park', 'School', 5), ('Market', 'School', 8)]
neighbours of School: ['Library', 'Market', 'Park', 'Station']
degree of every node: {'Home': 2, 'Park': 2, 'Market': 3, 'School': 4, 'Station': 3, 'Library': 3, 'Hospital': 1, 'Farm': 1, 'Mill': 1}
weighted degree (sum of road lengths): 21
edges touching Library: [('Library', 'Hospital'), ('Library', 'School'), ('Library', 'Station')]
```

The **degree** of a node is the number of edges touching it; with `weight="weight"` it becomes the **sum of the weights**. Nodes come out in the order they were **added**; do not rely on a different order. If a result should be the same on every machine, `sorted(...)` it first, as the examples do.

### 3.2 Whole-graph numbers

```python run
big = CITY.subgraph(nx.node_connected_component(CITY, "Home"))   # the town without the farm
print("nodes", big.number_of_nodes(), " edges", big.number_of_edges())
print("density:", round(nx.density(big), 3))                    # edges / possible edges, between 0 and 1
print("is connected:", nx.is_connected(big), " is a tree:", nx.is_tree(big))
lonely = nx.Graph([(1, 2)])
lonely.add_node(3)                                         # a node with no edge
print("isolated nodes:", list(nx.isolates(lonely)))
```

```text
nodes 7  edges 9
density: 0.429
is connected: True  is a tree: False
isolated nodes: [3]
```

**Density** is the number of edges divided by the number of edges a complete graph on those nodes would have. A road map is sparse (small density); a group of close friends is dense. A **tree** is a connected graph with no cycle, which has exactly `nodes - 1` edges.

### 3.3 A graph as text and as a matrix

You can look at a graph without drawing a plot. For a quick check in the terminal, `generate_network_text` prints a graph as a tree-like diagram (it works best for directed graphs and trees). A node with **more than one parent** is drawn once, under its first parent; its other parents are listed after `╾`, and `...` marks a place where a node already drawn is not drawn again:

```python run
print("\n".join(nx.generate_network_text(TASKS)))
print()
family = nx.DiGraph([("root", "a"), ("root", "b"), ("a", "c")])
print("\n".join(nx.generate_network_text(family)))
```

```text
╟── buy
╎   └─╼ cook
╎       └─╼ serve ╾ lay table
╙── lay table
    └─╼  ...

╙── root
    ├─╼ a
    │   └─╼ c
    └─╼ b
```

For maths and for libraries such as NumPy, the **adjacency matrix** is the table with a row and a column per node, filled with 1 (or the weight) where there is an edge:

```python run
import numpy as np

order = ["Home", "Park", "Market", "School"]
sub = CITY.subgraph(order)
print(nx.to_numpy_array(sub, nodelist=order, weight="weight", dtype=int))
```

```text
[[0 4 2 0]
 [4 0 0 5]
 [2 0 0 8]
 [0 5 8 0]]
```

Pass **`nodelist`** whenever the row order matters, otherwise you get the graph's own node order. The matrix is symmetric for an undirected graph; a `DiGraph` gives a matrix that is not.

> **Predict the output.** For the `TASKS` graph, what do `TASKS.in_degree("serve")` and `TASKS.out_degree("serve")` return?

<details><summary>Answer</summary>

`2` and `0`. Two arrows point **into** `serve` (from `cook` and from `lay table`) and none leaves it. A node with in-degree 0 is a **start** (here `buy` and `lay table`); a node with out-degree 0 is an **end** (here `serve`). Section 7 uses exactly these ideas to order tasks.

</details>

## 4. Walking through a graph: BFS and DFS

In dsa.12 you wrote **breadth-first search** (visit the nearest nodes first, in waves) and **depth-first search** (go as deep as you can, then back up). networkx has both, and a family of helpers built on them. They all take the graph and a **source** node.

A small warning that applies to this whole section: when two neighbours are equally good, the **order** in which networkx visits them follows the order the nodes and edges were **added**. The results below are correct for this graph; a different insertion order may give a different (equally valid) order.

### 4.1 Breadth-first search

```python run
print("BFS edges from Home:")
for u, v in nx.bfs_edges(CITY, "Home"):
    print("  ", u, "->", v)

print("layers (waves):", list(nx.bfs_layers(CITY, "Home")))
print("who discovered whom:", dict(nx.bfs_predecessors(CITY, "Home")))
```

```text
BFS edges from Home:
   Home -> Park
   Home -> Market
   Park -> School
   Market -> Station
   School -> Library
   Library -> Hospital
layers (waves): [['Home'], ['Park', 'Market'], ['School', 'Station'], ['Library'], ['Hospital']]
who discovered whom: {'Park': 'Home', 'Market': 'Home', 'School': 'Park', 'Station': 'Market', 'Library': 'School', 'Hospital': 'Library'}
```

- `bfs_edges` gives the edges that BFS **uses to discover** a new node: a **BFS tree**. It is a generator (it produces one edge at a time, nothing is computed until you loop).
- `bfs_layers` is the **waves**: first the source alone, then everything one step away, then two steps, and so on. This is the picture of dsa.12 section 3 as a list of lists.
- `bfs_predecessors` answers "through which node did I first reach this one?". Walk it backwards from a target and you have a path.

Other forms: `nx.bfs_tree(G, source)` returns the BFS tree **as a graph**; `nx.bfs_successors(G, source)` groups the same information by parent; `depth_limit=2` stops after 2 waves:

```python run
tree = nx.bfs_tree(CITY, "Home", depth_limit=2)
print(sorted(tree.nodes), "-", tree.number_of_edges(), "edges, is_directed:", tree.is_directed())
print(dict(nx.bfs_successors(CITY, "Home", depth_limit=2)))
```

```text
['Home', 'Market', 'Park', 'School', 'Station'] - 4 edges, is_directed: True
{'Home': ['Park', 'Market'], 'Park': ['School'], 'Market': ['Station']}
```

Note that the nodes of a farm that the town never reaches (`Farm`, `Mill`) never appear: BFS only visits what can be reached from the source.

### 4.2 Depth-first search

```python run
print("preorder :", list(nx.dfs_preorder_nodes(CITY, "Home")))
print("postorder:", list(nx.dfs_postorder_nodes(CITY, "Home")))
print("DFS edges:", list(nx.dfs_edges(CITY, "Home"))[:5], "...")
```

```text
preorder : ['Home', 'Park', 'School', 'Market', 'Station', 'Library', 'Hospital']
postorder: ['Hospital', 'Library', 'Station', 'Market', 'School', 'Park', 'Home']
DFS edges: [('Home', 'Park'), ('Park', 'School'), ('School', 'Market'), ('Market', 'Station'), ('Station', 'Library')] ...
```

**Preorder** lists a node when DFS first arrives. **Postorder** lists it when DFS has finished everything below it and leaves (the order that topological sort uses, section 7). `dfs_tree`, `dfs_predecessors` and `dfs_successors` mirror the BFS ones, and `depth_limit` works here too.

networkx's DFS uses a **stack inside**, not recursion, so it does not hit Python's recursion limit on a long chain (the trap of dsa.12 section 4).

### 4.3 Reachability in a directed graph

In a `DiGraph` two questions are common: "what can I reach from here?" and "what can reach me?". Both have a function:

```python run
print("reachable from buy:", sorted(nx.descendants(TASKS, "buy")))
print("needed before serve:", sorted(nx.ancestors(TASKS, "serve")))
print("is serve reachable from lay table?", nx.has_path(TASKS, "lay table", "serve"))
```

```text
reachable from buy: ['cook', 'serve']
needed before serve: ['buy', 'cook', 'lay table']
is serve reachable from lay table? True
```

`descendants(G, n)` is every node reachable **from** `n` (not counting `n`); `ancestors(G, n)` is every node from which `n` is reachable. For tasks, ancestors of a task are **everything it depends on, directly or not**.

### 4.4 Why use it instead of your own BFS?

You can. This is a hand-written BFS in the style of dsa.12, and the networkx function it matches:

```python run
from collections import deque


def my_bfs_distances(graph, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for nxt in graph[node]:
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    return dist


mine = my_bfs_distances(CITY, "Home")
theirs = dict(nx.single_source_shortest_path_length(CITY, "Home"))
print(mine == theirs)
print(theirs)
```

```text
True
{'Home': 0, 'Park': 1, 'Market': 1, 'School': 2, 'Station': 2, 'Library': 3, 'Hospital': 4}
```

Same answer. The library's version has been tested far more than yours, handles directed and multi graphs, and offers `cutoff` (stop after N steps). The hand-written one is still the right choice when the **graph is implicit**: a maze given as text, or a puzzle whose states you generate on the fly (dsa.12 section 3). networkx needs a real graph object.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Animate BFS on the city map starting at Home. Draw the 7 connected places as circles with the road lengths on the lines (ignore Farm and Mill). Wave 0: only Home lit up. Wave 1: Park and Market light up. Wave 2: School and Station. Wave 3: Library. Wave 4: Hospital. Show the wave number under each circle, and draw in a different colour the edge that first discovered each node (the BFS tree). Then show DFS on the same map: a single moving marker that goes deep from Home through Park, School and so on, and backs up when stuck."

## 5. Paths and distances

### 5.1 The shortest path: by steps, and by distance

This is the most used feature of the library, and it has the most common trap. Look at one question asked two ways:

```python run
by_steps = nx.shortest_path(CITY, "Home", "Library")                    # no weight= : counts edges
by_km = nx.shortest_path(CITY, "Home", "Library", weight="weight")      # Dijkstra: adds the road lengths

print("fewest roads:", by_steps, nx.path_weight(CITY, by_steps, "weight"), "km")
print("shortest in km:", by_km, nx.path_weight(CITY, by_km, "weight"), "km")
print("lengths only:", nx.shortest_path_length(CITY, "Home", "Library"),
      nx.shortest_path_length(CITY, "Home", "Library", weight="weight"))
```

```text
fewest roads: ['Home', 'Park', 'School', 'Library'] 15 km
shortest in km: ['Home', 'Park', 'School', 'Station', 'Library'] 14 km
lengths only: 3 14
```

**The trap:** without `weight="weight"`, `shortest_path` treats **every edge as length 1**, even when your edges have a `weight` attribute. The fewest-roads route is 3 roads and 15 km; the shortest route in kilometres has 4 roads and only 14 km. Always say `weight="weight"` when the numbers mean distance, cost or time. (The attribute can have any name: `weight="minutes"`.)

`nx.path_weight(G, path, weight)` adds up the weights along a path you already have.

You can also pass a **function** instead of a name, to compute the cost of an edge on the fly (for example, to avoid roads of a certain kind): `weight=lambda u, v, data: data["weight"] * 2`. Returning `None` hides that edge for this one call.

Two related calls ask for **many targets at once**, which is cheaper than calling `shortest_path` in a loop:

```python run
dist, paths = nx.single_source_dijkstra(CITY, "Home")            # to every node reachable from Home
print({n: dist[n] for n in sorted(dist)})
print("path to Hospital:", paths["Hospital"])
print(nx.multi_source_dijkstra_path_length(CITY, {"Home", "Hospital"}))   # nearest of several starts
```

```text
{'Home': 0, 'Hospital': 18, 'Library': 14, 'Market': 2, 'Park': 4, 'School': 9, 'Station': 11}
path to Hospital: ['Home', 'Park', 'School', 'Station', 'Library', 'Hospital']
{'Home': 0, 'Hospital': 0, 'Market': 2, 'Park': 4, 'Library': 4, 'Station': 7, 'School': 9}
```

`multi_source_dijkstra` is "the distance to the **nearest** of several sources", for example the nearest of three fire stations.

### 5.2 When there is no path, and when the node is not there

Two different mistakes, two different exceptions. Learn the difference; it tells you what to fix:

```python run
for source, target in [("Home", "Mill"), ("Home", "Airport")]:
    try:
        nx.shortest_path(CITY, source, target)
    except nx.NetworkXNoPath as error:
        print("no path   :", error)
    except nx.NodeNotFound as error:
        print("not a node:", error)

print(nx.has_path(CITY, "Home", "Mill"), nx.has_path(CITY, "Home", "Library"))
```

```text
no path   : No path between Home and Mill.
not a node: Target Airport is not in G
False True
```

`NetworkXNoPath` means both places exist but are in **different pieces** of the graph. `NodeNotFound` means a name is not in the graph at all: usually a typo. Both inherit from `NetworkXException`, so one `except nx.NetworkXException` catches every error of the library. `has_path` answers yes or no without raising for a missing path, but it still raises `NodeNotFound` for an unknown name.

### 5.3 Every route, not just the best one

```python run
from itertools import islice

print("all shortest by steps:", sorted(nx.all_shortest_paths(CITY, "Home", "Library")))
print("the 3 best routes by km:")
for route in islice(nx.shortest_simple_paths(CITY, "Home", "Library", weight="weight"), 3):
    print("  ", nx.path_weight(CITY, route, "weight"), "km", route)

short_ones = list(nx.all_simple_paths(CITY, "Home", "Station", cutoff=3))
print("routes to Station using at most 3 roads:", sorted(short_ones))
```

```text
all shortest by steps: [['Home', 'Market', 'School', 'Library'], ['Home', 'Market', 'Station', 'Library'], ['Home', 'Park', 'School', 'Library']]
the 3 best routes by km:
   14 km ['Home', 'Park', 'School', 'Station', 'Library']
   15 km ['Home', 'Market', 'Station', 'Library']
   15 km ['Home', 'Park', 'School', 'Library']
routes to Station using at most 3 roads: [['Home', 'Market', 'School', 'Station'], ['Home', 'Market', 'Station'], ['Home', 'Park', 'School', 'Station']]
```

- `all_shortest_paths` gives **all the ties** for the best length.
- `shortest_simple_paths` gives routes **from best to worse**, one at a time (a generator), with no repeated node. Use `islice` to take the first *k*: this is "the 3 best alternatives".
- `all_simple_paths` lists **every** route that does not repeat a node, with `cutoff` as a limit on the length. **Warning:** the number of simple paths grows explosively with the size of the graph. Always set `cutoff`, or know the graph is tiny:

```python run
for side in (3, 4, 5):
    square = nx.grid_2d_graph(side, side)
    count = sum(1 for _ in nx.all_simple_paths(square, (0, 0), (side - 1, side - 1)))
    print(side, "x", side, "places:", count, "routes from corner to corner")
```

```text
3 x 3 places: 12 routes from corner to corner
4 x 4 places: 184 routes from corner to corner
5 x 5 places: 8512 routes from corner to corner
```

The count grows from 12 to 184 to 8,512 for each step of one more row and column. One more row and column (6 x 6) gives 1,262,816 routes; counting them took about 52 seconds on the machine that wrote this chapter (*measured in an earlier test run*, so it is not in the block above). A 10 x 10 grid has more routes than anyone could ever count.

### 5.4 Negative weights and "no best answer"

Dijkstra's algorithm needs all weights to be non-negative. If some edges are **negative** (a discount, a refund, a gain), use Bellman-Ford:

```python run
cash = nx.DiGraph()
cash.add_weighted_edges_from([("A", "B", 4), ("A", "C", 2), ("C", "B", -3), ("B", "D", 2)])
print(nx.bellman_ford_path(cash, "A", "D"), nx.bellman_ford_path_length(cash, "A", "D"))

cash.add_edge("D", "C", weight=-1)                   # now the loop C -> B -> D -> C costs -3 + 2 - 1 = -2
try:
    nx.bellman_ford_path(cash, "A", "D")
except nx.NetworkXUnbounded as error:
    print("unbounded:", error)
```

```text
['A', 'C', 'B', 'D'] 1
unbounded: Negative cycle detected.
```

A **negative cycle** (a loop whose edge weights add up below zero) has no shortest path: you could go round it for ever and keep lowering the cost. networkx detects it and raises `NetworkXUnbounded`.

### 5.5 Distances between all pairs, and the "size" of a graph

```python run
town = CITY.subgraph(nx.node_connected_component(CITY, "Home"))
table = dict(nx.all_pairs_dijkstra_path_length(town, weight="weight"))
print("Park to Hospital:", table["Park"]["Hospital"])

print("eccentricity (distance to the farthest place, in roads):", nx.eccentricity(town))
print("diameter:", nx.diameter(town), " radius:", nx.radius(town), " centre:", nx.center(town))
print("average roads between two places:", round(nx.average_shortest_path_length(town), 2))
```

```text
Park to Hospital: 14
eccentricity (distance to the farthest place, in roads): {'Home': 4, 'Park': 3, 'Market': 3, 'School': 2, 'Station': 2, 'Library': 3, 'Hospital': 4}
diameter: 4  radius: 2  centre: ['School', 'Station']
average roads between two places: 1.81
```

The **eccentricity** of a node is the distance to the node farthest from it. The **diameter** is the largest eccentricity (the two places that are farthest apart), the **radius** the smallest, and the **centre** is the set of nodes with the smallest eccentricity: the best place for a hospital if you only count the number of roads. These work only on a **connected** graph, which is why we took the `town` subgraph first; on `CITY` itself they would raise `NetworkXError`.

### 5.6 A* with a guess

On a map you often know the straight-line distance to the goal. **A\*** uses that guess to search less. On a grid you can use the Manhattan distance (rows plus columns):

```python run
grid = nx.grid_2d_graph(4, 4)                         # nodes are (row, column) tuples
grid.remove_nodes_from([(1, 1), (1, 2), (2, 1)])       # walls

def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

route = nx.astar_path(grid, (0, 0), (3, 3), heuristic=manhattan)
print(len(route) - 1, "steps:", route)
```

```text
6 steps: [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3)]
```

`astar_path` returns the same **optimal** answer as Dijkstra as long as the guess never over-estimates the true distance (here the Manhattan distance is never more than the real number of steps). A bad guess gives a wrong answer, not just a slow one.

> **Predict the output.** In `cash` (before the negative cycle was added, so `A->B 4`, `A->C 2`, `C->B -3`, `B->D 2`), what is the cheapest cost from `A` to `D`, and which route does it take? Would plain `shortest_path(cash, "A", "D", weight="weight")` also be right?

<details><summary>Answer</summary>

The route `A -> C -> B -> D` costs 2 - 3 + 2 = **1**; the direct `A -> B -> D` would cost 6. On this small graph the default `shortest_path(..., weight="weight")` also returns the right route, but only by luck: it uses **Dijkstra's method**, whose guarantee assumes **no negative weights**, and with negative edges it can give a wrong answer on other graphs. Ask for `method="bellman-ford"` (or call `bellman_ford_path`) whenever a weight may be negative.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "On the city map, draw the road lengths on the lines. Highlight in blue the route Home-Market-Station-Library (3 roads, 15 km) and in orange Home-Park-School-Station-Library (4 roads, 14 km). Add a label under each: 'fewest roads' and 'fewest kilometres'. Then add a small legend: 'shortest_path(G, a, b) counts roads; shortest_path(G, a, b, weight=\"weight\") adds kilometres'."

## 6. Pieces, bridges and the cheapest network

### 6.1 Connected components

A **connected component** is a piece of the graph in which every node can reach every other. The town and the farm are two pieces:

```python run
pieces = list(nx.connected_components(CITY))             # a generator of sets, made into a list
print([sorted(p) for p in sorted(pieces, key=len, reverse=True)])
print("how many:", nx.number_connected_components(CITY), "  connected?", nx.is_connected(CITY))
print("piece of Mill:", sorted(nx.node_connected_component(CITY, "Mill")))

biggest = max(nx.connected_components(CITY), key=len)
town_only = CITY.subgraph(biggest).copy()               # an independent graph of the biggest piece
print(town_only.number_of_nodes(), "nodes in the biggest piece")
```

```text
[['Home', 'Hospital', 'Library', 'Market', 'Park', 'School', 'Station'], ['Farm', 'Mill']]
how many: 2   connected? False
piece of Mill: ['Farm', 'Mill']
7 nodes in the biggest piece
```

`is_connected` raises `NetworkXPointlessConcept` on an **empty** graph (there is nothing to be connected). `connected_components` is for undirected graphs only; for directed ones see the next section.

### 6.2 Directed graphs: weak and strong

In a `DiGraph`, "connected" has two meanings. **Weakly connected**: connected if you ignore the arrows. **Strongly connected**: you can get from any node to any other **following the arrows**. A one-way street system makes the difference clear:

```python run
streets = nx.DiGraph([("A", "B"), ("B", "C"), ("C", "A"), ("C", "D")])       # A,B,C loop; D is a dead end

print("weakly :", [sorted(c) for c in nx.weakly_connected_components(streets)])
print("strongly:", sorted(sorted(c) for c in nx.strongly_connected_components(streets)))
print(nx.is_weakly_connected(streets), nx.is_strongly_connected(streets))

summary = nx.condensation(streets)           # shrink every strong piece to one node
print("condensation:", list(summary.edges), "members:", {n: sorted(d["members"]) for n, d in summary.nodes(data=True)})
```

```text
weakly : [['A', 'B', 'C', 'D']]
strongly: [['A', 'B', 'C'], ['D']]
True False
condensation: [(1, 0)] members: {0: ['D'], 1: ['A', 'B', 'C']}
```

`condensation` replaces each strongly connected piece by one node (networkx chooses the numbers; the `members` data says who is inside). The result is always a **DAG** (a directed graph with no cycle), which is why this trick is used to turn a graph with cycles into one you can order (section 7).

### 6.3 Weak points: articulation points and bridges

A road network has places and roads that, if they close, **cut the network in two**:

```python run
town = CITY.subgraph(nx.node_connected_component(CITY, "Home"))
print("critical junctions (articulation points):", sorted(nx.articulation_points(town)))
print("critical roads (bridges):", sorted(nx.bridges(town)))
print("pieces of the 2-connected parts:", [sorted(c) for c in nx.biconnected_components(town)])

before = nx.number_connected_components(town)
without = town.copy()
without.remove_edge("Library", "Hospital")
print("pieces before / after closing Library-Hospital:", before, "/", nx.number_connected_components(without))
```

```text
critical junctions (articulation points): ['Library']
critical roads (bridges): [('Library', 'Hospital')]
pieces of the 2-connected parts: [['Hospital', 'Library'], ['Home', 'Library', 'Market', 'Park', 'School', 'Station']]
pieces before / after closing Library-Hospital: 1 / 2
```

An **articulation point** is a node whose removal splits its piece. A **bridge** is an edge whose removal does. `Library` is a critical junction because `Hospital` hangs from it alone, and the road `Library-Hospital` is a bridge for the same reason. A good network has none. `nx.minimum_node_cut(G, s, t)` and `nx.node_connectivity(G)` tell you how many nodes would have to fail to cut two places apart.

### 6.4 The cheapest way to connect everything: spanning trees

You want to lay cable to every place in the town using as little cable as possible. A **minimum spanning tree** keeps just enough roads to connect all nodes, with the smallest total length:

```python run
mst = nx.minimum_spanning_tree(town, weight="weight")                 # Kruskal by default
print(sorted(mst.edges(data="weight")))
print("total:", mst.size(weight="weight"), "km of", town.size(weight="weight"), "km of roads")
print("a tree?", nx.is_tree(mst), "-", mst.number_of_edges(), "edges for", mst.number_of_nodes(), "nodes")
```

```text
[('Home', 'Market', 2), ('Home', 'Park', 4), ('Library', 'Hospital', 4), ('Park', 'School', 5), ('School', 'Station', 2), ('Station', 'Library', 3)]
total: 20.0 km of 44.0 km of roads
a tree? True - 6 edges for 7 nodes
```

`size(weight="weight")` adds the weights of all edges (`number_of_edges()` would count them). A spanning tree of *n* nodes always has *n - 1* edges. `algorithm="prim"` and `"boruvka"` exist as options, and `maximum_spanning_tree` flips the question. On a graph with several pieces you get a **spanning forest** (a tree for each piece).

> **Try it.** `CITY` also contains `Farm` and `Mill`. What does `nx.minimum_spanning_tree(CITY)` return for them, and what happens to `nx.diameter(CITY)`?

<details><summary>Answer</summary>

`minimum_spanning_tree(CITY)` returns a **forest**: the 6 edges of the town's tree **and** the single edge `Farm-Mill` (there is no cheaper way to connect them, and nothing connects them to the town). `nx.diameter(CITY)` raises `NetworkXError`, because the diameter needs a connected graph; take a connected component first, as `town` does.

</details>

## 7. Cycles and ordering tasks

### 7.1 Is there a cycle, and where?

A **cycle** is a way to start at a node and come back to it without repeating an edge. In a task graph a cycle means "A needs B and B needs A": an impossible plan. Here is a small study plan, with the number of days each topic takes written on the arrow that leaves it:

```python run
PLAN = nx.DiGraph()
PLAN.add_weighted_edges_from([
    ("basics", "functions", 5), ("basics", "collections", 5),
    ("functions", "files", 4), ("collections", "files", 3),
    ("functions", "testing", 4), ("files", "project", 3), ("testing", "project", 2),
], weight="days")

print("is a DAG (no cycle)?", nx.is_directed_acyclic_graph(PLAN))

PLAN.add_edge("project", "basics", days=1)      # "the project teaches you the basics" - a loop!
print("is a DAG now?      ", nx.is_directed_acyclic_graph(PLAN))
print("one cycle found:   ", nx.find_cycle(PLAN, source="basics"))
cycles = sorted(sorted(c) for c in nx.simple_cycles(PLAN))
print("all simple cycles:", len(cycles), cycles)

PLAN.remove_edge("project", "basics")           # remove it again for the next examples
```

```text
is a DAG (no cycle)? True
is a DAG now?       False
one cycle found:    [('basics', 'functions'), ('functions', 'files'), ('files', 'project'), ('project', 'basics')]
all simple cycles: 3 [['basics', 'collections', 'files', 'project'], ['basics', 'files', 'functions', 'project'], ['basics', 'functions', 'project', 'testing']]
```

- `is_directed_acyclic_graph` answers yes/no. A **DAG** (directed acyclic graph) is exactly a graph of tasks that can be done in some order.
- `find_cycle` returns **one** cycle as a list of edges, or raises `NetworkXNoCycle` if there is none.
- `simple_cycles` generates **all** cycles (take care: on a big graph there can be a huge number, like `all_simple_paths`).
- For an **undirected** graph the question is "which loops would I walk around?", and `nx.cycle_basis(G)` returns a small set of cycles from which all the others are made.

### 7.2 A valid order: topological sort

If there is no cycle, you can line the tasks up so that **every task comes after the tasks it depends on**. That is a **topological order** (dsa.12 section 7 builds it with Kahn's algorithm):

```python run
print("one valid order:", list(nx.topological_sort(PLAN)))
print("rounds (everything in a round can be done in parallel):")
for number, round_ in enumerate(nx.topological_generations(PLAN), start=1):
    print("  round", number, sorted(round_))
print("smallest-name-first:", list(nx.lexicographical_topological_sort(PLAN)))
```

```text
one valid order: ['basics', 'functions', 'collections', 'testing', 'files', 'project']
rounds (everything in a round can be done in parallel):
  round 1 ['basics']
  round 2 ['collections', 'functions']
  round 3 ['files', 'testing']
  round 4 ['project']
smallest-name-first: ['basics', 'collections', 'functions', 'files', 'testing', 'project']
```

- `topological_sort` gives **one** valid order. There are usually many; which one you get depends on the insertion order, so do not depend on it.
- `topological_generations` groups the tasks into **rounds**: round 1 has nodes with no dependency, round 2 has those that only need round 1, and so on. If you have enough helpers, **the number of rounds is the minimum number of steps**.
- `lexicographical_topological_sort` is the same with a **tie-breaker** (alphabetical by default, or `key=`), so that the order is **stable and repeatable**. Use it when the output goes into a file or a test.

If you ask for an order of a graph with a cycle, you get an error that tells you something is wrong with the plan, not with your code:

```python run
PLAN.add_edge("project", "basics", days=1)
try:
    list(nx.topological_sort(PLAN))
except nx.NetworkXUnfeasible as error:
    print("cannot order:", error)
PLAN.remove_edge("project", "basics")
```

```text
cannot order: Graph contains a cycle or graph changed during iteration
```

Note the `list(...)`: `topological_sort` is a **generator**, so the error only appears when you start to loop. A bare `nx.topological_sort(PLAN)` in a `try` block would raise nothing.

### 7.3 The longest path: the critical path

If the helpers work in parallel, the project takes as long as its **longest chain** of dependent tasks. That chain is the **critical path**: any delay on it delays everything.

```python run
critical = nx.dag_longest_path(PLAN, weight="days")
print("critical path:", critical)
print("total days   :", nx.dag_longest_path_length(PLAN, weight="days"))
```

```text
critical path: ['basics', 'functions', 'files', 'project']
total days   : 12
```

`dag_longest_path` works only on a DAG (on a graph with cycles "longest" has no meaning). It visits the nodes in topological order and keeps the best total so far, which is why it is **fast on a DAG** even though the longest path in a general graph is a famously hard problem.

Two more tools for DAGs: `nx.transitive_closure(G)` adds an edge for **every** "can reach" pair, and `nx.transitive_reduction(G)` removes every edge that is implied by a longer route, leaving the **smallest graph with the same reachability**. Reduction is how you tidy a dependency diagram:

```python run
redundant = nx.DiGraph([("a", "b"), ("b", "c"), ("a", "c")])         # a->c is implied by a->b->c
print(sorted(nx.transitive_reduction(redundant).edges))
```

```text
[('a', 'b'), ('b', 'c')]
```

> **Predict the output.** In `PLAN`, how many rounds does `topological_generations` produce, and what is the length of the critical path in days?

<details><summary>Answer</summary>

Look at the output above: the rounds are `basics`; `collections` and `functions`; `files` and `testing`; `project`. That is **4 rounds**, so even with unlimited helpers the plan needs at least 4 steps. The critical path is `basics -> functions -> files -> project`: 5 + 4 + 3 = **12 days**. The other two chains are shorter (through `testing`: 5 + 4 + 2 = 11; through `collections`: 5 + 3 + 3 = 11), so a delay of one day there would not move the end date, but a delay on the critical path moves it by a day. The number of rounds counts **steps**; the critical path counts **days**. They can disagree: a plan with 3 rounds can still take months if one task is long.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw the study plan as a left-to-right diagram of boxes and arrows: basics -> functions (5 days), basics -> collections (5), functions -> files (4), collections -> files (3), functions -> testing (4), files -> project (3), testing -> project (2). Group the boxes into four vertical columns labelled 'round 1' to 'round 4' (topological generations). Draw the critical path (the chain with the largest total of days) with a thick red line and write its total in days at the end. Then add a dotted arrow project -> basics and mark the loop with a red cross and the words 'cycle: no valid order'."

## 8. Who matters? Measuring a graph

Sometimes the question is not a route but **importance**: which web page, person, road junction or server matters most? Several centrality measures answer slightly different versions of that question. We use a small real social network that **ships inside networkx** (no download): Zachary's karate club, the standard test graph of 34 members and 78 friendships.

### 8.1 Four ways to be important

```python run
club = nx.karate_club_graph()
print(club.number_of_nodes(), "members,", club.number_of_edges(), "friendships")

def top(scores, n=3):
    return [(node, round(value, 3)) for node, value in sorted(scores.items(), key=lambda item: (-item[1], item[0]))[:n]]

print("degree centrality     :", top(nx.degree_centrality(club)))
print("betweenness centrality:", top(nx.betweenness_centrality(club)))
print("closeness centrality  :", top(nx.closeness_centrality(club)))
print("pagerank              :", top(nx.pagerank(club)))
```

```text
34 members, 78 friendships
degree centrality     : [(33, 0.515), (0, 0.485), (32, 0.364)]
betweenness centrality: [(0, 0.438), (33, 0.304), (32, 0.145)]
closeness centrality  : [(0, 0.569), (2, 0.559), (33, 0.55)]
pagerank              : [(33, 0.097), (0, 0.089), (32, 0.076)]
```

| Measure | It asks | Large for |
|---|---|---|
| Degree | how many direct friends? | the best-connected node |
| Betweenness | how many shortest routes between *other* pairs pass through me? | a **bridge person** or junction whose loss would hurt |
| Closeness | how few steps to everybody else? | a node in the **middle** of the graph |
| PageRank | how important are the nodes that point to me? | a node linked from important nodes (the idea behind web search) |

The numbers are **scaled** by default (degree, betweenness and closeness fall between 0 and 1; PageRank scores add up to 1) so that graphs of different sizes can be compared roughly. All of them return a **dictionary** `node -> score`, so `max(scores, key=scores.get)` gives the winner. On a `DiGraph`, `in_degree_centrality` and `out_degree_centrality` split the first one.

Betweenness exists for **edges** too (`edge_betweenness_centrality`): the road everyone's shortest routes cross. For big graphs, add `k=100` to estimate from a sample, with `seed=` to make it repeatable.

### 8.2 Clusters: triangles, clustering and communities

```python run
print("triangles through member 0:", nx.triangles(club, 0))
print("clustering of member 0   :", round(nx.clustering(club, 0), 3))
print("average clustering        :", round(nx.average_clustering(club), 3))
print("transitivity              :", round(nx.transitivity(club), 3))

groups = nx.community.greedy_modularity_communities(club)
print("communities found:", len(groups), "sizes:", sorted((len(g) for g in groups), reverse=True))
```

```text
triangles through member 0: 18
clustering of member 0   : 0.15
average clustering        : 0.571
transitivity              : 0.256
communities found: 3 sizes: [17, 9, 8]
```

The **clustering coefficient** of a node is the share of its friends who are also friends with each other (1.0 means all of them: a tight group). **Transitivity** is the same idea for the whole graph ("a friend of my friend is my friend"). **Communities** are groups that are densely linked inside and loosely linked outside: `greedy_modularity_communities` is a standard method, and the module `nx.community` has others (`louvain_communities`, `label_propagation_communities`). Different methods and different seeds can split the same graph differently: communities are a **model of the graph, not a fact in it**.

### 8.3 The k-core, and the odd and the even

Two small tools that answer common questions:

```python run
core = nx.k_core(club, k=4)                                # the part where everyone has at least 4 friends inside it
print("4-core members:", sorted(core.nodes))
print("core number of member 0:", nx.core_number(club)[0])

square = nx.cycle_graph(4)                                 # 0-1-2-3-0
triangle = nx.cycle_graph(3)
print("square two-colourable (bipartite)?", nx.is_bipartite(square), "  triangle?", nx.is_bipartite(triangle))
print("colouring of the square:", nx.bipartite.color(square))
```

```text
4-core members: [0, 1, 2, 3, 7, 8, 13, 30, 32, 33]
core number of member 0: 4
square two-colourable (bipartite)? True   triangle? False
colouring of the square: {0: 1, 1: 0, 3: 0, 2: 1}
```

A graph is **bipartite** if its nodes can be split in two groups with every edge going **between** the groups: students and courses, workers and jobs. An odd cycle (like a triangle) makes that impossible. It is the same idea as colouring a map with two colours.

### 8.4 Flow and matching

Two classic problems have ready answers. **Maximum flow**: how much can I send from a source to a sink when each edge has a **capacity**? **Matching**: how do I pair workers and jobs, each pair allowed by an edge, so that as many jobs as possible are done?

```python run
pipes = nx.DiGraph()
pipes.add_edge("source", "a", capacity=3)
pipes.add_edge("source", "b", capacity=2)
pipes.add_edge("a", "b", capacity=1)
pipes.add_edge("a", "sink", capacity=2)
pipes.add_edge("b", "sink", capacity=3)

value, flow = nx.maximum_flow(pipes, "source", "sink")
print("maximum flow:", value)
print("on each pipe:", {u: dict(v) for u, v in flow.items()})
cut_value, (reachable, other_side) = nx.minimum_cut(pipes, "source", "sink")
print("minimum cut :", cut_value, "separates", sorted(reachable), "from", sorted(other_side))

jobs = nx.Graph([("Ana", "web"), ("Ana", "data"), ("Ben", "web"), ("Cy", "data")])
matching = nx.bipartite.maximum_matching(jobs, top_nodes={"Ana", "Ben", "Cy"})
print("who does what:", {k: v for k, v in sorted(matching.items()) if k in {"Ana", "Ben", "Cy"}})
```

```text
maximum flow: 5
on each pipe: {'source': {'a': 3, 'b': 2}, 'a': {'b': 1, 'sink': 2}, 'b': {'sink': 3}, 'sink': {}}
minimum cut : 5 separates ['a', 'b', 'source'] from ['sink']
who does what: {'Ana': 'web', 'Cy': 'data'}
```

The **max-flow min-cut theorem** says the largest flow equals the smallest total capacity of edges whose removal cuts source from sink: both numbers above are 5. `bipartite.maximum_matching` returns a dictionary that lists **both directions** (`Ana: web` and `web: Ana`), which is why the example keeps only the worker keys. There are three workers and only two jobs, so one worker (here `Ana`) is left without a job: a matching can never be larger than the smaller side. Tell the function which side is the "top" with `top_nodes`; without it, networkx works the two sides out by itself, and on a graph that is **not connected** it cannot, and raises `AmbiguousSolution`.

## 9. Making, reading and drawing graphs

### 9.1 Ready-made graphs for experiments

You do not always need data. The `generators` build the classic shapes in one call, which is perfect for testing and for learning:

```python run
shapes = {
    "path_graph(5)": nx.path_graph(5),
    "cycle_graph(5)": nx.cycle_graph(5),
    "complete_graph(5)": nx.complete_graph(5),
    "star_graph(4)": nx.star_graph(4),
    "grid_2d_graph(3, 3)": nx.grid_2d_graph(3, 3),
    "balanced_tree(2, 3)": nx.balanced_tree(2, 3),
}
for name, graph in shapes.items():
    print(f"{name:<20} nodes={graph.number_of_nodes():<3} edges={graph.number_of_edges():<3} diameter={nx.diameter(graph)}")
```

```text
path_graph(5)        nodes=5   edges=4   diameter=4
cycle_graph(5)       nodes=5   edges=5   diameter=2
complete_graph(5)    nodes=5   edges=10  diameter=1
star_graph(4)        nodes=5   edges=4   diameter=2
grid_2d_graph(3, 3)  nodes=9   edges=12  diameter=4
balanced_tree(2, 3)  nodes=15  edges=14  diameter=6
```

For **random** graphs always pass `seed=`, so the same program gives the same graph every time:

```python run
r1 = nx.gnp_random_graph(8, 0.3, seed=42)        # 8 nodes, each pair joined with probability 0.3
r2 = nx.gnp_random_graph(8, 0.3, seed=42)
print(sorted(r1.edges) == sorted(r2.edges), r1.number_of_edges(), "edges")
```

```text
True 13 edges
```

The generated random edges depend on the networkx version (the same seed can give a different graph after an upgrade). Use a fixed graph, not a seeded random one, in anything that must stay exactly the same for years.

### 9.2 Reading and writing

A graph is worth little if you cannot save it. networkx writes and reads many formats; the ones you will use are below. The block writes into a temporary folder that is deleted at the end, so nothing is left on your disk:

```python run
import json
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    folder = Path(folder)

    nx.write_weighted_edgelist(town_only, folder / "town.edgelist")
    print((folder / "town.edgelist").read_text(encoding="utf-8").splitlines()[:3])
    again = nx.read_weighted_edgelist(folder / "town.edgelist")
    print("edge list round trip:", sorted(again.edges) == sorted(town_only.edges))

    data = nx.node_link_data(town_only, edges="edges")
    (folder / "town.json").write_text(json.dumps(data), encoding="utf-8")
    loaded = nx.node_link_graph(json.loads((folder / "town.json").read_text(encoding="utf-8")), edges="edges")
    print("json round trip     :", loaded.number_of_edges(), "edges, weights kept:", loaded["Home"]["Park"]["weight"])

    nx.write_graphml(town_only, folder / "town.graphml")
    print("graphml round trip  :", nx.read_graphml(folder / "town.graphml").number_of_nodes(), "nodes")
```

```text
['Home Park 4', 'Home Market 2', 'Park School 5']
edge list round trip: True
json round trip     : 9 edges, weights kept: 4
graphml round trip  : 7 nodes
```

| Format | Functions | Good for | Watch out |
|---|---|---|---|
| Edge list (text) | `write_edgelist`, `read_edgelist`, `write_weighted_edgelist` | simple, human-readable, one edge per line | node names become **text** unless you pass `nodetype=int` |
| JSON (node-link) | `node_link_data`, `node_link_graph` | web apps and APIs; keeps every attribute | name the edge key with `edges="edges"` (older versions called it `"links"`), so files can be shared across versions |
| GraphML / GML | `write_graphml`, `write_gml` | opening the graph in other tools (Gephi, yEd) | attribute values must be simple (numbers, text) |
| Adjacency list | `write_adjlist`, `read_adjlist` | unweighted graphs | no attributes at all |
| Python objects | `nx.to_dict_of_dicts`, `to_pandas_edgelist` | handing the graph to other Python code | |

Do not save a graph with `pickle`: the file is tied to one library version, and **loading a pickle from someone else can run their code**.

### 9.3 Drawing a graph (optional)

networkx does not draw by itself: it prepares **positions** (a *layout*) and lets **matplotlib** paint. The layout functions return a dictionary `node -> (x, y)`. A layout that involves no randomness gives the same numbers every time:

```python run
positions = nx.circular_layout(nx.cycle_graph(4))
print({node: tuple(round(float(c), 2) for c in xy) for node, xy in positions.items()})
```

```text
{0: (1.0, 0.0), 1: (-0.0, 1.0), 2: (-1.0, -0.0), 3: (0.0, -1.0)}
```

Drawing itself is a few lines (this block creates a file in a temporary folder and shows only that it worked; open a window instead with `plt.show()`):

```python run
import matplotlib

matplotlib.use("Agg")                         # draw into memory: no window, so it works anywhere
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(5, 4))
pos = nx.spring_layout(town_only, seed=7)     # a force-directed layout; seed= makes it repeatable
nx.draw_networkx(town_only, pos=pos, ax=ax, node_color="#cfe3ff", node_size=900, font_size=8)
nx.draw_networkx_edge_labels(town_only, pos, edge_labels=nx.get_edge_attributes(town_only, "weight"), ax=ax, font_size=8)
ax.set_axis_off()
with tempfile.TemporaryDirectory() as folder:
    target = Path(folder) / "town.png"
    fig.savefig(target, dpi=80)
    print("PNG written:", target.read_bytes()[:4] == b"\x89PNG")
plt.close(fig)
```

```text
PNG written: True
```

The layouts to know: `spring_layout` (the default; it pushes connected nodes together and unconnected apart; use `seed=`), `circular_layout`, `shell_layout`, `kamada_kawai_layout` (often neater on small graphs), `bipartite_layout` and `planar_layout` (no crossing lines, if the graph allows it). `draw_networkx` has the same options as the pieces `draw_networkx_nodes`, `draw_networkx_edges` and `draw_networkx_labels`, which you call separately when you want to colour nodes by a value or make edges thicker by weight. A picture of more than about 100 nodes is rarely readable: compute first, then draw only the part you want to show.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Show the karate club graph (34 members) as a network picture: size each circle by betweenness centrality and colour it by the community found by greedy modularity. Label members 0 and 33, the two best-connected ones. Next to it draw a small bar chart of the top three members by degree, betweenness, closeness and pagerank, so I can see that the four rankings are similar but not the same."

> **Try it.** Build `nx.complete_graph(4)` and check the number of edges with `number_of_edges()`. What formula gives it for `n` nodes, and what is `nx.density` of every complete graph?

<details><summary>Answer</summary>

Every pair of nodes is joined: `n * (n - 1) / 2` edges, which is 6 for `n = 4`. Since density is "edges divided by the number of possible edges", **every complete graph has density 1.0**, whatever its size. A path graph on 4 nodes has 3 edges, so a density of 0.5.

</details>

## 10. Common traps

Nine surprises, each with a short demonstration. Most come from the same root: networkx is helpful and forgiving, so a mistake often **does not raise an error**: it quietly builds the wrong graph.

### 10.1 A typo is a new node

```python run
trap = nx.Graph([("Home", "Park")])
trap.add_edge("Hmoe", "Market")                 # a typo: Home is not connected to Market
print(sorted(trap.nodes))
print("nodes with no link to Home:", sorted(set(trap.nodes) - nx.node_connected_component(trap, "Home")))
```

```text
['Hmoe', 'Home', 'Market', 'Park']
nodes with no link to Home: ['Hmoe', 'Market']
```

`add_edge` never complains about an unknown name, because creating it is its job. When the names come from data, **check them first** (`if name not in graph`), or build the graph from a clean list of nodes you trust. An unexpected number of connected components is the usual symptom.

### 10.2 Changing a graph while looping over it

```python run
trap = nx.path_graph(3)
try:
    for node in trap.nodes:
        trap.add_edge(node, node + 10)
except RuntimeError as error:
    print("RuntimeError:", error)

trap = nx.path_graph(3)
for node in list(trap.nodes):                  # a snapshot: safe to change the graph inside the loop
    trap.add_edge(node, node + 10)
print(sorted(trap.nodes))
```

```text
RuntimeError: dictionary changed size during iteration
[0, 1, 2, 10, 11, 12]
```

`G.nodes`, `G.edges` and `G.adj` are **live views** (section 2.5). Loop over `list(G.nodes)` when the loop body adds or removes nodes or edges.

### 10.3 Views are read-only

```python run
frame = CITY.subgraph(["Home", "Park"])
try:
    frame.add_edge("Home", "Zoo")
except nx.NetworkXError as error:
    print("NetworkXError:", error)
editable = frame.copy()
editable.add_edge("Home", "Zoo")
print(sorted(editable.nodes))
```

```text
NetworkXError: Frozen graph can't be modified
['Home', 'Park', 'Zoo']
```

Call `.copy()` when you want a subgraph you can change. (`restricted_view` and `subgraph_view` make cheap read-only views, which section 12 uses to hide closed roads without copying the graph.)

### 10.4 Generators are used up

```python run
parts = nx.connected_components(CITY)
print(len(list(parts)), len(list(parts)))        # the second pass finds nothing left
```

```text
2 0
```

`connected_components`, `bfs_edges`, `all_simple_paths`, `topological_sort` and many more return **generators**: one pass only. If you need the answer twice, store it: `parts = list(...)`.

### 10.5 `1` is not `"1"`

```python run
from_text = nx.parse_edgelist(["1 2", "2 3"])                    # no nodetype: the names stay text
print(sorted(from_text.nodes), 1 in from_text, "1" in from_text)
as_numbers = nx.parse_edgelist(["1 2", "2 3"], nodetype=int)
print(sorted(as_numbers.nodes), 1 in as_numbers)
```

```text
['1', '2', '3'] False True
[1, 2, 3] True
```

After reading a file, the nodes are **text** unless you say otherwise, and `1 in G` is `False`. The same happens with JSON, where object keys are always text.

### 10.6 Edge order in an undirected graph

```python run
undirected = nx.Graph([(2, 1)])
print(list(undirected.edges), undirected.has_edge(1, 2))
print({frozenset(edge) for edge in undirected.edges} == {frozenset((1, 2))})
```

```text
[(2, 1)] True
True
```

The edge is stored as it was first added, and `edges` may show `(2, 1)` or `(1, 2)`. When you **compare** edge lists from two graphs, compare sets of `frozenset` pairs or sorted pairs, never the raw tuples.

### 10.7 A missing weight counts as 1

```python run
mixed = nx.Graph()
mixed.add_edge("a", "b", weight=10)
mixed.add_edge("b", "c")                                  # no weight given
print(nx.shortest_path_length(mixed, "a", "c", weight="weight"))
```

```text
11
```

The total is 11, not an error: an edge without the attribute is treated as weight **1**. If a missing weight means bad data, check it: `[e for e in G.edges(data="weight") if e[2] is None]`.

### 10.8 Nodes must be hashable

```python run
try:
    nx.Graph().add_node([1, 2])
except TypeError as error:
    print("TypeError:", error)
print(nx.Graph([((1, 2), (2, 3))]).number_of_nodes(), "tuples work fine as nodes")
```

```text
TypeError: cannot use 'list' as a dict key (unhashable type: 'list')
2 tuples work fine as nodes
```

Use a **tuple** where you want a list as a name. Remember that a node `"1"` and a node `1` are different, and that `None` is not allowed as a node.

### 10.9 Slow by design

Do not call `shortest_path` in a loop over every pair: ask once for `all_pairs_dijkstra_path_length`, or use `single_source_dijkstra` for one start. Do not call `all_simple_paths` or `simple_cycles` on a big graph (section 5.3). Do not rebuild a graph inside a loop when `G.copy()` or a view would do. And for a graph that does not fit in memory, networkx is the wrong tool.

> **Predict the output.** `g = nx.Graph([("a", "b")]); g.add_edge("b", "a", weight=5); print(g.number_of_edges(), g["a"]["b"])`. What is printed?

<details><summary>Answer</summary>

`1 {'weight': 5}`. In an undirected graph `("b", "a")` is the **same edge** as `("a", "b")`, so the second call does not add an edge; it **updates the attributes** of the first, which now has a weight. (In a `DiGraph`, `b -> a` would be a second edge; in a `MultiGraph`, too.)

</details>

## 11. The controls on one page

Every function of this chapter, grouped by the question you are asking. `G` is a graph, `u` and `v` are nodes. "Returns" says what you get back; **gen** means a generator (one pass), **view** a live view.

### 11.1 Build and change

| Call | Returns | Notes |
|---|---|---|
| `nx.Graph()`, `DiGraph()`, `MultiGraph()`, `MultiDiGraph()` | a new empty graph | pass a list of edges, a dict of lists, or another graph to fill it |
| `G.add_node(n, **attrs)`, `add_nodes_from(it)` | None | existing node: attributes are updated |
| `G.add_edge(u, v, **attrs)`, `add_edges_from(it)` | None (`MultiGraph`: the key) | creates missing nodes; same pair again updates |
| `G.add_weighted_edges_from([(u, v, w)])` | None | `weight=` names the attribute |
| `G.remove_node(n)`, `remove_edge(u, v)` | None | raise `NetworkXError` if missing |
| `G.remove_nodes_from(it)`, `remove_edges_from(it)` | None | silently skip missing ones |
| `G.clear()` | None | removes everything |
| `G.copy()`, `G.subgraph(nodes).copy()` | a new graph | the plain `subgraph` is a read-only view |
| `nx.relabel_nodes(G, mapping)` | a copy with new names | `copy=False` changes `G` itself |
| `G.reverse()` | `DiGraph` with arrows flipped | |
| `G.to_undirected()`, `G.to_directed()` | a new graph | |
| `nx.compose(G, H)`, `nx.union(G, H)` | a merged graph | `union` needs distinct node names |
| `nx.parse_edgelist(lines, nodetype=, data=)` | a graph | text with no types: say what each column is |
| `nx.from_pandas_edgelist(df, src, dst, edge_attr=)` | a graph | and `to_pandas_edgelist(G)` back |
| `nx.from_dict_of_lists(d)`, `to_dict_of_lists(G)` | graph, dict | the adjacency list of dsa.12 |
| `nx.from_numpy_array(a)`, `to_numpy_array(G, nodelist=)` | graph, array | the adjacency matrix |

### 11.2 Look at it

| Call | Returns | Notes |
|---|---|---|
| `G.nodes`, `G.edges`, `G.adj` | view | `data=True` or `data="weight"` adds attributes |
| `G.neighbors(n)`, `G.successors(n)`, `G.predecessors(n)` | iterator | `neighbors` of a `DiGraph` = successors |
| `G.degree`, `G.in_degree`, `G.out_degree` | view of `(node, count)` | `weight="weight"` gives the sum of weights |
| `G.number_of_nodes()`, `G.number_of_edges()`, `len(G)`, `G.size(weight=)` | int / float | `size` with a weight is the sum of weights |
| `n in G`, `G.has_node(n)`, `G.has_edge(u, v)` | bool | |
| `G[u][v]`, `G.get_edge_data(u, v)` | dict of attributes | `get_edge_data` gives None if missing |
| `G.nodes[n]`, `G.graph` | dict | node attributes, graph attributes |
| `nx.density(G)`, `nx.is_tree(G)`, `nx.is_connected(G)` | float / bool | `is_connected` needs a non-empty undirected graph |
| `nx.isolates(G)`, `nx.number_of_isolates(G)` | iterator / int | nodes with no edge |
| `nx.generate_network_text(G)` | iterator of lines | a text picture, best for trees and DAGs |

### 11.3 Walk and reach

| Call | Returns | Notes |
|---|---|---|
| `nx.bfs_edges(G, s)`, `bfs_tree`, `bfs_predecessors`, `bfs_successors`, `bfs_layers` | gen / graph / gen | `depth_limit=` stops early |
| `nx.dfs_edges(G, s)`, `dfs_tree`, `dfs_preorder_nodes`, `dfs_postorder_nodes` | gen / graph | no recursion limit |
| `nx.descendants(G, n)`, `nx.ancestors(G, n)` | set | directed graphs |
| `nx.has_path(G, u, v)` | bool | raises `NodeNotFound` for an unknown name |

### 11.4 Paths and distances

| Call | Returns | Notes |
|---|---|---|
| `nx.shortest_path(G, u, v, weight=None)` | list of nodes | **no weight = count edges** |
| `nx.shortest_path_length(G, u, v, weight=None)` | number | same rule |
| `nx.dijkstra_path`, `dijkstra_path_length` | list / number | weights must not be negative |
| `nx.single_source_dijkstra(G, s)` | `(distances, paths)` | to every reachable node |
| `nx.multi_source_dijkstra_path_length(G, sources)` | dict | distance to the nearest source |
| `nx.bellman_ford_path`, `bellman_ford_path_length` | list / number | allows negative weights; `NetworkXUnbounded` on a negative cycle |
| `nx.all_shortest_paths(G, u, v)` | gen | all ties |
| `nx.shortest_simple_paths(G, u, v, weight=)` | gen | best first; use `islice` for the first k |
| `nx.all_simple_paths(G, u, v, cutoff=)` | gen | explodes on big graphs |
| `nx.astar_path(G, u, v, heuristic=)` | list | the guess must never over-estimate |
| `nx.path_weight(G, path, "weight")` | number | the total of a path you hold |
| `nx.all_pairs_dijkstra_path_length(G)` | gen of `(node, dict)` | |
| `nx.eccentricity`, `diameter`, `radius`, `center` | dict / number / list | connected graphs only |
| `nx.average_shortest_path_length(G)` | float | connected graphs only |

### 11.5 Pieces, weak points, cheapest network

| Call | Returns | Notes |
|---|---|---|
| `nx.connected_components(G)` | gen of sets | undirected |
| `nx.number_connected_components(G)`, `node_connected_component(G, n)` | int / set | |
| `nx.weakly_connected_components`, `strongly_connected_components` | gen of sets | directed |
| `nx.is_weakly_connected`, `is_strongly_connected` | bool | |
| `nx.condensation(G)` | a DAG | one node per strong piece, with `members` |
| `nx.articulation_points(G)`, `nx.bridges(G)` | gen | nodes / edges whose loss splits a piece |
| `nx.biconnected_components(G)` | gen of sets | |
| `nx.node_connectivity(G)`, `minimum_node_cut(G, u, v)` | int / set | how many nodes must fail |
| `nx.minimum_spanning_tree(G, weight=)`, `maximum_spanning_tree` | graph | a forest if not connected |

### 11.6 Cycles and order

| Call | Returns | Notes |
|---|---|---|
| `nx.is_directed_acyclic_graph(G)` | bool | |
| `nx.find_cycle(G, source=)` | list of edges | `NetworkXNoCycle` if none |
| `nx.simple_cycles(G)`, `nx.cycle_basis(G)` | gen / list | `cycle_basis`: undirected |
| `nx.topological_sort(G)` | gen | `NetworkXUnfeasible` on a cycle |
| `nx.topological_generations(G)` | gen of lists | the parallel rounds |
| `nx.lexicographical_topological_sort(G, key=)` | gen | a stable order |
| `nx.dag_longest_path(G, weight=)`, `dag_longest_path_length` | list / number | the critical path |
| `nx.transitive_closure(G)`, `transitive_reduction(G)` | graph | all reachability / the smallest equal graph |

### 11.7 Importance, groups, flow

| Call | Returns | Notes |
|---|---|---|
| `nx.degree_centrality`, `closeness_centrality`, `betweenness_centrality`, `pagerank` | dict node -> score | `k=` and `seed=` estimate on big graphs |
| `nx.edge_betweenness_centrality(G)` | dict edge -> score | the busiest road |
| `nx.triangles`, `nx.clustering`, `nx.average_clustering`, `nx.transitivity` | dict / float | how tight the groups are |
| `nx.community.greedy_modularity_communities(G)` | list of sets | also `louvain_communities`, `label_propagation_communities` |
| `nx.k_core(G, k=)`, `nx.core_number(G)` | graph / dict | |
| `nx.is_bipartite(G)`, `nx.bipartite.color(G)` | bool / dict | two groups with edges only between them |
| `nx.maximum_flow(G, s, t)`, `nx.minimum_cut(G, s, t)` | `(value, flow)` / `(value, partition)` | edges need `capacity=` |
| `nx.bipartite.maximum_matching(G, top_nodes=)` | dict | both directions in one dict |

### 11.8 Make, save, draw

| Call | Returns | Notes |
|---|---|---|
| `nx.path_graph(n)`, `cycle_graph`, `complete_graph`, `star_graph`, `grid_2d_graph(r, c)`, `balanced_tree(r, h)` | a graph | the classic shapes |
| `nx.gnp_random_graph(n, p, seed=)` | a graph | always pass a seed |
| `nx.karate_club_graph()` | a graph | a 34-member practice network inside the library |
| `nx.write_weighted_edgelist`, `read_weighted_edgelist` | file | text, one edge per line |
| `nx.node_link_data(G, edges="edges")`, `node_link_graph(d, edges="edges")` | dict / graph | for JSON |
| `nx.write_graphml`, `read_graphml`; `write_gml`, `read_gml` | file | for other tools |
| `nx.circular_layout`, `spring_layout(seed=)`, `shell_layout`, `kamada_kawai_layout` | dict node -> `(x, y)` | |
| `nx.draw_networkx(G, pos=, ax=)`, `draw_networkx_edge_labels` | None | needs matplotlib |
| `nx.restricted_view(G, nodes, edges)`, `nx.subgraph_view(G, filter_node=, filter_edge=)` | read-only view | hide parts without copying |

### 11.9 The exceptions

| Exception | Raised when |
|---|---|
| `nx.NetworkXException` | the base of all the others: catch this for "anything from the library" |
| `nx.NetworkXError` | a general mistake: removing a missing node, a disconnected graph for `diameter`, changing a frozen view |
| `nx.NodeNotFound` | a node name you gave is not in the graph |
| `nx.NetworkXNoPath` | both nodes exist but no path joins them |
| `nx.NetworkXNoCycle` | `find_cycle` found none |
| `nx.NetworkXUnfeasible` | topological sort of a graph with a cycle |
| `nx.NetworkXUnbounded` | a negative cycle makes "shortest" meaningless |
| `nx.NetworkXPointlessConcept` | a question about an empty graph (`is_connected(nx.Graph())`) |
| `nx.NetworkXNotImplemented` | the function does not support this kind of graph (components of a `DiGraph`) |

## 12. Three projects

Each project uses the controls of the chapter and adds a few lines of your own. They are written as functions that **return data** and one function that prints, so you can reuse them (and test them, as in core.19).

### 12.1 Project: a route finder with blocked roads

**The goal.** Given a text map of roads, find the shortest route between two places, **even when some roads are closed**. Say clearly when there is no route, and tell the driver which of the roads on the route would hurt most if it closed.

**The plan.**

1. `load_map(text)`: text lines `place place km` become a graph with a `km` weight.
2. `plan_route(road_map, start, goal, closed)`: a **read-only view** hides the closed roads (no copy); the shortest path runs on the view; unknown places and "no route" come back as a message, not a crash.
3. `what_if_closed(road_map, route)`: for each road on the route, how much longer would the best route be without it?
4. `show(...)`: one place for printing.

```python run
MAP_TEXT = """# place place km
Home Park 4
Home Market 2
Park School 5
Market School 8
Market Station 10
School Station 2
School Library 6
Station Library 3
Library Hospital 4
"""


def load_map(text):
    return nx.parse_edgelist(text.splitlines(), nodetype=str, data=(("km", float),))   # '#' lines are comments


def plan_route(road_map, start, goal, closed=()):
    for place in (start, goal):
        if place not in road_map:
            return {"ok": False, "why": f"unknown place: {place}"}
    usable = nx.restricted_view(road_map, [], list(closed))           # a view: nothing is copied or changed
    try:
        route = nx.shortest_path(usable, start, goal, weight="km")
    except nx.NetworkXNoPath:
        return {"ok": False, "why": f"no route from {start} to {goal} with {len(closed)} road(s) closed"}
    return {"ok": True, "route": route, "km": nx.path_weight(usable, route, "km"), "roads": len(route) - 1}


def what_if_closed(road_map, route, closed=()):
    result = {}
    for road in zip(route, route[1:]):
        trial = plan_route(road_map, route[0], route[-1], [*closed, road])
        result[road] = trial["km"] if trial["ok"] else None            # None: this road is the only way
    return result


def show(road_map, start, goal, closed=()):
    result = plan_route(road_map, start, goal, closed)
    print(f"{start} -> {goal}, closed: {list(closed) or 'nothing'}")
    if not result["ok"]:
        print("   no answer:", result["why"])
        return
    print(f"   {' > '.join(result['route'])}  ({result['km']:g} km, {result['roads']} roads)")
    for road, km in what_if_closed(road_map, result["route"], closed).items():
        text = "cut off" if km is None else f"{km:g} km"
        print(f"   if {road[0]}-{road[1]} closes: {text}")


road_map = load_map(MAP_TEXT)
show(road_map, "Home", "Library")
show(road_map, "Home", "Library", closed=[("Station", "School")])      # reversed order is the same road
show(road_map, "Home", "Hospital", closed=[("Library", "Hospital")])
show(road_map, "Home", "Airport")
print("critical junctions of this map:", sorted(nx.articulation_points(road_map)))
```

```text
Home -> Library, closed: nothing
   Home > Park > School > Station > Library  (14 km, 4 roads)
   if Home-Park closes: 15 km
   if Park-School closes: 15 km
   if School-Station closes: 15 km
   if Station-Library closes: 15 km
Home -> Library, closed: [('Station', 'School')]
   Home > Market > Station > Library  (15 km, 3 roads)
   if Home-Market closes: 15 km
   if Market-Station closes: 15 km
   if Station-Library closes: 15 km
Home -> Hospital, closed: [('Library', 'Hospital')]
   no answer: no route from Home to Hospital with 1 road(s) closed
Home -> Airport, closed: nothing
   no answer: unknown place: Airport
critical junctions of this map: ['Library']
```

**What to notice.**

- `restricted_view` does not copy the graph: it is a **filter** on the original. The closed road `("Station", "School")` hides the road in **either order**, because the graph is undirected.
- The three failure cases (unknown place, no route, a closed bridge) each return a **sentence** and not an exception. The caller decides how to show it.
- `what_if_closed` runs a route search once per road on the route; for a map of a few hundred roads that is instant. For a country-sized map you would not do that, and would use an algorithm built for it.
- The answer to "Home to Library" with nothing closed has 14 km, via School and Station. The same trip with `School-Station` closed becomes the 15 km route.

> **Try it.** Add a function `reachable_from(road_map, start, closed)` that returns the set of places you can still reach when some roads are closed. Which networkx function does most of the work?

<details><summary>Answer</summary>

```python
def reachable_from(road_map, start, closed=()):
    usable = nx.restricted_view(road_map, [], list(closed))
    return nx.node_connected_component(usable, start)
```

`node_connected_component` gives the set of places in the same piece as `start`. With `("Library", "Hospital")` closed, `reachable_from(road_map, "Home", ...)` returns every place **except** `Hospital`. The same set is what `descendants` would give on a directed graph.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Animate the route finder on the city map. Frame 1: nothing closed, the route Home-Park-School-Station-Library glows green with '14 km'. Frame 2: draw a red cross on the road School-Station; the green route jumps to Home-Market-Station-Library or Home-Park-School-Library with '15 km'. Frame 3: put a red cross on Library-Hospital and show Hospital greyed out with the label 'cut off: no route'. Add a small table on the side listing, for every road on the green route, the length of the best route if that road closed."

### 12.2 Project: a study planner

**The goal.** You list topics with the days each takes and what they need first. The program says whether the plan is possible, the **order**, which topics can be studied **in parallel** with a study group, the **earliest finishing day** of each topic, and the **critical path**. If the plan has a loop, it names the loop.

**The plan.** Build a `DiGraph` with an edge from each prerequisite to the topic. Use `is_directed_acyclic_graph` and `find_cycle` to check; `topological_generations` for the rounds; and **your own few lines** for the earliest finish (a day count that adds the longest chain before a topic), because here the days are on the **topics** and not on the edges.

```python run
def make_schedule(topics):
    """topics: {name: (days, [prerequisites])}. Returns rounds, finish day of each topic and the critical path."""
    graph = nx.DiGraph()
    for name, (days, needs) in topics.items():
        graph.add_node(name, days=days)
        graph.add_edges_from((need, name) for need in needs)
    unknown = sorted(set(graph) - set(topics))
    if unknown:
        raise ValueError(f"prerequisites that are not topics: {unknown}")
    if not nx.is_directed_acyclic_graph(graph):
        loop = [edge[0] for edge in nx.find_cycle(graph)]
        raise ValueError("the plan has a loop: " + " -> ".join(loop + loop[:1]))

    finish, came_from = {}, {}
    for name in nx.topological_sort(graph):
        before = max(graph.predecessors(name), key=lambda p: finish[p], default=None)
        finish[name] = topics[name][0] + (finish[before] if before else 0)
        came_from[name] = before
    last = max(finish, key=finish.get)
    critical = [last]
    while came_from[critical[-1]]:
        critical.append(came_from[critical[-1]])
    rounds = [sorted(group) for group in nx.topological_generations(graph)]
    return graph, rounds, finish, critical[::-1]


TOPICS = {
    "python basics": (10, []),
    "functions": (7, ["python basics"]),
    "collections": (6, ["python basics"]),
    "files": (5, ["functions", "collections"]),
    "testing": (6, ["functions"]),
    "git": (4, []),
    "project": (8, ["files", "testing", "git"]),
}
graph, rounds, finish, critical = make_schedule(TOPICS)
for number, group in enumerate(rounds, start=1):
    print(f"round {number}: {', '.join(group)}")
print("earliest finish (day):", dict(sorted(finish.items(), key=lambda item: item[1])))
print("critical path:", " > ".join(critical), f"= {finish[critical[-1]]} days")
print("after 'functions' you unlock:", sorted(nx.descendants(graph, "functions")))

for bad in ({**TOPICS, "python basics": (10, ["project"])}, {**TOPICS, "git": (4, ["version control"])}):
    try:
        make_schedule(bad)
    except ValueError as error:
        print("rejected:", error)
```

```text
round 1: git, python basics
round 2: collections, functions
round 3: files, testing
round 4: project
earliest finish (day): {'git': 4, 'python basics': 10, 'collections': 16, 'functions': 17, 'files': 22, 'testing': 23, 'project': 31}
critical path: python basics > functions > testing > project = 31 days
after 'functions' you unlock: ['files', 'project', 'testing']
rejected: the plan has a loop: python basics -> functions -> files -> project -> python basics
rejected: prerequisites that are not topics: ['version control']
```

**What to notice.**

- The ordering functions come from networkx; the **earliest finish** is five lines of our own that **walk the topological order**: every topic is handled after all its prerequisites, so their finish days are already known. This is why a topological order is useful, and exactly how real build systems and spreadsheets decide what to compute first.
- `make_schedule` **raises `ValueError` with a sentence** about the input. `find_cycle` is only called after `is_directed_acyclic_graph` said no, because it would raise `NetworkXNoCycle` otherwise.
- `git` has no prerequisite and nothing to do with the other topics until `project`, so it can be done on any free day: it sits in round 1 with `python basics`.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw the study plan as a Gantt chart. Rows: git, python basics, functions, collections, files, testing, project. Each bar starts when the last of its prerequisites ends and has the length in days: python basics 0-10, git 0-4, functions 10-17, collections 10-16, files 17-22, testing 17-23, project 23-31. Colour the bars on the critical path (python basics, functions, testing, project) red, and draw thin arrows from each prerequisite bar to the bar that needs it."

> **Try it.** Add the key `"debugging": (3, ["functions"])` to `TOPICS` and let `project` also need it. Does the project finish later? What changes in the rounds?

<details><summary>Answer</summary>

No later: `debugging` finishes on day 20 (17 for `functions` plus 3), earlier than `testing` (23), so `project` still starts when `testing` is done and finishes on day 31. In the rounds, `debugging` appears in **round 3**, next to `files` and `testing`, because it only needs `functions`. Adding a task that is **off the critical path** does not move the end date: that is what "critical" means. To change the end date you must shorten something on the critical path.

</details>

### 12.3 Project: who matters in a network, and what if they leave?

**The goal.** For any network of people (or servers, or pages), list the most important members by three measures, find the groups, and answer "what happens if this member leaves?".

```python run
def influence_report(network, top=3):
    measures = {
        "most friends (degree)": nx.degree_centrality(network),
        "key connector (betweenness)": nx.betweenness_centrality(network),
        "linked by the important (pagerank)": nx.pagerank(network),
    }
    ranking = lambda scores: [n for n, _ in sorted(scores.items(), key=lambda kv: (-kv[1], str(kv[0])))[:top]]
    return {name: ranking(scores) for name, scores in measures.items()}


def what_if_leaves(network, member):
    after = network.copy()
    after.remove_node(member)
    pieces = sorted((len(piece) for piece in nx.connected_components(after)), reverse=True)
    return {"pieces": pieces, "split": len(pieces) > nx.number_connected_components(network),
            "lonely": sorted(nx.isolates(after))}


members = nx.karate_club_graph()
for measure, names in influence_report(members).items():
    print(f"{measure:<36}{names}")

groups = nx.community.greedy_modularity_communities(members)
print("groups:", [sorted(group)[:4] + ["..."] for group in sorted(groups, key=len, reverse=True)])
for member in (0, 33, 5):
    print(f"if member {member} leaves:", what_if_leaves(members, member))
```

```text
most friends (degree)               [33, 0, 32]
key connector (betweenness)         [0, 33, 32]
linked by the important (pagerank)  [33, 0, 32]
groups: [[8, 14, 15, 18, '...'], [1, 2, 3, 7, '...'], [0, 4, 5, 6, '...']]
if member 0 leaves: {'pieces': [27, 5, 1], 'split': True, 'lonely': [11]}
if member 33 leaves: {'pieces': [33], 'split': False, 'lonely': []}
if member 5 leaves: {'pieces': [33], 'split': False, 'lonely': []}
```

**What to notice.**

- The three lists name members 0 and 33 (the club's two leaders) and 32; the **order** differs between measures, which is the point of having three.
- `what_if_leaves` works on a **copy** (`network.copy()`), because `remove_node` changes the graph. When member 0 leaves, the club falls into **three pieces**: a big one of 27, a group of 5 whose only link to the rest was member 0, and member 11 alone. Member 0 is a bridge person. When 33 or 5 leave, nothing splits.
- A **degree** ranking would have missed that: member 0 is both the best connector and the one whose departure strands someone.

> **Try it.** Change `top=3` to `top=5` and add the key `"closest to everyone (closeness)": nx.closeness_centrality(network)` to `measures`. Why is it risky to compare closeness scores on a graph that is **not connected**, and which networkx functions would raise?

<details><summary>Answer</summary>

`closeness_centrality` still works on a graph with several pieces (it scales by the size of each piece), but **a ranking across pieces is not meaningful**: a node in a tiny piece can look "close to everyone" because "everyone" is just one or two nodes. It is safer to compute each measure **per connected component** (`network.subgraph(piece)`). Functions that raise on a disconnected graph are the **distance summaries**: `diameter`, `radius`, `eccentricity` and `average_shortest_path_length` (`NetworkXError`).

</details>

## Summary

- A networkx graph is a **dictionary of dictionaries**: fast lookups, attributes on nodes, edges and the graph. Pick `Graph`, `DiGraph`, `MultiGraph` or `MultiDiGraph` by asking "is there a direction?" and "can two nodes have several edges?".
- **Build** from pairs, dictionaries, text (`parse_edgelist` with `nodetype` and `data`) or tables. `add_edge` creates missing nodes, which turns typos into silent new nodes.
- `G.nodes`, `G.edges`, `G.adj`, `subgraph` and `restricted_view` are **views**. Copy when you want to change. Do not change a graph while looping over it.
- **Walk** with `bfs_*` and `dfs_*`; ask reachability with `descendants`, `ancestors` and `has_path`.
- **Paths:** `shortest_path` **counts edges unless you pass `weight=`**. Use Dijkstra for non-negative weights, Bellman-Ford for negative ones, A\* with a good guess, and `shortest_simple_paths` for the next-best routes. Know `NetworkXNoPath` and `NodeNotFound`.
- **Pieces:** components (weak and strong for directed graphs), articulation points, bridges, spanning trees.
- **Order:** `is_directed_acyclic_graph`, `find_cycle`, `topological_sort`, `topological_generations`, `dag_longest_path`.
- **Importance:** degree, betweenness, closeness, pagerank; clustering and communities; flow and matching.
- **Save** as edge lists, JSON or GraphML; draw with matplotlib after choosing a layout with a seed; look at small graphs as text with `generate_network_text`.
- Many results are **generators**: one pass only. The order of equal choices follows insertion order.

## Checklist

Tick each one only when you can do it **without looking**.

- [ ] I can build an undirected, a directed and a weighted graph, and say which of the four classes fits a problem.
- [ ] I can read the attributes of a node, an edge and the graph, and explain why `add_edge` can hide a typo.
- [ ] I can list the neighbours, degree and edges of a node, and say which results are live views.
- [ ] I can find the shortest path by steps and by distance, and explain why the first needs no `weight=`.
- [ ] I can say which exception means "no path" and which means "no such node".
- [ ] I can get the first k best routes, and explain why `all_simple_paths` needs a `cutoff`.
- [ ] I can find the connected pieces, the critical junctions and the cheapest network that joins all nodes.
- [ ] I can tell weakly from strongly connected in a directed graph.
- [ ] I can detect a cycle, find one, and produce a valid order, the parallel rounds and the critical path of a task graph.
- [ ] I can name what degree, betweenness, closeness and pagerank each measure.
- [ ] I can save a graph to a file and load it back with the right node types.
- [ ] I can say when I would not use networkx.

## Further reading

- The networkx documentation (networkx.org/documentation): the **Reference** has every function with its parameters, and the **Gallery** shows drawings. The "Tutorial" page covers the same ground as sections 1 to 3.
- The book *Network Science* by Albert-Laszlo Barabasi, free online, for the ideas behind centrality, communities and random graphs.
- dsa.12 (Graphs) teaches, from scratch, what the functions of this chapter do inside: BFS, DFS, components, topological sort, Dijkstra, Bellman-Ford, spanning trees, bridges and strongly connected components. dsa.11 (heaps) explains the priority queue that Dijkstra and A\* run on, and dsa.17 uses graphs under time pressure.
- da.01 to da.04 (pandas) for `from_pandas_edgelist`, and core.20 (profiling) to measure whether networkx is fast enough for your graph.
- The next module of this track, lib.02, adds another library; each library chapter works alone.
