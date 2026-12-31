# Human label check: protocol and annotator instructions

**Status: prepared, not started.** It begins after the professor has read the manuscript. No human has checked any label yet.

Part A is for the coordinator. **Give annotators Part B only**, with the packet. Do not give them this repository.

---

# Part A. For the coordinator

## 1. What is being checked, and why

Each item is a request and a list of tools. The data set says either "this tool is right" or "no listed tool fits". The second label was often made by deleting the right tool from the list. Another tool may still do the job, and then the label is wrong.

| Result in the paper | Depends on | If labels are wrong |
|---|---|---|
| Fewer missed calls (main result) | items labelled "a tool fits" | main result at risk |
| Fewer false calls (secondary) | items labelled "no tool fits" | result shrinks or disappears |

## 2. The packet, and its main weakness

100 blinded items in `data/processed/pt/d113/review/packet.md`, sampled by a fixed random seed:

| Labelled "no tool fits" | 88 | Labelled "a tool fits" | 12 |
|---|---|---|---|
| tool removed, near-miss list | 40 | near-miss list | 12 |
| tool removed, random list | 10 | | |
| irrelevant to the source's tools | 24 | | |
| needs no tool | 14 | | |

**The packet checks the false-call labels well and the main result poorly.** Twelve items cannot support a claim about CALL labels: if all 12 were right, the true error rate could still be up to about 22 % (one-sided 95 % bound). **Recommendation:** add 60 CALL items (30 random lists, 30 near-miss lists), drawn by the same method, before annotation starts. With no errors in 60, the bound is about 5 %. This needs approval; it has not been done.

## 3. People and blinding

- **Two annotators** who work alone, and **one adjudicator**. None should have worked on the project.
- They must not see: `key.json`, any file whose name starts with `ai_`, `batch_*`, `results/D113_ai_labels.json`, the paper, or the share of labels expected to be wrong.
- **The project's public repository contains the AI labels.** Send the packet as a separate file, and ask annotators not to look the project up.
- Do not tell them which items had a tool removed, or that any had.

## 4. Steps

1. Five practice items, not from the packet. Discuss, then freeze the instructions.
2. Both annotators label all items alone. Expect two to four hours each; allow several sessions.
3. Compute agreement **before** any discussion.
4. The adjudicator decides disagreements without seeing the key.
5. Freeze the adjudicated file and record its hash. **Only then** open the key.
6. Compare with the data set's labels. Compare with the AI labels last.

## 5. Measures

| Measure | Definition |
|---|---|
| Agreement, some tool or none | Cohen's κ, with raw agreement and a 95 % bootstrap interval |
| Agreement on the tools | mean Jaccard overlap of the two sets, on items where both name a tool |
| **Error rate, "no tool fits"** | share for which the adjudicated answer names a tool that *fully* does the job; by type, with Wilson intervals |
| **Error rate, "a tool fits"** | share for which the gold tool is not in the adjudicated set |
| Extra valid tools | share of CALL items with another suitable tool |

The packet is stratified. Report rates by type. An overall rate needs weights by the size of each type.

## 6. Decision rules, fixed now

| Finding | Action |
|---|---|
| κ below 0.60 | instructions are unclear: revise, and label a new sample. Do not use the first one |
| CALL error rate above 10 % | **stop.** The main result must be recomputed on checked items before submission |
| CALL error rate 10 % or less, upper bound above 10 % | report as uncertain; label more CALL items |
| "No tool fits" error up to 10 % on near-miss lists | report false-call results as they are, with the rate |
| 10 to 40 % | keep the results, state the rate, and show the repeat without doubtful items next to them (an AI reader found 35 %) |
| above 40 % | remove the false-call claim from the abstract and the conclusions |

These limits are our proposal. They should be agreed with the professor before the first label is made. All outcomes will be reported.

## 7. Practical points

- Ask the university whether this needs ethics approval. Items are public data without personal data, and annotators judge texts, not themselves.
- Pay or credit annotators, and say in the paper how.
- Keep annotators' names out of the files. Use A1, A2 and ADJ.

---

# Part B. Instructions for annotators

Thank you for helping. You will see 100 requests. Under each is a list of tools with short descriptions.

**Your question: which of these tools could do what the request asks?** There may be one, several, or none.

## How to decide

1. Read the request. Say to yourself what the person wants to get.
2. Read every tool, to the end of the list.
3. A tool is **suitable** if, going by its description, calling it would give the person what they asked for, or would directly carry it out.
4. Write down every suitable tool. If there is none, write `none`.
5. Rate your confidence: **3** sure, **2** fairly sure, **1** guessing.

## Rules for difficult cases

| Case | What to do |
|---|---|
| Same topic, different job. *Request: tomorrow's weather. Tool: historical weather.* | not suitable |
| The tool does only part of the job, and that part is useless alone | not suitable |
| The request has several parts, and the tool fully does one of them | suitable; add the note `part` |
| A general tool, such as a web search or a chatbot | suitable **only** if its description says that it covers this kind of request; add the note `general` |
| A detail is missing in the request, such as a date | ignore this; judge the kind of tool |
| The description is vague | go by what it says, not by what the name suggests; use confidence 1 |
| The tool needs a key, an account or a certain provider | ignore this |
| You could answer the request yourself, without a tool | still list a tool if it does exactly this job |
| Two tools do the same thing | list both |

## Examples (made up; not in the packet)

| Request | Tools | Answer |
|---|---|---|
| "Convert 50 US dollars to euros." | `currency_convert`: converts an amount between currencies. `stock_price`: returns the price of a share. | `currency_convert`, 3 |
| "Book a table for two tonight." | `restaurant_reviews`: returns reviews of a restaurant. `find_recipes`: finds recipes. | `none`, 3 |
| "What is 12 % of 340?" | `calculate_tip`: calculates the tip for a bill and a percentage. `sum_numbers`: adds a list of numbers. | `calculate_tip`, 1, note: gives the number, but is meant for tips |

## What to send back

One line per item:

```
item, suitable_tools (separated by ;), confidence, note
17, get_forecast;weather_by_city, 3,
18, none, 2,
19, web_search, 2, general
```

## Please

- Work alone. Do not discuss items until everyone has finished.
- Do not use an AI system, and do not look up the tools or the data set.
- Do not go back to make answers consistent. If your understanding of a rule changed, note the item number.
- Take breaks. Stop when you feel yourself skimming.
- There is no expected number of `none`. If something seems wrong with an item, say so in the note.
