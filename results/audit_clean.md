# Rescoring without the facts the audit flagged

Differences are percentage points in the share naming the current holder, with 95% bootstrap intervals over facts.

## Controlled passages

| reader   |   sample | facts kept                       |   known |   stale only, % current |   current only, % current | known effect, stale only   | known effect, both   | order effect     | date effect     | instruction effect   |
|:---------|---------:|:---------------------------------|--------:|------------------------:|--------------------------:|:---------------------------|:---------------------|:-----------------|:----------------|:---------------------|
| 0.5B     |      150 | all facts (150)                  |      37 |                     4.7 |                      93.7 | +5 (-4 to +14)             | +12 (-4 to +27)      | +20 (+11 to +29) | +1 (-1 to +2)   | +9 (+5 to +13)       |
| 0.5B     |      150 | without wrong-person facts (135) |      34 |                     1.5 |                      97.8 | +2 (-3 to +9)              | +11 (-4 to +27)      | +22 (+13 to +31) | +1 (-1 to +2)   | +10 (+6 to +14)      |
| 0.5B     |      150 | without any listed fact (128)    |      32 |                     1.6 |                      97.7 | +2 (-3 to +9)              | +9 (-8 to +25)       | +22 (+12 to +31) | +1 (-1 to +2)   | +11 (+6 to +15)      |
| 0.5B     |      150 | full names only (123)            |      32 |                     0   |                      98.4 | +0 (+0 to +0)              | +11 (-5 to +27)      | +24 (+14 to +33) | +1 (-1 to +2)   | +11 (+7 to +16)      |
| 0.5B     |      300 | all facts (300)                  |      75 |                     3.7 |                      94.5 | +8 (+1 to +15)             | +6 (-4 to +17)       | +22 (+16 to +27) | +1 (+0 to +2)   | +7 (+5 to +10)       |
| 0.5B     |      300 | without wrong-person facts (285) |      72 |                     2.1 |                      96.5 | +6 (+1 to +12)             | +6 (-5 to +16)       | +23 (+17 to +29) | +1 (+0 to +3)   | +8 (+5 to +11)       |
| 0.5B     |      300 | without any listed fact (278)    |      70 |                     2.2 |                      96.4 | +7 (+1 to +14)             | +5 (-7 to +15)       | +23 (+17 to +29) | +1 (+0 to +3)   | +8 (+5 to +11)       |
| 0.5B     |      300 | full names only (246)            |      62 |                     0   |                      98.4 | +0 (+0 to +0)              | +5 (-6 to +16)       | +25 (+19 to +32) | +2 (+0 to +3)   | +9 (+5 to +12)       |
| 1.5B     |      150 | all facts (150)                  |      30 |                     6   |                      94   | +22 (+7 to +37)            | +26 (+9 to +42)      | +10 (+3 to +17)  | +1 (+0 to +3)   | +5 (+2 to +9)        |
| 1.5B     |      150 | without wrong-person facts (135) |      23 |                     2.2 |                      97.8 | +8 (-2 to +21)             | +20 (+2 to +37)      | +11 (+3 to +19)  | +1 (+0 to +3)   | +6 (+2 to +10)       |
| 1.5B     |      150 | without any listed fact (128)    |      23 |                     2.3 |                      97.7 | +8 (-2 to +21)             | +20 (+2 to +38)      | +11 (+2 to +20)  | +2 (+0 to +3)   | +5 (+2 to +9)        |
| 1.5B     |      150 | full names only (123)            |      20 |                     0.8 |                      98.4 | +5 (+0 to +15)             | +12 (-7 to +31)      | +11 (+2 to +20)  | +2 (+0 to +3)   | +6 (+2 to +10)       |
| 1.5B     |      300 | all facts (300)                  |      62 |                     5   |                      93.7 | +20 (+11 to +30)           | +18 (+7 to +29)      | +17 (+12 to +23) | +2 (+0 to +3)   | +5 (+2 to +7)        |
| 1.5B     |      300 | without wrong-person facts (285) |      55 |                     3.2 |                      95.4 | +14 (+6 to +24)            | +15 (+2 to +27)      | +18 (+12 to +24) | +2 (+0 to +3)   | +5 (+2 to +8)        |
| 1.5B     |      300 | without any listed fact (278)    |      55 |                     3.2 |                      95.3 | +14 (+6 to +24)            | +15 (+2 to +27)      | +18 (+13 to +24) | +2 (+0 to +3)   | +5 (+2 to +7)        |
| 1.5B     |      300 | full names only (246)            |      42 |                     0.4 |                      99   | +2 (+0 to +7)              | +6 (-8 to +19)       | +21 (+14 to +28) | +2 (+0 to +3)   | +5 (+2 to +9)        |
| 3B       |      150 | all facts (150)                  |      27 |                     3.7 |                      94   | +9 (-2 to +22)             | +30 (+17 to +42)     | -22 (-31 to -14) | +8 (+5 to +11)  | -5 (-9 to -2)        |
| 3B       |      150 | without wrong-person facts (135) |      24 |                     1.5 |                      97.8 | +3 (-3 to +12)             | +27 (+14 to +40)     | -24 (-33 to -16) | +9 (+6 to +12)  | -6 (-10 to -2)       |
| 3B       |      150 | without any listed fact (128)    |      23 |                     1.6 |                      97.7 | +3 (-3 to +13)             | +27 (+12 to +40)     | -25 (-34 to -16) | +9 (+5 to +12)  | -6 (-10 to -2)       |
| 3B       |      150 | full names only (123)            |      21 |                     0   |                      98.4 | +0 (+0 to +0)              | +22 (+7 to +36)      | -25 (-35 to -15) | +10 (+7 to +14) | -8 (-12 to -4)       |

## Retrieval, 150 facts, true date stamps

| reader   | retriever   | facts kept                 | newest_first   | decay           | latest          | date stamps, raw   | date stamps, latest   |
|:---------|:------------|:---------------------------|:---------------|:----------------|:----------------|:-------------------|:----------------------|
| 0.5B     | bm25        | all facts                  | +0 (-4 to +4)  | +9 (+3 to +15)  | +7 (+1 to +13)  | -1 (-3 to +1)      | -1 (-3 to +1)         |
| 0.5B     | dense       | all facts                  | -1 (-5 to +3)  | +13 (+6 to +20) | +13 (+7 to +20) | +1 (+0 to +3)      | +1 (+0 to +2)         |
| 0.5B     | bm25        | without wrong-person facts | +0 (-4 to +4)  | +11 (+5 to +18) | +10 (+4 to +16) | -1 (-4 to +0)      | -1 (-4 to +1)         |
| 0.5B     | dense       | without wrong-person facts | -1 (-5 to +4)  | +15 (+7 to +22) | +16 (+8 to +23) | +1 (+0 to +4)      | +1 (+0 to +2)         |
| 0.5B     | bm25        | without any listed fact    | +0 (-5 to +5)  | +12 (+5 to +19) | +10 (+4 to +17) | -2 (-4 to +0)      | -1 (-3 to +2)         |
| 0.5B     | dense       | without any listed fact    | -1 (-5 to +4)  | +14 (+6 to +22) | +15 (+8 to +23) | +2 (+0 to +4)      | +1 (+0 to +2)         |
| 0.5B     | bm25        | full names only            | +1 (-4 to +6)  | +13 (+7 to +20) | +11 (+5 to +17) | -2 (-4 to +0)      | -1 (-3 to +2)         |
| 0.5B     | dense       | full names only            | +0 (-5 to +5)  | +13 (+6 to +20) | +15 (+7 to +22) | +2 (+0 to +4)      | +1 (+0 to +2)         |
| 1.5B     | bm25        | all facts                  | +1 (-3 to +4)  | +5 (-1 to +10)  | +5 (-1 to +11)  | +1 (-1 to +4)      | -1 (-5 to +1)         |
| 1.5B     | dense       | all facts                  | +0 (-4 to +4)  | +10 (+3 to +17) | +10 (+3 to +17) | -2 (-5 to +1)      | -1 (-3 to +0)         |
| 1.5B     | bm25        | without wrong-person facts | +1 (-3 to +4)  | +6 (+0 to +12)  | +6 (-1 to +13)  | +1 (-1 to +3)      | -1 (-5 to +2)         |
| 1.5B     | dense       | without wrong-person facts | +0 (-4 to +4)  | +10 (+3 to +19) | +12 (+5 to +19) | -2 (-6 to +1)      | -1 (-4 to +0)         |
| 1.5B     | bm25        | without any listed fact    | +2 (-2 to +5)  | +7 (+2 to +13)  | +7 (+0 to +14)  | +0 (-2 to +2)      | -1 (-4 to +2)         |
| 1.5B     | dense       | without any listed fact    | +0 (-4 to +4)  | +11 (+3 to +19) | +12 (+5 to +20) | -2 (-6 to +1)      | -2 (-4 to +0)         |
| 1.5B     | bm25        | full names only            | +1 (-3 to +5)  | +7 (+0 to +13)  | +4 (-3 to +11)  | +1 (-2 to +3)      | -3 (-7 to -1)         |
| 1.5B     | dense       | full names only            | +0 (-4 to +4)  | +8 (+0 to +16)  | +10 (+3 to +17) | -2 (-5 to +2)      | -1 (-2 to +0)         |
| 3B       | bm25        | all facts                  | -5 (-10 to +1) | +4 (-2 to +11)  | +5 (-1 to +11)  | +5 (+1 to +9)      | +0 (-4 to +4)         |
| 3B       | dense       | all facts                  | -1 (-6 to +5)  | +11 (+4 to +19) | +9 (+1 to +17)  | +4 (-1 to +9)      | -1 (-4 to +1)         |
| 3B       | bm25        | without wrong-person facts | -4 (-10 to +1) | +7 (+1 to +13)  | +8 (+2 to +14)  | +4 (+1 to +8)      | +1 (-4 to +5)         |
| 3B       | dense       | without wrong-person facts | -1 (-7 to +4)  | +13 (+5 to +21) | +10 (+2 to +19) | +4 (-1 to +8)      | -1 (-3 to +1)         |
| 3B       | bm25        | without any listed fact    | -4 (-10 to +2) | +8 (+2 to +15)  | +9 (+2 to +16)  | +4 (+0 to +8)      | +2 (-2 to +5)         |
| 3B       | dense       | without any listed fact    | -1 (-7 to +5)  | +13 (+5 to +22) | +11 (+2 to +20) | +4 (-1 to +9)      | +0 (-2 to +2)         |
| 3B       | bm25        | full names only            | -4 (-11 to +2) | +7 (+0 to +14)  | +7 (+1 to +14)  | +4 (+0 to +8)      | +0 (-5 to +4)         |
| 3B       | dense       | full names only            | -2 (-7 to +4)  | +11 (+2 to +19) | +8 (-1 to +17)  | +5 (+0 to +10)     | -1 (-4 to +2)         |
