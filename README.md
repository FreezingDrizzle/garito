# Garito - Underground Pirate Gambling Den

This repo contains verification scripts for the Roulette, Lottery, and Sic-bo games.
You can run this on your PC with the informatino provided on the game to verify
the result shown in the web ui. 

All games on Pirate Garito are provably fair and verifiable!

# roulette-verify.py
Either edit the python script for the blockhash and spin-in or provide it on the command line
--expect <mumber> will assert (prove true or false) if the result is what is expected
provided the information given.

```shell
python verify_spin.py
python verify_spin.py --expect 17
python verify_spin.py --json
python verify_spin.py --block-hash <hash> --spin-id <spin_id> --modulus 38
```
