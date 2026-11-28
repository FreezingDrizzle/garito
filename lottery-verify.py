import hashlib
import random

# ========== ENTER VALUES HERE ==========

# Enter game hash (shown at game start)
game_hash = "YOUR_GAME_HASH_HERE"

# Enter game secret (revealed after draw)
game_secret = "YOUR_GAME_SECRET_HERE"

# Enter ARRR block hash (from Pirate Chain blockchain)
block_hash = "YOUR_BLOCK_HASH_HERE"

# ========================================

# Verify the hash matches
secret_hashed = hashlib.sha512()
secret_hashed.update(game_secret.encode())
secret_hashed = secret_hashed.hexdigest()

if secret_hashed == game_hash:
    # Extract actual secret (after the pipe)
    game_secret = game_secret.split("|")[1]

    # Generate winning number
    seed = game_secret + block_hash
    random.seed(seed)
    winning_number = random.randint(1, 10000)

    print(f"✅ Hash verified!")
    print(f"🎉 Winning number: {winning_number}")
else:
    print("❌ Invalid game hash! The secret does not match.")
