Welcome to my digital garden. This is where I keep my notes on the things I love learning about: machine learning, algorithms and computer science, and the maths that holds it all together. They come from the papers I read, the courses I take and the topics I just wanted to understand properly. The notes are continuously updated and refined, so feel free to explore and learn something new.

There is no single way in. Browse the folders in the sidebar on the left, search everything with <kbd>Ctrl</kbd> + <kbd>K</kbd>, or wander the knowledge graph on the [home page](/) and see where the links take you. A good place to start is [[attention]], which pulls in half of modern machine learning.

## What is a digital garden?

A digital garden is a mix between a notebook and a blog. It is a place to share thoughts and cultivate them into a garden, and also a place to store my notes, summaries and tutorials for my studies.

The main difference to a blog is that a blog has articles and publication dates and rarely changes after it has been published, whereas a digital garden is continuously edited and refined. The notes are also very free flowing. They span from a short cheat sheet to a full set of notes on an entire subject that goes into every nitty-gritty detail.

Another key difference is the navigation. A blog is usually read in chronological order, but a digital garden can be read in any order and uses lots of internal links to connect all the notes into a network.

If you are interested in learning more about digital gardens, I can recommend this [article by Maggie Appleton](https://maggieappleton.com/garden-history).

## How is my garden built?

The garden has been rebuilt a few times, and every version taught me something about how I actually want to take notes.

- **2021, MkDocs** ([source](https://github.com/DarthVeigar/digital-garden-mkdocs)). The garden started as notes I wrote in [Obsidian](https://obsidian.md/), synced from my notes repository and published with [MkDocs](https://www.mkdocs.org/) and its Material theme.
- **2022, Docusaurus** ([source](https://github.com/DarthVeigar/digital-garden-docusaurus)). The notes moved into my personal website, built with [Docusaurus](https://docusaurus.io/). I started writing some notes directly as Jupyter notebooks: JupyterLab ran next to the site, and a watcher converted every changed notebook into a page, so the code and its outputs became a readable note. This is also where I started drawing diagrams with PlantUML, in my own purple theme.
- **2023, Nextra** ([source](https://github.com/DarthVeigar/digital-garden-nextra)). Next came [Nextra](https://nextra.site/), a static site generator on top of Next.js and MDX. I wrote my notes in markdown with JSX components mixed in, built a custom callout component, and wrote my own notebook converter, "the hound". It watched my Jupyter notebooks, converted the changed ones to markdown so they became readable note pages, and then barked to let me know.
- **2026, an LLM wiki** ([source](https://github.com/DarthVeigar/georgerowlands.ch)). The current version is a complete rebuild around Andrej Karpathy's [LLM wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) pattern. The notes are back in an Obsidian vault of plain markdown, so the garden has come full circle. This time I have help with the gardening: [Claude Code](https://claude.com/claude-code) reads the sources I give it (papers, books, lecture slides), drafts and links notes, and follows a written contract that sets out how the garden is organised and written. The site is built with [SvelteKit](https://svelte.dev/) and renders the vault straight from the markdown.

Having an AI gardener changes a lot:

- **The links actually get made.** Connecting every note to the ones it builds on used to be the part I never kept up with. Now new notes are linked into the existing ones as they are written, and the graph stays dense.
- **The garden stays consistent.** One style guide covers the writing and the maths notation, so a vector looks the same in every note, no matter when or how it was written.
- **Nothing silently breaks.** `wiki lint` checks every link, figure and notebook embed, so a renamed note or a moved figure gets caught straight away.
- **Every note shows its sources.** The original papers, books and lecture slides are kept untouched, each with a fingerprint (a hash of the file), and the sources dropdown at the bottom of every note lists what it was built from. Course material stays private, so it only shows up as the course it comes from.
- **Growing is cheap.** Turning a paper or a lecture into well-linked notes is a fraction of the work it used to be, so the garden grows much faster.

A lot of the garden is still written by hand, though. Many notes are mine from start to finish, and the ones Claude Code drafts I read, correct and often rewrite. The AI does the tedious parts of gardening. Deciding what grows here, and making sure it is right, is still my job.

## Features

In this section I briefly go over the features the garden supports and how to use them.

### Markdown

Every note is plain markdown, so anything markdown supports works: headers, lists, links, images, code blocks, tables and blockquotes. For a full list of markdown features check out the [Markdown Guide](https://www.markdownguide.org/).

Code blocks render as a small terminal window. Put a filename after the language and it shows up in the title bar.

```python attention.py
def attention(q, k, v):
    weights = softmax(q @ k.T / sqrt(k.shape[-1]))
    return weights @ v
```

### Wikilinks and the graph

Notes link to each other with Obsidian's double-bracket wikilinks, by filename only, so moving a note between folders never breaks a link. Writing `[[multi-head-attention]]` renders as [[multi-head-attention]].

Every link is also an edge in the knowledge graph. The home page shows the whole garden, and each note has a small graph in its sidebar with its direct neighbours.

### Callouts

Callouts highlight a piece of text and give it a category. A callout opens with three colons and its type, takes an optional title, and closes with three colons again. Inside, it is ordinary markdown, so display maths, lists and code all work.

```md
:::warning Mind the scale
Without the $\sqrt{d_k}$ the dot products grow with the dimension and the softmax saturates.
:::
```

Renders to:

:::warning Mind the scale
Without the $\sqrt{d_k}$ the dot products grow with the dimension and the softmax saturates.
:::

The supported types are `note`, `info`, `warning`, `example`, `definition`, `theorem`, `proof` and `quote`.

:::example
A worked example usually lives in one of these.
:::

:::proof
And so does the proof of a claim, so it can be skipped on a first read.
:::

### LaTeX

Maths is written in LaTeX and rendered with [KaTeX](https://katex.org/). Inline maths goes between single dollar signs, so `$e^{i\pi} + 1 = 0$` renders as $e^{i\pi} + 1 = 0$, and display maths goes between double dollar signs.

$$
\operatorname{Attention}(Q, K, V) = \operatorname{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V
$$

The maths is rendered when the site is built, not in your browser, so pages load fast and look the same in Obsidian and on the site. To keep the notation consistent across hundreds of notes, every note follows my [notation guide](https://github.com/DarthVeigar/georgerowlands.ch/blob/main/.agents/skills/writing/notation.md).

### Figures

Images become captioned figures. The alt text is the caption, and an optional `|width` after it sets the width in pixels. Click a figure to zoom in, or use the toggle in its corner to swap the background between dark and light.

```md
![Adding $\mathbf{a}$, $\mathbf{b}$ and $\mathbf{c}$ in each of the $3! = 6$ possible orders. Every route ends in the same corner, which is why vector addition is associative.|500](../../../assets/vectors/vector-addition-associative.webp)
```

![Adding $\mathbf{a}$, $\mathbf{b}$ and $\mathbf{c}$ in each of the $3! = 6$ possible orders. Every route ends in the same corner, which is why vector addition is associative.|500](/assets/vectors/vector-addition-associative.webp)

That one comes from the note on [[vectors]]. Many of the maths figures are drawn in code with [manim](https://www.manim.community/), the animation library that started with 3Blue1Brown's videos, so it uses the same LaTeX notation as the text and can even move.

### Jupyter notebooks

In the Nextra version, the hound converted whole notebooks into pages. Now notebooks live in their own folder next to the vault, and a note embeds individual cells by their tag, code and output together. The outputs are read from the executed notebook when the site is built, so the cells, plots and tables show up without running any Python.

````md
```notebook byte-pair-encoding/explore.ipynb
cells: bpe-interactive
setup: bpe-data-helpers, corpus, bpe-implementation, bpe-widget-helper
interactive
```
````

The example below comes from the note on [[byte-pair-encoding]], the tokenization algorithm behind GPT. The widget learns merges on a small text corpus, and you can change the merge budget, the minimum pair count and the word to see how the word gets split into tokens. Adding `interactive` makes a cell live like this: click the button and Python starts right in your browser.

```notebook byte-pair-encoding/explore.ipynb
cells: bpe-interactive
setup: bpe-data-helpers, corpus, bpe-implementation, bpe-widget-helper
interactive
```

### Search

Press <kbd>Ctrl</kbd> + <kbd>K</kbd> (or <kbd>⌘</kbd> + <kbd>K</kbd> on a Mac) anywhere on the site to search every note. The search uses [Pagefind](https://pagefind.app/): when the site is built, it indexes every note into many small static files, and your browser only downloads the few it needs for what you type. There is no search server, and results show up as you type.

The gardener has a search of its own. `wiki search` is a hybrid search over the vault: it ranks notes by matching keywords (BM25) and by meaning, using an embedding model that runs locally, and fuses the two rankings into one. It is built for Claude Code, so it can find what the garden already says before writing something new, and answer questions with links to the notes.

## How can I contribute?

Do you enjoy the content and want to contribute to the garden by adding some new plants or watering the existing ones? Then feel free to open an issue or a pull request on [GitHub](https://github.com/DarthVeigar/georgerowlands.ch). I am human (enhanced by AI) and can therefore make mistakes, so corrections are just as welcome as new notes. There are however some rules to keep in mind.

- Filenames are lowercase and hyphenated, like `multi-head-attention.md`, and must be unique across the whole vault, because wikilinks only use the filename.
- Every note starts with frontmatter: its title, type, tags, status and sources.
- Prose and maths follow the [style guide](https://github.com/DarthVeigar/georgerowlands.ch/blob/main/.agents/skills/writing/SKILL.md) and its [notation guide](https://github.com/DarthVeigar/georgerowlands.ch/blob/main/.agents/skills/writing/notation.md). If a symbol is not defined there yet, you can of course add it.
- A new note is added to `vault/navigation.json`, which places it in the sidebar, and to `vault/index.md`, the catalog of all notes.
- `wiki lint` checks the vault for broken links, orphaned notes, bad frontmatter and missing figures, and should pass before you open a pull request.

If you use an AI agent such as Claude Code, point it at [`AGENTS.md`](https://github.com/DarthVeigar/georgerowlands.ch/blob/main/AGENTS.md). That is the contract the gardener follows, and it takes care of all of the above.
