# Futoshiki Blitz

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/yudi04cod/aica-futoshiki-blitz/rank.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/yudi04cod/aica-futoshiki-blitz/reward.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun competition [Futoshiki Blitz](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).
Referral code: 38m33ybw

## What it does

A fast Futoshiki solver using bitmask domains for every cell. It propagates inequality bounds through empty cells, applies row and column all-different reasoning including hidden singles, and branches on the most constrained cell. It reads the grading batch from /input and writes matching grids to /output, with a stdin/stdout fallback for local checks.
