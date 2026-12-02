# Remove running headers and footers

Chapter section 2.2. Every page of a manual repeats the same header ("Kestrel Outdoor Gear - public document") and a footer with the page number. Indexed, those lines match every query a little and waste tokens. Write `remove_repeated_lines(pages, min_fraction=0.6)`:

- `pages` is a list of page texts; return a new list of the same length;
- with **fewer than 3 pages**, return the pages unchanged (too little evidence);
- compare lines after stripping spaces and after **replacing every run of digits with `#`**, so `Page 3` and `Page 4` count as the same line;
- count each line **once per page** (a line repeated on one page counts once); a line is boilerplate if it appears on at least `min_fraction` of the pages;
- remove the boilerplate lines from every page (empty lines may stay); keep every other line exactly as it was, in order, joined with `"\n"`.

## Example

```text
4 pages, each "Kestrel Outdoor Gear\n<body>\nPage n of 4"  ->  each page keeps only "<body>"
```
