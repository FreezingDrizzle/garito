# Garito - Underground Pirate Gambling Den

This repo contains verification scripts for the Roulette, Lottery, and Sic-bo games.
You can run this on your PC with the informatino provided on the game to verify
the result shown in the web ui. 

All games on Pirate Garito are provably fair and verifiable!

### roulette-verify.py
Either edit the python script for the blockhash and spin-in or provide it on the command line
--expect <mumber> will assert (prove true or false) if the result is what is expected
provided the information given.

```shell
python roulette-verify.py
python roulette-verify.py --expect 17
python roulette-verify.py --json
python roulette-verify.py --block-hash <hash> --spin-id <spin_id> --modulus 38
```
### lottery-verify.py
Edit the first 3 values of the script with what is shown on the site in the History.

```shell
python lottery-verify.py
```

### sicbo-verify.py
