| target | acts | best layer | n (pos) | AUC | shuffled mean / p95 | p, corrected over layers | text-baseline AUC |
|---|---|---|---|---|---|---|---|
| a_only_any | qwen-pt/base | 4 | 81 (27) | 0.636 | 0.492 / 0.617 | 0.347 | 0.530 |
| a_only_any | qwen/base | 21 | 81 (27) | 0.588 | 0.493 / 0.618 | 0.564 | 0.530 |
| a_only_cluster | qwen-pt/base | 3 | 75 (34) | 0.555 | 0.499 / 0.631 | 0.832 | 0.435 |
| a_only_cluster | qwen/base | 3 | 75 (34) | 0.583 | 0.497 / 0.620 | 0.644 | 0.435 |
| a_use:a:join | qwen-pt/base | 16 | 164 (21) | 0.940 | 0.491 / 0.626 | 0.010 | 0.785 |
| a_use:a:join | qwen/base | 28 | 164 (21) | 0.836 | 0.493 / 0.641 | 0.010 | 0.785 |
| a_use:b:sum | qwen-pt/base | 22 | 176 (41) | 0.895 | 0.495 / 0.602 | 0.010 | 0.738 |
| a_use:b:sum | qwen/base | 2 | 176 (41) | 0.744 | 0.508 / 0.615 | 0.010 | 0.738 |
| a_use:c:dict | qwen-pt/base | 24 | 165 (16) | 0.934 | 0.503 / 0.658 | 0.010 | 0.568 |
| a_use:c:dict | qwen/base | 27 | 165 (16) | 0.860 | 0.494 / 0.653 | 0.020 | 0.568 |
| a_use:c:maxmin | qwen-pt/base | 23 | 170 (42) | 0.941 | 0.491 / 0.615 | 0.010 | 0.658 |
| a_use:c:maxmin | qwen/base | 22 | 170 (42) | 0.881 | 0.495 / 0.602 | 0.010 | 0.658 |
| a_use:c:set | qwen-pt/base | 21 | 179 (17) | 0.903 | 0.485 / 0.640 | 0.010 | 0.462 |
| a_use:c:set | qwen/base | 21 | 179 (17) | 0.859 | 0.506 / 0.659 | 0.010 | 0.462 |
| a_use:c:sort | qwen-pt/base | 26 | 173 (26) | 0.922 | 0.492 / 0.620 | 0.010 | 0.591 |
| a_use:c:sort | qwen/base | 21 | 173 (26) | 0.849 | 0.506 / 0.635 | 0.010 | 0.591 |
| a_use:m:collections | qwen-pt/base | 20 | 173 (15) | 0.977 | 0.502 / 0.659 | 0.010 | 0.631 |
| a_use:m:collections | qwen/base | 23 | 173 (15) | 0.949 | 0.504 / 0.659 | 0.010 | 0.631 |
| a_use:m:math | qwen-pt/base | 28 | 146 (27) | 0.951 | 0.499 / 0.645 | 0.010 | 0.730 |
| a_use:m:math | qwen/base | 28 | 146 (27) | 0.904 | 0.493 / 0.611 | 0.010 | 0.730 |
| b_use:a:join | qwen-pt/base | 26 | 183 (18) | 0.914 | 0.515 / 0.655 | 0.010 | 0.725 |
| b_use:a:join | qwen/base | 28 | 183 (18) | 0.842 | 0.509 / 0.686 | 0.010 | 0.725 |
| b_use:b:sum | qwen-pt/base | 21 | 177 (43) | 0.871 | 0.497 / 0.629 | 0.010 | 0.725 |
| b_use:b:sum | qwen/base | 19 | 177 (43) | 0.836 | 0.487 / 0.614 | 0.010 | 0.725 |
| b_use:c:dict | qwen-pt/base | 24 | 164 (19) | 0.956 | 0.498 / 0.644 | 0.010 | 0.585 |
| b_use:c:dict | qwen/base | 26 | 164 (19) | 0.889 | 0.495 / 0.621 | 0.010 | 0.585 |
| b_use:c:maxmin | qwen-pt/base | 21 | 172 (36) | 0.907 | 0.513 / 0.644 | 0.010 | 0.667 |
| b_use:c:maxmin | qwen/base | 28 | 172 (36) | 0.863 | 0.510 / 0.597 | 0.010 | 0.667 |
| b_use:c:set | qwen-pt/base | 21 | 176 (18) | 0.908 | 0.488 / 0.633 | 0.010 | 0.566 |
| b_use:c:set | qwen/base | 19 | 176 (18) | 0.891 | 0.488 / 0.645 | 0.010 | 0.566 |
| b_use:c:sort | qwen-pt/base | 27 | 181 (19) | 0.930 | 0.508 / 0.686 | 0.010 | 0.621 |
| b_use:c:sort | qwen/base | 28 | 181 (19) | 0.801 | 0.509 / 0.660 | 0.010 | 0.621 |
| b_use:m:collections | qwen-pt/base | 27 | 144 (15) | 0.988 | 0.490 / 0.641 | 0.010 | 0.758 |
| b_use:m:collections | qwen/base | 22 | 144 (15) | 0.982 | 0.500 / 0.672 | 0.010 | 0.758 |
| b_use:m:math | qwen-pt/base | 26 | 149 (19) | 0.979 | 0.501 / 0.637 | 0.010 | 0.763 |
| b_use:m:math | qwen/base | 23 | 149 (19) | 0.983 | 0.505 / 0.669 | 0.010 | 0.763 |

The p-value compares the best layer with the best layer of each label shuffle (same permutations for every layer). A probe that does not beat the text baseline may only be reading the problem's wording.
