### oneway-4k-consume (6 and 6 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 547732 | 478822 |
| rate | resp | 543516 | 465374 |
| datagrams per recvmmsg | req | 1.31 | 1.92 |
| datagrams per recvmmsg | resp | 31 | 10 |
| recvmmsg calls a second | req | 7928 | 5928 |
| recvmmsg calls a second | resp | 15886 | 42097 |
| datagrams per sendmmsg | req | 31 | 31 |
| datagrams per sendmmsg | resp | 1.02 | 1.04 |
| mdp-recv busy | req | 0.185 | 0.166 |
| mdp-recv busy | resp | 0.739 | 0.479 |
| mdp-send busy | req | 0.577 | 0.524 |
| mdp-send busy | resp | 0.216 | 0.0821 |
| application busy | req | 0.303 | 0.275 |
| application busy | resp | 0.334 | 0.23 |
| pending transmissions, mean | req | 271 | 385 |
| pending transmissions, mean | resp | 0 | 0 |
| pending transmissions, largest | req | 1024 | 1024 |
| pending transmissions, largest | resp | 0 | 0 |
| pending confirmations, mean | req | 0 | 0 |
| pending confirmations, mean | resp | 50896 | 54402 |
| pending confirmations, largest | req | 0 | 0 |
| pending confirmations, largest | resp | 130246 | 111178 |
| delivery queue, mean | req | 0 | 0 |
| delivery queue, mean | resp | 7.9 | 7.84 |
| delivery queue, largest | req | 0 | 0 |
| delivery queue, largest | resp | 166 | 132 |
| kernel drops | req | 0 | 0 |
| kernel drops | resp | 604 | 800 |
| data retransmissions | req | 604 | 800 |
| data retransmissions | resp | 0 | 0 |

### oneway-4k (6 and 6 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 328232 | 343177 |
| rate | resp | 327387 | 339137 |
| datagrams per recvmmsg | req | 1.67 | 4.92 |
| datagrams per recvmmsg | resp | 6.72 | 3.71 |
| recvmmsg calls a second | req | 6083 | 4309 |
| recvmmsg calls a second | resp | 45208 | 84814 |
| datagrams per sendmmsg | req | 13 | 11 |
| datagrams per sendmmsg | resp | 1 | 1 |
| mdp-recv busy | req | 0.132 | 0.133 |
| mdp-recv busy | resp | 0.377 | 0.347 |
| mdp-send busy | req | 0.38 | 0.381 |
| mdp-send busy | resp | 0.107 | 0.0913 |
| application busy | req | 0.853 | 0.888 |
| application busy | resp | 0.67 | 0.677 |
| pending transmissions, mean | req | 97 | 98 |
| pending transmissions, mean | resp | 0 | 0 |
| pending transmissions, largest | req | 593 | 901 |
| pending transmissions, largest | resp | 0 | 0 |
| pending confirmations, mean | req | 0 | 0 |
| pending confirmations, mean | resp | 24673 | 22070 |
| pending confirmations, largest | req | 0 | 0 |
| pending confirmations, largest | resp | 85160 | 82273 |
| delivery queue, mean | req | 0 | 0 |
| delivery queue, mean | resp | 20 | 22 |
| delivery queue, largest | req | 0 | 0 |
| delivery queue, largest | resp | 240 | 396 |
| kernel drops | req | 0 | 0 |
| kernel drops | resp | 338 | 300 |
| data retransmissions | req | 338 | 300 |
| data retransmissions | resp | 0 | 0 |

### rr-1024-consume (6 and 6 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 323333 | 382110 |
| rate | resp | 322246 | 381112 |
| datagrams per recvmmsg | req | 202 | 82 |
| datagrams per recvmmsg | resp | 29 | 16 |
| recvmmsg calls a second | req | 1484 | 4311 |
| recvmmsg calls a second | resp | 10151 | 21712 |
| datagrams per sendmmsg | req | 26 | 29 |
| datagrams per sendmmsg | resp | 27 | 29 |
| mdp-recv busy | req | 0.563 | 0.514 |
| mdp-recv busy | resp | 0.464 | 0.461 |
| mdp-send busy | req | 0.442 | 0.455 |
| mdp-send busy | resp | 0.437 | 0.459 |
| application busy | req | 0.477 | 0.462 |
| application busy | resp | 0.284 | 0.303 |
| pending transmissions, mean | req | 423 | 358 |
| pending transmissions, mean | resp | 452 | 378 |
| pending transmissions, largest | req | 966 | 884 |
| pending transmissions, largest | resp | 976 | 898 |
| pending confirmations, mean | req | 480 | 2814 |
| pending confirmations, mean | resp | 3928 | 11962 |
| pending confirmations, largest | req | 992 | 47388 |
| pending confirmations, largest | resp | 54320 | 71737 |
| delivery queue, mean | req | 14 | 8.95 |
| delivery queue, mean | resp | 22 | 25 |
| delivery queue, largest | req | 143 | 82 |
| delivery queue, largest | resp | 147 | 312 |
| kernel drops | req | 6 | 69 |
| kernel drops | resp | 89 | 236 |
| data retransmissions | req | 96 | 236 |
| data retransmissions | resp | 6 | 69 |

### rr-1024 (6 and 6 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 184532 | 195593 |
| rate | resp | 184419 | 195529 |
| datagrams per recvmmsg | req | 12 | 8.63 |
| datagrams per recvmmsg | resp | 13 | 8.63 |
| recvmmsg calls a second | req | 14930 | 21497 |
| recvmmsg calls a second | resp | 13232 | 21525 |
| datagrams per sendmmsg | req | 14 | 14 |
| datagrams per sendmmsg | resp | 11 | 11 |
| mdp-recv busy | req | 0.26 | 0.235 |
| mdp-recv busy | resp | 0.247 | 0.226 |
| mdp-send busy | req | 0.248 | 0.238 |
| mdp-send busy | resp | 0.254 | 0.246 |
| application busy | req | 0.887 | 0.924 |
| application busy | resp | 0.83 | 0.868 |
| pending transmissions, mean | req | 75 | 84 |
| pending transmissions, mean | resp | 85 | 77 |
| pending transmissions, largest | req | 420 | 434 |
| pending transmissions, largest | resp | 574 | 458 |
| pending confirmations, mean | req | 118 | 121 |
| pending confirmations, mean | resp | 93 | 100 |
| pending confirmations, largest | req | 826 | 885 |
| pending confirmations, largest | resp | 368 | 494 |
| delivery queue, mean | req | 11 | 12 |
| delivery queue, mean | resp | 515 | 527 |
| delivery queue, largest | req | 164 | 134 |
| delivery queue, largest | resp | 850 | 850 |
| kernel drops | req | 0 | 0 |
| kernel drops | resp | 0 | 0 |
| data retransmissions | req | 0 | 0 |
| data retransmissions | resp | 0 | 0 |

