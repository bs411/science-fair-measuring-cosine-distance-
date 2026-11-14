import gzip
import re
import sys

# Settings you can change:
MIN_WORDS_PER_LINE = 6    # shorter lines are usually menus and buttons
MIN_WORDS_PER_PAGE = 50   # skip the short pages 
MIN_ENGLISH_SHARE = 0.20  # share of words that must be very common English words
MIN_ASCII_SHARE = 0.90    # share of letters that must be a-z (filters out Japanese, etc)

COMMON_ENGLISH = set(
    "the of and to in is that it for with as was on are be this at by"
    "from or have an not but they you his her we" .split()
)

def read_pages(path):
    """Go through a WET file and give back the lines of text for each web page."""
    with gzip.open(path, "rt", encoding="utf-8", errors="ignore") as f:
        in_header = False
        is_page = False
        body = []
        for line in f:
            line = line.rstrip()
            if line == "WARC/1.0":    # a new record starts here
                if is_page and body:
                    yield body
                in_header = True
                is_page = False
                body = []
            elif in_header:
                if line.startswith("WARC-Type:") and "conversion" in line:
                    is_page = True     # this record is the first page of text
                if line == "":
                    in_header = False  # blank line = header is over 
            else:
                body.append(line)

        if is_page and body: 
            yield body


def process_page(lines):
    """Return a list of cleaned sentences (each a list of words), or [] if the page isn't English."""
    text = "\n". join(lines)
    letters = [c for c in text if c.isalpha ()]
    if len(letters) < 200:
        return []
    ascil_share = sum(c.isascii() for c in letters) / len(letters)
    if ascil_share < MIN_ASCII_SHARE:
        return []
    
    sentences = []
    for line in lines:
        line = line.lower().replace("\u2019", "'")
        words = re.findall(r"[a-z]+(?:'[a-z]+)?", line)
        if len(words) >= MIN_WORDS_PER_LINE:
            sentences.append(words)
    all_words = [w for s in sentences for w in s]
    if len(all_words) < MIN_WORDS_PER_PAGE:
        return[]
    english_share = sum(w in COMMON_ENGLISH for w in all_words) / len(all_words)
    if english_share < MIN_ENGLISH_SHARE:
        return[]
    return sentences

def main():
    if len(sys.argv) != 4:
        print("Usage: python clean_text.py INPUT.wet.gz OUTPUT.txt MAX_WORDS")
        return
    in_path = sys.argv[1]
    out_path = sys.argv[2]
    max_words = int(sys.argv[3])

    pages_seen = 0
    pages_kept = 0
    words_written = 0
    with open(out_path, "w", encoding="utf-8") as out:
        for lines in read_pages(in_path):
            pages_seen += 1
            sentences = process_page(lines)
            if not sentences:
                continue
            pages_kept += 1
            for s in sentences:
                out.write(" ".join(s) + "\n")
                words_written += len(s)
            if words_written >= max_words:
                break
    
    print("Pages looked at:", pages_seen)
    print("English pages kept:", pages_kept)
    print("Words written:", words_written)

main()
