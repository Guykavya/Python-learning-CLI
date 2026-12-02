# Single linkage chains

Chapter sections 10.5 and 10.6. Two round blobs of 100 points each sit 10 units apart. A thin **bridge** of 8 points, spaced 1 unit apart,
connects them (noise, or a few unusual customers between two segments). You ask agglomerative clustering for 2 clusters.

Write an explanation (about 150-250 words) in `answer.md`:

1. how **single** linkage measures the distance between two clusters, and why it joins the two blobs into one cluster through the bridge
   (what are the 2 clusters it returns likely to be?);
2. how **average** linkage measures it, and why the bridge cannot fool it the same way;
3. why the same chaining made single linkage **perfect** (adjusted Rand index 1.0) on the two moons in the chapter, where average scored 0.33
   and Ward 0.24;
4. the general lesson about choosing a linkage.

## After you answer

Compare with the model answer and tick the checklist.
