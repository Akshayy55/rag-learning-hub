# 08. Indexing explained: Flat, HNSW, IVF and DiskANN

This is the chapter that separates the idea of storing vectors from the method used to search them efficiently.

## First: what does indexing mean in vector search?

Imagine a collection containing 10 million document vectors. If every query compares the query vector with every stored vector, the search may become expensive.

An index is a data structure that helps the database find likely nearest neighbors without necessarily comparing the query against every vector.

Indexing is normally part of preparing and maintaining the searchable collection. The database may build or update the index as vectors are inserted, updated or deleted.

## 1. Flat / brute-force search

Flat search compares the query against every vector in the collection and returns the nearest results.

**Advantages**
- Exact nearest-neighbor results for the selected metric.
- Conceptually simple.
- Useful for small collections and evaluation baselines.

**Disadvantages**
- Work grows with the number of vectors.
- Can be expensive for large collections and high query volume.

Use it when the corpus is small, exact search is important, or you need a baseline to compare approximate search quality.

## 2. HNSW

HNSW means **Hierarchical Navigable Small World**. It is a graph-based approximate nearest-neighbor search approach.

Intuition:
- Each vector is represented as a node.
- Nodes are connected to nearby nodes.
- The graph has multiple layers.
- Upper layers are sparser and help navigate long distances.
- Lower layers are denser and help refine the search around likely neighbors.

At query time, search navigates through the graph rather than comparing against every vector.

**Advantages**
- Fast approximate nearest-neighbor search.
- Common in vector search systems.
- Good recall/latency trade-off when tuned.

**Trade-offs**
- Uses memory for graph connections.
- Index construction and parameter tuning matter.
- Search is approximate, so it may not always return the exact same neighbors as brute force.

### HNSW parameters (conceptual)

Implementations expose different names and defaults. Common HNSW concepts include:

- `M`: approximate maximum graph connectivity per node. More connections can improve navigability but use more memory and increase construction work.
- `ef_construction`: breadth of candidate exploration while building the graph. Higher values can improve graph quality at higher build cost.
- `ef_search`: breadth of exploration during a query. Higher values can improve recall but increase query work and latency.

Chroma versions have exposed HNSW metadata settings such as `hnsw:M`, `hnsw:construction_ef` and `hnsw:search_ef`; exact supported configuration and mutability depend on the installed version. Check the version-specific documentation.

## 3. IVF

IVF means **Inverted File Index**. It groups vectors into clusters, often using a clustering method such as k-means.

At query time:
1. Find the nearest cluster centers to the query.
2. Search only selected clusters.
3. Return the best candidates found there.

The number of clusters searched is often controlled by a probe parameter (commonly called `nprobe` in some systems).

**Advantages:** reduces the amount of the corpus that needs to be searched.

**Trade-offs:** if the relevant vector is in a cluster that is not searched, it may be missed. More probes can improve recall but increase work.

## 4. DiskANN

DiskANN is a family of graph-based approximate nearest-neighbor methods designed to support very large vector collections with SSD-backed storage.

It can be useful when the index is too large or expensive to keep entirely in RAM. It introduces storage and operational considerations and is not the default choice for every RAG project.

## Comparison

| Approach | Search idea | Strength | Limitation |
|---|---|---|---|
| Flat | Compare all vectors | Exact baseline | Costly at scale |
| HNSW | Navigate a proximity graph | Fast, strong practical recall | Memory and tuning |
| IVF | Search selected clusters | Reduces search work | Probe/cluster trade-off |
| DiskANN | Graph search designed around SSD | Very large datasets | More operational complexity |

## Are these the same as MySQL indexes?

No. Both are called indexes because they help find data, but they solve different search problems.

- MySQL commonly uses a **B-Tree index** for structured column lookups, equality and range conditions, sorting and joins.
- Vector indexes such as HNSW and IVF support nearest-neighbor search over high-dimensional embedding vectors.

A B-Tree does not become an HNSW index. The data representation, query operation and index structure are different.

## Does indexing happen every time the user asks a question?

No, not normally. Document vectors are inserted and the vector index is built or maintained during ingestion and database updates. For each user question, the application creates a query embedding and searches the existing index.

## Interview answer

"After document chunks are embedded and stored, the vector database maintains an index such as HNSW or IVF to make nearest-neighbor search efficient. Flat search compares all vectors; HNSW navigates a graph; IVF searches selected clusters; DiskANN is designed for very large SSD-backed vector search. At query time, we embed the question and search that prepared index."
