import os
import random
import time
from beem import Steem
from beem.account import Account
from beem.comment import Comment

# =========================================================================
# 1. CONFIGURATION
# =========================================================================
TARGET_AUTHORS = ["thestorybook", "cookfood"]
VOTE_WEIGHT = 100
VOTE_DELAY_SECONDS = 1.0  # Small pause between broadcasts to ease node load

VOTER_ACCOUNTS = [
    "cryptoza",
    "fodom",
    "hima159",
    "jehan11",
    "kelvintonge",
    "lifewith-jess",
    "molly16",
    "kavii",
    "steemilt",
    "steemtax",
    "surya-mani",
    "thestorybook",
    "vla-dimir",
    "zikray",
    "aanya-divya",
    "blog.god",
    "cookfood",
    "freemanj",
    "gikunju",
]

STEEM_NODES = [
    "https://api.moecki.online",
    "https://api.campingclub.me",
    "https://api2.justyy.com",
    "https://api3.justyy.com",
    "https://steem-proxy.gikunju.workers.dev",
]


def to_secret_name(username: str) -> str:
    """Convert a Steem username (with dots/hyphens) to a valid env/secret name."""
    sanitized = username.replace(".", "_").replace("-", "_").upper()
    return f"{sanitized}_KEY"


def get_latest_authored_post(account: Account, author_name: str):
    """Fetch from the top of the author's blog and return the newest original post."""
    blog_entries = account.get_blog(limit=5)
    for post in blog_entries:
        if post.get("author") == author_name:
            return post
    return None


def main() -> None:
    voter_keys = {}
    for acct in VOTER_ACCOUNTS:
        secret_name = to_secret_name(acct)
        key = os.getenv(secret_name)
        if key and key.strip():
            voter_keys[acct] = key.strip()

    if not voter_keys:
        print("Error: No voter keys found in environment / GitHub Secrets!")
        exit(1)

    print(f"Loaded keys for {len(voter_keys)} / {len(VOTER_ACCOUNTS)} voter accounts.")

    try:
        print(f"Connecting to Steem nodes ({len(STEEM_NODES)} endpoints)...")
        stm = Steem(node=STEEM_NODES, keys=list(voter_keys.values()))

        targets_order = TARGET_AUTHORS.copy()
        random.shuffle(targets_order)

        total_votes_cast = 0
        total_already_voted = 0
        total_errors = 0

        for target_author in targets_order:
            print(f"\nScanning latest post for @{target_author}...")
            target_acct = Account(target_author, blockchain_instance=stm)
            latest_post = get_latest_authored_post(target_acct, target_author)

            if not latest_post:
                print(f"No original posts found at the top of @{target_author}'s blog.")
                continue

            permlink = latest_post.get("permlink")
            identifier = f"@{target_author}/{permlink}"
            print(f"Latest post found: {identifier}")

            comment = Comment(identifier, blockchain_instance=stm)
            active_votes = comment.get("active_votes") or []
            existing_voters = {
                v["voter"] for v in active_votes if v.get("percent", 0) != 0
            }

            pending_voters = [
                acct for acct in voter_keys.keys() if acct not in existing_voters
            ]
            already_count = len(voter_keys) - len(pending_voters)
            total_already_voted += already_count

            if not pending_voters:
                print(
                    f"All {len(voter_keys)} loaded accounts have already voted on "
                    f"{identifier}. Skipping cleanly."
                )
                continue

            print(
                f"Casting {VOTE_WEIGHT}% upvotes on {identifier} for "
                f"{len(pending_voters)} remaining account(s)..."
            )

            for voter in pending_voters:
                try:
                    comment.upvote(weight=VOTE_WEIGHT, voter=voter)
                    print(f"  [OK] @{voter} upvoted {identifier} ({VOTE_WEIGHT}%).")
                    total_votes_cast += 1
                    time.sleep(VOTE_DELAY_SECONDS)
                except Exception as vote_err:
                    msg = str(vote_err).lower()
                    if "already voted" in msg or "identical" in msg:
                        print(f"  [SKIP] @{voter} already voted on {identifier}.")
                        total_already_voted += 1
                    else:
                        print(f"  [WARN] @{voter} failed on {identifier}: {vote_err}")
                        total_errors += 1

        print(
            f"\nRun complete -> Votes cast: {total_votes_cast}, "
            f"Already voted/skipped: {total_already_voted}, Vote warnings: {total_errors}."
        )
        exit(0)

    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        exit(1)


if __name__ == "__main__":
    main()
