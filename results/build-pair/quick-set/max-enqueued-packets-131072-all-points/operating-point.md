### oneway-4k-consume (6 and 6 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 365560 | 460563 |
| rate | resp | 359670 | 463137 |
| datagrams per recvmmsg | req | 1.63 | 1.83 |
| datagrams per recvmmsg | resp | 15 | 11 |
| recvmmsg calls a second | req | 4745 | 6200 |
| recvmmsg calls a second | resp | 22217 | 39364 |
| datagrams per sendmmsg | req | 31 | 31 |
| datagrams per sendmmsg | resp | 1.04 | 1.03 |
| mdp-recv busy | req | 0.119 | 0.167 |
| mdp-recv busy | resp | 0.421 | 0.494 |
| mdp-send busy | req | 0.387 | 0.507 |
| mdp-send busy | resp | 0.114 | 0.095 |
| application busy | req | 0.2 | 0.27 |
| application busy | resp | 0.196 | 0.232 |
| pending transmissions, mean | req | 281 | 365 |
| pending transmissions, mean | resp | 0 | 0 |
| pending transmissions, largest | req | 1024 | 1024 |
| pending transmissions, largest | resp | 0 | 0 |
| pending confirmations, mean | req | 0 | 0 |
| pending confirmations, mean | resp | 43306 | 52761 |
| pending confirmations, largest | req | 0 | 0 |
| pending confirmations, largest | resp | 83904 | 124153 |
| delivery queue, mean | req | 0 | 0 |
| delivery queue, mean | resp | 1.64 | 12 |
| delivery queue, largest | req | 0 | 0 |
| delivery queue, largest | resp | 20 | 249 |
| kernel drops | req | 0 | 0 |
| kernel drops | resp | 672 | 768 |
| data retransmissions | req | 672 | 768 |
| data retransmissions | resp | 0 | 0 |

### oneway-4k (6 and 6 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 337238 | 341947 |
| rate | resp | 334760 | 341330 |
| datagrams per recvmmsg | req | 4.15 | 4.78 |
| datagrams per recvmmsg | resp | 3.93 | 3.73 |
| recvmmsg calls a second | req | 4721 | 4422 |
| recvmmsg calls a second | resp | 78984 | 84208 |
| datagrams per sendmmsg | req | 11 | 11 |
| datagrams per sendmmsg | resp | 1 | 1 |
| mdp-recv busy | req | 0.136 | 0.133 |
| mdp-recv busy | resp | 0.344 | 0.345 |
| mdp-send busy | req | 0.382 | 0.382 |
| mdp-send busy | resp | 0.0913 | 0.0916 |
| application busy | req | 0.883 | 0.89 |
| application busy | resp | 0.669 | 0.676 |
| pending transmissions, mean | req | 86 | 89 |
| pending transmissions, mean | resp | 0 | 0 |
| pending transmissions, largest | req | 568 | 424 |
| pending transmissions, largest | resp | 0 | 0 |
| pending confirmations, mean | req | 0 | 0 |
| pending confirmations, mean | resp | 21649 | 20698 |
| pending confirmations, largest | req | 0 | 0 |
| pending confirmations, largest | resp | 77824 | 77259 |
| delivery queue, mean | req | 0 | 0 |
| delivery queue, mean | resp | 29 | 19 |
| delivery queue, largest | req | 0 | 0 |
| delivery queue, largest | resp | 511 | 224 |
| kernel drops | req | 0 | 0 |
| kernel drops | resp | 413 | 351 |
| data retransmissions | req | 413 | 351 |
| data retransmissions | resp | 0 | 0 |

### rr-1024-consume (6 and 6 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 356963 | 382264 |
| rate | resp | 348516 | 381510 |
| datagrams per recvmmsg | req | 79 | 81 |
| datagrams per recvmmsg | resp | 16 | 16 |
| recvmmsg calls a second | req | 4148 | 4355 |
| recvmmsg calls a second | resp | 19868 | 21967 |
| datagrams per sendmmsg | req | 29 | 29 |
| datagrams per sendmmsg | resp | 29 | 29 |
| mdp-recv busy | req | 0.472 | 0.515 |
| mdp-recv busy | resp | 0.425 | 0.463 |
| mdp-send busy | req | 0.423 | 0.458 |
| mdp-send busy | resp | 0.424 | 0.463 |
| application busy | req | 0.425 | 0.464 |
| application busy | resp | 0.283 | 0.308 |
| pending transmissions, mean | req | 314 | 357 |
| pending transmissions, mean | resp | 325 | 379 |
| pending transmissions, largest | req | 904 | 984 |
| pending transmissions, largest | resp | 871 | 916 |
| pending confirmations, mean | req | 3682 | 3037 |
| pending confirmations, mean | resp | 11726 | 12683 |
| pending confirmations, largest | req | 55270 | 58925 |
| pending confirmations, largest | resp | 65504 | 72318 |
| delivery queue, mean | req | 12 | 14 |
| delivery queue, mean | resp | 25 | 28 |
| delivery queue, largest | req | 191 | 121 |
| delivery queue, largest | resp | 327 | 244 |
| kernel drops | req | 68 | 50 |
| kernel drops | resp | 234 | 219 |
| data retransmissions | req | 234 | 219 |
| data retransmissions | resp | 68 | 50 |

### rr-1024 (24 and 24 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 160263 | 160275 |
| rate | resp | 160125 | 160183 |
| datagrams per recvmmsg | req | 6.8 | 6.98 |
| datagrams per recvmmsg | resp | 6.87 | 6.91 |
| recvmmsg calls a second | req | 22477 | 22139 |
| recvmmsg calls a second | resp | 22724 | 22640 |
| datagrams per sendmmsg | req | 11 | 11 |
| datagrams per sendmmsg | resp | 9.16 | 9.15 |
| mdp-recv busy | req | 0.216 | 0.214 |
| mdp-recv busy | resp | 0.22 | 0.221 |
| mdp-send busy | req | 0.237 | 0.238 |
| mdp-send busy | resp | 0.246 | 0.246 |
| application busy | req | 0.771 | 0.766 |
| application busy | resp | 0.72 | 0.718 |
| pending transmissions, mean | req | 45 | 39 |
| pending transmissions, mean | resp | 42 | 46 |
| pending transmissions, largest | req | 155 | 170 |
| pending transmissions, largest | resp | 148 | 150 |
| pending confirmations, mean | req | 72 | 68 |
| pending confirmations, mean | resp | 54 | 52 |
| pending confirmations, largest | req | 346 | 405 |
| pending confirmations, largest | resp | 152 | 138 |
| delivery queue, mean | req | 4.65 | 6.29 |
| delivery queue, mean | resp | 243 | 231 |
| delivery queue, largest | req | 68 | 82 |
| delivery queue, largest | resp | 424 | 416 |
| kernel drops | req | 0 | 0 |
| kernel drops | resp | 0 | 0 |
| data retransmissions | req | 0 | 0 |
| data retransmissions | resp | 0 | 0 |

