import datetime
import os
import random
import time

from beem import Steem
from beem.account import Account
from beem.comment import Comment
from beem.discussions import Discussions_by_created

# =========================================================================
# GITHUB ACTIONS RUNTIME DELAY BUFFER
# =========================================================================
random_delay_seconds = random.randint(0, 0)
print(f"[DELAY] Sleeping {random_delay_seconds / 60:.1f} minutes ({random_delay_seconds}s) before running...")
time.sleep(random_delay_seconds)

# =========================================================================
# 1. CONFIGURATION
# =========================================================================
MY_ACCOUNT = "blog.god"
MIN_RC_THRESHOLD = 70.0
UPVOTE_WEIGHT = 6.0
FOOTER_IMAGE_URL = "https://cdn.steemitimages.com/DQmeJV5dmDXBLXQHGxdfsDggpQNgBymH7wuuQSZ4pmyACVi/1000029381.png"
REWARD_PAGE_URL = "https://shorturl.at/00Pgu"

# Newcomer, post age & STEEM balance filters
MAX_POST_AGE_MINUTES = 15
MAX_ACCOUNT_AGE_DAYS = 30
MIN_STEEM_BALANCE = 0.0
MAX_STEEM_BALANCE = 300
ZERO_BAL_MIN_REWARD = 19.3
ZERO_BAL_MAX_REWARD = 73.0
SCAN_POST_LIMIT = 100

# Reply verification polling settings (Steem block time is ~3s)
REPLY_VERIFY_POLL_INTERVAL = 3.5
REPLY_VERIFY_MAX_WAIT_SECONDS = 21.0

STEEM_NODES = [
    "https://api.moecki.online",
    "https://api.campingclub.me",
    "https://api2.justyy.com",
    "https://api3.justyy.com",
]

# =========================================================================
# 2. PRESET COMMENT LIBRARIES (SHORT & VARIED)
# =========================================================================
DOUBLED_COMMENT_TEMPLATES = [
    "Welcome to Steem, @{author}! With **{steem_balance:.3f} STEEM** in your wallet, you've unlocked a **{reward_str} STEEM** newcomer reward (2x your balance). Claim it below!",
    "Great post, @{author}! Our newcomer curation spotted **{steem_balance:.3f} STEEM** on your account, so we're doubling it to **{reward_str} STEEM**. Tap below to claim.",
    "Hey @{author}, welcome aboard! You currently hold **{steem_balance:.3f} STEEM**—that qualifies you for a **{reward_str} STEEM** reward (double your balance). Claim yours below.",
    "Nice work, @{author}! As a new Steemian holding **{steem_balance:.3f} STEEM**, you can claim a **{reward_str} STEEM** curation bonus (2x) right now.",
    "Shout-out to @{author} for sharing this! Your **{steem_balance:.3f} STEEM** balance earns you a doubled newcomer reward of **{reward_str} STEEM**. Claim it below!",
    "Welcome to the blockchain, @{author}! We're matching your **{steem_balance:.3f} STEEM** at 2x—head over to claim your **{reward_str} STEEM** reward.",
    "Keep posting, @{author}! With **{steem_balance:.3f} STEEM** in your account, you're eligible to claim **{reward_str} STEEM** (double your balance) through our newcomer program.",
    "Awesome contribution, @{author}! Since you hold **{steem_balance:.3f} STEEM**, a doubled **{reward_str} STEEM** newcomer reward is waiting for you below.",
    "Glad to see you active on Steem, @{author}! Your **{steem_balance:.3f} STEEM** balance unlocks a **{reward_str} STEEM** reward (2x). Use the button below to claim.",
    "Props on the post, @{author}! Newcomers with **{steem_balance:.3f} STEEM** receive double—claim your **{reward_str} STEEM** curation reward below.",
    "Hello @{author}! Our curation tracker noticed your **{steem_balance:.3f} STEEM** balance and lined up a 2x reward of **{reward_str} STEEM** for you to claim.",
    "Big welcome, @{author}! You've got **{steem_balance:.3f} STEEM** in your wallet, and we're doubling that to **{reward_str} STEEM**. Claim your reward below!",
    "Thanks for contributing to Steem, @{author}! Your **{steem_balance:.3f} STEEM** qualifies you for a **{reward_str} STEEM** newcomer payout (2x).",
    "Way to start strong, @{author}! Holding **{steem_balance:.3f} STEEM** puts you in line for **{reward_str} STEEM** (double your balance). Claim below.",
]

ZERO_BALANCE_COMMENT_TEMPLATES = [
    "Welcome to Steem, @{author}! Your wallet is currently at **0.000 STEEM**, so our newcomer program is awarding you a **{reward_str} STEEM** starter reward. Claim it below!",
    "Great first steps, @{author}! Since your account holds **0.000 STEEM**, we've selected you for a **{reward_str} STEEM** newcomer bonus. Tap below to claim.",
    "Hey @{author}, welcome aboard! With **0.000 STEEM** in your balance right now, you've been granted a **{reward_str} STEEM** curation reward to get started.",
    "Nice post, @{author}! Our newcomer tracker noticed your **0.000 STEEM** balance and lined up a **{reward_str} STEEM** welcome reward for you below.",
    "Shout-out to @{author} for sharing this! You're starting at **0.000 STEEM**, so we're gifting you a **{reward_str} STEEM** newcomer reward—claim it below!",
    "Welcome to the blockchain, @{author}! Accounts starting at **0.000 STEEM** qualify for a starter drop—yours is **{reward_str} STEEM**. Claim it below!",
    "Glad to have you here, @{author}! Even at **0.000 STEEM**, our curation program has a **{reward_str} STEEM** newcomer reward waiting for you.",
    "Awesome contribution, @{author}! Since your wallet currently shows **0.000 STEEM**, you can claim a **{reward_str} STEEM** newcomer boost right now.",
    "Keep posting, @{author}! Starting with **0.000 STEEM**? We've assigned you a **{reward_str} STEEM** newcomer curation reward—tap below to claim.",
    "Big welcome, @{author}! Your balance sits at **0.000 STEEM**, so we're kicking things off for you with a **{reward_str} STEEM** reward. Claim yours below!",
]

# =========================================================================
# 3. ACCOUNT & BLOCKCHAIN SCANNING HELPERS
# =========================================================================
def parse_utc_datetime(raw_dt):
    if not raw_dt:
        return None
    if isinstance(raw_dt, datetime.datetime):
        dt = raw_dt
    else:
        dt_str = str(raw_dt).strip().replace("Z", "+00:00")
        dt = datetime.datetime.fromisoformat(dt_str)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt.astimezone(datetime.timezone.utc)


def get_post_age_minutes(post):
    created_raw = post.get("created") or post.get("timestamp")
    created_dt = parse_utc_datetime(created_raw)
    if created_dt is None:
        return None
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    return (now_utc - created_dt).total_seconds() / 60.0


def get_account_age_days(acc):
    created_dt = parse_utc_datetime(acc.get("created"))
    if created_dt is None:
        return None
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    return (now_utc - created_dt).total_seconds() / 86400.0


def get_liquid_steem_balance(acc):
    try:
        balances = acc.balances
        if isinstance(balances, dict) and "STEEM" in balances:
            val = balances["STEEM"]
            return float(val.amount) if hasattr(val, "amount") else float(str(val).split()[0])
    except Exception as err:
        print(f"[SCAN] acc.balances read issue for @{acc.name}: {err}")

    try:
        raw_bal = acc.get("balance")
        if raw_bal is not None:
            return float(raw_bal.amount) if hasattr(raw_bal, "amount") else float(str(raw_bal).split()[0])
    except Exception as err:
        print(f"[SCAN] raw balance read issue for @{acc.name}: {err}")

    return None


def get_recently_commented_authors(blockchain_instance, limit=200):
    commented_authors = set()
    try:
        acc = Account(MY_ACCOUNT, blockchain_instance=blockchain_instance)
        for op in acc.get_account_history(-1, limit, only_ops=["comment"]):
            if op.get("author") == MY_ACCOUNT and op.get("parent_author"):
                commented_authors.add(op["parent_author"])
        print(f"[SCAN] Loaded {len(commented_authors)} recently commented authors to skip.")
    except Exception as err:
        print(f"[SCAN] Could not load recent comment history: {err}")
    return commented_authors


def already_commented(author, permlink, blockchain_instance):
    try:
        post_obj = Comment(f"@{author}/{permlink}", blockchain_instance=blockchain_instance)
        for reply in post_obj.get_replies():
            if reply.get("author") == MY_ACCOUNT:
                return True
    except Exception as err:
        print(f"[SCAN] Could not check replies on @{author}/{permlink}: {err}")
    return False


def _find_reply_on_instance(parent_author, parent_permlink, stm_instance):
    parent_obj = Comment(f"@{parent_author}/{parent_permlink}", blockchain_instance=stm_instance)
    parent_obj.refresh()
    for reply in parent_obj.get_replies():
        if reply.get("author") == MY_ACCOUNT:
            return reply.get("permlink") or "verified"
    return None


def verify_reply_exists(
    parent_author,
    parent_permlink,
    primary_stm,
    secondary_node_url=None,
    poll_interval=REPLY_VERIFY_POLL_INTERVAL,
    max_wait=REPLY_VERIFY_MAX_WAIT_SECONDS,
):
    secondary_stm = None
    if secondary_node_url and secondary_node_url != primary_stm.rpc.url:
        try:
            secondary_stm = Steem(
                node=[secondary_node_url],
                num_retries=1,
                num_retries_call=1,
                timeout=15,
            )
        except Exception as err:
            print(f"[VERIFY] Could not init secondary check node {secondary_node_url}: {err}")

    deadline = time.monotonic() + max_wait
    attempt = 0

    while True:
        attempt += 1
        time.sleep(poll_interval)

        for label, instance in (("primary", primary_stm), ("secondary", secondary_stm)):
            if instance is None:
                continue
            try:
                found_permlink = _find_reply_on_instance(parent_author, parent_permlink, instance)
                if found_permlink:
                    print(
                        f"[VERIFY] Confirmed reply ({found_permlink}) via {label} node "
                        f"({instance.rpc.url}) on attempt {attempt}."
                    )
                    return found_permlink
            except Exception as err:
                print(
                    f"[VERIFY] Poll attempt {attempt} ({label} node {instance.rpc.url}) "
                    f"on @{parent_author}/{parent_permlink} error: {err}"
                )

        if time.monotonic() >= deadline:
            break

    return None


def try_reply_on_post(target, comment_body, posting_key):
    ordered_nodes = list(STEEM_NODES)
    random.shuffle(ordered_nodes)

    for idx, node_url in enumerate(ordered_nodes):
        fallback_node_url = ordered_nodes[(idx + 1) % len(ordered_nodes)] if len(ordered_nodes) > 1 else None
        try:
            stm = Steem(
                node=[node_url],
                keys=[posting_key],
                num_retries=1,
                num_retries_call=1,
                timeout=15,
            )
            parent_comment = Comment(
                f"@{target['author']}/{target['permlink']}",
                blockchain_instance=stm,
            )
            print(
                f"[COMMENT] Broadcasting reply via {node_url} "
                f"on @{target['author']}/{target['permlink']}..."
            )
            parent_comment.reply(
                body=comment_body,
                title="",
                author=MY_ACCOUNT,
            )
            print(
                f"[COMMENT] Broadcast accepted by {node_url}; polling up to "
                f"{REPLY_VERIFY_MAX_WAIT_SECONDS:.0f}s for indexing confirmation..."
            )

            verified_permlink = verify_reply_exists(
                target["author"],
                target["permlink"],
                stm,
                secondary_node_url=fallback_node_url,
            )
            if verified_permlink:
                return stm, verified_permlink

            print(
                f"[WARN] Reply broadcast via {node_url} was not indexed within "
                f"{REPLY_VERIFY_MAX_WAIT_SECONDS:.0f}s; trying next node..."
            )
        except Exception as err:
            print(f"[COMMENT] Broadcast failed on {node_url}: {err}")

    return None, None


def find_newcomer_posts(blockchain_instance):
    print(
        f"[SCAN] Scanning latest {SCAN_POST_LIMIT} blockchain posts "
        f"(post age < {MAX_POST_AGE_MINUTES}m, account age <= {MAX_ACCOUNT_AGE_DAYS}d, "
        f"STEEM in [{MIN_STEEM_BALANCE}, {MAX_STEEM_BALANCE}])..."
    )
    recently_commented = get_recently_commented_authors(blockchain_instance)
    checked_authors = set()
    candidates = []
    scanned_count = 0

    try:
        discussions = Discussions_by_created(
            {"limit": SCAN_POST_LIMIT, "tag": ""},
            blockchain_instance=blockchain_instance,
        )
        for post in discussions:
            scanned_count += 1
            author = str(post.get("author") or "").strip()
            permlink = str(post.get("permlink") or "").strip()

            if not author or not permlink or author == MY_ACCOUNT:
                continue

            post_age_mins = get_post_age_minutes(post)
            if post_age_mins is None or post_age_mins >= MAX_POST_AGE_MINUTES:
                continue

            if author in checked_authors:
                continue
            checked_authors.add(author)

            if author in recently_commented:
                print(f"[SCAN] Skip @{author}: already commented on this author recently.")
                continue

            try:
                acc = Account(author, blockchain_instance=blockchain_instance)
            except Exception as err:
                print(f"[SCAN] Could not load @{author}: {err}")
                continue

            age_days = get_account_age_days(acc)
            if age_days is None or age_days > MAX_ACCOUNT_AGE_DAYS:
                continue

            steem_balance = get_liquid_steem_balance(acc)
            if steem_balance is None:
                continue

            if not (MIN_STEEM_BALANCE <= steem_balance <= MAX_STEEM_BALANCE):
                continue

            if already_commented(author, permlink, blockchain_instance):
                print(f"[SCAN] Skip @{author}/{permlink}: already commented.")
                continue

            print(
                f"[SCAN] Candidate newcomer @{author}/{permlink} "
                f"(post_age={post_age_mins:.1f}m, acc_age={age_days:.1f}d, balance={steem_balance:.3f} STEEM)"
            )
            candidates.append({
                "author": author,
                "permlink": permlink,
                "steem_balance": steem_balance,
                "age_days": age_days,
                "post_age_mins": post_age_mins,
            })

        print(f"[SCAN] Checked {scanned_count} posts; found {len(candidates)} candidate(s).")
    except Exception as err:
        print(f"[SCAN] Error during blockchain scan: {err}")

    return candidates

# =========================================================================
# 4. COMMENT BUILDER (LIGHTWEIGHT, CROSS-PLATFORM BUTTON & FOOTER)
# =========================================================================
def build_comment_body(target):
    steem_balance = target["steem_balance"]
    current_year = datetime.datetime.now(datetime.timezone.utc).year

    if steem_balance <= 0.0:
        reward_steem = round(random.uniform(ZERO_BAL_MIN_REWARD, ZERO_BAL_MAX_REWARD), 3)
        reward_str = f"{reward_steem:.3f}"
        template = random.choice(ZERO_BALANCE_COMMENT_TEMPLATES)
    else:
        reward_steem = steem_balance * 2.0
        reward_str = f"{reward_steem:.3f}"
        template = random.choice(DOUBLED_COMMENT_TEMPLATES)

    message = template.format(
        author=target["author"],
        steem_balance=steem_balance,
        reward_str=reward_str,
    )

    claim_button = (
        f'<center>\n'
        f'  <table>\n'
        f'    <tr>\n'
        f'      <th><a href="{REWARD_PAGE_URL}">&#127873; Claim {reward_str} STEEM Reward</a></th>\n'
        f'    </tr>\n'
        f'  </table>\n'
        f'</center>'
    )

    footer_block = (
        f'<hr />\n'
        f'<div class="pull-left">\n'
        f'  <sub>Curated by @{MY_ACCOUNT} ©EGM {current_year}</sub>\n'
        f'</div>\n'
        f'<div class="pull-right">\n'
        f'  <img src="{FOOTER_IMAGE_URL}" width="110" alt="EGM" />\n'
        f'</div>'
    )

    return f"{message}\n\n{claim_button}\n\n{footer_block}"

# =========================================================================
# 5. MAIN EXECUTION
# =========================================================================
print("[BOOT] Starting Steem newcomer curation commenting bot...")
MY_PRIVATE_POSTING_KEY = os.getenv("STEEM_POSTING_KEY")
if not MY_PRIVATE_POSTING_KEY:
    print("[BOOT] Error: STEEM_POSTING_KEY secret is missing!")
    exit(1)

try:
    print(f"[STEEM] Connecting to {len(STEEM_NODES)} RPC nodes for @{MY_ACCOUNT}...")
    stm = Steem(
        node=STEEM_NODES,
        keys=[MY_PRIVATE_POSTING_KEY],
        num_retries=1,
        num_retries_call=1,
        timeout=15,
    )
    print(f"[STEEM] Active node: {stm.rpc.url}")

    account_info = Account(MY_ACCOUNT, blockchain_instance=stm)
    rc_manabar = account_info.get_rc_manabar()
    current_rc = (rc_manabar["current_mana"] / rc_manabar["max_mana"]) * 100
    print(f"[STEEM] @{MY_ACCOUNT} Resource Credits: {current_rc:.2f}% (min required: {MIN_RC_THRESHOLD:.2f}%)")

    if current_rc < MIN_RC_THRESHOLD:
        print(f"[HALT] Safety Halt: RC ({current_rc:.2f}%) below {MIN_RC_THRESHOLD}%.")
        exit(0)

    candidates = find_newcomer_posts(stm)
    if not candidates:
        print("[HALT] No eligible newcomer post found this run. Exiting cleanly.")
        exit(0)

    posted = False
    for target in candidates:
        comment_body = build_comment_body(target)
        active_stm, used_permlink = try_reply_on_post(target, comment_body, MY_PRIVATE_POSTING_KEY)
        if not used_permlink:
            print(f"[WARN] Could not verify comment on @{target['author']}/{target['permlink']}; trying next candidate...")
            continue

        print(f"[COMMENT] Verified comment ({used_permlink}) on @{target['author']}/{target['permlink']}!")
        posted = True

        try:
            print(f"[VOTE] Upvoting @{target['author']}/{target['permlink']} with {UPVOTE_WEIGHT:.1f}% weight...")
            target_post = Comment(
                f"@{target['author']}/{target['permlink']}",
                blockchain_instance=active_stm or stm,
            )
            target_post.upvote(weight=UPVOTE_WEIGHT, voter=MY_ACCOUNT)
            print(f"[VOTE] Successfully upvoted @{target['author']}/{target['permlink']} ({UPVOTE_WEIGHT:.1f}%)!")
        except Exception as vote_err:
            print(f"[VOTE] Warning: Upvote failed on @{target['author']}/{target['permlink']}: {vote_err}")
        break

    if not posted:
        print("[HALT] Could not post/verify on any candidate in this run. Exiting cleanly.")
        exit(0)

except Exception as e:
    print(f"[CRITICAL] CRITICAL ERROR: {e}")
    exit(1)
