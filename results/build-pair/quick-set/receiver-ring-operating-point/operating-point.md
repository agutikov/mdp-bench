### oneway-4k-consume (6 and 6 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 373223 | 364581 |
| rate | resp | 377562 | 359132 |
| datagrams per recvmmsg | req | 1.33 | 1.66 |
| datagrams per recvmmsg | resp | 37 | 15 |
| recvmmsg calls a second | req | 4933 | 4717 |
| recvmmsg calls a second | resp | 9090 | 22030 |
| datagrams per sendmmsg | req | 31 | 31 |
| datagrams per sendmmsg | resp | 1.03 | 1.04 |
| mdp-recv busy | req | 0.125 | 0.125 |
| mdp-recv busy | resp | 0.512 | 0.429 |
| mdp-send busy | req | 0.393 | 0.393 |
| mdp-send busy | resp | 0.156 | 0.122 |
| application busy | req | 0.207 | 0.206 |
| application busy | resp | 0.234 | 0.201 |
| pending transmissions, mean | req | 219 | 310 |
| pending transmissions, mean | resp | 0 | 0 |
| pending transmissions, largest | req | 1024 | 1024 |
| pending transmissions, largest | resp | 0 | 0 |
| pending confirmations, mean | req | 0 | 0 |
| pending confirmations, mean | resp | 39262 | 43858 |
| pending confirmations, largest | req | 0 | 0 |
| pending confirmations, largest | resp | 80112 | 82922 |
| delivery queue, mean | req | 0 | 0 |
| delivery queue, mean | resp | 5.32 | 3.29 |
| delivery queue, largest | req | 0 | 0 |
| delivery queue, largest | resp | 98 | 32 |
| kernel drops | req | 0 | 0 |
| kernel drops | resp | 576 | 670 |
| data retransmissions | req | 576 | 670 |
| data retransmissions | resp | 0 | 0 |

### oneway-4k (6 and 6 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 327851 | 333588 |
| rate | resp | 327817 | 333128 |
| datagrams per recvmmsg | req | 1.66 | 3.71 |
| datagrams per recvmmsg | resp | 6.83 | 3.99 |
| recvmmsg calls a second | req | 6016 | 5013 |
| recvmmsg calls a second | resp | 44559 | 77697 |
| datagrams per sendmmsg | req | 14 | 12 |
| datagrams per sendmmsg | resp | 1 | 1 |
| mdp-recv busy | req | 0.132 | 0.137 |
| mdp-recv busy | resp | 0.378 | 0.343 |
| mdp-send busy | req | 0.38 | 0.381 |
| mdp-send busy | resp | 0.109 | 0.09 |
| application busy | req | 0.849 | 0.878 |
| application busy | resp | 0.67 | 0.668 |
| pending transmissions, mean | req | 82 | 93 |
| pending transmissions, mean | resp | 0 | 0 |
| pending transmissions, largest | req | 472 | 872 |
| pending transmissions, largest | resp | 0 | 0 |
| pending confirmations, mean | req | 0 | 0 |
| pending confirmations, mean | resp | 30494 | 24183 |
| pending confirmations, largest | req | 0 | 0 |
| pending confirmations, largest | resp | 85208 | 78850 |
| delivery queue, mean | req | 0 | 0 |
| delivery queue, mean | resp | 26 | 22 |
| delivery queue, largest | req | 0 | 0 |
| delivery queue, largest | resp | 308 | 290 |
| kernel drops | req | 0 | 0 |
| kernel drops | resp | 402 | 416 |
| data retransmissions | req | 402 | 416 |
| data retransmissions | resp | 0 | 0 |

### rr-1024-consume (6 and 6 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 321632 | 359651 |
| rate | resp | 321558 | 358789 |
| datagrams per recvmmsg | req | 209 | 77 |
| datagrams per recvmmsg | resp | 30 | 17 |
| recvmmsg calls a second | req | 1419 | 4340 |
| recvmmsg calls a second | resp | 9972 | 19595 |
| datagrams per sendmmsg | req | 26 | 29 |
| datagrams per sendmmsg | resp | 27 | 29 |
| mdp-recv busy | req | 0.562 | 0.483 |
| mdp-recv busy | resp | 0.46 | 0.433 |
| mdp-send busy | req | 0.44 | 0.429 |
| mdp-send busy | resp | 0.436 | 0.431 |
| application busy | req | 0.478 | 0.434 |
| application busy | resp | 0.281 | 0.287 |
| pending transmissions, mean | req | 430 | 348 |
| pending transmissions, mean | resp | 436 | 294 |
| pending transmissions, largest | req | 940 | 952 |
| pending transmissions, largest | resp | 992 | 888 |
| pending confirmations, mean | req | 2736 | 2224 |
| pending confirmations, mean | resp | 1495 | 10501 |
| pending confirmations, largest | req | 54199 | 36663 |
| pending confirmations, largest | resp | 33344 | 65522 |
| delivery queue, mean | req | 5.28 | 11 |
| delivery queue, mean | resp | 24 | 29 |
| delivery queue, largest | req | 95 | 162 |
| delivery queue, largest | resp | 194 | 258 |
| kernel drops | req | 28 | 66 |
| kernel drops | resp | 64 | 228 |
| data retransmissions | req | 64 | 228 |
| data retransmissions | resp | 28 | 66 |

### rr-1024 (6 and 6 runs)

| | role | A | B |
| --- | --- | --- | --- |
| rate | req | 184921 | 196365 |
| rate | resp | 184810 | 196220 |
| datagrams per recvmmsg | req | 12 | 8.77 |
| datagrams per recvmmsg | resp | 13 | 8.71 |
| recvmmsg calls a second | req | 14480 | 21212 |
| recvmmsg calls a second | resp | 13344 | 21448 |
| datagrams per sendmmsg | req | 14 | 14 |
| datagrams per sendmmsg | resp | 11 | 11 |
| mdp-recv busy | req | 0.26 | 0.236 |
| mdp-recv busy | resp | 0.247 | 0.225 |
| mdp-send busy | req | 0.248 | 0.24 |
| mdp-send busy | resp | 0.254 | 0.246 |
| application busy | req | 0.887 | 0.931 |
| application busy | resp | 0.83 | 0.87 |
| pending transmissions, mean | req | 91 | 75 |
| pending transmissions, mean | resp | 85 | 79 |
| pending transmissions, largest | req | 474 | 370 |
| pending transmissions, largest | resp | 388 | 425 |
| pending confirmations, mean | req | 121 | 129 |
| pending confirmations, mean | resp | 102 | 84 |
| pending confirmations, largest | req | 907 | 899 |
| pending confirmations, largest | resp | 435 | 298 |
| delivery queue, mean | req | 9.89 | 15 |
| delivery queue, mean | resp | 521 | 525 |
| delivery queue, largest | req | 138 | 154 |
| delivery queue, largest | resp | 850 | 848 |
| kernel drops | req | 0 | 0 |
| kernel drops | resp | 0 | 0 |
| data retransmissions | req | 0 | 0 |
| data retransmissions | resp | 0 | 0 |

