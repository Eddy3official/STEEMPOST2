import os
import random
from beem import Steem
from beem.account import Account
from beem.comment import Comment

# =========================================================================
# 1. CONFIGURATION
# =========================================================================
TARGET_AUTHORS = ["thestorybook", "cookfood"]
VOTE_WEIGHT = 100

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
    # Checks up to 5 top entries to skip any reblogs/resteems without scanning history
    blog_entries = account.get_blog(limit=5)
    for post in blog_entries:
        if post.get("author") == author_name:
            return post
    return None


def main() -> None:
    # Load keys for all configured voter accounts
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

        # Shuffle target order so neither @thestorybook nor @cookfood is always favored
        targets_order = TARGET_AUTHORS.copy()
        random.shuffle(targets_order)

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

            # Safely collect voters who already upvoted this post
            comment = Comment(identifier, blockchain_instance=stm)
            active_votes = comment.get("active_votes") or []
            existing_voters = {v["voter"] for v in active_votes if v.get("percent", 0) > 0}

            # Find accounts with keys loaded that have NOT upvoted yet
            pending_voters = [
                acct for acct in voter_keys.keys() if acct not in existing_voters
            ]

            if not pending_voters:
                print(
                    f"All {len(voter_keys)} configured accounts have already upvoted "
                    f"{identifier}. Moving on..."
                )
                continue

            # Select one account randomly to cast a single 100% upvote this run
            chosen_voter = random.choice(pending_voters)
            print(
                f"Pending voters remaining: {len(pending_voters)}. "
                f"Selected @{chosen_voter} to upvote {identifier} at {VOTE_WEIGHT}%..."
            )

            comment.upvote(weight=VOTE_WEIGHT, voter=chosen_voter)
            print(f"Success: @{chosen_voter} upvoted {identifier} ({VOTE_WEIGHT}%).")

            # Exit immediately after 1 upvote so only one target/account runs per execution
            return

        print(
            "\nBoth @thestorybook and @cookfood latest posts are already upvoted "
            "by all configured accounts. Exiting cleanly."
        )

    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        exit(1)


if __name__ == "__main__":
    main()
