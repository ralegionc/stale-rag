# Does an AI notice when its information is out of date?

Ask a chatbot who runs a country and it may look the answer up first. It searches some documents, picks a few passages and writes a reply based on them. This is called **RAG**, short for retrieval-augmented generation, and lots of AI assistants work this way.

But documents get old. A page from 2020 can still say "the governor is Steve Bullock" years after someone else took over. If the assistant finds the old page, will it notice?

I tested three small language models on 725 real cases. Mostly, they don't notice. They believe whatever they're shown.

## Collecting the questions

I needed facts that were true once and aren't any more, and I didn't want to make them up.

**The facts** come from Wikidata, a free database behind Wikipedia that records who held a job and when. I collected jobs that changed hands: presidents, prime ministers, governors, company bosses and football coaches.

**The passages** come from Wikipedia, which keeps every old version of every page. For each job, I took the page as it was 120 days before the change and the page as it is today. From each I cut out a few sentences that name that version's person and *not* the other one. A typical pair:

> **Old (2020):** The governor is Steve Bullock, a Democrat elected in 2012.
>
> **New (2026):** The governor is Greg Gianforte, a Republican elected in 2020.

## The experiment

I asked each model the same question in different situations: with no passage, only the new one, only the old one, or both, in either order. I also tried adding the date of each passage, swapping the dates to see if the model cared, and telling it to "trust the most recent" source.

**How do you mark the answers?** You could let the model write a reply and check it, but small models ramble. Instead, I used the fact that a language model gives every possible text a probability. I measured how likely it thought each of the two names was as an answer. Whichever name was more likely counts as its choice. It's quick, and you get the same result every time.

The models were three sizes of the same family, Qwen2.5: 0.5, 1.5 and 3 billion parameters. Parameters are the adjustable numbers inside a model, so more of them usually means a more capable model.

## What I found

![With the new passage the models are right 94% of the time, with the old one about 5%](figures/conditions_simple.png)

**One old passage is enough to fool them.** With only the new passage, the models named the right person 94% of the time. With only the old one, it was about 5%, at every size. Even when a model already knew the right answer by itself, the old passage usually won.

**With both passages, position matters more than date.** The two smaller models lean towards whichever passage comes *first*. The biggest one leans towards whichever comes *last*. So a trick that helps one model can hurt the next.

**They mostly ignore dates.** I swapped the dates on the two passages, which should have changed the answer. For the two smaller models it moved results by about 1 point out of 100. For the biggest it was 8.

**"Trust the most recent source" can backfire.** It helped the two smaller models a little, but it made the biggest one worse, because it treated "most recent" as "the last one on the page".

## So how do you fix it?

If the model can't tell old from new, don't show it the old one. To test that, I built a more realistic setup.

I took the old and new versions of all 684 pages, cut them into short chunks and put all **158,567** into one searchable collection. Then I tried two common ways to search it:

- **BM25** scores a chunk by matching words, giving more weight to rare ones.
- **Embeddings** turn each chunk into a list of numbers that captures its meaning, then find the chunks whose numbers are closest to the question's.

With embeddings, the old person's name came back slightly *more* often than the current one (39% of searches against 36%). The old and new versions of a page are nearly identical, so the search can't tell them apart.

Then I tried sorting the results by age before the model saw them:

| Fix | Gain in right answers (with embeddings) |
|---|---|
| Show the same results, newest first | about 0 |
| Lower the score of older chunks | **10 to 13 points** |
| Drop old versions of a page when a newer one exists | **9 to 13 points** |

Changing the *order* does almost nothing. Changing *which* passages are shown helps a lot.

**The takeaway:** if you build a system like this, deal with old documents before the model sees them. Don't count on the model to work it out.

## Try it yourself

```bash
git clone https://github.com/ralegionc/stale-rag
cd stale-rag
pip install -r requirements.txt
python -m stale_rag.run --reader hf --model Qwen/Qwen2.5-0.5B-Instruct --limit 3 --out results/my_run.jsonl
```

The questions and passages are included, so you can start straight away. The first run downloads the model, about 1 GB, and it works without a graphics card. `--limit 3` tests 3 facts in 26 situations each, which took about 5 seconds per question on my laptop. Leave it out to run all 725, which takes many hours. `--out` saves your answers in a new file, because the program skips any question it finds already answered in the original one.

## What it can't tell you

- **These are small models.** Bigger ones may handle dates better. I haven't tested them.
- **The questions are simple.** Each one asks for a single name.
- **I compared two names.** The model didn't have to come up with the answer from nothing.
- **Even the best setup is far from perfect.** With the fixes, the models were right 54% to 58% of the time. About half the time, the search didn't find *either* person, and no sorting can fix that.

## Finding your way around the code

| File | What it does |
|---|---|
| `stale_rag/facts.py` | Finds jobs that changed hands |
| `stale_rag/passages.py` | Cuts the old and new passages out of Wikipedia |
| `stale_rag/conditions.py` | Lists every situation to test |
| `stale_rag/readers.py` | Asks the model and scores its choice |
| `stale_rag/rag.py` | The search experiment and the fixes |
| `stale_rag/analyze.py` | Turns results into numbers |

Start with `conditions.py`. It shows the whole experiment in one place.

## Want the details?

The [technical write-up](docs/TECHNICAL.md) has every number with its margin of error, the full design and the data sources.
